"""Portalı tek dosya olarak üretir: portal/index.html (çevrimdışı uygulama) ve portal/artifact.html."""
import json, hashlib
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
state = json.loads((ROOT / "data/antalya_kafeler_durum.json").read_text(encoding="utf-8"))
h = pd.read_csv(ROOT / "data/qr_oturum_gecmisi.csv", parse_dates=["check_in"])
end = h.check_in + pd.to_timedelta(h.actual_duration_min, unit="min")
day = h.check_in.dt.normalize()
ndays = day.nunique()
tot = {c["cafe_id"]: c["total_tables"] for c in state["cafes"]}

# 1. Saatlik ortalama doluluk (%)
hourly = {cid: [] for cid in tot}
for hr in range(8, 23):
    at = day + pd.Timedelta(hours=hr, minutes=30)
    n = h[(h.check_in <= at) & (end > at)].groupby("cafe_id").size()
    for cid in tot:
        hourly[cid].append(dict(h=hr, v=int(round(100 * n.get(cid, 0) / ndays / tot[cid]))))

# 2. Haftalık verimlilik özeti (Pzt-Paz ortalama doluluk % ve ortalama odak süresi dk)
DAYS_TR = ["Pzt", "Sal", "Çar", "Per", "Cum", "Cmt", "Paz"]
weekly = {cid: [] for cid in tot}
day_counts = h.groupby("weekday")["check_in"].apply(lambda s: s.dt.normalize().nunique()).to_dict()
at_14 = day + pd.Timedelta(hours=14, minutes=30)
active_14 = h[(h.check_in <= at_14) & (end > at_14)]
wd_occ = active_14.groupby(["cafe_id", "weekday"]).size()
wd_avg = h.groupby(["cafe_id", "weekday"])["actual_duration_min"].mean()
for cid in tot:
    for wd, lbl in enumerate(DAYS_TR):
        d_n = max(1, day_counts.get(wd, 1))
        occ_pct = int(round(100 * wd_occ.get((cid, wd), 0) / d_n / tot[cid]))
        avg_m = int(round(wd_avg.get((cid, wd), 90)))
        weekly[cid].append(dict(d=lbl, occ=min(100, occ_pct), avg=avg_m))

# 3. Kafe bazlı en çok tercih edilen masa tipleri ve sınav haftası etkisi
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
    weekly=weekly,
    prefs=prefs,
    model=model_json["table"],
    winner_model=model_json.get("winner_model", ""),
    metrics=json.loads((ROOT / "model/metrikler.json").read_text(encoding="utf-8")),
    chunks=json.loads((ROOT / "rag/chunks.json").read_text(encoding="utf-8")),
)
data["version"] = hashlib.md5(json.dumps(data, sort_keys=True).encode()).hexdigest()[:8]
blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
page = (ROOT / "portal/template.html").read_text(encoding="utf-8")
page = (
    page.replace("/*ENGINE*/", (ROOT / "portal/engine.js").read_text(encoding="utf-8"))
        .replace("/*QR*/", (ROOT / "portal/vendor/qrcode.js").read_text(encoding="utf-8"))
        .replace("/*DATA*/", blob)
)
(ROOT / "portal/artifact.html").write_text(page, encoding="utf-8")
(ROOT / "portal/index.html").write_text(
    '<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
    '<style>body{margin:0}img{max-width:100%}[hidden]{display:none!important}</style></head><body>\n'
    + page + "\n</body></html>",
    encoding="utf-8",
)
print("boyut KB:", len(page) // 1024)
