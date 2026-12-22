#!/usr/bin/env python3
"""Test des compos dans un vrai navigateur (GitHub : vérification « verify »).

Le dépôt est servi en local sous son vrai nom (atelier.madness-art.com), avec le service worker et le stockage
du site. Le test importe deux images et une vidéo de _dev/fixtures/, tient une composition, ferme complètement
le navigateur puis le rouvre avec le même profil, et vérifie :
- la compo s'enregistre seule et revient telle quelle (calques, lumière, moment tenu, vidéo rechargée) ;
- « tenir » garde la composition tenue, rangée sous la compo d'où elle vient ;
- ouvrir, commencer une nouvelle composition, revenir, supprimer (les fichiers encore utilisés restent) ;
- un partage venu d'une autre app attend « Ajouter » ; l'envoi d'un autre site s'arrête à la question
  et un fichier qui n'est ni image, ni vidéo, ni son est écarté ;
- les raccourcis de l'icône, le manifeste, l'installation, et aucune erreur.
Captures dans _dev/captures/compos-*.png (non versionnées). Prérequis : pip install playwright==1.63.0 et Google Chrome.
"""
import asyncio, functools, http.server, json, os, shutil, socket, sys, tempfile, threading
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
FIX = ROOT / '_dev' / 'fixtures'
OUT = ROOT / '_dev' / 'captures'
CHROME = os.environ.get('CHROME') or shutil.which('google-chrome') or '/usr/bin/google-chrome'
BASE = 'http://atelier.madness-art.com/'
IMGS, VID = [FIX / 'beton.jpg', FIX / 'crepuscule.jpg'], FIX / 'brume.mp4'
PAGES = {  # pages de test servies en plus du dépôt : un formulaire de partage, et le même depuis un autre site
    '/__partage.html': b'<!doctype html><meta charset=utf-8><link rel=icon href="data:,"><form id=f method=post action="./partage" enctype="multipart/form-data"><input type=file id=i name=media multiple></form>',
    '/__attaque.html': b'<!doctype html><meta charset=utf-8><link rel=icon href="data:,"><form id=f method=post action="http://atelier.madness-art.com/partage" enctype="multipart/form-data"><input type=file id=i name=media multiple></form>',
}
SIG = "__a.S.layers.map(l => (__a.media.get(l.mid) || {}).kind + ':' + l.mode + ':' + l.mask)"
COUNT = """() => new Promise(res => { const r = indexedDB.open('atelier-ando'); r.onsuccess = () => { const d = r.result, t = d.transaction(['compos', 'fichiers']);
  const a = t.objectStore('compos').count(), b = t.objectStore('fichiers').count(); t.oncomplete = () => { res([a.result, b.result]); d.close(); }; }; r.onerror = () => res([-1, -1]); })"""
fails = []


def check(name, cond, info=''):
    print(('OK    ' if cond else 'ÉCHEC ') + name + (f'  ({info})' if info and not cond else ''))
    if not cond:
        fails.append(name)


class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, '.webmanifest': 'application/manifest+json', '.js': 'text/javascript'}

    def end_headers(self):
        self.send_header('Cache-Control', 'no-store'); super().end_headers()

    def log_message(self, *a):
        pass

    def do_GET(self):
        page = PAGES.get(self.path.split('?')[0])
        if page:
            self.send_response(200); self.send_header('Content-Type', 'text/html; charset=utf-8'); self.end_headers(); self.wfile.write(page); return
        return super().do_GET()

    def do_POST(self):  # le partage doit être reçu par le service worker, jamais par le serveur
        self.send_response(405); self.end_headers()


def serve():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); port = s.getsockname()[1]; s.close()
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', port), functools.partial(Handler, directory=str(ROOT)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return port


async def session(p, prof, port):
    ctx = await p.chromium.launch_persistent_context(prof, executable_path=CHROME, viewport={'width': 412, 'height': 915}, device_scale_factor=2, is_mobile=True,
        args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required', '--no-proxy-server',
              f'--host-resolver-rules=MAP atelier.madness-art.com 127.0.0.1:{port}, MAP autre-site.test 127.0.0.1:{port}',
              '--unsafely-treat-insecure-origin-as-secure=http://atelier.madness-art.com'])
    await ctx.route('https://gateway.umami.is/**', lambda r: r.fulfill(status=200, body='{}'))
    pg = ctx.pages[0] if ctx.pages else await ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    return ctx, pg, errs


