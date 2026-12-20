#!/usr/bin/env python3
"""Construit les deux versions de l'app à partir de src/.

  index.html            version publique (GitHub Pages) : polices intégrées, politique de sécurité
                        stricte (CSP) avec l'empreinte exacte de chaque script.
  dist/artefact.html    version pour Claude : identique, sans balise CSP (l'artefact a déjà
                        celle de claude.ai, plus stricte encore pour le réseau).

Usage :  python3 _dev/build.py          écrit les deux fichiers
         python3 _dev/build.py --check  échoue si les fichiers ne correspondent pas aux sources
Aucune dépendance : bibliothèque standard de Python seulement.
"""
import base64, hashlib, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'src'
AUDIENCE_HOST = 'https://gateway.umami.is'

FONTS = [  # (famille, style, graisse, fichier)
    ('Cormorant Garamond', 'normal', 500, 'cormorant-garamond-latin-500-normal.woff2'),
    ('Cormorant Garamond', 'italic', 400, 'cormorant-garamond-latin-400-italic.woff2'),
    ('Inter', 'normal', 400, 'inter-latin-400-normal.woff2'),
    ('Inter', 'normal', 500, 'inter-latin-500-normal.woff2'),
]


def fonts_css():
    rules = []
    for fam, style, weight, f in FONTS:
        b64 = base64.b64encode((SRC / 'fonts' / f).read_bytes()).decode()
        rules.append(f"@font-face{{font-family:'{fam}';font-style:{style};font-weight:{weight};font-display:swap;"
                     f"src:url(data:font/woff2;base64,{b64}) format('woff2')}}")
    return '<style>' + ''.join(rules) + '</style>'


def inline_scripts(html):
    return re.findall(r'<script>(.*?)</script>', html, flags=re.S)


def csp_for(html):
    hashes = ' '.join("'sha256-%s'" % base64.b64encode(hashlib.sha256(s.encode()).digest()).decode()
                      for s in inline_scripts(html))
    return ("default-src 'none'; "
            f"script-src {hashes}; "
            "style-src 'unsafe-inline'; img-src 'self' blob: data:; media-src blob:; font-src data:; "
            f"connect-src {AUDIENCE_HOST}; "
            "base-uri 'none'; form-action 'none'; object-src 'none'; worker-src 'self'; manifest-src 'self'")


PWA = ('<link rel="manifest" href="manifest.webmanifest"><link rel="icon" type="image/png" href="icons/favicon-48.png">'
       '<link rel="apple-touch-icon" href="icons/apple-touch-icon.png"><meta name="mobile-web-app-capable" content="yes">'
       '<meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="Atelier Ando">'
       '<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">')
ICONS = ['icon-192.png', 'icon-512.png', 'icon-maskable-512.png', 'apple-touch-icon.png', 'favicon-48.png']


def build():
    tpl = (SRC / 'app.html').read_text(encoding='utf-8')
    demo = (SRC / 'demo.js').read_text(encoding='utf-8')
    body = tpl.replace('%%FONTS%%', fonts_css()).replace('%%DEMO%%', demo)
    artefact = body.replace('%%CSP%%\n', '').replace('%%PWA%%\n', '')
    pages = (body.replace('%%PWA%%', PWA)
             .replace('%%CSP%%', f'<meta http-equiv="Content-Security-Policy" content="{csp_for(artefact)}">'))
    return pages, artefact


def extras(pages):
    version = hashlib.sha256(pages.encode()).hexdigest()[:12]
    out = {ROOT / 'manifest.webmanifest': (SRC / 'manifest.webmanifest').read_text(encoding='utf-8'),
           ROOT / 'sw.js': (SRC / 'sw.js').read_text(encoding='utf-8').replace('%%VERSION%%', version)}
    for f in ICONS:
        out[ROOT / 'icons' / f] = (SRC / 'brand' / f).read_bytes()
    return out


def main():
    pages, artefact = build()
    targets = {ROOT / 'index.html': pages, ROOT / 'dist' / 'artefact.html': artefact, **extras(pages)}
    def same(p, c):
        return p.exists() and (p.read_bytes() == c if isinstance(c, bytes) else p.read_text(encoding='utf-8') == c)
    if '--check' in sys.argv:
        bad = [p.relative_to(ROOT) for p, c in targets.items() if not same(p, c)]
        if bad:
            print('Fichiers construits différents des sources :', ', '.join(map(str, bad)))
            print('Lance : python3 _dev/build.py, puis valide le résultat.')
            sys.exit(1)
        print('build : fichiers à jour')
        return
    for p, c in targets.items():
        p.parent.mkdir(exist_ok=True)
        if isinstance(c, bytes):
            p.write_bytes(c)
        else:
            p.write_text(c, encoding='utf-8')
        size = len(c) if isinstance(c, bytes) else len(c.encode())
        print('écrit', p.relative_to(ROOT), f'({size // 1024} Ko)')


if __name__ == '__main__':
    main()
