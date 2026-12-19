"""Antalya Study Kafe Ekosistemi - Sentetik veri üretici. Tamamı kurgudur. Çalıştır: python data_gen.py"""
import json, random, math, csv
from datetime import datetime, timedelta
from pathlib import Path

R = random.Random(2026)
DATA = Path(__file__).parent / "data"
DATA.mkdir(exist_ok=True)
DEMO_NOW = datetime(2026, 12, 21, 14, 0)  # Vize/final hazırlık haftası (Pazartesi 14:00)
DEMO_EXAM_WEEK = True
QUOTA, STOP = 0.40, 0.85

# (id, ad, ilçe, semt, masa, prizli, internet, Mbps, gürültü, kapalı, açık, açık_ad, dolu,
#  haftanın_menüsü, qr_kampanya, vibe_etiketleri)
CAFES = [
 # --- KONYAALTI (5 study kafe) ---
 ("KSL","Kültür Study Lab","Konyaaltı","Kültür",20,18,"Fiber",300,"Sessiz",20,0,None,11,
  "V60 Etiyopya + Yulaflı Kurabiye · 2. Filtre %20",
  "Sanal Koleksiyon +20 Odak Puanı · 2. Filtre Kahve %20",
  ["Ultra Sessiz","Yüksek Priz","Kampüs Yakını"]),
 ("AUM","Akdeniz Kampüs Odak","Konyaaltı","Pınarbaşı",24,22,"Fiber",500,"Sessiz",20,4,"Bahçe",16,
  "Sınav Haftası Termos Filtre + Simit Sandviç",
  "QR Giriş-Çıkışta +20 Odak Puanı · Termos Dolum Avantajı",
  ["Sınav Dostu","500 Mbps Fiber","Ergonomik Masa"]),
 ("GSS","Gürsu Sahil Study","Konyaaltı","Gürsu",15,13,"Fiber",250,"Sessiz",10,5,"Teras",8,
  "Cold Brew + Limonlu Kek · Sabah Odak Paketi",
  "QR Girişte +15 Odak Puanı · Ücretsiz Boy Büyütme",
  ["Ferah Teras","Sessiz Bölge","Prizli Cam Kenarı"]),
 ("LRW","Liman Roastery & Work","Konyaaltı","Liman",15,12,"Fiber",200,"Orta",10,5,"Açık alan",9,
  "Flat White + Bademli Kruvasan · Lo-Fi Mix",
  "QR Giriş-Çıkışta +20 Odak Puanı · Haftalık Roastery Tadımı",
  ["Lo-Fi Müzik","Remote Dostu","Geniş Masalar"]),
 ("UCD","Uncalı DeepWork Studio","Konyaaltı","Uncalı",20,18,"Fiber",350,"Sessiz",16,4,"Veranda",13,
  "Matcha Latte + Granola Kase · 3 Saat Odak Seti",
  "QR Check-in ile +20 Odak Puanı · Sessiz Kabin Önceliği",
  ["Derin Odak","Sessiz Kabin","Yüksek Priz"]),

 # --- MURATPAŞA (6 study kafe) ---
 ("SFH","Şirinyalı Focus Hub","Muratpaşa","Şirinyalı",15,14,"Fiber",300,"Sessiz",12,3,"Balkon",6,
  "Chemex Demleme + Cevizli Brownie",
  "QR Giriş-Çıkışta +20 Odak Puanı · Akşam Odak Rozeti",
  ["Ultra Sessiz","Deniz Esintisi","Tam Priz"]),
 ("FLC","Fener Laptop & Coffee","Muratpaşa","Fener",20,17,"Fiber",250,"Sessiz",14,6,"Bahçe",12,
  "Cortado + Avokadolu Tost · Remote Öğle Menüsü",
  "QR Check-in'de +15 Odak Puanı · Toplantı Masası Önceliği",
  ["Remote Çalışma","Hızlı Wi-Fi","Bahçe Masası"]),
 ("LLC","Lara Lo-Fi Study House","Muratpaşa","Lara",20,16,"Fiber",200,"Orta",12,8,"Teras",14,
  "Iced Americano + San Sebastian · Grup Çalışma Seti",
  "QR Çıkışta +20 Odak Puanı · Grup Masası Rozeti",
  ["Grup Çalışması","Lo-Fi Vibe","Geniş Teras"]),
 ("BKK","Bahçelievler Kitap & Kahve","Muratpaşa","Bahçelievler",12,10,"Standart",100,"Sessiz",9,3,"Bahçe",5,
  "Türk Kahvesi / Filtre + Ev Yapımı Kurabiye",
  "QR Giriş-Çıkışta +20 Odak Puanı · Okuma Köşesi Rozeti",
  ["Kütüphane Modu","Sakin Bahçe","Kitap Dostu"]),
 ("KTA","Kaleiçi Tarihi Study Avlu","Muratpaşa","Kaleiçi",15,10,"Standart",80,"Orta",7,8,"Avlu",13,
  "Ev Yapımı Limonata + Zeytinli Focaccia",
  "QR Check-in ile +15 Odak Puanı · Tarihi Avlu Rozeti",
  ["Tarihi Avlu","Yaratıcı Ortam","Yoğun Lokasyon"]),
 ("MTC","Meltem Tech & Espresso","Muratpaşa","Meltem",18,16,"Fiber",400,"Sessiz",15,3,"Balkon",11,
  "Double Espresso + Protein Bar · Yazılımcı Paketi",
  "QR Giriş-Çıkışta +20 Odak Puanı · Fiber Hız Rozeti",
  ["Yazılımcı Dostu","400 Mbps Fiber","Ergonomik"]),

 # --- KEPEZ (4 study kafe) ---
 ("KKE","Kepez Kampüs Espresso","Kepez","Kültür-Dokuma",20,17,"Fiber",250,"Orta",15,5,"Bahçe",11,
  "Öğrenci Filtre + Tost · Bütçe Dostu Study Menü",
  "Öğrenci QR Check-in'de +20 Odak Puanı · Kampüs Rozeti",
  ["Öğrenci Dostu","Ekonomik Menü","Bol Priz"]),
 ("DKL","Dokuma Kütüphane & Kahve","Kepez","Dokuma",22,20,"Fiber",300,"Sessiz",18,4,"Avlu",15,
  "Bitki Çayı / Filtre + Havuçlu Kek · Sessiz Salon",
  "QR Giriş-Çıkışta +20 Odak Puanı · Uzun Odak Rozeti",
  ["Kütüphane Sessizliği","Geniş Salon","Tam Priz"]),
 ("VSW","Varsak Study Works","Kepez","Varsak",15,12,"Standart",100,"Orta",12,3,"Teras",7,
  "Latte + Sandviç · Sabah Çalışma Paketi",
  "QR Check-in'de +15 Odak Puanı · Mahalle Study Rozeti",
  ["Sakin Semt","Ferah Salon","Grup Masaları"]),
 ("KPH","Kepez Park Co-Study","Kepez","Gülveren",16,14,"Fiber",200,"Sessiz",12,4,"Bahçe",9,
  "Americano + Çikolatalı Muffin · Sınav Hazırlık",
  "QR Giriş-Çıkışta +20 Odak Puanı · Park Manzaralı Odak",
  ["Yeşil Manzara","Sessiz Ortam","Kampüs Hattı"]),

 # --- DÖŞEMEALTI (3 study kafe) ---
 ("ABU","Bilim Kampüs Study Lounge","Döşemealtı","Çıplaklı",20,18,"Fiber",500,"Sessiz",16,4,"Bahçe",13,
  "Cold Brew + Bagel · Mühendislik & Kodlama Menüsü",
  "QR Giriş-Çıkışta +20 Odak Puanı · Bilim Kampüs Rozeti",
  ["500 Mbps Fiber","Üniversite Odaklı","24 Saat Vibe"]),
 ("YKF","Yeniköy Pine Focus","Döşemealtı","Yeniköy",15,13,"Fiber",250,"Sessiz",10,5,"Orman Terası",7,
  "Filtre Kahve + Tarçınlı Rulo · Çam Kokulu Odak",
  "QR Check-in'de +15 Odak Puanı · Doğa Odak Rozeti",
  ["Doğa Manzarası","Ultra Sessiz","Temiz Hava"]),
 ("DMB","Döşemealtı Minimal Brew & Desk","Döşemealtı","Altınkale",15,12,"Fiber",200,"Orta",11,4,"Veranda",8,
  "V60 + Kruvasan · Minimalist Remote Paketi",
  "QR Giriş-Çıkışta +20 Odak Puanı · Minimalist Masa Rozeti",
  ["Minimalist","Geniş Masalar","Remote Dostu"]),
]

