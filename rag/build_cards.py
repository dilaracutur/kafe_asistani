"""Antalya Study Kafe bilgi kartlarını (RAG kaynağı) veri setinden üretir. Her '##' başlığı bir chunk'tır."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
s = json.loads((ROOT / "data/antalya_kafeler_durum.json").read_text(encoding="utf-8"))
OUT = ROOT / "rag/cards"
OUT.mkdir(exist_ok=True)

# Eski kafe kartlarını temizle
for old in OUT.glob("*.md"):
    old.unlink()

NOISE = {"Sessiz": "Sessiz (kütüphane / derin odak modu)", "Orta": "Orta (hafif lo-fi arka plan müziği)"}
for c in s["cafes"]:
    alan = "Tamamı kapalı çalışma mekânı." if not c["outdoor_tables"] else f"{c['indoor_tables']} kapalı, {c['outdoor_tables']} {c['outdoor_label'].lower()} masası."
    vibes = ", ".join(c.get("vibe_tags", []))
    (OUT / f"{c['cafe_id']}.md").write_text(f"""# {c['name']}
## Konum ve kapasite
{c['name']}, {c['district']} ilçesi {c['neighborhood']} semtindedir. Toplam {c['total_tables']} çalışma masası vardır; en fazla {c['reservation_quota']} tanesi (%40) randevuya açıktır. Çalışma saatleri {c['open']}-{c['close']} (sentetik).
## İnternet ve priz
{c['name']} internet: {c['internet']} (yaklaşık {c['internet_mbps_synthetic']} Mbps, sentetik değer). Prizli masa sayısı: {c['socket_tables']} / {c['total_tables']}.
## Ortam, alan ve vibe
{c['name']} gürültü seviyesi: {NOISE.get(c['noise'], c['noise'])}. {alan} Öne çıkan etiketler: {vibes}.
## Haftanın menüsü ve QR odak programı
Haftanın study menüsü: {c.get('weekly_menu', '')}. QR programı: {c['qr_campaign']}.
""", encoding="utf-8")

(OUT / "KURALLAR.md").write_text("""# Sistem kuralları
## Kural 1: Tekil kullanım (1 kişi = 1 QR) ve Teşvikli QR akışı
Her kullanıcı yalnızca kendi adına tekil randevu veya giriş yapabilir. Müşteri oturunca Giriş QR okutur; masa Dolu olur, Wi-Fi erişimi ve Çekirdek puanı tanımlanır. Kalkarken Çıkış QR okutur; masa Boş olur ve Çekirdek koleksiyon ilerlemesi kazanılır.
## Kural 2: Sabit 4 saat (240 dk) otomatik oturum kapatma ve kalan süre tahmini
Çıkış QR okutulmazsa oturum tam 4 saat (240 dakika) sonunda otomatik kapatılır ve masa Boş olur; kullanıcı oturmaya devam etmek için süre dolmadan Süreyi Uzat (QR) butonunu kullanabilir. Dolu (kırmızı) masalardaki tahmini kalan süre (~XX dk) canlı olarak hesaplanır.
## Kural 3: %40 randevu kontenjanı ve %85 doluluk sınırı
Masaların en fazla %40'ı randevuyla ayrılabilir, %60'ı kapıdan gelen (walk-in) müşterilere kalır. Doluluk %85'i geçince yeni randevu alımı durur.
## Kural 4: Masa krokisi renkleri ve Sarı masa koruması
Yeşil: anlık boş, walk-in. Mavi: boş, randevuya açık. Kırmızı: dolu, tahmini kalan süre görünür. Sarı: 30 dk veya 1 saat sonrası için onaylanmış yaklaşan randevu (kalan dakika canlı gösterilir; başka kullanıcıların oturumuyla çakışmayı önlemek için ayrılır).
## Kural 5: Pilot çalışma ekosistemi (4 ilçe, 18 study kafe)
Pilot bölge Antalya'nın öğrenci ve uzaktan çalışan yoğunluklu 4 ilçesidir: Konyaaltı (Kültür, Pınarbaşı, Gürsu, Liman, Uncalı), Muratpaşa (Şirinyalı, Fener, Lara, Bahçelievler, Kaleiçi, Meltem), Kepez (Kültür-Dokuma, Dokuma, Varsak, Gülveren) ve Döşemealtı (Çıplaklı, Yeniköy, Altınkale).
## Kural 6: Standart study kafe kriterleri
Her study kafe şu kriterlerle tanımlanır: çalışma masası sayısı, internet durumu ve hızı, prizli masa oranı, gürültü seviyesi, kapalı/açık alan, indirimli haftanın study menüsü ve topluluk vibe etiketleri.
## Uygulama kararı: randevu penceresi (30 dk ve 1 saat)
Randevu yalnızca şimdiden 30 dakika veya 1 saat (60 dakika) sonrası için oluşturulabilir. Onaylandığı anda masa Sarı koruma durumuna geçer; randevu saatinden 15 dakika sonra Giriş QR okutulmazsa masa otomatik serbest kalır.
""", encoding="utf-8")

chunks = []
for p in sorted(OUT.glob("*.md")):
    title, *parts = p.read_text(encoding="utf-8").split("\n## ")
    for i, part in enumerate(parts, 1):
        head, body = part.split("\n", 1)
        chunks.append(dict(
            id=f"{p.stem}#{i}", source=f"rag/cards/{p.name}",
            title=title[2:].strip(), section=head, text=body.strip()
        ))

(ROOT / "rag/chunks.json").write_text(json.dumps(chunks, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(chunks), "chunk,", len(list(OUT.glob("*.md"))), "kart")
