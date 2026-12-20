"""Antalya Study Kafe Süre Tahmini ve ML Model Kıyaslaması.
Zaman bazlı doğrulama: ilk 96 gün eğitim (yalnızca çıkış QR okutulan oturumlar), son 24 gün test.
Baseline (istatistiksel kantil) vs Ridge vs Random Forest vs HistGradientBoosting vs LightGBM.
"""
import json
from datetime import datetime, timedelta
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_pinball_loss, root_mean_squared_error
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

try:
    import lightgbm as lgb
    HAS_LGBM = True
except ImportError:
    HAS_LGBM = False

ROOT = Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT / "data/qr_oturum_gecmisi.csv", parse_dates=["check_in"])

cut = df.check_in.dt.normalize().max() - pd.Timedelta(days=23)
train = df[(df.check_in < cut) & (df.checkout_scanned == 1)].copy()
test = df[df.check_in >= cut].copy()

y_tr = train.actual_duration_min.to_numpy(dtype=float)
y_te = test.actual_duration_min.to_numpy(dtype=float)
forgot_mask = (test.checkout_scanned == 0).to_numpy()

CAT_FEATS = ["cafe_id", "noise", "slot"]
NUM_FEATS = ["hour", "weekday", "is_weekend", "is_exam_week", "has_socket", "is_indoor"]
ALL_FEATS = CAT_FEATS + NUM_FEATS

FEAT_LABELS = {
    "cafe_id": "Kafe profili",
    "noise": "Gürültü seviyesi",
    "slot": "Saat dilimi",
    "hour": "Giriş saati",
    "weekday": "Haftanın günü",
    "is_weekend": "Hafta sonu",
    "is_exam_week": "Sınav / yoğun hafta",
    "has_socket": "Prizli masa",
    "is_indoor": "Kapalı / açık alan",
}

def eval_model(name, kind, pred_med, pred_p95):
    pred_med = np.clip(np.asarray(pred_med, dtype=float), 15, 360)
    pred_p95 = np.clip(np.maximum(np.asarray(pred_p95, dtype=float), pred_med + 10), 20, 360)
    mae = round(float(mean_absolute_error(y_te, pred_med)), 2)
    rmse = round(float(root_mean_squared_error(y_te, pred_med)), 2)
    pinball = round(float(mean_pinball_loss(y_te, pred_p95, alpha=0.95)), 2)
    early_pct = round(float(np.mean(y_te > pred_p95) * 100), 1)
    extra_med = int(round(float(np.median(np.maximum(pred_p95[forgot_mask] - y_te[forgot_mask], 0)))))
    return dict(
        name=name,
        type=kind,
        mae=mae,
        rmse=rmse,
        p95_pinball=pinball,
        p95_early_close_pct=early_pct,
        p95_extra_min_median=extra_med,
    )

# 1. Baseline: İstatistiksel Kantil Tablosu (Kafe × Saat Dilimi × Priz)
BASE_KEYS = ["cafe_id", "slot", "has_socket"]
base_med = train.groupby(BASE_KEYS).actual_duration_min.median().rename("bm")
base_p95 = train.groupby(BASE_KEYS).actual_duration_min.quantile(0.95).rename("bp")
g_med = float(train.actual_duration_min.median())
g_p95 = float(train.actual_duration_min.quantile(0.95))
te_base_med = test.join(base_med, on=BASE_KEYS)["bm"].fillna(g_med).to_numpy()
te_base_p95 = test.join(base_p95, on=BASE_KEYS)["bp"].fillna(g_p95).to_numpy()

models_report = [
    eval_model("İstatistiksel Kantil (Baseline)", "Baseline", te_base_med, te_base_p95)
]

# Ortak kategorik hazırlık (HistGB ve LightGBM için)
def to_cat_df(d):
    out = d[ALL_FEATS].copy()
    for c in CAT_FEATS:
        out[c] = pd.Categorical(out[c], categories=sorted(df[c].unique()))
    return out

X_tr_cat = to_cat_df(train)
X_te_cat = to_cat_df(test)