SEED_VIBES = [
 ("KSL","@elif.akd","🎧 Ultra Sessiz","Bugün kütüphane gibiydi, cam kenarı prizli masada 3 saat aralıksız kod yazdım.","13:20"),
 ("KSL","@mert.dev","⚡ Priz Bol","M-03 ve çevresindeki prizler çok rahat, 300 Mbps upload toplantıda hiç kopmadı.","11:45"),
 ("AUM","@zeynep.tip","📚 Sınav Dostu","Final haftası için birebir, gürültü sıfır. Sabah 09:00'da yer bulmak daha kolay.","12:50"),
 ("GSS","@can.ux","☀️ Ferah Teras","Gürsu terasta hafif esintiyle tasarım çalışmak şahaneydi, prizli köşe favorim.","13:10"),
 ("LRW","@selin.pm","🎵 Lo-Fi Vibe","Arka plandaki lo-fi müzik odaklanmayı hiç bozmuyor, flat white efsane.","10:35"),
 ("UCD","@burak.ml","🎧 Ultra Sessiz","Uncalı'da derin odak için tek adres. 50 dk Pomodoro x3 çok verimli geçti.","13:05"),
 ("SFH","@deniz.arc","⚡ Priz Bol","Neredeyse her masada priz var, balkon masaları öğleden sonra çok keyifli.","12:15"),
 ("FLC","@kerem.js","📶 Hızlı Wi-Fi","Fener'de remote çalışanlar için çok dengeli bir ortam, Zoom görüşmesi sorunsuzdu.","11:20"),
 ("LLC","@irem.end","👥 Grup Çalışması","Proje ödevi için 4 kişilik teras masasında buluştuk, ortam enerjik ama dağınık değil.","12:40"),
 ("BKK","@yagmur.ed","🎧 Ultra Sessiz","Kitap okuma ve tez yazımı için Bahçelievler'deki en huzurlu köşe.","10:50"),
 ("KTA","@onur.des","☕ Harika Kahve","Avlu çok kalabalık ama enerjisi müthiş; randevu kapandığında walk-in şansı yakaladım.","13:30"),
 ("MTC","@kaan.eng","📶 Hızlı Wi-Fi","400 Mbps fiber gerçek anlamda akıyor, büyük dataset indirirken hiç takılmadı.","12:05"),
 ("KKE","@buse.stu","☕ Harika Kahve","Öğrenci dostu fiyatlar + bol priz. Kepez tarafında ders çalışmak için favorim.","11:55"),
 ("DKL","@emre.huk","📚 Sınav Dostu","Dokuma salonu kocaman ve çıt çıkmıyor, 2 saatlik kesintisiz okuma yaptım.","13:15"),
 ("VSW","@sude.mat","⚡ Priz Bol","Sakin ve ferah, kalabalıktan kaçıp odaklanmak isteyenlere öneririm.","10:40"),
 ("KPH","@arda.cs","🎧 Ultra Sessiz","Park manzarasına karşı çalışmak gözü dinlendiriyor, internet stabil.","12:30"),
 ("ABU","@nil.bilim","📶 Hızlı Wi-Fi","Antalya Bilim'den çıkıp direkt buraya geldik, 500 Mbps ile grup sunumunu bitirdik.","13:25"),
 ("YKF","@tarik.rem","☀️ Ferah Teras","Çam ağaçlarının arasında laptop açmak bambaşka, tam kafa dinlemelik study kafe.","11:10"),
 ("DMB","@ece.fin","⚡ Priz Bol","Masalar çok geniş, monitör/tablet + defter aynı anda rahatça sığıyor.","12:20"),
]

