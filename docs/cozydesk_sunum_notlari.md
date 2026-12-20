# cozydesk · Sunum Konuşmacı Metni, Pazarlama Rehberi ve Jüri Soru-Cevap Kılavuzu

Bu belge, `docs/cozydesk_sunum.html` (16 slaytlık interaktif sunum) ve `portal/index.html` (canlı uygulama) eşliğinde **8–10 dakikalık etkileyici bir jüri, yatırımcı veya study kafe işletmecisi sunumu** yapmanız için hazırlanmıştır.

> **Kısayollar (`docs/cozydesk_sunum.html`):** `←` / `→` Slayt değiştir · `N` Konuşmacı notlarını aç/kapat · `G` Slayt genel bakışı · `T` Cozy / Dark tema · `🖨️ PDF / Yazdır` ile 16:9 PDF dışa aktar.

---

## 1. Slayt Bazlı Konuşmacı Metni (Zaman Planlı)

### Slayt 1 — Kapak (`0:00 – 0:35`)
> *"Merhaba, ben **cozydesk**'i sunuyorum: Antalya'daki öğrenciler, uzaktan çalışanlar ve study kafeler için tasarlanmış uçtan uca bir çalışma ve odak ekosistemi. 4 ilçe, 18 study kafe ve 317 tekil masa üzerinde, 151 binden fazla çalışma oturumuyla eğitilmiş yapay zeka destekli bir sistemi tek bir çevrimdışı uygulamada birleştirdik."*

### Slayt 2 — Problem & Pazar Fırsatı (`0:35 – 1:15`)
> *"Sorun iki taraflı. Öğrenci tarafında sınav haftasında prizli ve sessiz masa aramak büyük zaman kaybı; dolu masanın ne zaman boşalacağını bilmiyoruz ve odaklanmak için üç farklı uygulama arasında dağılıyoruz. İşletmeci tarafında ise çıkış yapmayı unutanlar yüzünden sistemde boş masalar dolu görünüyor, tüm masalar randevuya açılırsa kapıdan gelen sadık müşteri kaybediliyor ve hangi gün/saatte ne kadar oturulduğu ölçülmüyor."*

### Slayt 3 — Çözüm: cozydesk Döngüsü (`1:15 – 1:55`)
> *"cozydesk bu iki tarafı birbirini besleyen tek bir döngüde buluşturuyor. Kullanıcı masayı keşfedip QR ile oturuyor, Odak Odası'nda gerçek ortam sesleriyle çalışıp Çekirdek puanıyla kendi sanal köşesini büyütüyor. Üstelik **Ev Modu** sayesinde kafeye gitmediği gün de uygulamayı kullanıyor — bu da yüksek tutundurma sağlıyor. İşletmeci ise aynı platformdan indirimli kupon yayınlayıp öğrencileri doğrudan masasına çekiyor."*

### Slayt 4 & 5 — Teknik Mimari & Klasör Haritası (`1:55 – 2:50`)
> *"Mimari 5 temiz katmandan oluşuyor: `data_gen.py` 120 günlük tekil oturum verisini üretiyor; `model/train.py` 5 makine öğrenmesi modelini yarıştırıyor; `rag/` klasörü 79 parçalık bilgi kartı indeksini kuruyor; `mcp_server/` ile `portal/engine.js` birebir aynı iş kurallarını hem Python yapay zeka sunucusunda hem tarayıcıda çalıştırıyor. Son adımda `portal/build.py` tüm bunları tek bir `583 KB`'lık çevrimdışı `index.html` dosyasına derliyor."*

### Slayt 6 — Çekirdek İş Kuralları (`2:50 – 3:40`)
> *"Her kuralın arkasında gerçek bir kafe operasyonu var:*
> 1. ***1 Kişi = 1 QR:** Her kullanıcı kendi adına oturur; doluluk verisi %100 nettir.*
> 2. ***Sabit 4 Saat + Süreyi Uzat QR:** Unutulan çıkışlar tam 240 dakikada temizlenir; ama aktif çalışan kişi asla sürpriz yaşamaz, tek QR ile 4 saat daha uzatır.*
> 3. ***%40 Kontenjan / %85 Durdurma:** Masaların %60'ı hep kapıdan gelenlere (Yeşil) korunur.*
> 4. ***30 dk / 1 Saat Randevu + Sarı Koruma:** Onaylanan masa çalışma oturumuyla çakışmaması için anında Sarı olur; 15 dk gelinmezse otomatik serbest kalır."*

