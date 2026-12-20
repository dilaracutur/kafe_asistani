# cozydesk · Antalya Study Cafe & Odak Ekosistemi

**cozydesk**, Antalya'nın öğrenci ve uzaktan çalışan yoğunluklu **4 ilçesinde (Konyaaltı, Muratpaşa, Kepez, Döşemealtı)** yer alan **18 study kafe** ve **317 tekil çalışma masası** için tasarlanmış; canlı masa krokisi, akıllı süre tahmini, interaktif Odak Odası, topluluk Vibe Akışı ve işletme yönetim panelini tek bir çevrimdışı web uygulamasında (`portal/index.html`) birleştiren uçtan uca bir çalışma kafesi ekosistemidir.

> **Not:** Projede yer alan tüm kafe oturumları, rezervasyonlar ve metrikler sentetik olarak üretilmiştir.

---

## Öne Çıkan Özellikler

### Genel Deneyim
- **İki Arayüz Teması:** Giriş ekranından ve üst menüden anlık geçilebilen **☀️ Antalya (Cozy)** ve **🌙 Antalya (Dark)** modları.
- **Eş Zamanlı Rol Senkronizasyonu:** Kullanıcı Girişi ve İşletme Sahibi Girişi arasında (ayrı tarayıcı sekmeleri dahil) `Sıfırla` butonuna basılana kadar yapılan tüm QR, randevu, kupon, duyuru ve yorum değişiklikleri anlık senkronize olur.
- **Dinamik Demo Saati:** Üst bardaki `+15 dk`, `+1 sa`, `+2 sa`, `+3 sa` kontrolleri ve Odak/Mola blokları zamanı ilerletirken 4 saatlik otomatik kapanmaları, 15 dk no-show serbest bırakmalarını ve saatlik yoğunluk akışını birlikte günceller.

### Kullanıcı / Öğrenci Ekranı (5 Sekme)
1. **Keşfet:** Doğal dil ile akıllı masa önerici, ilçe/semt/ortam/alan filtreleri, **Priz Sayısı (En Çok → En Az)** ve **İnternet Hızı (En İyi → En Düşük)** sıralaması, canlı doluluk ve indirimli kupon kartları.
2. **Kroki:** 4 renkli canlı masa haritası (Yeşil: walk-in, Mavi: randevuya açık, Sarı: onaylı yaklaşan randevu + geri sayım, Kırmızı: dolu + ML tahmini kalan süre), **30 dk veya 1 saat sonrası** randevu seçimi ve QR giriş/çıkış/süre uzatma akışı.
3. **Odak Odası:**
   - **☕ Kafe Modu** ve **🏡 Ev Modu (Kafesiz)** tek tıkla geçişi.
   - **Odak (25 / 50 / 75 dk)** ve **Mola (10 / 20 / 30 dk)** sayaçları + büyütülebilir tam ekran Odak Stüdyosu.
   - 4 Ambiyans teması (**Ev, Sahil, Kütüphane, Kafe**) ve 3 Gün Modu (**Sabah, Öğle, Akşam**).
   - `portal/sounds_cozydesk/` altındaki **8 gerçek ortam sesi** (`classical.m4a`, `fire.m4a`, `jazz.mov`, `Lofi.m4a`, `ocean.m4a`, `pixie.m4a`, `rain.m4a`, `wind.m4a`) ile çoklu karıştırma ve kart bazlı ses seviyesi kontrolü.
   - Sahnede tıklanabilir, etkileşimli eşyalar ve günlük odak görevleri.
4. **Vibe Akışı:** Ziyaret doğrulamalı (yalnızca QR okutulmuş kafelere) yeni kafe notu paylaşımı; tüm notlara şartsız 6 ifade tepkisi (`❤️ 👍 👎 ☕ 🥐 🌅`) ve alt yorum desteği.
5. **Köşem:** 4 kategoride 16 etkileşimli eşya içeren Çekirdek puanı mağazası ve seviye ilerlemesi.

### İşletme Sahibi Paneli (Seçili Kafeye Kilitli · 4 Sekme)
1. **Genel Bakış & Grafik:** Anlık doluluk, %40 randevu kontenjanı, boş walk-in ve otomatik kapatma KPI kartları; **tüm 18 hafta** ve **5 ay (Ağustos–Aralık 2026)** için tarihli, birbirleriyle etkileşimli **Saatlik Ortalama Doluluk (%)** ve **Verimlilik Özeti (Ortalama Oturma Süresi · dk)** grafikleri; masa tipi ve **Uzun Oturum (2+ saat) Oranı** analizi; canlı olay kaydı.
2. **Haftanın Menüsü:** Normal/indirimli TL fiyatı ve geçerlilik koşulu girildiğinde indirim oranını otomatik hesaplayıp öğrenci ekranında kupon kartı olarak yayınlayan düzenleyici.
3. **Yorumlar:** **İşletme Güncellemeleri** (silinebilir `📢 İşletme Duyurusu` ve `🎟️ Yeni Kupon` paylaşımları) ve en yeniden eskiye sıralı kafeye özel müşteri **Vibe Notları**.
4. **Sistem Bilgisi:** Güncel 8 maddelik **Sistem İş Kuralları** özeti.

---

## Temel Sistem İş Kuralları