# 2. Ridge Regresyon (One-Hot + Ölçeklenmiş Özellikler)
pre = ColumnTransformer([
    ("cat", OneHotEncoder(handle_unknown="ignore"), CAT_FEATS),
    ("num", StandardScaler(), NUM_FEATS),
])
ridge = Pipeline([("pre", pre), ("reg", Ridge(alpha=10.0))])
ridge.fit(train[ALL_FEATS], y_tr)
ridge_tr_pred = ridge.predict(train[ALL_FEATS])
ridge_te_pred = ridge.predict(test[ALL_FEATS])
# Log-oranlı rezidüel kalibrasyonu ile P95
ridge_ratio_p95 = float(np.quantile(y_tr / np.clip(ridge_tr_pred, 15, None), 0.95))
models_report.append(
    eval_model("Ridge Regresyon (Lineer ML)", "ML", ridge_te_pred, ridge_te_pred * ridge_ratio_p95)
)

# 3. Random Forest Regressor (One-Hot kodlama ile)
ohe = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
X_tr_rf = np.hstack([ohe.fit_transform(train[CAT_FEATS]), train[NUM_FEATS].to_numpy(dtype=float)])
X_te_rf = np.hstack([ohe.transform(test[CAT_FEATS]), test[NUM_FEATS].to_numpy(dtype=float)])
rf = RandomForestRegressor(n_estimators=70, max_depth=14, min_samples_leaf=25, n_jobs=-1, random_state=42)
rf.fit(X_tr_rf, y_tr)
rf_tr_pred = rf.predict(X_tr_rf)
rf_te_pred = rf.predict(X_te_rf)
rf_ratio_p95 = float(np.quantile(y_tr / np.clip(rf_tr_pred, 15, None), 0.95))
models_report.append(
    eval_model("Random Forest (Topluluk Ağaç)", "ML", rf_te_pred, rf_te_pred * rf_ratio_p95)
)

# 4. HistGradientBoosting Regressor (Medyan + P95 Kantil)
hgb_med = HistGradientBoostingRegressor(
    loss="absolute_error", categorical_features="from_dtype",
    max_iter=260, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=30, random_state=42
)
hgb_p95 = HistGradientBoostingRegressor(
    loss="quantile", quantile=0.95, categorical_features="from_dtype",
    max_iter=260, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=40, random_state=42
)
hgb_med.fit(X_tr_cat, y_tr)
hgb_p95.fit(X_tr_cat, y_tr)
hgb_te_med = hgb_med.predict(X_te_cat)
hgb_te_p95 = hgb_p95.predict(X_te_cat)
models_report.append(
    eval_model("HistGradientBoosting (Sklearn)", "ML", hgb_te_med, hgb_te_p95)
)

# 5. LightGBM Regressor (L1 Medyan + P95 Kantil)
lgb_models = {}
if HAS_LGBM:
    lgb_med = lgb.LGBMRegressor(
        objective="regression_l1", n_estimators=320, learning_rate=0.05,
        num_leaves=31, min_child_samples=35, subsample=0.85, colsample_bytree=0.9,
        random_state=42, verbosity=-1, n_jobs=-1
    )
    lgb_p95 = lgb.LGBMRegressor(
        objective="quantile", alpha=0.95, n_estimators=320, learning_rate=0.05,
        num_leaves=31, min_child_samples=45, subsample=0.85, colsample_bytree=0.9,
        random_state=42, verbosity=-1, n_jobs=-1
    )
    lgb_med.fit(X_tr_cat, y_tr)
    lgb_p95.fit(X_tr_cat, y_tr)
    lgb_te_med = lgb_med.predict(X_te_cat)
    lgb_te_p95 = lgb_p95.predict(X_te_cat)
    models_report.append(
        eval_model("LightGBM (Kantil Gradient Boosting)", "ML", lgb_te_med, lgb_te_p95)
    )
    lgb_models = {"med": lgb_med, "p95": lgb_p95}

# Kazanan modeli seç (en düşük test RMSE, ardından P95 fazla süre ve MAE)
winner = min(models_report, key=lambda r: (r["rmse"], r["p95_extra_min_median"], r["mae"]))
for r in models_report:
    r["is_winner"] = (r["name"] == winner["name"])
use_rf = winner["name"].startswith("Random Forest")
use_lgb = HAS_LGBM and winner["name"].startswith("LightGBM")

# Kazanan model ile [P25, P50, P75, P90, P95] kantil başlıklarını hazırla
Q_LIST = [0.25, 0.50, 0.75, 0.90, 0.95]
q_models = {}
rf_ratios = {}
if use_rf:
    # Random Forest log-oranlı rezidüel kalibrasyonu ile tüm kantiller (P25..P95)
    rf_tr_ratios = y_tr / np.clip(rf_tr_pred, 15, None)
    for q in (0.25, 0.50, 0.75, 0.85, 0.90, 0.95):
        rf_ratios[q] = float(np.quantile(rf_tr_ratios, q))