### Slayt 7 — ML Model Kıyaslaması (`3:40 – 4:30`)
> *"Dolu masalarda 'tahminen kaç dakika sonra boşalır?' sorusu için rastgele değil, gerçek hayatı simüle eden **zaman bazlı doğrulama** (96 gün eğitim, 24 gün test) kullandık. 5 model yarıştırdık; **Random Forest** en düşük **RMSE (`46,86 dk`)**, en dengeli **P95 erken kapatma (`%4,9`)** ve unutulan çıkışta en düşük fazla süre (**`67 dk`**) ile kazanan oldu ve Baseline'a göre RMSE hatasını **%17,5** düşürdü. Modelin en çok ağırlık verdiği özellik ise **%33,1 ile prizli masa** — yani elektrik erişimi oturma süresini doğrudan belirliyor."*

### Slayt 8 — UI / UX Tasarım Dili (`4:30 – 5:05`)
> *"Mühendislik ne kadar derin olursa olsun, kullanıcıya tek bir teknik terim göstermiyoruz. Müşteri tarafında MCP, RAG veya RMSE kelimesi hiç geçmez. Z kuşağına hitap eden **Antalya (Cozy)** ve gece çalışanlar için **Antalya (Dark)** olmak üzere iki tam tema, mobil uyumlu 5 sekmeli yapı ve yüksek kontrastlı erişilebilir bileşenler tasarladık."*

### Slayt 9, 10 & 11 — Kullanıcı Yolculuğu, Odak Odası, Köşem & Vibe (`5:05 – 6:15`)
> *"Kullanıcı Keşfet'te priz sayısına veya internet hızına göre sıralama yapıyor; Kroki'de 30 dk veya 1 saat sonrasına masasını ayırıyor. Odak Odası'nda ister Kafe Modu'nda ister Ev Modu'nda, 4 Antalya ambiyansı ve 3 gün moduyla, `portal/sounds_cozydesk/` içindeki **8 gerçek ortam sesini** aynı anda karıştırarak çalışıyor. Oyunlaştırmayı işletmeciye bedava kahve yükü bindirmeden 16 eşyalı sanal çalışma köşesiyle çözdük. Vibe Akışı'nda ise yeni kafe notu için QR ziyaret şartı koyarak sahte yorumları engelledik."*

### Slayt 12 & 13 — İşletme Sahibi Paneli & Senkronizasyon (`6:15 – 7:15`)
> *"İşletmeci giriş yaptığında yalnızca kendi kafesini görür. Genel Bakış'ta **tüm 18 hafta** ve **Ağustos–Aralık 5 ay** boyunca tarihli, çift yönlü etkileşimli grafiklerle ortalama oturma süresini ve saatlik doluluğu inceler. Haftanın Menüsü'nde fiyat girdiğinde indirim oranı otomatik hesaplanır ve saniyeler içinde öğrencinin ekranına kupon kartı olarak düşer. İşletme Güncellemeleri altından duyuru/kupon yayınlayıp dilediği an silebilir. Üstelik iki ayrı sekmede Kullanıcı ve İşletme açıkken her değişiklik anlık senkronize olur."*

### Slayt 14, 15 & 16 — Testler, İş Modeli & Canlı Demo Geçişi (`7:15 – 8:00`)
> *"Tüm iş kuralları 10 otomatik birim testi ve gerçek MCP istemci testiyle doğrulandı. İş modelimiz öğrencilere tamamen ücretsiz, study kafelere ise aylık sabit B2B SaaS aboneliği + sınav haftalarına özel öne çıkan kupon paketleri üzerine kurulu. Şimdi izninizle 3 dakikalık canlı demoya geçelim."*

---

## 2. 3 Dakikalık Canlı Demo Koreografisi (`portal/index.html`)

Sunumda iki tarayıcı sekmesini yan yana açarsanız (Sol sekme: **Kullanıcı**, Sağ sekme: **İşletme Sahibi — Kültür Study Lab**) **etki iki katına çıkar!**

