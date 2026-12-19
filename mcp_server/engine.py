"""Kural motoru: sistem kuralları + ML tabanlı P95 tahminleme. MCP sunucusu ve testler bunu kullanır."""
import json, shutil
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEED = ROOT / "data/antalya_kafeler_durum.json"
LIVE = ROOT / "data/canli_durum.json"
HOLD_MIN, WINDOW_MIN, AUTO_CLOSE_MIN = 15, 60, 240
ALLOWED_LEAD_MINS = (30, 60)

_MODEL_CACHE = None

def _model_data():
    global _MODEL_CACHE
    if _MODEL_CACHE is None:
        _MODEL_CACHE = json.loads((ROOT / "model/sure_tablosu.json").read_text(encoding="utf-8"))
    return _MODEL_CACHE

class RuleError(ValueError):
    pass

def load(path=LIVE):
    path = Path(path)
    if not path.exists():
        shutil.copy(SEED, path)
    return json.loads(path.read_text(encoding="utf-8"))

def save(s, path=LIVE):
    Path(path).write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")

def reset(path=LIVE):
    shutil.copy(SEED, path)
    return load(path)

def now(s):
    return datetime.fromisoformat(s["demo_now"])

def slot(h):
    return "sabah" if 8 <= h < 12 else "ogle" if 12 <= h < 17 else "aksam"

def cafe(s, cid):
    for c in s["cafes"]:
        if c["cafe_id"] == cid:
            return c
    raise RuleError(f"Kafe bulunamadı: {cid}")

def table(s, cid, tid):
    for t in s["tables"]:
        if t["cafe_id"] == cid and t["table_id"] == tid:
            return t
    raise RuleError(f"Masa bulunamadı: {cid} {tid}")

def tables_of(s, cid):
    return [t for t in s["tables"] if t["cafe_id"] == cid]

def color(t):
    return {"occupied": "kirmizi", "upcoming": "sari"}.get(t["status"], "mavi" if t["reservable"] else "yesil")

def quantiles(s, t):
    md = _model_data()
    tbl, base = md["table"], md.get("baseline_table", {})
    start = datetime.fromisoformat(t["session"]["check_in"])
    sl = slot(start.hour)
    we = int(start.weekday() >= 5)
    ex = int(bool(s.get("is_exam_week", True)))
    k = f"{t['cafe_id']}|{sl}|{int(t['has_socket'])}|{we}|{ex}"
    if k in tbl:
        return tbl[k]
    bk = f"{t['cafe_id']}|{sl}|{int(t['has_socket'])}"
    return base.get(bk) or tbl.get(bk) or [60, 100, 140, 180, 210]