else:
    for q in Q_LIST:
        if use_lgb:
            if q == 0.50:
                q_models[q] = lgb_models["med"]
            elif q == 0.95:
                q_models[q] = lgb_models["p95"]
            else:
                m = lgb.LGBMRegressor(
                    objective="quantile", alpha=q, n_estimators=260, learning_rate=0.05,
                    num_leaves=31, min_child_samples=40, random_state=42, verbosity=-1, n_jobs=-1
                )
                m.fit(X_tr_cat, y_tr)
                q_models[q] = m
        else:
            if q == 0.50:
                q_models[q] = hgb_med
            elif q == 0.95:
                q_models[q] = hgb_p95
            else:
                m = HistGradientBoostingRegressor(
                    loss="quantile", quantile=q, categorical_features="from_dtype",
                    max_iter=240, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=40, random_state=42
                )
                m.fit(X_tr_cat, y_tr)
                q_models[q] = m

# Kazanan modelin tüm çalışma bağlamları için hızlı tahmin tablosunu üret
# Anahtar: cafe_id|slot|has_socket|is_weekend|is_exam_week (1 kişi = 1 QR tekil model)
sp = ROOT / "data/antalya_kafeler_durum.json"
state = json.loads(sp.read_text(encoding="utf-8"))
cafe_noise = {c["cafe_id"]: c["noise"] for c in state["cafes"]}
SLOT_HOUR = {"sabah": 10, "ogle": 14, "aksam": 19}

grid_rows = []
grid_keys = []
for cid, noise in sorted(cafe_noise.items()):
    for sl, hr in SLOT_HOUR.items():
        for sock in (0, 1):
            for we in (0, 1):
                for ex in (0, 1):
                    grid_keys.append(f"{cid}|{sl}|{sock}|{we}|{ex}")
                    grid_rows.append(dict(
                        cafe_id=cid, noise=noise, slot=sl, hour=hr,
                        weekday=5 if we else 1, is_weekend=we, is_exam_week=ex,
                        has_socket=sock, is_indoor=1
                    ))

grid_raw = pd.DataFrame(grid_rows)
if use_rf:
    X_grid_rf = np.hstack([ohe.transform(grid_raw[CAT_FEATS]), grid_raw[NUM_FEATS].to_numpy(dtype=float)])
    rf_grid_base = np.clip(rf.predict(X_grid_rf), 15, 360)
    q_preds = np.column_stack([rf_grid_base * rf_ratios[q] for q in Q_LIST])
else:
    grid_df = to_cat_df(grid_raw)
    q_preds = np.column_stack([q_models[q].predict(grid_df) for q in Q_LIST])
ml_table = {}
for k, vals in zip(grid_keys, q_preds):
    # Monotonik artan [P25, P50, P75, P90, P95] tamsayı dakikalar
    arr = [int(round(max(15, min(360, v)))) for v in vals]
    for i in range(1, len(arr)):
        if arr[i] < arr[i - 1]:
            arr[i] = arr[i - 1]
    ml_table[k] = arr

# Baseline referans tablosu (yedek / uyumluluk)
base_table = {
    "|".join(map(str, k)): [int(round(v)) for v in np.quantile(g.actual_duration_min, Q_LIST)]
    for k, g in train.groupby(BASE_KEYS)
}

# Özellik önemi (kazanan Random Forest / ağaç modeli üzerinden)
if use_lgb:
    imp_raw = lgb_models["med"].booster_.feature_importance(importance_type="gain")
    tot = float(np.sum(imp_raw)) or 1.0
    feat_imp = sorted(
        [{"feature": FEAT_LABELS[f], "key": f, "pct": round(float(v / tot * 100), 1)} for f, v in zip(ALL_FEATS, imp_raw)],
        key=lambda x: -x["pct"]
    )
else:
    # Random Forest önem sırası (gruplanmış)
    imp_map = {f: 0.0 for f in ALL_FEATS}
    cat_names = ohe.get_feature_names_out(CAT_FEATS)
    for cname, v in zip(cat_names, rf.feature_importances_[:len(cat_names)]):
        for cf in CAT_FEATS:
            if cname.startswith(cf + "_"):
                imp_map[cf] += float(v)
    for nf, v in zip(NUM_FEATS, rf.feature_importances_[len(cat_names):]):
        imp_map[nf] += float(v)
    tot = sum(imp_map.values()) or 1.0
    feat_imp = sorted(
        [{"feature": FEAT_LABELS[f], "key": f, "pct": round(v / tot * 100, 1)} for f, v in imp_map.items()],
        key=lambda x: -x["pct"]
    )

