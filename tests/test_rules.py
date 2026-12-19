import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pytest
from mcp_server import engine as E

@pytest.fixture
def s():
    return json.loads(E.SEED.read_text(encoding="utf-8"))

def test_study_kafe_ekosistemi_veri_butunlugu(s):
    districts = {c["district"] for c in s["cafes"]}
    assert districts == {"Konyaaltı", "Muratpaşa", "Kepez", "Döşemealtı"}
    assert len(s["cafes"]) == 18
    assert len(s.get("vibe_notes", [])) >= 18
    for c in s["cafes"]:
        ts = E.tables_of(s, c["cafe_id"])
        assert len(ts) == c["total_tables"]
        assert sum(t["has_socket"] for t in ts) == c["socket_tables"]
        assert sum(t["reservable"] for t in ts) == c["reservation_quota"] == round(c["total_tables"] * 0.40)
        assert c.get("weekly_menu")
        assert len(c.get("vibe_tags", [])) >= 2

def test_demo_senaryosu_ve_dosemealti(s):
    r_ksl = E.match(s, district="Konyaaltı", neighborhood="Kültür", noise="Sessiz", needs_socket=True, area="kapali")[0]
    assert (r_ksl["cafe_id"], r_ksl["table_id"], r_ksl["color"]) == ("KSL", "M-03", "mavi")
    r_dos = E.match(s, district="Döşemealtı", noise="Sessiz", needs_socket=True, fiber=True)
    assert len(r_dos) >= 1 and r_dos[0]["color"] == "mavi"

def test_randevu_ve_qr_akisi(s):
    rid = E.reserve(s, "KSL", "M-03", "15:00", "Test")["reservation_id"]
    assert E.color(E.table(s, "KSL", "M-03")) == "sari"
    with pytest.raises(E.RuleError):
        E.check_in(s, "KSL", "M-03")  # başkasının randevusu
    E.check_in(s, "KSL", "M-03", reservation_id=rid)
    assert E.color(E.table(s, "KSL", "M-03")) == "kirmizi"
    E.check_out(s, "KSL", "M-03")
    assert E.color(E.table(s, "KSL", "M-03")) == "mavi"

def test_yesil_masaya_randevu_yok(s):
    t = next(t for t in E.tables_of(s, "KSL") if E.color(t) == "yesil")
    with pytest.raises(E.RuleError, match="kontenjan"):
        E.reserve(s, "KSL", t["table_id"], "15:00", "x")

def test_yuzde85_durdurma(s):
    assert E.stats(s, "KTA")["reservations_stopped"]
    t = next((t for t in E.tables_of(s, "KTA") if E.color(t) == "mavi"), E.tables_of(s, "KTA")[0])
    with pytest.raises(E.RuleError, match="85"):
        E.reserve(s, "KTA", t["table_id"], "15:00", "x")
    assert not E.match(s, neighborhood="Kaleiçi")

def test_unutulan_cikis_sabit_4_saat_kapanir_ve_uzatilir(s):
    assert not E.sweep(s)  # 14:00 başlangıcında hiçbir oturum 240 dk sınırını aşmaz
    t = next(t for t in E.tables_of(s, "KSL") if t["status"] == "occupied")
    assert E.timeout_min(s, t) == 240
    assert E.remaining_min(s, t) >= 5  # ML modeli tahmini kalan süreyi hesaplamaya devam eder
    closed = E.advance(s, 15)
    assert sum(c["reason"] == "ai_zaman_asimi" and c["limit_min"] == 240 for c in closed) >= 18
    # Süreyi Uzat (QR) testi: yeni giriş yap, 200 dk ilerlet, uzat, 200 dk daha ilerlet -> hâlâ dolu
    E.check_in(s, "KSL", "M-03")
    E.advance(s, 200)
    assert E.table(s, "KSL", "M-03")["status"] == "occupied"
    ext = E.extend_session(s, "KSL", "M-03")
    assert ext["new_limit_min"] == 240
    E.advance(s, 200)
    assert E.table(s, "KSL", "M-03")["status"] == "occupied"
    E.advance(s, 45)
    assert E.table(s, "KSL", "M-03")["status"] == "free"

def test_gelmeyen_randevu_serbest(s):
    E.reserve(s, "KSL", "M-03", "14:30", "x")
    assert any(c["table_id"] == "M-03" and c["reason"] == "randevu_gelmedi" for c in E.advance(s, 46))

def test_ml_model_baseline_kiyaslamasi():
    m = json.loads((E.ROOT / "model/metrikler.json").read_text(encoding="utf-8"))
    by_name = {r["name"]: r for r in m["models"]}
    baseline = next(r for r in m["models"] if r["type"] == "Baseline")
    winner = next(r for r in m["models"] if r["is_winner"])
    assert len(m["models"]) >= 4
    assert winner["type"] == "ML"
    assert winner["mae"] < baseline["mae"]
    assert winner["rmse"] < baseline["rmse"]
