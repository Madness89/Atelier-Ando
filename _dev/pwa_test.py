#!/usr/bin/env python3
"""Test de la version installable : sert le dépôt comme s'il était sur GitHub Pages, puis vérifie
le manifeste, l'absence d'erreur d'installabilité, le service worker et l'ouverture hors connexion."""
import asyncio, mimetypes, os, shutil, sys
from pathlib import Path
from playwright.async_api import async_playwright
ROOT = Path(__file__).resolve().parent.parent
BASE = 'https://madness89.github.io/Atelier-Ando/'
CHROME = os.environ.get('CHROME') or shutil.which('google-chrome') or '/usr/bin/google-chrome'
mimetypes.add_type('application/manifest+json', '.webmanifest')

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME, args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        ctx = await b.new_context(viewport={'width': 390, 'height': 820})
        async def serve(route):
            rel = route.request.url.split(BASE, 1)[-1].split('?')[0] or 'index.html'
            f = ROOT / rel
            if not f.is_file(): return await route.fulfill(status=404, body='')
            await route.fulfill(status=200, body=f.read_bytes(), content_type=mimetypes.guess_type(str(f))[0] or 'application/octet-stream')
        await ctx.route(BASE + '**', serve)
        await ctx.route('https://gateway.umami.is/**', lambda r: r.fulfill(status=200, body='{}'))
        pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        await pg.goto(BASE); await pg.wait_for_timeout(4000)
        ready = await pg.evaluate("navigator.serviceWorker.ready.then(r => !!r.active).catch(() => false)")
        cdp = await ctx.new_cdp_session(pg)
        man = await cdp.send('Page.getAppManifest')
        inst = await cdp.send('Page.getInstallabilityErrors')
        print('manifeste :', 'OK' if man.get('data') and not man.get('errors') else man.get('errors'))
        print('erreurs d\'installabilité :', [e['errorId'] for e in inst.get('installabilityErrors', [])] or 'aucune')
        print('service worker actif :', ready)
        await pg.click('#eNo'); await pg.click('#brand'); await pg.wait_for_timeout(400)
        await pg.screenshot(path=str(ROOT / '_dev' / 'captures' / 'pwa-guide.png'))

        await ctx.unroute_all(); await ctx.set_offline(True)
        await pg.reload(); await pg.wait_for_timeout(3500)
        title = await pg.title(); canvas = await pg.locator('#cv').count()
        print('hors connexion :', 'OK' if canvas and 'Atelier' in title else 'ÉCHEC', '|', title)
        await pg.screenshot(path=str(ROOT / '_dev' / 'captures' / 'pwa-horsligne.png'))
        print('erreurs :', [e for e in errs if 'ERR_INTERNET_DISCONNECTED' not in e][:4] or 'aucune')
        await b.close()
asyncio.run(main())