# P85 / P90 / P95 eşik kıyaslaması (kazanan model üzerinden)
timeout_cmp = {}
for q in (0.85, 0.90, 0.95):
    if use_rf:
        th = np.clip(rf_te_pred * rf_ratios[q], 20, 360)
    elif q in q_models:
        th = q_models[q].predict(X_te_cat)
    else:
        if use_lgb:
            mq = lgb.LGBMRegressor(objective="quantile", alpha=q, n_estimators=240, learning_rate=0.05, num_leaves=31, random_state=42, verbosity=-1, n_jobs=-1)
        else:
            mq = HistGradientBoostingRegressor(loss="quantile", quantile=q, categorical_features="from_dtype", max_iter=220, learning_rate=0.05, random_state=42)
        mq.fit(X_tr_cat, y_tr)
        th = mq.predict(X_te_cat)
    timeout_cmp[f"P{int(q*100)}"] = {
        "erken_kapatma_orani_%": round(float(np.mean(y_te > th) * 100), 1),
        "unutulan_cikista_fazladan_dolu_dk_medyan": int(round(float(np.median(np.maximum(th[forgot_mask] - y_te[forgot_mask], 0)))))
    }

# Kaydet: sure_tablosu.json & metrikler.json
(ROOT / "model/sure_tablosu.json").write_text(json.dumps({
    "winner_model": winner["name"],
    "quantiles": Q_LIST,
    "keys": ["cafe_id", "slot", "has_socket", "is_weekend", "is_exam_week"],
    "table": ml_table,
    "baseline_table": base_table,
}, ensure_ascii=False), encoding="utf-8")

metrics = {
    "train_sessions": int(len(train)),
    "test_sessions": int(len(test)),
    "split_days": {"train": 96, "test": 24},
    "winner_model": winner["name"],
    "selected_timeout": "P95",
    "models": models_report,
    "mae_minutes": {r["name"]: r["mae"] for r in models_report},
    "feature_importance": feat_imp[:8],
    "timeout_comparison": timeout_cmp,
}
(ROOT / "model/metrikler.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8")

# Demo başlangıç durumunu sabit 4 saat (240 dk) otomatik kapanma kuralıyla kalibre et:
# 14:00'te hiçbir oturum 240 dk sınırını aşmaz; her kafede 1 unutulmuş oturum 228 dk ile başlar (+15 dk'da kapanır).
AUTO_CLOSE_MIN = 240
now = datetime.fromisoformat(state["demo_now"])
for c in state["cafes"]:
    occ = [t for t in state["tables"] if t["cafe_id"] == c["cafe_id"] and t["status"] == "occupied"]
    old = lambda t: int((now - datetime.fromisoformat(t["session"]["check_in"])).total_seconds() // 60)
    longest = max(occ, key=old)
    for t in occ:
        el = old(t)
        if t is longest:
            el = AUTO_CLOSE_MIN - 12
        else:
            while el > 10 and el > AUTO_CLOSE_MIN - 30:
                el -= 15
        t["session"]["check_in"] = (now - timedelta(minutes=max(8, el))).isoformat(timespec="minutes")

sp.write_text(json.dumps(state, ensure_ascii=False, indent=1), encoding="utf-8")
m_csv = pd.read_csv(ROOT / "data/masalar.csv")
ci = {(t["cafe_id"], t["table_id"]): t["session"]["check_in"] for t in state["tables"] if t["session"]}
m_csv["check_in"] = [ci.get((r.cafe_id, r.table_id), "") for r in m_csv.itertuples()]
m_csv.to_csv(ROOT / "data/masalar.csv", index=False)

print("=== ML MODEL KIYASLAMASI ===")
for r in models_report:
    mark = " ★ KAZANAN" if r["is_winner"] else ""
    print(f"{r['name']:40s} | MAE: {r['mae']:5.2f} | RMSE: {r['rmse']:5.2f} | P95 Erken: %{r['p95_early_close_pct']:4.1f} | Fazla dk: {r['p95_extra_min_median']:3d}{mark}")
print("Özellik önemi (ilk 5):", feat_imp[:5])
