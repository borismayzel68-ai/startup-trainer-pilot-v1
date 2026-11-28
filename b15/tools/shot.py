import asyncio,sys
from playwright.async_api import async_playwright
port=sys.argv[1]; items=sys.argv[2:]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
        for it in items:
            u,out=it.split("=")
            c=await b.new_context(locale="en-US" if u.startswith("/en") else "ru-RU",viewport={"width":390,"height":844},device_scale_factor=1); pg=await c.new_page()
            await pg.goto(f"http://localhost:{port}{u}"); await pg.wait_for_timeout(300)
            await pg.screenshot(path=out,full_page=True)
        await b.close()
asyncio.run(main())
