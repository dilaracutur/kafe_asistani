# MasaBul Antalya: Akıllı Kafe Doluluk ve Kontenjanlı Rezervasyon Asistanı

DİGEM Yapay Zeka Seviye 2 bitirme projesi prototipi. Tüm veri sentetiktir.

## Hızlı başlangıç
Portalı görmek için `portal/index.html` dosyasını tarayıcıda açın. Kurulum gerekmez.

## Yeniden üretme (Python 3.10+)
    pip install -r requirements.txt
    python data_gen.py          # 1. sentetik veri
    python model/train.py       # 2. süre modeli + demo durumunu kalibre eder
    python rag/build_cards.py   # 3. bilgi kartları
    python portal/build.py      # 4. portal
Sıra önemlidir.

## Testler
    python -m pytest -q tests/test_rules.py
    python tests/test_mcp_client.py
    node tests/test_portal_engine.js
    python tests/test_portal_ui.py     # ayrıca: pip install playwright && playwright install chromium

## MCP sunucusunu Claude Desktop'a bağlama
`claude_desktop_config.json` dosyasına ekleyin (yolu kendi klasörünüzle değiştirin):

    {"mcpServers": {"antalya-kafe": {"command": "python", "args": ["C:/yol/kafe-asistani/mcp_server/server.py"]}}}

Sonra sorun: "Konyaaltı'nda sessiz, prizli, kapalı bir masa bul ve 14:30'a ayır."

## Klasörler
- `data/` veri setleri · `model/` tahmin modeli ve metrikler · `rag/` bilgi kartları ve arama
- `mcp_server/` kural motoru ve MCP sunucusu · `portal/` web portalı · `docs/` sistem istemi, demo, atıf kontrolü
- `portal/vendor/qrcode.js`: qrcode-generator 1.4.4 (MIT, Kazuhiko Arase)