MEDIAN = {"Sessiz": 122, "Orta": 88}
SLOTS = [("sabah", 8, 12), ("ogle", 12, 17), ("aksam", 17, 23)]
def slot(h): return next(n for n, a, b in SLOTS if a <= h < b) if 8 <= h < 23 else "aksam"

# 120 günlük pencerede üniversite vize/final sınav haftaları (gerçekçi dönemler)
def is_exam_day(d_offset):
    # d_offset: bugünden geriye gün sayısı (0 = demo günü, 120 = 4 ay önce)
    # Son 10 gün (final hazırlık), 45-58 gün önce (vize haftası), 90-99 gün önce (bütünleme/quiz)
    return d_offset <= 10 or (45 <= d_offset <= 58) or (90 <= d_offset <= 99)

def duration(noise, sl, socket, party, weekend, exam_week, indoor, cafe_factor):
    m = MEDIAN[noise] * cafe_factor
    m *= {"sabah": 1.04, "ogle": 1.16, "aksam": 0.84}[sl]
    m *= 1.32 if socket else 0.78
    m *= 1.08 if indoor else 0.92
    is_group = party >= 2
    if is_group:
        m *= (1.14 if sl == "ogle" else 0.96) * (1 + 0.05 * (party - 2))
    else:
        m *= 1.06 if (noise == "Sessiz" and socket) else 0.97
    if weekend:
        m *= 1.12 if sl != "aksam" else 0.88
    if exam_week:
        m *= 1.28 if noise == "Sessiz" else 1.16
        if socket:
            m *= 1.08
    return int(min(360, max(20, R.lognormvariate(math.log(m), 0.30))))

