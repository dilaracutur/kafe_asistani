"""Uçtan uca demo senaryosu (Playwright)."""
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width":1200,"height":900}); errs=[]
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.route("**/*", lambda r: r.continue_() if r.request.url.startswith("file:") else r.abort())
    pg.goto((ROOT/"portal/index.html").as_uri())
    pg.click('[data-act=quick-login]')
    assert pg.locator("[data-act=view][data-v=biz]").count() == 0
    pg.click('[data-act=ex] >> nth=0'); pg.wait_for_selector("text=Öneri:")
    pg.click('[data-act=goto] >> nth=0'); pg.wait_for_selector("#resForm")
    pg.fill("#resName","Ayşe"); pg.click("#resForm button"); pg.wait_for_selector("text=Yaklaşan randevu")
    pg.click("[data-act=qrin]"); pg.wait_for_selector("#qr svg"); pg.click("[data-ok]"); pg.wait_for_selector("text=Dolu")
    pg.click("#nav [data-act=view][data-v=focus]"); pg.click("[data-act=timer-demo]")
    pg.click("#nav [data-act=view][data-v=corner]"); pg.wait_for_selector("text=Sanal Çalışma Köşem")
    pg.click('[data-act=adv][data-v="15"]')
    pg.click("[data-act=logout]"); pg.click('[data-act=login-tab][data-v=owner]'); pg.click('[data-act=quick-login]')
    assert pg.locator("[data-act=view][data-v=find]").count() == 0
    pg.wait_for_selector("text=AI otomatik kapatma")
    pg.click('[data-act=biztab][data-v=system]'); pg.wait_for_selector("text=ML Süre Tahmini")
    pg.click("[data-act=logout]"); pg.click('[data-act=login-tab][data-v=customer]'); pg.click('[data-act=quick-login]')
    pg.click("[data-act=reset]")
    pg.click('[data-act=ex] >> nth=2'); pg.wait_for_selector("text=tamamına uyan boş masa yok")
    pg.set_viewport_size({"width":390,"height":844}); pg.click("[data-act=reset]")
    assert pg.evaluate("document.documentElement.scrollWidth") <= 390, "yatay taşma"
    print("hatalar:", errs or "yok"); assert not errs
    b.close()
print("uçtan uca senaryo geçti")