1. **Giriş & Tema (20 sn):** Ortalanmış tema seçiciden `Antalya (Cozy)` ↔ `Antalya (Dark)` geçişini gösterin, `cozydesk` logosunu vurgulayın ve **Kullanıcı Girişi (Demo)** yapın.
2. **Keşfet & Sıralama (25 sn):** Sıralama menüsünden **`⚡ Priz sayısı (En çok → En az)`** ve **`📶 İnternet hızı (En iyi → En düşük)`** seçin; ardından ilk hazır örneğe tıklayıp **Krokide Göster** deyin.
3. **30 Dk / 1 Saat Randevu & Giriş QR (30 sn):** Mavi masada `30 dk sonra` / `1 saat sonra` seçeneğini gösterip masayı ayırın (masa **Sarı** olur ve geri sayım yazar). Ardından **Giriş QR Okut** deyin (masa **Kırmızı**, `+10 Çekirdek`, 4 saatlik uyarı).
4. **Odak Odası Şovu (45 sn):** **Odak Odası** sekmesine geçin:
   - **Ev Modu (Kafesiz)** ↔ **Kafe Modu** geçişini gösterin.
   - **Gün Modu → Akşam** seçin (parlayan laptop & gece atmosferi).
   - **Odak Sesleri** bölümünde **Yağmur** + **Lo-fi** kartlarını aynı anda açıp ayrı ses sürgülerini oynatın!
   - **⚡ Demo: Odak (25 dk) tamamla** butonuna basın → üstteki saat `14:00 → 14:25`, aktif oturumdaki Odak süresi `25 dk` ve Çekirdek bakiyesi anında artar!
   - **Köşem** sekmesinden `Sıcak Filtre Kahve`'yi açıp yerleştirin → Odak Odası'nda kahve fincanına tıklayın (koyu kontrastlı konuşma balonu açılır, `×` ile veya tekrar tıklayınca kapanır).
5. **İşletme Paneli & Eş Zamanlı Senkron (40 sn):** **İşletme Sahibi Girişi** (`Kültür Study Lab`) açın:
   - Üstten iki kez **`+2 sa`** tıklayın (`14:00 → 18:00`) → Anlık Doluluk, Kontenjan, Canlı Olay Kaydı ve `18:00` saatlik grafiği birlikte güncellenir!
   - Sağ grafikte **Aylık → Ekim** seçip haftaları, ardından **Gün Gün İncele** ile günlük kırılımı gösterin.
   - **Yorumlar → İşletme Güncellemeleri** altından bir duyuru yayınlayıp **`🗑️ Sil`** ile geri çekin.

---

## 3. Jüri, Yatırımcı ve İşletmeci İçin Soru-Cevap Kılavuzu

| Olası Soru | Kısa, Net ve İkna Edici Cevap |
|---|---|
| **"Otomatik kapatmayı neden ML (P95) yerine sabit 4 saate bağladınız?"** | *"Çünkü tahmine dayalı kapatma aktif ders çalışan bir öğrencinin oturumunu beklenmedik anda kapatabilir. Biz yetkiyi ayırdık: ML (`Random Forest`) dolu masanın tahmini kalan süresini öngörür, kapatma yetkisi ise şeffaf 4 saat kuralında ve kullanıcının `Süreyi Uzat (QR)` kontrolündedir."* |
| **"Kafe işletmecisi neden bu uygulamaya para ödesin?"** | *"Üç somut getirisi var: (1) %60 walk-in koruması ve 4 saat otomatik temizleme ile masa devir hızı artar, (2) 18 haftalık/5 aylık saatlik verimlilik grafiğiyle personel ve priz yatırımı veriye dayanır, (3) Fiyatlı kupon kartlarıyla QR check-in yapan öğrencilere doğrudan ürün satar."* |
| **"Öğrenciler kafeye gitmediği gün uygulamayı silmez mi?"** | *"Bunu özellikle **Ev Modu (Kafesiz)**, 8 gerçek ortam sesi ve 16 eşyalı **Köşem** koleksiyonuyla çözdük. Öğrenci evde çalışırken de cozydesk'i Pomodoro ve ses mikseri olarak kullanmaya devam ediyor; kafeye gideceği gün zaten elinin altında hazır."* |
| **"Sahte veya rakip kafe yorumlarını nasıl önlüyorsunuz?"** | *"Yeni bir kafe Vibe notu bırakmak için kullanıcının o kafede aktif oturumu veya geçmiş QR check-in kaydı zorunludur. Mevcut notlara tepki ve alt yorum ise topluluk canlılığı için herkese açıktır."* |
| **"Gerçek veriye geçildiğinde mimari değişecek mi?"** | *"Hayır. `data_gen.py` yalnızca pilot öncesi sentetik veri katmanıdır. Gerçek QR logları aynı CSV/veritabanı şemasına aktığında `model/train.py` yeniden eğitilir; `mcp_server/engine.py`, `portal/engine.js` ve arayüz hiçbir yapısal değişiklik olmadan gerçek veriyi çalıştırır."* |
| **"Neden tek dosya `portal/index.html`?"** | *"Sunumda, sahada veya internetin zayıf olduğu kafelerde sıfır kurulum ve sıfır sunucu gecikmesiyle anında çalışabilmesi için. Üretim aşamasında aynı ön yüz doğrudan bir REST/WebSocket API'ye bağlanabilir."* |