async def shot(pg, name):
    await pg.screenshot(path=str(OUT / f'compos-{name}.png'))


async def close_news(pg):
    if await pg.locator('#sheet.on #eNo').count():
        await pg.click('#eNo'); await pg.wait_for_timeout(300)


async def settle(pg, sel, ms=20000):
    try:
        await pg.wait_for_selector(sel, timeout=ms)
    except Exception:
        pass


async def submit(pg, page, files):
    await pg.goto(BASE.replace('atelier.madness-art.com', 'autre-site.test') + page[1:] if page == '/__attaque.html' else BASE + page[1:])
    await pg.wait_for_timeout(400)
    await pg.set_input_files('#i', [str(f) for f in files])
    async with pg.expect_navigation(url='**partage=1**', timeout=30000):
        await pg.evaluate("document.getElementById('f').submit()")
    await pg.wait_for_timeout(5000)


async def main():
    OUT.mkdir(exist_ok=True); port = serve(); prof = tempfile.mkdtemp(prefix='atelier-compos-')
    try:
        async with async_playwright() as p:
            # 1re ouverture : import, enregistrement seul, tenir
            ctx, pg, errs = await session(p, prof, port)
            await pg.goto(BASE + '?utm_source=app&utm_medium=installee'); await pg.wait_for_timeout(4500); await close_news(pg)
            check('stockage disponible', await pg.evaluate('__a.dbOk'))
            await pg.set_input_files('#file', [str(f) for f in IMGS + [VID]]); await pg.wait_for_timeout(5000)
            check('trois calques importés', await pg.evaluate('__a.S.layers.length') == 3)
            await pg.wait_for_timeout(2500)
            cid, n = await pg.evaluate('__a.CUR.id'), await pg.evaluate(COUNT)
            check('la compo se crée seule', bool(cid) and n == [1, 3], f'compos, fichiers = {n}')
            await pg.click('#rnd'); await pg.wait_for_timeout(1200); await pg.click('#rnd'); await pg.wait_for_timeout(1500)
            b = await pg.locator('#tenir').bounding_box()
            await pg.mouse.move(b['x'] + b['width'] / 2, b['y'] + b['height'] / 2); await pg.mouse.down(); await pg.wait_for_timeout(500); await pg.mouse.up()
            await pg.wait_for_timeout(250); await shot(pg, '1-tenir'); await pg.wait_for_timeout(2300)
            held = await pg.evaluate("__a.COMPOS.find(c => c.name.startsWith('Tenue')) || null")
            check('« tenir » garde la compo tenue', bool(held) and await pg.evaluate(COUNT) == [2, 3])
            check('la tenue est rangée sous sa compo', bool(held) and held.get('parent') == cid)
            hsig = await pg.evaluate("(r => JSON.parse(r.js).layers.map(l => r.media[l.mid].kind + ':' + l.mode + ':' + l.mask))(__a.COMPOS.find(c => c.name.startsWith('Tenue')))")
            base_sig, shape = await pg.evaluate(SIG), await pg.evaluate('__a.S.light.shape')
            await pg.wait_for_timeout(1500)
            check('aucune erreur (1re ouverture)', not errs, '; '.join(errs[:3]))
            await ctx.close()  # l'app est quittée

            # 2e ouverture : tout revient
            ctx, pg, errs = await session(p, prof, port)
            await pg.goto(BASE + '?utm_source=app&utm_medium=installee'); await pg.wait_for_timeout(3000); await close_news(pg)
            await shot(pg, '2-retour'); await pg.wait_for_timeout(3000)
            check('la même compo revient', await pg.evaluate('__a.CUR.id') == cid)
            check('mêmes calques, même lumière, moment tenu', await pg.evaluate(SIG) == base_sig and await pg.evaluate('__a.S.light.shape') == shape and await pg.evaluate('__a.S.moments.length') == 1, str(base_sig))
            vid = await pg.evaluate("[...__a.media.values()].filter(m => m.kind === 'vid').map(m => [m.el.readyState, m.el.duration])")
            check('la vidéo revient depuis le stockage', bool(vid) and vid[0][0] >= 2 and abs(vid[0][1] - 3) < .2, str(vid))
            await pg.locator('.tool', has_text='Compos').click(); await pg.wait_for_timeout(600)
            check('le panneau range la tenue sous sa compo', await pg.locator('.cps .fv:not(.kid) small', has_text='1 tenue').count() == 1 and await pg.locator('.cps .fv.kid').count() == 1)
            await shot(pg, '3-panneau')
            await pg.evaluate("() => { __a.TL.playing = false; __a.TL.T = 1.7; __a.syncMedia(true); window.__el = [...__a.media.values()].find(m => m.kind === 'vid').el; }")
            await pg.locator('.cps .ap[aria-label^="Ouvrir Tenue"]').first.click(); await pg.wait_for_timeout(4000)
            suite = await pg.evaluate("[__a.TL.T, [...__a.media.values()].find(m => m.kind === 'vid').el === window.__el, window.__el.currentTime]")
            check('d\'une compo à l\'autre, le son et la vidéo restent où ils en sont', abs(suite[0] - 1.7) < .01 and suite[1] and abs(suite[2] - 1.7) < .1, str(suite))
            got = [await pg.evaluate(SIG), await pg.evaluate('__a.CUR.id'), await pg.evaluate('__a.CUR.parent')]
            check('la tenue se rouvre telle quelle', got == [hsig, held['id'], cid], f'{got} attendu {[hsig, held["id"], cid]}')
            await pg.locator('.chip', has_text='Nouvelle composition').click(); await pg.wait_for_timeout(1500)
            check('nouvelle composition vide', await pg.evaluate('__a.S.layers.length') == 0 and await pg.evaluate('__a.CUR.id') is None)
            await pg.locator('.tool', has_text='Compos').click(); await pg.wait_for_timeout(500)
            name = await pg.evaluate(f"__a.COMPOS.find(c => c.id === {json.dumps(cid)}).name")
            await pg.locator(f'.cps .ap[aria-label="Ouvrir {name}"]').click(); await pg.wait_for_timeout(4000)
            check('retour à la première compo', await pg.evaluate(SIG) == base_sig)
            moved = await pg.evaluate('''async () => {
                const el = [...__a.media.values()].find(m => m.kind === 'vid').el, D = Object.getOwnPropertyDescriptor(HTMLMediaElement.prototype, 'currentTime'); let n = 0;
                __a.TL.playing = true; __a.syncMedia(true); for (let i = 0; i < 100 && (el.paused || el.seeking); i++) await new Promise(r => setTimeout(r, 50));
                Object.defineProperty(el, 'currentTime', { configurable: true, get() { return D.get.call(this); }, set(v) { n++; D.set.call(this, v); } });
                window.__n = 0; for (let i = 0; i < 10; i++) { __a.abstractComp(); window.__n++; await new Promise(r => setTimeout(r, 120)); if (el.currentTime > 2.4) break; }
                delete el.currentTime; return n; }''')
            check('dix compositions abstraites ne déplacent pas le son', moved == 0, str(moved))
            await pg.evaluate("while (window.__n-- > 0) __a.undo(); __a.select(null); __a.openPanel('compos')"); await pg.wait_for_timeout(400)
            got = []; pg.on('download', lambda d: got.append(d)); was = [await pg.evaluate('__a.CUR.id'), await pg.evaluate(SIG)]
            await pg.locator('.fav button').click(); await pg.locator('#bAll .chip', has_text='Toutes').click(); await shot(pg, '4-enregistrer'); await pg.click('#bGo')
            await pg.wait_for_selector('#bEnd', timeout=180000); names = [d.suggested_filename for d in got]
            sizes = [os.path.getsize(await d.path()) for d in got]
            check('toutes les compos enregistrées en images', len(set(names)) == 2 and all(n.endswith('.png') for n in names) and min(sizes) > 100_000, f'{names} {sizes}')
            check('la compo de départ revient, rien n\'est réécrit', [await pg.evaluate('__a.CUR.id'), await pg.evaluate(SIG)] == was and await pg.evaluate(COUNT) == [2, 3])
            await pg.click('#eNo'); await pg.wait_for_timeout(400)
            await pg.locator('.fav button').click(); await pg.locator('#bKind .chip', has_text='Un seul film').click(); await pg.locator('#bAll .chip', has_text='Toutes').click()
            await pg.locator('#bPer .chip', has_text='8 s').click(); await pg.click('#bGo'); await pg.wait_for_selector('#eSave, #bEnd', timeout=240000); await shot(pg, '5-film')
            film = await pg.evaluate("(async () => { const b = new Uint8Array(await (__a.blob || new Blob()).slice(0, 8).arrayBuffer()); return [String.fromCharCode(...b.slice(4, 8)), __a.blob?.size || 0, __a.FILM, __a.BATCH]; })()")
            check('un film des deux compos', film[1] > 20_000 and film[2:] == [None, None], str(film))
            check('après le film, la compo de départ revient', [await pg.evaluate('__a.CUR.id'), await pg.evaluate(SIG)] == was and await pg.evaluate(COUNT) == [2, 3])
            await pg.click('#eNo'); await pg.wait_for_timeout(400)
            await pg.locator('.cps .x[aria-label^="Supprimer Tenue"]').first.click(); await pg.wait_for_timeout(300); await pg.click('#eDel'); await pg.wait_for_timeout(1500)
            check('suppression : les fichiers encore utilisés restent', await pg.evaluate(COUNT) == [1, 3])

            # partage depuis une autre app, puis tentative depuis un autre site
            check('service worker actif', await pg.evaluate('navigator.serviceWorker.ready.then(r => !!r.active)'))
            await submit(pg, '/__partage.html', [IMGS[0]])
            await settle(pg, '#sheet.on #eAdd')  # sur une machine lente, la compo et la question arrivent plus tard
            check('un partage attend « Ajouter »', await pg.locator('#sheet.on #eAdd').count() == 1 and await pg.evaluate('__a.S.layers.length') == 3)
            await shot(pg, '4-partage')
            await pg.click('#eAdd'); await pg.wait_for_timeout(3000)
            names = await pg.evaluate('__a.S.layers.map(l => __a.media.get(l.mid).name)')
            check('la photo partagée entre dans le montage', len(names) == 4 and names[-1] == IMGS[0].name and not await pg.evaluate("new URLSearchParams(location.search).has('partage')"), str(names))
            trap = Path(tempfile.mkdtemp()) / 'piege.html'; trap.write_text('<script>alert(1)</script>')
            await submit(pg, '/__attaque.html', [IMGS[1], trap])
            await settle(pg, '#sheet.on #eNo')
            note = await pg.text_content('#sheetIn .note') or ''
            check('envoi d\'un autre site : arrêté à la question, fichier non média écarté', await pg.locator('#sheet.on #eNo').count() == 1 and '1 image' in note and 'son' not in note, note)
            await pg.click('#eNo'); await pg.wait_for_timeout(1500)
            check('« Ignorer » ne change rien', await pg.evaluate('__a.S.layers.map(l => __a.media.get(l.mid).name)') == names)

            # raccourcis, manifeste, installation
            await pg.goto(BASE + '?utm_source=app&utm_medium=raccourci&ouvrir=abstraite'); await pg.wait_for_timeout(4000)
            check('raccourci « Composition abstraite »', await pg.evaluate('__a.absBase') is not None)
            await pg.goto(BASE + '?utm_source=app&utm_medium=raccourci&ouvrir=compos'); await pg.wait_for_timeout(3500)
            check('raccourci « Mes compos »', await pg.locator('.ph h3', has_text='Compos').count() == 1)
            cdp = await ctx.new_cdp_session(pg); man = await cdp.send('Page.getAppManifest'); inst = await cdp.send('Page.getInstallabilityErrors')
            mj = json.loads(man['data'])
            check('manifeste : partage et trois raccourcis', 'share_target' in mj and len(mj.get('shortcuts', [])) == 3 and not man.get('errors'))
            check('installable', not inst.get('installabilityErrors'), str(inst.get('installabilityErrors')))
            check('aucune erreur (2e ouverture)', not errs, '; '.join(errs[:3]))
            await ctx.close()
    finally:
        shutil.rmtree(prof, ignore_errors=True)
    if fails:
        print(f'Test des compos : ÉCHEC ({len(fails)})'); sys.exit(1)
    print('Test des compos : OK')


if __name__ == '__main__':
    asyncio.run(main())
