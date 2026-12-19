"""Antalya Kafe MCP sunucusu (stdio). Çalıştır: python mcp_server/server.py"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mcp.server.fastmcp import FastMCP
from mcp_server import engine as E
from rag.search import search

mcp = FastMCP("antalya-kafe", instructions=(Path(__file__).resolve().parents[1]/"docs/sistem_istemi.md").read_text(encoding="utf-8"))

def run(fn, write=False):
    s = E.load(); closed = E.sweep(s)
    try: result = fn(s)
    except E.RuleError as e: result = dict(error=str(e))
    if write or closed: E.save(s)
    return result

@mcp.tool()
def kafeleri_listele(ilce: str | None = None) -> list[dict]:
    """Kafeleri canlı doluluk ve kalan randevu kontenjanıyla listeler."""
    return run(lambda s: [dict(c, **E.stats(s, c["cafe_id"])) for c in s["cafes"] if not ilce or c["district"] == ilce])

@mcp.tool()
def masa_krokisi(kafe_id: str) -> dict:
    """Bir kafenin masa bazlı durumunu (renk, priz, alan, tahmini kalan süre) verir."""
    def f(s):
        E.cafe(s, kafe_id)
        return dict(now=s["demo_now"], stats=E.stats(s, kafe_id), tables=[dict(
            table_id=t["table_id"], color=E.color(t), socket=t["has_socket"], area=t["area"], seats=t["seats"],
            remaining_min=E.remaining_min(s, t) if t["status"] == "occupied" else None,
            reservation_time=t["reservation"]["time"] if t["reservation"] else None) for t in E.tables_of(s, kafe_id)])
    return run(f)

@mcp.tool()
def masa_oner(ilce: str | None = None, semt: str | None = None, gurultu: str | None = None, priz: bool = False,
              alan: str | None = None, fiber: bool = False, mod: str = "randevu", kisi: int = 1) -> dict:
    """Kriterlere uyan en iyi masaları önerir. gurultu: Sessiz|Orta|Sosyal; alan: kapali|acik; mod: randevu|simdi."""
    def f(s):
        res = E.match(s, ilce, semt, gurultu, priz, alan, fiber, mod, kisi)
        cites = [c for r in res for c in search(r["cafe"] + " kampanya priz internet gürültü", 8) if c["title"] == r["cafe"]]
        return dict(oneriler=res, kaynaklar=[dict(id=c["id"], metin=c["text"]) for c in cites],
                    not_=None if res else "Bu kriterlerin tamamını karşılayan boş masa yok")
    return run(f)

@mcp.tool()
def randevu_olustur(kafe_id: str, masa_id: str, saat: str, ad: str) -> dict:
    """%40 kontenjan ve %85 doluluk kuralına uyarak randevu oluşturur (saat: HH:MM)."""
    return run(lambda s: E.reserve(s, kafe_id, masa_id, saat, ad), write=True)

@mcp.tool()
def qr_giris(kafe_id: str, masa_id: str, kisi: int = 1, randevu_id: str | None = None) -> dict:
    """Giriş QR: masayı Dolu yapar ve ödülü tanımlar."""
    return run(lambda s: E.check_in(s, kafe_id, masa_id, kisi, randevu_id), write=True)

@mcp.tool()
def qr_cikis(kafe_id: str, masa_id: str) -> dict:
    """Çıkış QR: masayı Boş yapar ve kampanya ödülünü tanımlar."""
    return run(lambda s: E.check_out(s, kafe_id, masa_id), write=True)

@mcp.tool()
def sure_uzat(kafe_id: str, masa_id: str) -> dict:
    """Süreyi Uzat (QR): aktif oturumun 4 saatlik otomatik kapanma süresini yeniler."""
    return run(lambda s: E.extend_session(s, kafe_id, masa_id), write=True)

@mcp.tool()
def zamani_ilerlet(dakika: int) -> dict:
    """Demo saati: zamanı ilerletir ve otomatik kapatmaları uygular."""
    return run(lambda s: dict(closed=E.advance(s, dakika), now=s["demo_now"]), write=True)

@mcp.tool()
def bilgi_ara(sorgu: str) -> list[dict]:
    """RAG: kafe bilgi kartları ve kurallarda arama yapar, kaynak kimliğiyle döner."""
    return search(sorgu, 4)

@mcp.tool()
def demoyu_sifirla() -> dict:
    """Canlı durumu başlangıç verisine döndürür."""
    return dict(now=E.reset()["demo_now"])

if __name__ == "__main__": mcp.run()
