"""Portalı tek dosya olarak üretir: portal/index.html (çevrimdışı uygulama) ve portal/artifact.html."""
import base64, io, json, hashlib
from pathlib import Path
import pandas as pd
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]

def load_logo_data_uri():
    p = ROOT / "portal/logo.png"
    if not p.exists():
        return ""
    im = Image.open(p).convert("RGB")
    im.thumbnail((320, 320), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="JPEG", quality=92, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")
state = json.loads((ROOT / "data/antalya_kafeler_durum.json").read_text(encoding="utf-8"))
h = pd.read_csv(ROOT / "data/qr_oturum_gecmisi.csv", parse_dates=["check_in"])
h["end"] = h.check_in + pd.to_timedelta(h.actual_duration_min, unit="min")
h["day"] = h.check_in.dt.normalize()
ndays = h["day"].nunique()
tot = {c["cafe_id"]: c["total_tables"] for c in state["cafes"]}

# 1. Genel saatlik ortalama doluluk (%) (geriye dönük uyumluluk)
hourly = {cid: [] for cid in tot}
for hr in range(8, 23):
    at = h["day"] + pd.Timedelta(hours=hr, minutes=30)
    n = h[(h.check_in <= at) & (h["end"] > at)].groupby("cafe_id").size()
    for cid in tot:
        hourly[cid].append(dict(h=hr, v=min(100, int(round(100 * n.get(cid, 0) / ndays / tot[cid])))))

# 2. Tüm 120 gün (Ağustos–Aralık 2026 · 18 hafta · 5 ay) için kafe bazlı kompakt günlük matris
# Her gün kaydı: [sum_duration_min, session_count, aktif_masa_08, ..., aktif_masa_22]
all_days = sorted(h["day"].unique())
day_to_idx = {d: i for i, d in enumerate(all_days)}
days_iso = [d.strftime("%Y-%m-%d") for d in all_days]

# Saatlik aktif masa sayıları (cafe_id, day_idx, hr_offset) -> int
daily = {cid: [[0] * 17 for _ in range(len(all_days))] for cid in tot}
h["d_idx"] = h["day"].map(day_to_idx)
agg_dur = h.groupby(["cafe_id", "d_idx"])["actual_duration_min"].agg(["sum", "count"])
for (cid, di), row in agg_dur.iterrows():
    daily[cid][int(di)][0] = int(round(row["sum"]))
    daily[cid][int(di)][1] = int(row["count"])

for hi, hr in enumerate(range(8, 23)):
    at = h["day"] + pd.Timedelta(hours=hr, minutes=30)
    act = h[(h["check_in"] <= at) & (h["end"] > at)].groupby(["cafe_id", "d_idx"]).size()
    for (cid, di), cnt in act.items():
        daily[cid][int(di)][2 + hi] = int(cnt)

# 3. Kafe bazlı en çok tercih edilen masa tipleri ve sınav/yoğun hafta etkisi
prefs = {}
for cid, g in h.groupby("cafe_id"):
    ex1 = g[g.is_exam_week == 1]["actual_duration_min"].mean()
    ex0 = g[g.is_exam_week == 0]["actual_duration_min"].mean()
    boost = int(round((ex1 / ex0 - 1) * 100)) if ex0 and pd.notna(ex1) else 0
    prefs[cid] = dict(
        socket_pct=int(round(g["has_socket"].mean() * 100)),
        indoor_pct=int(round(g["is_indoor"].mean() * 100)),
        solo_pct=int(round((g["is_group"] == 0).mean() * 100)),
        avg_min=int(round(g["actual_duration_min"].mean())),
        exam_boost_pct=boost,
        sessions=int(len(g)),
    )

model_json = json.loads((ROOT / "model/sure_tablosu.json").read_text(encoding="utf-8"))
data = dict(
    state=state,
    hourly=hourly,
    days=days_iso,
    daily=daily,
    prefs=prefs,
    model=model_json["table"],
    winner_model=model_json.get("winner_model", ""),
    metrics=json.loads((ROOT / "model/metrikler.json").read_text(encoding="utf-8")),
    chunks=json.loads((ROOT / "rag/chunks.json").read_text(encoding="utf-8")),
)
data["version"] = hashlib.md5(json.dumps(data, sort_keys=True).encode()).hexdigest()[:8]
blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
logo_uri = load_logo_data_uri()
page = (ROOT / "portal/template.html").read_text(encoding="utf-8")
page = (
    page.replace("/*ENGINE*/", (ROOT / "portal/engine.js").read_text(encoding="utf-8"))
        .replace("/*QR*/", (ROOT / "portal/vendor/qrcode.js").read_text(encoding="utf-8"))
        .replace("/*DATA*/", blob)
        .replace("/*LOGO*/", logo_uri)
)
(ROOT / "portal/artifact.html").write_text(page, encoding="utf-8")
(ROOT / "portal/index.html").write_text(
    '<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
    '<style>body{margin:0}img{max-width:100%}[hidden]{display:none!important}</style></head><body>\n'
    + page + "\n</body></html>",
    encoding="utf-8",
)
print("boyut KB:", len(page) // 1024)