| Kural | Açıklama |
|---|---|
| **1 Kişi = 1 QR (Tekil Kullanım)** | Tüm masalar ve QR giriş/randevuları tekil kullanım kuralıyla çalışır; grup veya çoklu kişi girişi yoktur. |
| **Sabit 4 Saat Otomatik Kapatma** | Çıkış QR okutulmazsa oturum tam **240 dk (4 saat)** sonunda otomatik kapanır. Kullanıcı süre dolmadan **Süreyi Uzat (QR)** ile +4 saat uzatabilir. |
| **%40 Kontenjan & %85 Sınırı** | Masaların en fazla **%40'ı** randevuya açıktır (Mavi), **%60'ı** walk-in'dir (Yeşil). Doluluk **%85'i** geçince yeni randevu durur. |
| **30 Dk / 1 Saat Randevu & Sarı Koruma** | Randevular yalnızca **30 dk** veya **1 saat** sonrası için alınır. Onaylanan masa çakışmayı önlemek için hemen **Sarı** korumaya geçer; diğer kullanıcılar kalan dakikayı görür. Randevu saatinden **15 dk** sonra QR okutulmazsa masa serbest kalır. |

---

## Makine Öğrenmesi Süre Tahmini

Dolu (kırmızı) masalardaki tahmini kalan süreyi (`~XX dk`) hesaplamak için **120 günlük (`23 Ağustos 2026 – 20 Aralık 2026`, 151.296 tekil oturum)** veri seti üzerinde zaman bazlı doğrulama (96 gün eğitim / 24 gün test) yapılmıştır:

| Model | Tür | RMSE (dk) | MAE (dk) | P95 Erken | Fazla Süre (Medyan) |
|---|---|---:|---:|---:|---:|
| **Random Forest (Topluluk Ağaç) ★ Kazanan** | ML | **46,86** | **35,34** | **%4,9** | **67 dk** |
| HistGradientBoosting (Sklearn) | ML | 47,01 | 34,90 | %7,1 | 71 dk |
| LightGBM (Kantil Gradient Boosting) | ML | 47,10 | 34,95 | %5,1 | 70 dk |
| Ridge Regresyon | ML | 51,70 | 40,50 | %4,1 | 110 dk |
| İstatistiksel Kantil | Baseline | 56,83 | 42,08 | %5,2 | 83 dk |

**En Etkili Özellikler:** Prizli masa (`%33,1`), Saat dilimi (`%17,3`), Giriş saati (`%17,2`), Gürültü seviyesi (`%16,6`), Sınav / yoğun hafta (`%10,0`).

---

## Proje Yapısı

```text
kafe-asistani/
├── index.html                  # portal/index.html yönlendirmesi (GitHub Pages)
├── data_gen.py                 # 4 ilçe, 18 kafe, 120 günlük tekil sentetik veri üretici
├── requirements.txt            # Python bağımlılıkları
├── data/                       # Üretilen CSV ve JSON veri setleri
├── model/
│   ├── train.py                # 5 model kıyaslama ve tahmin tablosu eğitimi
│   ├── sure_tablosu.json       # Kazanan ML modeli kantil tahmin tablosu
│   └── metrikler.json          # Model değerlendirme metrikleri ve özellik önemi
├── mcp_server/
│   ├── engine.py               # Python kural motoru ve ML kalan süre hesabı
│   └── server.py               # FastMCP stdio sunucusu
├── rag/
│   ├── build_cards.py          # Kafe bilgi kartları ve kurallar chunk üretici
│   ├── search.py               # Karakter n-gram TF-IDF bilgi arama
│   ├── cards/                  # 18 kafe + KURALLAR.md bilgi kartları
│   └── chunks.json             # 79 arama parçası (chunk)
├── docs/
│   ├── sistem_istemi.md        # MCP sunucusu sistem yönergesi
│   ├── cozydesk_proje_raporu.md # Kapsamlı mimari, UX, 12 akış ve teknik sözlük raporu
│   ├── cozydesk_sunum.html     # 16 slaytlık interaktif offline sunum (PDF destekli)
│   └── cozydesk_sunum_notlari.md # Slayt konuşmacı metni, demo akışı ve soru-cevap rehberi
├── portal/
│   ├── build.py                # Tek dosya portal/index.html derleyici
│   ├── template.html           # cozydesk arayüz ve uygulama mantığı
│   ├── engine.js               # Tarayıcı tarafı kural motoru
│   ├── index.html              # Derlenmiş çevrimdışı tek dosya uygulama
│   ├── logo.png                # cozydesk logosu
│   ├── sounds_cozydesk/        # 8 gerçek ortam ses dosyası
│   └── vendor/qrcode.js        # QR kod üretici kütüphane
└── tests/
    ├── test_rules.py           # Kural motoru, tekil giriş, 30dk/60dk ve ML testleri
    ├── test_mcp_client.py      # Gerçek stdio MCP istemci entegrasyon testi
    ├── test_portal_engine.js   # Node.js portal kural motoru testi
    └── test_portal_ui.py       # Playwright uçtan uca arayüz testi
```

---

## Kurulum ve Çalıştırma

### 1. Bağımlılıkları Yükle
```bash
pip install -r requirements.txt
```

### 2. Uygulamayı Aç
Doğrudan `portal/index.html` dosyasını tarayıcıda açabilirsiniz (ek sunucu gerektirmez).

**Demo Giriş Bilgileri:**
- **Kullanıcı Girişi:** `ogrenci@cozydesk.com` / `1234`
- **İşletme Sahibi Girişi:** `kafe@cozydesk.com` / `1234`

### 3. Veri, Model ve Portalı Yeniden Üret
```bash
python data_gen.py          # 120 günlük sentetik veri setini üretir
python rag/build_cards.py   # Bilgi kartlarını ve RAG chunk'larını üretir
python model/train.py       # ML modellerini eğitir ve demo durumunu kalibre eder
python portal/build.py      # portal/index.html dosyasını derler
```

### 4. Testleri Çalıştır
```bash
python -m pytest -v tests/test_rules.py
python tests/test_mcp_client.py
```