def elapsed(s, t):
    return int((now(s) - datetime.fromisoformat(t["session"]["check_in"])).total_seconds() // 60)

def timeout_min(s, t):
    return AUTO_CLOSE_MIN  # Sabit 4 saat (240 dk) otomatik kapatma; ML modeli kalan süreyi tahmin eder

def remaining_min(s, t):
    e, q = elapsed(s, t), quantiles(s, t)
    if len(q) >= 39:
        longer = [v for v in q if v > e]
        return max(5, longer[len(longer) // 2] - e) if longer else 5
    for v in q[1:]:
        if v > e:
            return max(5, v - e)
    return 5

def stats(s, cid):
    ts = tables_of(s, cid)
    c = cafe(s, cid)
    occ = sum(t["status"] == "occupied" for t in ts)
    up = sum(t["status"] == "upcoming" for t in ts)
    free_q = sum(color(t) == "mavi" for t in ts)
    ratio = occ / len(ts)
    stopped = ratio > s["rules"]["stop_occupancy"]
    return dict(
        total=len(ts), occupied=occ, upcoming=up, free_walkin=sum(color(t) == "yesil" for t in ts),
        free_reservable=free_q, quota=c["reservation_quota"], occupancy=round(ratio, 3),
        reservations_stopped=stopped, open_for_reservation=0 if stopped else free_q
    )

def sweep(s):
    """Randevu zaman aşımı (15 dk) ve ML P95 otomatik oturum kapatma."""
    closed = []
    for t in s["tables"]:
        if t["status"] == "upcoming" and now(s) > datetime.fromisoformat(t["reservation"]["time"]) + timedelta(minutes=HOLD_MIN):
            closed.append(dict(cafe_id=t["cafe_id"], table_id=t["table_id"], reason="randevu_gelmedi"))
            t.update(status="free", reservation=None)
        elif t["status"] == "occupied":
            e, limit = elapsed(s, t), timeout_min(s, t)
            closing = now(s).strftime("%H:%M") >= cafe(s, t["cafe_id"])["close"]
            if e > limit or closing:
                closed.append(dict(
                    cafe_id=t["cafe_id"], table_id=t["table_id"], reason="ai_zaman_asimi",
                    elapsed_min=e, limit_min=limit
                ))
                t.update(status="free", session=None)
    return closed

def advance(s, minutes):
    if not 0 < minutes <= 600:
        raise RuleError("Süre 1-600 dakika olmalı")
    s["demo_now"] = (now(s) + timedelta(minutes=minutes)).isoformat(timespec="minutes")
    return sweep(s)

def reserve(s, cid, tid, time, name):
    t, st = table(s, cid, tid), stats(s, cid)
    if st["reservations_stopped"]:
        raise RuleError("Doluluk %85'i geçti; yeni randevu alınmıyor")
    if not t["reservable"]:
        raise RuleError("Bu masa walk-in'e ayrılmış; %40 randevu kontenjanında değil")
    if t["status"] != "free":
        raise RuleError("Masa şu anda boş değil")
    at = datetime.combine(now(s).date(), datetime.strptime(time, "%H:%M").time())
    lead = int(round((at - now(s)).total_seconds() / 60))
    if lead not in ALLOWED_LEAD_MINS:
        raise RuleError("Randevu yalnızca şimdiden 30 dk veya 1 saat sonrası için oluşturulabilir")
    if time >= cafe(s, cid)["close"]:
        raise RuleError("Kafe o saatte kapalı")
    rid = f"R-{cid}-{tid}-{at:%H%M}"
    t.update(status="upcoming", reservation=dict(reservation_id=rid, time=at.isoformat(timespec="minutes"), name=name))
    return dict(reservation_id=rid, cafe_id=cid, table_id=tid, time=time, lead_min=lead)

def check_in(s, cid, tid, party=1, reservation_id=None):
    t = table(s, cid, tid)
    if t["status"] == "occupied":
        raise RuleError("Masa dolu")
    if t["status"] == "upcoming" and t["reservation"]["reservation_id"] != reservation_id:
        res_dt = datetime.fromisoformat(t["reservation"]["time"])
        rel_dt = res_dt + timedelta(minutes=HOLD_MIN)
        rem = int(round((res_dt - now(s)).total_seconds() / 60))
        if rem > 0:
            raise RuleError(
                f"Bu masa {res_dt:%H:%M} randevusu için ayrıldı (randevuya {rem} dk kaldı). "
                f"{rel_dt:%H:%M} saatine kadar gelinmezse otomatik serbest kalır."
            )
        raise RuleError(
            f"Bu masa {res_dt:%H:%M} randevusu için 15 dk bekleme süresinde tutuluyor "
            f"({rel_dt:%H:%M} saatinde serbest kalır)."
        )
    if party != 1:
        raise RuleError("Her QR girişi tekil (1 kişi = 1 QR) olarak yapılır")
    t.update(
        status="occupied", reservation=None,
        session=dict(session_id=f"S-{cid}-{tid}-{now(s):%H%M}", party=1, check_in=s["demo_now"])
    )
    c = cafe(s, cid)
    return dict(session_id=t["session"]["session_id"], reward="Wi-Fi erişimi + Odak Puanı", campaign=c["qr_campaign"])

def check_out(s, cid, tid):
    t = table(s, cid, tid)
    if t["status"] != "occupied":
        raise RuleError("Masada aktif oturum yok")
    t.update(status="free", session=None)
    return dict(ok=True, campaign=cafe(s, cid)["qr_campaign"])

def extend_session(s, cid, tid):
    t = table(s, cid, tid)
    if t["status"] != "occupied" or not t.get("session"):
        raise RuleError("Masada uzatılacak aktif oturum yok")
    t["session"]["check_in"] = s["demo_now"]
    t["session"]["extended"] = t["session"].get("extended", 0) + 1
    return dict(ok=True, session_id=t["session"]["session_id"], new_limit_min=AUTO_CLOSE_MIN, check_in=s["demo_now"])

ORDER = {"Fiber": 2, "Standart": 1, "Kısıtlı": 0}
def match(s, district=None, neighborhood=None, noise=None, needs_socket=False, area=None, fiber=False,
          mode="randevu", party=1, limit=3):
    """area: 'kapali' | 'acik'. mode: 'randevu' (yalnız mavi) | 'simdi' (yeşil veya mavi)."""
    out = []
    for c in s["cafes"]:
        if district and c["district"] != district:
            continue
        if neighborhood and c["neighborhood"] != neighborhood:
            continue
        if noise and c["noise"] != noise:
            continue
        if fiber and c["internet"] != "Fiber":
            continue
        st = stats(s, c["cafe_id"])
        if mode == "randevu" and st["reservations_stopped"]:
            continue
        ok = [
            t for t in tables_of(s, c["cafe_id"])
            if color(t) in (("mavi",) if mode == "randevu" else ("yesil", "mavi"))
            and (not needs_socket or t["has_socket"])
            and (area is None or t["is_indoor"] == (area == "kapali"))
        ]
        if not ok:
            continue
        ok.sort(key=lambda t: (mode == "simdi" and color(t) != "yesil", t["table_id"]))
        out.append(dict(
            cafe_id=c["cafe_id"], cafe=c["name"], table_id=ok[0]["table_id"], color=color(ok[0]),
            alternatives=len(ok) - 1, occupancy=st["occupancy"], internet=c["internet"],
            campaign=c["qr_campaign"],
            _rank=(-ORDER.get(c["internet"], 0), -c["internet_mbps_synthetic"], st["occupancy"])
        ))
    out.sort(key=lambda r: r["_rank"])
    for r in out:
        del r["_rank"]
    return out[:limit]