def make_tables(c):
    cid, _, _, _, n, ns, _, _, _, indoor, outdoor, outname, *_ = c
    areas = ["Kapalı"] * indoor + ([outname] * outdoor if outdoor else [])
    socket_idx = set(range(min(ns, n)))
    if outdoor and ns > 3:
        out_k = max(min(2, outdoor), ns - indoor)
        out_k = min(out_k, outdoor)
        socket_idx = set(range(ns - out_k)) | set(range(indoor, indoor + out_k))
    quota = round(n * QUOTA)
    out = []
    for i in range(n):
        out.append(dict(
            table_id=f"M-{i+1:02d}", cafe_id=cid, area=areas[i], is_indoor=(areas[i] == "Kapalı"),
            has_socket=(i in socket_idx), seats=R.choice([2, 2, 2, 4]), reservable=False,
            status="free", session=None, reservation=None
        ))
    first = ["M-03"] if cid == "KSL" else []
    pref = first + [t["table_id"] for t in R.sample(out, len(out)) if t["table_id"] not in first]
    for t in out:
        if t["table_id"] in pref[:quota]:
            t["reservable"] = True
    return out

def build_state():
    cafes, tables = [], []
    cafe_factors = {}
    for idx, c in enumerate(CAFES):
        cid, name, district, hood, n, ns, net, mbps, noise, indoor, outdoor, outname, full, menu, camp, vibes = c
        cafe_factors[cid] = 0.92 + (idx % 5) * 0.04  # Kafe bazlı gerçekçi çalışma kültürü farkı
        ts = make_tables(c)
        pool = [t for t in ts if not (cid == "KSL" and t["table_id"] == "M-03")]
        occupied = R.sample(pool, full)
        if cid == "KSL":
            must = [t for t in pool if t["table_id"] in ("M-01", "M-02")]
            occupied = must + R.sample([t for t in pool if t not in must], full - len(must))
        for k, t in enumerate(occupied):
            party = R.choice([1, 1, 1, 2, 2, 3]) if t["seats"] == 4 else R.choice([1, 1, 1, 2])
            d = duration(noise, "ogle", t["has_socket"], party, False, DEMO_EXAM_WEEK, t["is_indoor"], cafe_factors[cid])
            elapsed = R.randint(8, max(12, int(d * 0.85)))
            if k == 0:
                elapsed = min(330, int(MEDIAN[noise] * 2.5))
            t["status"] = "occupied"
            t["session"] = dict(
                session_id=f"S-{cid}-{t['table_id']}", party=party,
                check_in=(DEMO_NOW - timedelta(minutes=elapsed)).isoformat(timespec="minutes")
            )
        freeq = [t for t in ts if t["reservable"] and t["status"] == "free" and not (cid == "KSL" and t["table_id"] == "M-03")]
        for t in freeq[:max(0, min(2, len(freeq) - 1))]:
            at = DEMO_NOW + timedelta(minutes=R.choice([30, 45, 60]))
            t["status"] = "upcoming"
            t["reservation"] = dict(reservation_id=f"R-{cid}-{t['table_id']}", time=at.isoformat(timespec="minutes"), name="Sentetik Öğrenci")
        cafes.append(dict(
            cafe_id=cid, name=name, district=district, neighborhood=hood, total_tables=n,
            socket_tables=ns, reservation_quota=round(n * QUOTA), internet=net, internet_mbps_synthetic=mbps,
            noise=noise, indoor_tables=indoor, outdoor_tables=outdoor, outdoor_label=outname,
            weekly_menu=menu, qr_campaign=camp, vibe_tags=vibes, open="08:00", close="23:00"
        ))
        tables += ts
    vibe_notes = [
        dict(id=f"V{i+1:03d}", cafe_id=cid, user=u, tag=tag, text=txt, time=tm, role="student")
        for i, (cid, u, tag, txt, tm) in enumerate(SEED_VIBES)
    ]
    return cafes, tables, vibe_notes, cafe_factors

