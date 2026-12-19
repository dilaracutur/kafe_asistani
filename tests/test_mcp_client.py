"""Sunucuyu gerçek bir MCP istemcisiyle stdio üzerinden dener."""
import asyncio, json, sys
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
ROOT = Path(__file__).resolve().parents[1]

async def main():
    p = StdioServerParameters(command=sys.executable, args=[str(ROOT/"mcp_server/server.py")])
    async with stdio_client(p) as (r, w), ClientSession(r, w) as c:
        await c.initialize()
        print("Araçlar:", [t.name for t in (await c.list_tools()).tools])
        async def call(name, **a):
            res = await c.call_tool(name, a)
            out = res.structuredContent or json.loads(res.content[0].text)
            print(f"\n> {name} {a}\n", json.dumps(out, ensure_ascii=False)[:420])
            return out
        await call("demoyu_sifirla")
        o = await call("masa_oner", ilce="Konyaaltı", gurultu="Sessiz", priz=True, alan="kapali")
        top = o["oneriler"][0]
        rv = await call("randevu_olustur", kafe_id=top["cafe_id"], masa_id=top["table_id"], saat="14:30", ad="Demo")
        await call("qr_giris", kafe_id=top["cafe_id"], masa_id=top["table_id"], randevu_id=rv["reservation_id"])
        await call("qr_cikis", kafe_id=top["cafe_id"], masa_id=top["table_id"])
        await call("zamani_ilerlet", dakika=60)
        await call("demoyu_sifirla")
asyncio.run(main())
