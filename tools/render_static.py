"""Regenerate the static #app copy of an interactive page from its <template> (runtime render)."""
import asyncio, sys, re
from playwright.async_api import async_playwright
path, url = sys.argv[1], sys.argv[2]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = await b.new_page()
        async def block(route): await route.fulfill(status=200, content_type='application/javascript', body='')
        await pg.route('**/motion.js', block); await pg.route('**/home.js', block)
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(url); await pg.wait_for_timeout(500)
        inner = await pg.evaluate("document.getElementById('app').innerHTML")
        await b.close()
    if errs: print('PAGE ERRORS', errs); sys.exit(1)
    s = open(path, encoding='utf-8').read()
    a = s.index('<div id="app">') + len('<div id="app">')
    t = s.index('<template id="page-template">')
    close = s.rindex('</div>', a, t)
    s = s[:a] + inner + s[close:]
    open(path, 'w', encoding='utf-8').write(s)
    print('static copy regenerated', len(inner))
asyncio.run(main())