def history(cafes, tables, cafe_factors, days=120):
    """120 günlük zengin sentetik çalışma oturumu geçmişi (~140K+ oturum)."""
    rows = []
    n = 0
    info = {c["cafe_id"]: c for c in cafes}
    for d in range(days, 0, -1):
        day = DEMO_NOW.date() - timedelta(days=d)
        wd = day.weekday()
        we = wd >= 5
        ex = is_exam_day(d)
        base = datetime.combine(day, datetime.min.time())
        for t in tables:
            c = info[t["cafe_id"]]
            cf = cafe_factors[c["cafe_id"]]
            start_wait = R.expovariate(1 / (48 if ex else 68))
            now = base + timedelta(hours=8, minutes=start_wait)
            while now < base + timedelta(hours=22):
                h = now.hour
                sl = slot(h)
                party = R.choice([1, 1, 1, 2, 2, 3, 4]) if t["seats"] == 4 else R.choice([1, 1, 1, 2])
                dur = duration(c["noise"], sl, t["has_socket"], party, we, ex, t["is_indoor"], cf)
                dur = min(dur, int((base + timedelta(hours=23) - now).total_seconds() // 60))
                if dur < 15:
                    break
                forgot = R.random() < 0.17
                n += 1
                rows.append(dict(
                    session_id=f"H{n:06d}", cafe_id=c["cafe_id"], table_id=t["table_id"],
                    check_in=now.isoformat(timespec="minutes"), weekday=wd, is_weekend=int(we),
                    is_exam_week=int(ex), hour=h, slot=sl, has_socket=int(t["has_socket"]),
                    is_indoor=int(t["is_indoor"]), seats=t["seats"], party=party,
                    is_group=int(party >= 2), noise=c["noise"], actual_duration_min=dur,
                    checkout_scanned=int(not forgot), observed_duration_min="" if forgot else dur
                ))
                gap = R.expovariate(1 / (45 if ex else (52 if we else 70))) + 4
                now += timedelta(minutes=dur + gap)
    return rows

def reservations(cafes, tables, days=45):
    out = []
    n = 0
    for d in range(days, 0, -1):
        day = DEMO_NOW.date() - timedelta(days=d)
        ex = is_exam_day(d)
        for c in cafes:
            q = [t for t in tables if t["cafe_id"] == c["cafe_id"] and t["reservable"]]
            k_min = min(len(q), 2) if ex else 0
            for t in R.sample(q, R.randint(k_min, len(q))):
                n += 1
                out.append(dict(
                    reservation_id=f"RH{n:05d}", cafe_id=c["cafe_id"], table_id=t["table_id"],
                    date=day.isoformat(), time=f"{R.randint(9, 20):02d}:{R.choice(['00', '30'])}",
                    user_id=f"U{R.randint(1, 900):04d}", is_exam_week=int(ex),
                    outcome=R.choices(["tamamlandi", "gelmedi", "iptal"], [84, 7, 9])[0]
                ))
    return out

def write_csv(name, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

if __name__ == "__main__":
    cafes, tables, vibe_notes, cafe_factors = build_state()
    hist = history(cafes, tables, cafe_factors, days=120)
    res = reservations(cafes, tables, days=45)
    state = dict(
        synthetic=True,
        demo_now=DEMO_NOW.isoformat(timespec="minutes"),
        is_exam_week=DEMO_EXAM_WEEK,
        rules=dict(quota_ratio=QUOTA, stop_occupancy=STOP),
        cafes=cafes,
        tables=tables,
        vibe_notes=vibe_notes,
    )
    (DATA / "antalya_kafeler_durum.json").write_text(json.dumps(state, ensure_ascii=False, indent=1), encoding="utf-8")
    write_csv("kafeler.csv", [{k: (", ".join(v) if isinstance(v, list) else v) for k, v in c.items()} for c in cafes])
    write_csv("masalar.csv", [
        {k: v for k, v in t.items() if k not in ("session", "reservation")} |
        {"check_in": (t["session"] or {}).get("check_in", ""), "reservation_time": (t["reservation"] or {}).get("time", "")}
        for t in tables
    ])
    write_csv("qr_oturum_gecmisi.csv", hist)
    write_csv("rezervasyon_gecmisi.csv", res)
    write_csv("vibe_notlari.csv", vibe_notes)
    write_csv("odul_kampanyalari.csv", [
        dict(campaign_id=f"K-{c['cafe_id']}", cafe_id=c["cafe_id"], weekly_menu=c["weekly_menu"], reward=c["qr_campaign"])
        for c in cafes
    ])
    write_csv("kullanicilar.csv", [
        dict(
            user_id=f"U{i:04d}",
            profile=R.choice(["üniversite öğrencisi", "üniversite öğrencisi", "uzaktan çalışan", "sınav hazırlık"]),
            home_district=R.choice(["Konyaaltı", "Muratpaşa", "Kepez", "Döşemealtı"]),
            needs_socket=int(R.random() < 0.85),
            prefers_quiet=int(R.random() < 0.72),
        )
        for i in range(1, 901)
    ])
    print(f"ilçe: {len(set(c['district'] for c in cafes))}, kafe: {len(cafes)}, masa: {len(tables)}")
    print(f"oturum: {len(hist)}, rezervasyon: {len(res)}, vibe_not: {len(vibe_notes)}")
