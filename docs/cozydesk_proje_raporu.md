# cozydesk · Antalya Study Cafe & Odak Ekosistemi
## Kapsamlı Sistem Mimarisi, UX Tasarımı, İşleyiş Akışları ve Pazarlama Proje Raporu

> **Proje Adı:** `cozydesk`  
> **Hedef Bölge:** Antalya (4 İlçe · 18 Study Kafe · 317 Tekil Çalışma Masası)  
> **Mimari Yaklaşım:** Tek Dosya Çevrimdışı Web Uygulaması (`SPA`) + Python `FastMCP` Sunucusu + `RAG` Bilgi Kartları + `Random Forest` Süre Tahmin Modeli  
> **Durum:** Tüm kural motoru, entegrasyon ve tekil tutarlılık testleri doğrulandı (`10/10` birim testi + canlı `MCP` istemci akışı).

---

## İçindekiler

1. [Yönetici Özeti, Problem–Çözüm ve Pazarlama Değer Önerisi](#1-yönetici-özeti-problemçözüm-ve-pazarlama-değer-önerisi)
2. [Bütünsel Sistem Mimarisi ve Eksiksiz Dosya Haritası](#2-bütünsel-sistem-mimarisi-ve-eksiksiz-dosya-haritası)
3. [Veri Mühendisliği ve Makine Öğrenmesi (ML) Süre Tahmin Hattı](#3-veri-mühendisliği-ve-makine-öğrenmesi-ml-süre-tahmin-hattı)
4. [Çekirdek İş Kuralları ve Operasyonel Güvenceler](#4-çekirdek-iş-kuralları-ve-operasyonel-güvenceler)
5. [Arayüz Tasarımı (UI) ve Kullanıcı Deneyimi (UX) Mimarisi](#5-arayüz-tasarımı-ui-ve-kullanıcı-deneyimi-ux-mimarisi)
6. [Uçtan Uca Sistem İşleyiş Akışları (12 Senaryo: Kullanıcı + İşletmeci)](#6-uçtan-uca-sistem-işleyiş-akışları-12-senaryo-kullanıcı--işletmeci)
7. [Kalite Güvencesi ve Doğrulama Altyapısı](#7-kalite-güvencesi-ve-doğrulama-altyapısı)
8. [Sıfırdan Öğretici Teknik Terimler Sözlüğü](#8-sıfırdan-öğretici-teknik-terimler-sözlüğü)

---

## 1. Yönetici Özeti, Problem–Çözüm ve Pazarlama Değer Önerisi

### 1.1 Pazar Problemi: İki Taraflı Verimsizlik

Antalya gibi üniversite nüfusunun (Akdeniz Üniversitesi, Antalya Bilim Üniversitesi) ve uzaktan çalışan (remote/freelancer) kitlesinin hızla büyüdüğü şehirlerde **study kafe** ekosistemi iki yönlü kronik bir sorun yaşamaktadır:

| Paydaş | Günlük Yaşanılan Problem | İşletme / Kullanıcı Maliyeti |
|---|---|---|
| **Öğrenci & Uzaktan Çalışan** | Prizli, sessiz ve hızlı internetli masaya ulaşmak için kafeleri tek tek gezmek; dolu masaların ne zaman boşalacağını bilememek; odaklanmayı sürdürememek. | Zaman kaybı, motivasyon düşüşü, kafeye boşuna ulaşım maliyeti. |
| **Study Kafe İşletmecisi** | Çıkış yapmayı unutan müşteriler yüzünden sistemde boş masaların dolu görünmesi; randevu ile kapıdan gelen (*walk-in*) dengesinin bozulması; hangi gün/saatte ne kadar süre oturulduğunu ölçememek; indirimli kampanyaları doğru kitleye ulaştıramamak. | Masa devir hızı kaybı, müşteri memnuniyetsizliği, veri odaksız menü ve personel yönetimi. |

### 1.2 Çözüm: `cozydesk` Bütünsel Ekosistemi

**cozydesk**, yalnızca bir "masa rezervasyon aracı" değildir; **masa bulma → QR check-in → derin odaklanma → oyunlaştırılmış bağlılık → kafe içi kampanya dönüşümü → işletme analitiği** döngüsünü tek bir ürün içinde birleştiren çift taraflı bir ekosistemdir.

```mermaid
flowchart LR
    U["Öğrenci / Uzaktan Çalışan"] -->|"Keşfet & Sırala (Priz/Mbps)"| M["Canlı 4 Renkli Kroki"]
    M -->|"30 dk / 1 sa Randevu veya Walk-in QR"| F["Odak Odası (Kafe / Ev Modu)"]
    F -->|"25/50/75 dk Odak + 8 Gerçek Ses"| G["Çekirdek Puanı & Köşem (16 Eşya)"]
    G -->|"Ziyaret Doğrulamalı Yorum"| V["Antalya Study Vibe Akışı"]
    V -->|"Sosyal Kanıt & Sadakat"| B["İşletme Sahibi Paneli"]
    B -->|"Kupon, Duyuru & 18 Hafta / 5 Ay Analitik"| U
```

### 1.3 Pazarlama ve Konumlandırma Mesajları (Pitch Özeti)

- **Kullanıcıya Tek Cümlelik Değer Önerisi (B2C):**  
  *"Antalya'da prizli, sessiz ve fiber internetli çalışma masanı saniyeler içinde bul; ister kafede ister evde gerçek ortam sesleriyle odaklan, odaklandıkça kendi çalışma köşeni büyüt."*
- **İşletmeciye Tek Cümlelik Değer Önerisi (B2B):**  
  *"Kapıdan gelen müşterini kaybetmeden (%60 walk-in koruması) masa devir hızını artır, unutulan çıkışları otomatik 4 saat kuralıyla temizle, saatlik–haftalık–aylık verimliliğini izle ve QR check-in yapan öğrencilere anlık indirimli kupon sat."*
- **Neden Rakiplerden Ayrışır?**
  1. **İşletmeci Dostu Oyunlaştırma:** İşletmeciyi zorlayacak "bedava kahve" zorunluluğu yerine, kullanıcıya sanal çalışma köşesi (**Çekirdek Ekonomisi**) sunar; gerçek ticari teşvik ise işletmecinin kendi fiyatlandırdığı indirimli **Haftanın Menüsü / Kupon Kartı** ile gelir.
  2. **Evde de Kullanılan Uygulama (Yüksek Tutundurma):** Kullanıcı kafeye gitmediği günlerde de **Ev Modu (Kafesiz)** ile Odak Odası'nı ve 8 gerçek ortam sesini kullanmaya devam eder; böylece uygulama telefondan/tarayıcıdan silinmez, kafeye gitmek istediğinde ilk açılan yer olur.
  3. **Sahte Yorum Koruması:** Yeni kafe Vibe notu yalnızca mevcut oturumu bulunan veya geçmişte o kafede Giriş QR okutmuş kullanıcılar tarafından bırakılabilir.

---

## 2. Bütünsel Sistem Mimarisi ve Eksiksiz Dosya Haritası

### 2.1 Katmanlı Sistem Mimarisi Şeması

**cozydesk** beş ana katmandan oluşur: **Veri Üretim Katmanı**, **Makine Öğrenmesi & Bilgi Arama (RAG) Katmanı**, **Çift Yönlü Kural Motoru Katmanı (Python + JS)**, **Tek Dosya Portal Derleme Katmanı** ve **Sunum / Arayüz Katmanı**.

```mermaid
flowchart TB
    subgraph L1["1. Veri Üretim Katmanı"]
        DG["data_gen.py"] --> D_JSON["data/antalya_kafeler_durum.json"]
        DG --> D_CSV["data/qr_oturum_gecmisi.csv (151.296 oturum)"]
        DG --> D_AUX["kafeler.csv · masalar.csv · rezervasyon_gecmisi.csv · kullanicilar.csv · vibe_notlari.csv · odul_kampanyalari.csv"]
    end

    subgraph L2["2. Yapay Zeka, ML ve RAG Katmanı"]
        D_CSV --> TR["model/train.py (5 Model Kıyaslaması)"]
        TR --> M_TBL["model/sure_tablosu.json (Random Forest)"]
        TR --> M_MET["model/metrikler.json"]
        D_JSON --> RBC["rag/build_cards.py"]
        RBC --> CARDS["rag/cards/ (18 Kafe + KURALLAR.md)"]
        RBC --> CHUNKS["rag/chunks.json (79 chunk)"]
        CHUNKS --> RSEARCH["rag/search.py (TF-IDF n-gram)"]
    end

    subgraph L3["3. Çift Taraflı Kural Motoru & MCP Sunucusu"]
        D_JSON --> PY_ENG["mcp_server/engine.py (Python Kural Motoru)"]
        M_TBL --> PY_ENG
        PY_ENG --> MCP_SRV["mcp_server/server.py (FastMCP stdio)"]
        RSEARCH --> MCP_SRV
        SYS_MD["docs/sistem_istemi.md"] --> MCP_SRV
        JS_ENG["portal/engine.js (Tarayıcı Kural Motoru)"]
    end

    subgraph L4["4. Tek Dosya Derleme Hattı"]
        D_JSON --> BLD["portal/build.py"]
        D_CSV --> BLD
        M_TBL --> BLD
        M_MET --> BLD
        CHUNKS --> BLD
        JS_ENG --> BLD
        QR["portal/vendor/qrcode.js"] --> BLD
        LOGO["portal/logo.png"] --> BLD
        TPL["portal/template.html"] --> BLD
        BLD --> IDX["portal/index.html (583 KB Çevrimdışı Uygulama)"]
    end

    subgraph L5["5. Çalışma Anı & Kullanıcı Deneyimi"]
        ROOT_IDX["index.html (GitHub Pages Yönlendirme)"] --> IDX
        SOUNDS["portal/sounds_cozydesk/ (8 Gerçek Ses Dosyası)"] --> IDX
        IDX <--> LS["Tarayıcı localStorage + storage Event (Çift Sekme Senkronizasyonu)"]
    end
```

### 2.2 Proje Klasör ve Dosya Envanteri (Tüm Dosyalar)

| Dosya / Klasör | Katman | Görevi ve Sistemdeki Rolü |
|---|---|---|
| `index.html` | Giriş / Yayın | GitHub Pages kök yönlendirme dosyası; kullanıcıyı doğrudan `portal/index.html` uygulamasına yönlendirir. |
| `requirements.txt` | Bağımlılıklar | Python ortam paketleri: `mcp`, `pandas`, `numpy`, `scikit-learn`, `lightgbm`, `Pillow`, `pytest`. |
| `.gitignore` | Sürüm Kontrol | `__pycache__`, `.pytest_cache`, sanal ortamlar ve çalışma anı geçici dosyası `data/canli_durum.json` için hariç tutma kuralları. |
| `README.md` | Dokümantasyon | Projenin özet kurulum, mimari, model kıyaslama ve çalıştırma kılavuzu. |
| `data_gen.py` | Veri Üretimi | 4 ilçe, 18 study kafe, 317 tekil masa (`seats=1`), 120 günlük (`23 Ağu–20 Ara 2026`) **151.296** tekil (`party=1, is_group=0`) oturum, 3.135 rezervasyon ve 19 başlangıç Vibe notu üretir. |
| `data/antalya_kafeler_durum.json` | Canlı Tohum Veri | Demo başlangıç anı (`2026-12-21T14:00`) için 18 kafe, 317 masa, aktif oturumlar, yaklaşan randevular, kurallar ve Vibe notlarını barındıran ana JSON. |
| `data/qr_oturum_gecmisi.csv` | Tarihsel Veri | ML eğitimi ve işletme panelinin 18 haftalık / 5 aylık saatlik doluluk & ortalama oturma süresi grafikleri için 151.296 satırlık oturum geçmişi. |
| `data/kafeler.csv`, `masalar.csv`, `rezervasyon_gecmisi.csv`, `kullanicilar.csv`, `vibe_notlari.csv`, `odul_kampanyalari.csv` | Tablosal Veri | Raporlama, veri analizi ve şeffaf denetim için dışa aktarılan ilişkisel CSV tabloları. |
| `model/train.py` | ML Eğitimi | Zaman bazlı doğrulamayla 5 modeli (Baseline, Ridge, Random Forest, HistGradientBoosting, LightGBM) eğitir, kazananı seçer, 432 kombinasyonluk kantil tablosunu üretir ve demo başlangıç durumunu 4 saat kuralına kalibre eder. |
| `model/sure_tablosu.json` | ML Çıktısı | Kazanan `Random Forest (Topluluk Ağaç)` modelinin `cafe_id\|slot\|has_socket\|is_weekend\|is_exam_week` anahtarına göre `[P25, P50, P75, P90, P95]` dakika tahmin tablosu. |
| `model/metrikler.json` | ML Metrikleri | Tüm modellerin MAE, RMSE, Pinball kaybı, P95 erken kapatma oranı ve özellik önemi skorları. |
| `mcp_server/engine.py` | Backend Kural Motoru | Tekil giriş (`1 kişi = 1 QR`), `%40` kontenjan, `%85` durdurma, `30 dk / 1 saat` randevu penceresi, kalan dakikalı Sarı masa koruması, `15 dk` no-show, sabit `240 dk` kapatma, `extend_session` ve ML kalan süre tahminini uygular. |
| `mcp_server/server.py` | MCP Sunucusu | `FastMCP` üzerinden `stdio` protokolüyle 10 aracı (`kafeleri_listele`, `masa_krokisi`, `masa_oner`, `randevu_olustur`, `qr_giris`, `qr_cikis`, `sure_uzat`, `zamani_ilerlet`, `bilgi_ara`, `demoyu_sifirla`) yapay zeka ajanlarına açar. |
| `rag/build_cards.py` | RAG Üretici | 18 kafe kartını (`rag/cards/*.md`), `KURALLAR.md` belgesini ve 79 parçalık `rag/chunks.json` indeksini oluşturur. |
| `rag/search.py` | RAG Arama Motoru | Karakter `3-5 n-gram` tabanlı `TF-IDF` + kosinüs benzerliği ile Türkçe ek/yazım farklarına dayanıklı kaynak araması yapar. |
| `portal/build.py` | Derleyici | `portal/template.html` içine `engine.js`, `qrcode.js`, optimize edilmiş base64 `logo.png`, canlı durum JSON'ı, ML tablosu ve 120 günlük kompakt kafe analitik matrisini (`D.days`, `D.daily`) gömerek tek dosya `portal/index.html` üretir. |
| `portal/template.html` | Ön Yüz Uygulaması | Tüm HTML, CSS (`Antalya Cozy` & `Antalya Dark` temaları), interaktif SVG Odak Odası sahnesi, `<audio loop>` mikseri, 5 kullanıcı sekmesi ve 4 işletme paneli sekmesini içeren şablon. |
| `portal/engine.js` | İstemci Kural Motoru | `mcp_server/engine.py` ile birebir aynı iş kurallarını tarayıcı içinde sunucusuz çalıştıran JavaScript motoru. |
| `portal/index.html` | Üretim Çıktısı | Hiçbir kurulum gerektirmeden tarayıcıda doğrudan açılabilen tek dosya uygulama (`~583 KB`). |
| `portal/logo.png` | Marka Varlığı | Antalya Saat Kulesi, marina, laptop ve kahve öğelerini taşıyan `cozydesk` logosu. |
| `portal/sounds_cozydesk/` | Medya Varlıkları | 8 gerçek ortam ses dosyası: `classical.m4a`, `fire.m4a`, `jazz.mov`, `Lofi.m4a`, `ocean.m4a`, `pixie.m4a`, `rain.m4a`, `wind.m4a`. |
| `portal/vendor/qrcode.js` | QR Kütüphanesi | İnternetsiz ortamda SVG QR kodları üreten gömülü kütüphane. |
| `docs/sistem_istemi.md` | MCP Sistem Yönergesi | `mcp_server/server.py` tarafından yüklenen yapay zeka asistan davranış ve kural rehberi. |
| `docs/cozydesk_proje_raporu.md` | Proje Raporu | Bu kapsamlı mimari, UX, akış ve sözlük raporu. |
| `docs/cozydesk_sunum.html` | İnteraktif Sunum | Klavye kontrollü, gömülü SVG şemalı, konuşmacı notlu ve PDF çıktısı alınabilen 18 slaytlık sunum destesi. |
| `docs/cozydesk_sunum_notlari.md` | Konuşmacı Metni | Slayt bazlı anlatım metni, pazarlama vurguları ve jüri/yatırımcı soru-cevap hazırlık rehberi. |
| `tests/test_rules.py` | Birim Testleri | 10 kapsamlı `pytest` senaryosu (veri bütünlüğü, demo eşleştirme, QR akışı, %40/%85, 4 saat kapatma + uzatma, no-show, ML kıyaslama, 30dk/60dk randevu, Sarı masa uyarısı ve tekil giriş kontrolü). |
| `tests/test_mcp_client.py` | Entegrasyon Testi | Gerçek bir MCP istemcisi ile `stdio` üzerinden uçtan uca araç çağrısı doğrulaması. |
| `tests/test_portal_engine.js` & `tests/test_portal_ui.py` | İstemci & UI Testleri | Node.js kural motoru ve Playwright uçtan uca arayüz test senaryoları. |

---

## 3. Veri Mühendisliği ve Makine Öğrenmesi (ML) Süre Tahmin Hattı

### 3.1 Veri Setinin Tasarımı ve Tekil (`1 Kişi = 1 QR`) Tutarlılık

Sistemdeki tüm masalar ve oturumlar **1 kişi = 1 QR** ilkesiyle modellenmiştir (`seats = 1`, `party = 1`, `is_group = 0`). Bu kararın arkasında üç güçlü operasyonel neden vardır:
1. **Gerçek Masa Kapasitesi Şeffaflığı:** Her kullanıcı kendi oturumu için QR okutur; böylece doluluk oranı ve kontenjan hesabı kişi sayısı tahminine değil kesin giriş sayısına dayanır.
2. **Temiz ML Özellik Uzayı:** Grup/kişi sayısı gürültüsü çıkarıldığı için model tamamen çalışma davranışını belirleyen gerçek sinyallere odaklanır.
3. **Sıfır Çelişki:** Veri setinden ML eğitimine, MCP aracından kroki arayüzüne kadar hiçbir yerde "2 kişilik / 4 kişilik / grup masası" tutarsızlığı bulunmaz.

**Veri Seti Özeti:**
- **Tarih Aralığı:** `23 Ağustos 2026` – `20 Aralık 2026` (tam **120 gün**, 18 hafta, 5 ay: Ağustos, Eylül, Ekim, Kasım, Aralık).
- **Demo Başlangıç Anı:** `21 Aralık 2026 Pazartesi, 14:00` (`2026-12-21T14:00`).
- **Toplam Oturum:** `151.296` çalışma oturumu (`~%17` çıkış QR'ı unutulmuş oturum senaryosu içerir).
- **Pilot Kapsam:** Konyaaltı (5 kafe), Muratpaşa (6 kafe), Kepez (4 kafe), Döşemealtı (3 kafe) = **18 study kafe**, **317 masa**.

### 3.2 Zaman Bazlı Doğrulama ve 5 Model Kıyaslaması

Veri sızıntısını (*data leakage*) önlemek için rastgele bölme yerine **zaman bazlı doğrulama** uygulanmıştır:
- **Eğitim Seti:** İlk **96 gün** (yalnızca Çıkış QR okutulmuş, gerçek süresi gözlemlenmiş oturumlar).
- **Test Seti:** Son **24 gün** (gerçek süreler üzerinden hata ölçümü).

```mermaid
flowchart LR
    RAW["qr_oturum_gecmisi.csv (151.296 oturum)"] --> SPLIT{"Zaman Bazlı Bölme"}
    SPLIT -->|"İlk 96 Gün (QR Çıkışlı)"| TRAIN["Eğitim Seti"]
    SPLIT -->|"Son 24 Gün"| TEST["Test Seti"]
    TRAIN --> M1["Baseline (Kantil Tablosu)"]
    TRAIN --> M2["Ridge Regresyon"]
    TRAIN --> M3["Random Forest ★"]
    TRAIN --> M4["HistGradientBoosting"]
    TRAIN --> M5["LightGBM"]
    M1 & M2 & M3 & M4 & M5 --> EVAL["Değerlendirme (RMSE · P95 · MAE)"]
    TEST --> EVAL
    EVAL -->|"En Düşük RMSE: 46,86 dk · P95: %4,9"| OUT["model/sure_tablosu.json (432 Bağlam × 5 Kantil)"]
```

| Model | Tür | RMSE (dk) | MAE (dk) | P95 Erken Kapatma | Unutulan Çıkışta Fazla Süre (Medyan) |
|---|---|---:|---:|---:|---:|
| **Random Forest (Topluluk Ağaç) ★** | ML | **46,86** | **35,34** | **%4,9** | **67 dk** |
| HistGradientBoosting (Sklearn) | ML | 47,01 | 34,90 | %7,1 | 71 dk |
| LightGBM (Kantil Gradient Boosting) | ML | 47,10 | 34,95 | %5,1 | 70 dk |
| Ridge Regresyon (Lineer ML) | ML | 51,70 | 40,50 | %4,1 | 110 dk |
| İstatistiksel Kantil | Baseline | 56,83 | 42,08 | %5,2 | 83 dk |

- **Kazanım:** Kazanan `Random Forest (Topluluk Ağaç)` modeli, istatistiksel Baseline yöntemine göre **RMSE hatasını %17,5 oranında** (`56,83 dk → 46,86 dk`) ve **MAE hatasını %16,0 oranında** (`42,08 dk → 35,34 dk`) azaltmıştır. Ayrıca tüm modeller arasında en düşük RMSE (`46,86 dk`), en dengeli P95 kalibrasyonu (`%4,9`) ve unutulan çıkışta en düşük medyan fazla süre (`67 dk`) ile genel performansta liderdir.
- **Özellik Önemi Dağılımı:**
  1. **Prizli Masa (`has_socket`):** `%33,1` — Laptop şarj imkânı oturma süresini belirleyen en güçlü sinyaldir.
  2. **Saat Dilimi (`slot`):** `%17,3` — Öğle blokları akşam bloklarına göre daha uzun sürer.
  3. **Giriş Saati (`hour`):** `%17,2` — Kapanışa yaklaştıkça kalan süre doğal olarak kısalır.
  4. **Gürültü Seviyesi (`noise`):** `%16,6` — Ultra sessiz mekanlarda derin çalışma süresi belirgin artar.
  5. **Sınav / Yoğun Hafta (`is_exam_week`):** `%10,0` — Vize/final dönemlerinde çalışma blokları ortalama `+%25–35` uzar.
  6. **Kafe Profili (`cafe_id`), Kapalı/Açık Alan (`is_indoor`), Haftanın Günü (`weekday`):** `%5,8` toplam katkı.

### 3.3 Yetki Ayrımı: ML Tahmini vs Sabit 4 Saat Kuralı

Projedeki en önemli mühendislik kararlarından biri **tahminleme ile yaptırım yetkisini ayırmak** olmuştur:
- **ML Modeli (`Random Forest`) Görevi:** Dolu (kırmızı) masalardaki tahmini kalan süreyi (`~XX dk kaldı`) hesaplayarak kullanıcıya gerçekçi bir bekleme öngörüsü sunar.
- **Sabit İş Kuralı (`240 dk`) Görevi:** Çıkış QR okutmayı unutan oturumları otomatik kapatma yetkisi olasılıksal bir tahmine değil, şeffaf ve öngörülebilir **sabit 4 saat (240 dakika)** kuralına bağlanmıştır; böylece aktif çalışan bir öğrenci erken kapatma sürprizi yaşamaz ve isterse **Süreyi Uzat (QR)** ile tek tıkla +4 saat daha ekleyebilir.

---

## 4. Çekirdek İş Kuralları ve Operasyonel Güvenceler

| # | Kural Başlığı | İşleyiş Mantığı ve UX Gerekçesi |
|---|---|---|
| **Kural 1** | **Tekil Kullanım (`1 Kişi = 1 QR`) & QR Teşviki** | Giriş QR okutulduğunda masa kırmızıya döner ve kullanıcı `+10 Çekirdek` kazanır. Çıkış QR okutulduğunda masa anında boşa çıkar ve `+15 Çekirdek` kazanılır. Çıkış QR ve Süreyi Uzat (QR) butonlarına hem Odak Odası'ndan hem Kroki üst bandından erişilir. |
| **Kural 2** | **Sabit 4 Saat (`240 dk`) Otomatik Kapatma** | Çıkış QR unutulursa oturum tam 240 dk sonunda otomatik kapanır. Süre dolmadan **Süreyi Uzat (QR)** okutulursa oturum başlangıcı anlık saate yenilenerek tam 4 saat daha tanınır. |
| **Kural 3** | **%40 Randevu Kontenjanı & %85 Doluluk Sınırı** | Masaların en fazla %40'ı Mavi (randevuya açık), %60'ı Yeşil (walk-in) olarak ayrılır. Kafe doluluğu %85'i aştığında yeni randevu durdurulur; kapıdan gelen müşteriler mağdur edilmez. |
| **Kural 4** | **30 Dk / 1 Saat Randevu, Sarı Koruma & 15 Dk No-Show** | Randevular yalnızca **30 dk** veya **1 saat** sonrası için oluşturulur. Study kafelerde ortalama oturum 2–3 saat sürdüğünden, onaylanan masa çakışma olmaması için hemen **Sarı** korumaya geçer. Diğer kullanıcılar randevuya kaç dakika kaldığını, serbest kalma saatini ve tek tıkla boş alternatif masayı görür. Randevu saatinden **15 dk** sonra QR okutulmazsa masa otomatik Mavi olur. |
| **Kural 5** | **4 Renkli Canlı Kroki Dili** | **Yeşil:** Boş walk-in · **Mavi:** Boş randevuya açık · **Sarı:** Onaylı yaklaşan randevu (`14:30 · 30 dk`) · **Kırmızı:** Dolu (`~XX dk` tahmini kalan süre). |
| **Kural 6** | **Standart Study Kafe Kriterleri & Sıralama** | 4 ilçe, 18 study kafe; priz sayısı çoktan aza, internet hızı en iyiden düşüğe sıralanabilir; indirimli menü kuponu her kartta görünür. |
| **Kural 7** | **Ziyaret Doğrulamalı Vibe & İşletme Güncellemeleri** | Yeni kafe Vibe notunu yalnızca o kafede QR girişi olanlar bırakabilir; mevcut notlara herkes 6 emoji tepkisi ve alt yorum ekleyebilir. İşletme sahibi **İşletme Güncellemeleri** altından duyuru/kupon yayınlayıp istediği zaman silebilir. |
| **Kural 8** | **Odak Odası, Gerçek Sesler & Çekirdek Ekonomisi** | Kafe Modu veya Ev Modu (Kafesiz), 25/50/75 dk odak ve 10/20/30 dk mola, 4 ambiyans, 3 gün modu, 8 gerçek ortam sesi ve Köşem mağazasından açılan 16 etkileşimli eşya. |

---

## 5. Arayüz Tasarımı (UI) ve Kullanıcı Deneyimi (UX) Mimarisi

### 5.1 Görsel Kimlik ve Çift Tema Sistemi

- **Tipografi:** Başlıklarda karakterli ve modern **Bricolage Grotesque**, gövde metinlerinde yüksek okunurluklu **Figtree** yazı tipi kullanılmıştır. Sayısal sayaçlarda `font-variant-numeric: tabular-nums` ile titremesiz akış sağlanır.
- **İki Genel Tema Modu (`:root` CSS Değişkenleri):**
  - **☀️ Antalya (Cozy):** Sıcak krem/bej zemin (`#faf4ea`), adaçayı yeşili (`#548068`), pastel terakota (`#d16d4f`), latte kahvesi (`#b97f4e`) ve Akdeniz turkuazı (`#3e8397`). Z kuşağına hitap eden sıcak, dingin çalışma atmosferi.
  - **🌙 Antalya (Dark):** Gece çalışanlar için göz yormayan derin gece laciverti (`#12151c` / `#1a1f29`), yüksek kontrastlı krem metin (`#f3ede4`) ve yumuşatılmış sıcak vurgular.
- **Marka Bütünlüğü:** `portal/logo.png` dosyası `portal/build.py` içinde optimize edilip base64 olarak gömülerek giriş ekranı, üst menü ve tarayıcı sekmesi simgesinde (`favicon`) internet bağlantısı olmadan bile keskin görünür.

### 5.2 Bilgi Mimarisi ve "Sıfır Teknik Jargon" Prensibi

- **Net Sekme Ayrımı:** Her işlev kendi odaklı ekranında yaşar; bilgiler tek bir uzun sayfada yığılmaz.
  - Masaüstünde üst sekme çubuğu (`#nav`), `920px` altındaki mobil ekranlarda 5 sekmeli sabit alt uygulama çubuğu (`#bottomNav`) otomatik devreye girer.
- **Sıfır Teknik Jargon Kuralı:** Müşteri ekranlarında `MCP`, `RAG`, `RMSE`, `MAE`, `kantil`, `HistGradientBoosting` gibi hiçbir akademik/teknik terim görünmez. Kullanıcı yalnızca sade, sıcak ve eylem odaklı bir ürün deneyimi yaşar.
- **Erişilebilirlik ve Okunabilirlik:**
  - Tüm sekme ve geçiş bileşenlerinde `role="tablist"`, `role="tab"`, `aria-selected`, `aria-label` ve klavye (`Enter`/`Space`) desteği bulunur.
  - Sahnedeki eşyaların konuşma balonları (`.scene-bubble`), Dark tema ve Akşam modunda dahi okunabilirliği garanti etmek için sabit koyu kontrastlı metin (`#2b2420`) ve sağ köşede `×` kapatma butonuyla tasarlanmıştır; eşyaya tekrar tıklanınca, boş alana tıklanınca veya eşya odadan kaldırılınca anında kapanır.

### 5.3 İnteraktif Odak Odası ve Gerçek Ses Mikseri

- **Katmanlı SVG Sahne:** Ağır 3D motorlarına ihtiyaç duymadan, tek dosya içinde anında açılan vektörel çalışma sahnesi:
  - **4 Ambiyans:** `Ev`, `Sahil` (Akdeniz dalgaları + palmiye), `Kütüphane` (kemerli pencere + kitaplık), `Kafe` (Beydağları manzarası).
  - **3 Gün Modu:** `Sabah` (ferah mavi/krem), `Öğle` (sıcak altın ton), `Akşam` (gece gökyüzü, yıldızlar, parlayan laptop ekranı ve takılıysa etrafa sıcak ışık yayan masa lambası/peri ışıkları/mum).
  - **16 Canlı Eşya:** Köşem mağazasından açılıp kuşanılan her eşya (kahve, matcha, portakal suyu, kruvasan, monstera, begonvil, kaktüs, sarman kedi, Antalya Caretta figürü, bilge baykuş vb.) sahnede doğrudan belirir ve tıklanınca mikro etkileşim verir.
- **8 Gerçek Ortam Sesi (`<audio loop>`):** Sentetik gürültü yerine `portal/sounds_cozydesk/` klasöründeki gerçek ses kayıtları bağlanmıştır; birden fazla ses aynı anda açılıp her birinin ses seviyesi kendi sürgüsüyle bağımsız ayarlanabilir.

---

## 6. Uçtan Uca Sistem İşleyiş Akışları (12 Senaryo: Kullanıcı + İşletmeci)

Sistemde toplam **12 ana işleyiş senaryosu** vardır: **7 Kullanıcı (Öğrenci / Uzaktan Çalışan)** senaryosu ve **5 İşletme Sahibi** senaryosu.

### 6.1 Kullanıcı Akışları (7 Senaryo)

#### Akış K1: Giriş, Tema Seçimi ve Akıllı Masa Arama (Keşfet)
1. Kullanıcı `cozydesk` giriş ekranında **Antalya (Cozy)** veya **Antalya (Dark)** temasını seçer ve **Kullanıcı Girişi** ile içeri girer (`ogrenci@cozydesk.com` / `1234`).
2. **Keşfet** ekranında doğal dil kutusuna isteğini yazar (örn. *"Konyaaltı'nda sessiz, prizli ve kapalı alanda masa"*) veya filtre + **Sıralama** seçicisinden **⚡ Priz sayısı (En çok → En az)** / **📶 İnternet hızı (En iyi → En düşük)** seçer.
3. Motor (`portal/engine.js`) kriterlere uyan en iyi 3 masayı internet hızı ve doluluk dengesine göre sıralar, kafe indirimli kuponunu gösterir ve tek tıkla **Krokide Göster** ile ilgili masayı odaklar.

#### Akış K2: 30 Dk / 1 Saat Randevu Alma → Sarı Masa Koruması → Giriş QR veya 15 Dk No-Show
```mermaid
sequenceDiagram
    actor U1 as Randevu Alan Kullanıcı
    participant UI as cozydesk Portal (engine.js)
    actor U2 as Diğer Walk-in Kullanıcı

    U1->>UI: Mavi masaya tıkla → Ad + "30 dk sonra" veya "1 saat sonra" seç
    UI->>UI: Kontrol: Doluluk <= %85 && Mavi masa && süre ∈ {30, 60}
    UI-->>U1: Randevu onaylandı → Masa hemen SARI olur (örn. 14:30 · 30 dk)
    U2->>UI: Aynı Sarı masaya tıkla / QR dene
    UI-->>U2: Uyarı: "14:30 randevusu için ayrıldı (30 dk kaldı), 14:45'te serbest kalır" + Boş Alternatif Masa Butonu
    alt Randevu sahibi 15 dk içinde Giriş QR okutursa
        U1->>UI: Giriş QR okut
        UI-->>U1: Masa KIRMIZI (Dolu) + 10 Çekirdek + 4 saat sayacı başlar
    else Randevu saatinden +15 dk geçerse (No-Show)
        UI->>UI: stepClock() → sweep() çalışır
        UI-->>U1: Rezervasyon iptal, masa otomatik MAVİ (Boş) olur
    end
```

#### Akış K3: Walk-in (Yeşil) Masaya Doğrudan Giriş ve %85+ Yoğunluk Akışı
1. Kafe doluluğu **%85'i aştığında** (ör. Kaleiçi Tarihi Study Avlu) yeni randevu alımı otomatik durur; kullanıcıya bunun sebebi netçe açıklanır.
2. Kullanıcı mevcut boş **Yeşil (Walk-in)** masaya dokunur ve doğrudan **Giriş QR Okut** ile tekil oturumunu başlatır (`+10 Çekirdek`).
3. QR modalında hem **4 saatlik otomatik kapanma uyarısı** hem de çıkış/uzatma butonlarının **Odak Odası** ve **Kroki üst bandında** olduğu bilgisi gösterilir.

#### Akış K4: Aktif Oturum, Sabit 4 Saat Otomatik Kapanma ve `Süreyi Uzat (QR)` Akışı
```mermaid
flowchart TD
    IN["Giriş QR Okutuldu (0. dk · Masa Kırmızı)"] --> WORK["Odaklanma & Dinamik Zaman Akışı"]
    WORK --> DEC{"240 dk (4 saat) dolmadan kullanıcı işlemi?"}
    DEC -->|"Çıkış QR Okut"| OUT["Masa Boşalır + 15 Çekirdek Kazanılır"]
    DEC -->|"Süreyi Uzat (QR)"| EXT["Oturum Başlangıcı Anlık Saate Yenilenir (+4 Saat Daha)"]
    EXT --> WORK
    DEC -->|"Hiçbir işlem yapılmazsa (240 dk aşılır)"| AUTO["Otomatik Kapatma (4 sa kuralı) → Masa Boşalır + Olay Kaydına İşlenir"]
```

#### Akış K5: Odak Odası — Kafe Modu / Ev Modu (Kafesiz), Sayaç ve 8 Gerçek Ses Mikseri
1. Kullanıcı Odak Odası'nın üstünden **☕ Kafe Modu** (aktif QR oturumu veya seçili kafe) ya da **🏡 Ev Modu (Kafesiz)** (check-in zorunluluğu olmadan uzaktan/evde odaklanma) seçimini yapar.
2. **Ambiyans** (`Ev`, `Sahil`, `Kütüphane`, `Kafe`) ve **Gün Modu** (`Sabah`, `Öğle`, `Akşam`) ayarlarını seçer; 8 gerçek ses kartından dilediğini aynı anda açıp her birinin ses seviyesini ayrı ayarlar.
3. **Odak** (`25/50/75 dk`) veya **Mola** (`10/20/30 dk`) başlatıldığında (isteğe bağlı olarak tam ekran büyütülmüş stüdyoya geçerek) her dakika veya tamamlanan blokla birlikte aktif oturum süresi ve uygulama saati dinamik ilerler; odak bloğu bitiminde Çekirdek puanı, seri ve kombo çarpanı (`x1.2`, `x1.5`) kazanılır.

#### Akış K6: Çekirdek Ekonomisi, Köşem Mağazası ve Sahne Etkileşimi
1. Kullanıcı odak blokları, QR giriş/çıkış, Vibe paylaşımları ve günlük görevlerle **Çekirdek** puanı ve toplam odak dakikası biriktirir.
2. **Köşem** sekmesinde 4 kategorideki (`İçecek & Atıştırmalık`, `Masa & Dekor`, `Işık & Atmosfer`, `Çalışma Arkadaşları`) **16 eşyadan** koşulunu sağladıklarını (Başlangıç / Orta / Zorlu kademeli) açar ve **Odak Odasına Yerleştir** der.
3. Yerleştirilen eşya Odak Odası SVG sahnesinde canlı belirir; tıklandığında kontrastlı (`#2b2420`) konuşma balonu açılır, tekrar tıklayınca / `×` butonuyla / boş alana tıklayınca / eşya kaldırılınca anında kapanır.

#### Akış K7: Ziyaret Doğrulamalı Vibe Akışı, 6 İfade Tepkisi ve Alt Yorumlar
1. Yeni bir kafe notu bırakmak için kullanıcının o kafede aktif oturumu veya geçmiş QR girişi bulunması gerekir (`visitedCafeIds()`). Şartı sağlayan kullanıcı `+10 Çekirdek` kazanarak notunu paylaşır.
2. Paylaşılmış tüm notlara (kafe notları + işletme duyuruları) herkes herhangi bir ziyaret şartı olmadan **6 emoji ifadesi (`❤️ 👍 👎 ☕ 🥐 🌅`)** ekleyebilir ve **alt yorum (`+5 Çekirdek`)** yazabilir. Tüm notlar daima **en yeniden en eskiye** sıralanır.

---

### 6.2 İşletme Sahibi Akışları (5 Senaryo)

#### Akış İ1: Kafe Kilitli İşletme Girişi ve Canlı KPI İzleme
1. İşletmeci giriş ekranında **İşletme Sahibi Girişi** sekmesini ve kendi kafesini (ör. *Kültür Study Lab*) seçerek giriş yapar (`kafe@cozydesk.com` / `1234`).
2. Panel `ownerCafeId` ile yalnızca giriş yapılan kafeye kilitlenir; üstte 4 canlı KPI kartı (**Anlık Doluluk %**, **%40 Randevu Kontenjanı**, **Boş Walk-in Masası**, **Otomatik Kapatma**) anlık izlenir.

#### Akış İ2: Etkileşimli 18 Hafta / 5 Ay Analitiği ve Demo Zaman Senkronizasyonu
```mermaid
flowchart LR
    CTRL["Verimlilik Modu Seçimi"] --> W["Haftalık (Tüm 18 Hafta: ◀ / ▶ / Liste)"]
    CTRL --> M["Aylık (Tüm Aylar · Ağustos–Aralık 2026)"]
    W -->|"Bir Güne Tıkla (örn. Pzt 14 Ara)"| L["Sol Grafik: Saatlik Ortalama Doluluk (%) Anında O Tarihe Güncellenir"]
    M -->|"Bir Aya Tıkla (örn. Ekim)"| MW["Sağ Grafik: O Ayın Haftalık Kırılımı Açılır"]
    MW -->|"Bir Haftaya Tıkla + Gün Gün İncele"| W
    MW --> L
    CLK["Demo Saati (+15dk / +1sa / +2sa / +3sa)"] --> SYNC["syncLiveOccupancyFromDataset() → Canlı KPI, Kroki, Olay Kaydı & Saatlik Grafik Birlikte Güncellenir"]
```

#### Akış İ3: Fiyatlı İndirimli Menü & Kupon Oluşturma
1. İşletmeci **Haftanın Menüsü** sekmesinde ürün adı, normal fiyat (TL), indirimli fiyat (TL), geçerlilik koşulu ve kısa açıklama girer.
2. İndirim yüzdesi (`%XX İNDİRİM`) ve TL avantajı canlı hesaplanır; sağda **Öğrenci Ekranı Canlı Önizleme** anlık görünür.
3. **Kupon Kartını Yayınla** tıklandığında kart anında öğrencilerin **Keşfet** ve **Kroki** ekranlarında aktif olur.

#### Akış İ4: İşletme Güncellemeleri (Yayınla & Sil) ve Müşteri Vibe Takibi
1. **Yorumlar** sekmesinin üst bölümündeki **İşletme Güncellemeleri** altında iki alt seçenek vardır: **`📢 İşletme Duyurusu`** ve **`🎟️ Yeni Kupon`**.
2. İşletmeci yayınladığı duyuru veya kuponu aynı kart altında görür ve istediği zaman **`🗑️ Sil`** butonuyla hem işletme panelinden hem kullanıcının Vibe Akışı'ndan anında kaldırabilir.
3. Alt bölümdeki **Vibe Notları** kartı yalnızca o kafeye gelen müşteri yorumlarını, tepki sayılarını ve yanıt adetlerini **en yeniden en eskiye** sıralı gösterir.

#### Akış İ5: Çift Taraflı Eş Zamanlı Senkronizasyon ve `Sıfırla`
1. Kullanıcı ve İşletme girişleri ortak `localStorage` anahtarını (`cozydesk-<version>`) paylaşır ve `storage` olayıyla birbirini canlı dinler.
2. Aynı tarayıcıda hesap değiştirildiğinde veya iki ayrı sekmede yan yana açıldığında yapılan her işlem (QR giriş/çıkış, randevu, kupon, duyuru ekleme/silme, saat ilerletme) her iki tarafta anlık görünür; yalnızca **Sıfırla** butonuna basıldığında sistem demo başlangıcına (`14:00`) döner.

---

## 7. Kalite Güvencesi ve Doğrulama Altyapısı

| Test Paketi | Kapsam | Durum |
|---|---|---|
| `tests/test_rules.py` (`pytest`) | 10 otomatik test: 4 ilçe / 18 kafe / 317 tekil masa veri bütünlüğü, Akıllı öneri eşleştirme, Randevu + QR giriş/çıkış, Yeşil masaya randevu engeli, `%85` dolulukta randevu durdurma, Sabit 4 saat otomatik kapatma + `Süreyi Uzat (QR)`, 15 dk No-Show serbest bırakma, ML vs Baseline MAE/RMSE kıyaslaması, yalnızca `30 dk / 60 dk` randevu kabulü, Sarı masa kalan dakika uyarısı ve tekil (`party=1`) zorunluluğu. | **10 / 10 GEÇTİ** |
| `tests/test_mcp_client.py` | Gerçek Python `FastMCP` istemcisiyle `stdio` üzerinden uçtan uca araç keşfi ve 7 ardışık canlı araç çağrısı doğrulaması. | **GEÇTİ** |
| Veri & Arayüz Bütünlük Betikleri | 151.296 oturumun tamamında `(seats=1, party=1, is_group=0)`, 8 gerçek ses dosyasının büyük/küçük harf uyumu, 5 ayın CSV-doğrulanmış ortalamaları, 59 DOM kimliği ve müşteri ekranında sıfır teknik jargon kontrolü. | **GEÇTİ** |
| `tests/test_portal_engine.js` & `tests/test_portal_ui.py` | Node.js ve Playwright kurulu ortamlarda çalıştırılmaya hazır tarayıcı motoru ve uçtan uca UI testleri. | **GÜNCEL / HAZIR** |

---

## 8. Sıfırdan Öğretici Teknik Terimler Sözlüğü

Bu bölüm, sunum sırasında hem teknik olmayan dinleyicilere hem de teknik jüriye her kavramı yalın ve ikna edici biçimde anlatabilmeniz için hazırlanmıştır.

| Teknik Terim | Sade Türkçe Açıklama (Günlük Benzetme) | `cozydesk` İçindeki Yeri |
|---|---|---|
| **SPA (Single-Page Application)** | Sayfa yenilenmeden sekmeler arasında mobil uygulama gibi akıcı geçen tek sayfalık web uygulaması. | `portal/index.html` tüm ekranları tek dosyada sunar. |
| **Kural Motoru (Rule Engine)** | İşletme kurallarını ("doluluk %85'i geçerse randevu durur" gibi) kesin ve hatasız uygulayan karar mekanizması. | `mcp_server/engine.py` (Python) ve `portal/engine.js` (JS). |
| **MCP (Model Context Protocol)** | Yapay zeka asistanlarının dış araçlara (masa sorgula, randevu oluştur gibi) güvenli ve standart yoldan bağlanmasını sağlayan protokol. | `mcp_server/server.py` (FastMCP ile 10 araç). |
| **Stdio (Standard Input/Output)** | İki programın ağ/port açmadan doğrudan standart girdi-çıktı akışıyla hızlı ve güvenli haberleşmesi. | MCP istemcisi ile `server.py` arasındaki iletişim kanalı. |
| **RAG (Retrieval-Augmented Generation)** | Yapay zekanın ezbere konuşmak yerine önce doğru bilgi kartlarını bulup okuyarak kaynaklı cevap üretmesi. | `rag/build_cards.py`, `rag/chunks.json`, `rag/search.py`. |
| **Chunk (Bilgi Parçası)** | Uzun bir belgenin arama kolaylığı için başlık başlık bölünmüş küçük anlamlı parçaları. | 18 kafe + `KURALLAR.md` = 79 chunk. |
| **TF-IDF & Karakter n-gram** | Bir kelimenin belgedeki önemini ölçen klasik metin arama yöntemi; karakter n-gram (3–5 harflik parçalar) Türkçe ekleri ve yazım hatalarını yakalamayı sağlar. | `rag/search.py` içinde sıfır harici kütüphaneyle çalışır. |
| **Baseline (Referans Model)** | Yeni geliştirilen yapay zeka modelinin "gerçekten daha iyi mi?" diye kıyaslandığı basit başlangıç yöntemi. | İstatistiksel Kantil Tablosu (MAE `42,08 dk`). |
| **ML (Machine Learning / Makine Öğrenmesi)** | Geçmiş binlerce veriden örüntü öğrenerek yeni durumlar için tahmin üreten algoritmalar. | Kırmızı masalarda tahmini kalan süreyi (`~XX dk`) hesaplar. |
| **Random Forest (Topluluk Ağaç)** | Birçok bağımsız karar ağacının tahminlerini birleştirerek büyük sapmaları dengeleyen dayanıklı topluluk makine öğrenmesi algoritması. | En düşük RMSE (`46,86 dk`) ve en iyi P95 dengesiyle (`%4,9` · `67 dk`) kazanan modelimizdir. |
| **MAE (Mean Absolute Error)** | Tahminlerin gerçek değerden ortalama kaç dakika saptığı (ne kadar küçükse o kadar isabetli). | Kazanan Random Forest modelinde ortalama sapma `35,34 dk`. |
| **RMSE (Root Mean Squared Error)** | Büyük tahmin hatalarını daha ağır cezalandıran hata ölçütü. | Kazanan Random Forest modelinde `46,86 dk` (tüm modellerin en iyisi). |
| **Kantil (Quantile: P25, P50, P95)** | Veriyi yüzdelik dilimlere bölen eşik değer. `P50` ortanca (medyan) süreyi, `P95` ise oturumların %95'inin altında kaldığı üst sınırı gösterir. | `model/sure_tablosu.json` her bağlam için 5 kantil saklar. |
| **Zaman Bazlı Doğrulama (Time-Based Split)** | Modeli geçmiş günlerle eğitip daha sonraki günlerle test ederek gerçek hayatı simüle etme yöntemi. | İlk 96 gün eğitim, son 24 gün test. |
| **Feature Importance (Özellik Önemi)** | Bir tahmin modelinin karar verirken hangi bilgiye yüzde kaç ağırlık verdiği. | Prizli masa `%33,1` ile en etkili özelliktir. |
| **Walk-in** | Önceden randevu almadan doğrudan kapıdan gelip oturan müşteri. | Kafelerdeki masaların %60'ı (Yeşil) walk-in'e ayrılır. |
| **No-Show** | Randevu aldığı halde gelmeyen kullanıcı. | Randevu saatinden 15 dk sonra QR okutulmazsa masa serbest kalır. |
| **Kontenjan (Quota)** | Belirli bir amaca ayrılan üst sınır oranı. | Masaların en fazla %40'ı (Mavi) randevuya açılır. |
| **Base64 Data URI** | Bir görseli harici dosya bağlantısı yerine metin kodlamasıyla doğrudan HTML içine gömme tekniği. | `portal/logo.png` tek dosya `index.html` içine gömülür. |
| **`localStorage` & `storage` Olayı** | Tarayıcının veriyi cihazda saklaması ve başka sekmede veri değiştiğinde diğer sekmelere anında bildirim göndermesi. | Kullanıcı ve İşletme girişlerinin eş zamanlı senkronizasyonu. |
| **CSS Custom Properties (`:root`)** | Renk ve gölge gibi tasarım değerlerini tek yerden yönetip anında tema değiştirmeyi sağlayan CSS değişkenleri. | **Antalya (Cozy)** ve **Antalya (Dark)** tema geçişi. |
| **SVG Katmanlı Sahne** | Piksel bozulması olmadan her ekranda keskin görünen, kodla çizilip canlandırılan vektörel grafik katmanları. | Odak Odası'ndaki 4 ambiyans, 3 gün modu ve 16 canlı eşya. |
| **HTML5 `<audio loop>`** | Tarayıcının yerleşik ses oynatıcısıyla ses dosyalarını kesintisiz döngüde çalma mekanizması. | 8 gerçek ortam sesinin aynı anda karıştırılması. |
| **Responsive Design (Duyarlı Tasarım)** | Arayüzün telefon, tablet ve bilgisayar ekranlarına otomatik uyum sağlaması. | Masaüstü üst menü ↔ mobil 5 sekmeli alt navigasyon. |
| **ARIA Erişilebilirlik** | Ekran okuyucular ve klavye kullanıcıları için buton/sekme rollerini tanımlayan web standardı. | `role="tablist"`, `aria-selected`, `aria-label` özellikleri. |
