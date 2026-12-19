# Sistem kuralları
## Kural 1: Teşvikli QR giriş-çıkış ve Sanal Koleksiyon
Müşteri oturunca Giriş QR okutur; masa Dolu olur, Wi-Fi erişimi ve Odak Puanı tanımlanır. Kalkarken Çıkış QR okutur; masa Boş olur, Sanal Çalışma Köşesi koleksiyon ilerlemesi ve rozet kazanılır.
## Kural 2: Sabit 4 saat (240 dk) otomatik oturum kapatma ve ML kalan süre tahmini
Çıkış QR okutulmazsa oturum tam 4 saat (240 dakika) sonunda otomatik kapatılır ve masa Boş olur; kullanıcı oturmaya devam etmek için süre dolmadan Süreyi Uzat (QR) butonunu kullanabilir. Makine öğrenmesi (HistGradientBoosting) modeli ise dolu (kırmızı) masalardaki tahmini kalan süreyi (~XX dk kaldı) hesaplar.
## Kural 3: %40 randevu kontenjanı ve %85 doluluk sınırı
Masaların en fazla %40'ı randevuyla ayrılabilir, %60'ı kapıdan gelen (walk-in) müşterilere kalır. Doluluk %85'i geçince yeni randevu alımı durur.
## Kural 4: Masa krokisi renkleri
Yeşil: anlık boş, walk-in. Mavi: boş, randevuya açık. Kırmızı: dolu, ML tahmini kalan süre görünür. Sarı: yaklaşan randevu.
## Kural 5: Pilot çalışma ekosistemi (4 ilçe, 18 study kafe)
Pilot bölge Antalya'nın öğrenci ve uzaktan çalışan yoğunluklu 4 ilçesidir: Konyaaltı (Kültür, Pınarbaşı, Gürsu, Liman, Uncalı), Muratpaşa (Şirinyalı, Fener, Lara, Bahçelievler, Kaleiçi, Meltem), Kepez (Kültür-Dokuma, Dokuma, Varsak, Gülveren) ve Döşemealtı (Çıplaklı, Yeniköy, Altınkale).
## Kural 6: Standart study kafe kriterleri
Her study kafe şu kriterlerle tanımlanır: çalışma masası sayısı, internet durumu ve hızı, prizli masa oranı, gürültü seviyesi, kapalı/açık alan, haftanın study menüsü ve topluluk vibe etiketleri.
## Uygulama kararı: randevu penceresi
Randevu en fazla 2 saat sonrasına alınır. Randevu saatinden 15 dakika sonra Giriş QR okutulmazsa masa otomatik serbest kalır.
