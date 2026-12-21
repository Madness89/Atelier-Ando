#!/usr/bin/env python3
"""Test de fumée : ouvre les deux versions dans Chrome et vérifie l'essentiel.

- aucune erreur de page ni de console (une violation de la CSP en serait une) ;
- aucune requête réseau sortante (hors GitHub Pages, l'app ne parle à personne) ;
- l'image se dessine, la composition abstraite, le pastel, les panneaux et l'export 4K marchent.
Captures dans _dev/captures/ (non versionnées). Prérequis : pip install playwright==1.63.0 et Google Chrome.
"""
import asyncio, os, shutil, sys
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / '_dev' / 'captures'
CHROME = os.environ.get('CHROME') or shutil.which('google-chrome') or '/usr/bin/google-chrome'
ARGS = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required']


async def run(page_file):
    errs, net = [], []
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME, args=ARGS)
        pg = await b.new_page(viewport={'width': 390, 'height': 820})
        pg.on('pageerror', lambda e: errs.append('erreur de page : ' + str(e)))
        pg.on('console', lambda m: errs.append('console : ' + m.text) if m.type == 'error' else None)
        pg.on('request', lambda r: net.append(r.url) if not r.url.startswith(('file:', 'data:', 'blob:')) else None)
        await pg.goto(page_file.as_uri())
        await pg.wait_for_timeout(4000)
        name = page_file.stem
        await pg.screenshot(path=str(OUT / f'{name}-1-guide.png'))
        await pg.click('#eNo')
        lum = await pg.evaluate('''() => { const c = document.querySelector('#cv'), g = c.getContext('webgl2'), b = new Uint8Array(4 * 64);
            g.readPixels(c.width / 2 - 32, c.height / 2, 64, 1, g.RGBA, g.UNSIGNED_BYTE, b); let s = 0; for (let i = 0; i < b.length; i += 4) s += b[i] + b[i + 1] + b[i + 2]; return s / 64 / 3; }''')
        assert lum > 5, f'image noire (luminance {lum:.1f})'
        for _ in range(3):
            await pg.click('#rnd'); await pg.wait_for_timeout(900)
        await pg.screenshot(path=str(OUT / f'{name}-2-composition.png'))
        for tool in ('Forme', 'Temps', 'Favoris'):
            await pg.locator('.tool', has_text=tool).click(); await pg.wait_for_timeout(300)
            await pg.locator('.ok').click(); await pg.wait_for_timeout(200)
        await pg.locator('#strip .tile', has_text='Pastel').click(); await pg.wait_for_timeout(300)
        fb = await pg.locator('#frame').bounding_box()
        await pg.mouse.move(fb['x'] + 60, fb['y'] + 120); await pg.mouse.down()
        await pg.mouse.move(fb['x'] + 260, fb['y'] + 200, steps=8); await pg.mouse.up(); await pg.wait_for_timeout(500)
        n = await pg.evaluate('__a.S.layers.at(-1).strokes.length')
        assert n == 1, f'le trait de pastel n\'a pas été enregistré ({n})'
        await pg.screenshot(path=str(OUT / f'{name}-3-pastel.png'))
        await pg.locator('.ok').click()
        await pg.evaluate('__a.exportImg()'); await pg.wait_for_timeout(9000)
        size = await pg.evaluate('__a.blob ? __a.blob.size : 0')
        assert size > 100_000, 'export 4K vide'
        # vidéo : le fichier livré doit avoir un index complet et sa vraie durée (Google Photos bloquait à 3 s)
        await pg.click('#eNo'); await pg.evaluate('__a.exportVid()'); await pg.wait_for_timeout(5000)
        real = await pg.evaluate('(async () => { const r = __a.rec; await __a.stopRec(); return r.el; })()')
        v = bytes(await pg.evaluate('(async () => [...new Uint8Array(await __a.blob.arrayBuffer())])()'))
        if v[4:8] == b'ftyp':
            boxes, o = {}, 0
            while o + 8 <= len(v):
                n = int.from_bytes(v[o:o + 4], 'big'); boxes.setdefault(v[o + 4:o + 8], o); o += n if n >= 8 else len(v)
            assert list(boxes) == [b'ftyp', b'moov', b'mdat'], f'vidéo sans index complet : {list(boxes)}'
            m = boxes[b'moov'] + 8; long = v[m + 8] == 1
            scale = int.from_bytes(v[m + (28 if long else 20):][:4], 'big'); dur = int.from_bytes(v[m + (32 if long else 24):][:8 if long else 4], 'big') / scale
            assert abs(dur - real) < 1.5, f'durée écrite {dur:.1f} s, durée réelle {real:.1f} s'
        await b.close()
    assert not errs, '\n'.join(errs)
    assert not net, 'requêtes réseau inattendues : ' + ', '.join(net)
    print(f'{page_file.relative_to(ROOT)} : OK (export {size // 1024} Ko, aucune requête réseau)')


async def main():
    OUT.mkdir(exist_ok=True)
    for f in (ROOT / 'index.html', ROOT / 'dist' / 'artefact.html'):
        await run(f)


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except AssertionError as e:
        print('Test de fumée : ÉCHEC\n' + str(e)); sys.exit(1)
