#!/usr/bin/env python3
"""Garde-fou d'Atelier Ando. Lancé à chaque modification (GitHub : vérification « verify »).

Chaque règle vient de _dev/REGLES.md. Un échec indique le fichier, la ligne et quoi corriger.
Aucune dépendance : bibliothèque standard de Python seulement.
"""
import re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APP = ROOT / 'src' / 'app.html'
fails = []


def fail(rule, where, msg):
    fails.append(f'[{rule}] {where} : {msg}')


def lines(path):
    return path.read_text(encoding='utf-8').splitlines()


# R1 — Les fichiers publiés correspondent exactement aux sources (pas de retouche à la main).
r = subprocess.run([sys.executable, str(ROOT / '_dev' / 'build.py'), '--check'], capture_output=True, text=True)
if r.returncode:
    fail('R1', 'index.html / dist/artefact.html', r.stdout.strip())

src = APP.read_text(encoding='utf-8')
idx = (ROOT / 'index.html').read_text(encoding='utf-8') if (ROOT / 'index.html').exists() else ''

# R2 — La version publique porte une politique de sécurité stricte.
m = re.search(r'http-equiv="Content-Security-Policy" content="([^"]+)"', idx)
if not m:
    fail('R2', 'index.html', 'balise Content-Security-Policy absente')
else:
    csp = m.group(1)
    for need in ["default-src 'none'", "base-uri 'none'", "form-action 'none'", "object-src 'none'"]:
        if need not in csp:
            fail('R2', 'index.html', f'la CSP doit contenir {need}')
    sc = re.search(r'script-src ([^;]+)', csp)
    if not sc or 'unsafe' in sc.group(1) or 'http' in sc.group(1):
        fail('R2', 'index.html', "script-src doit n'autoriser que les empreintes des scripts (ni unsafe, ni domaine)")
    cn = re.search(r'connect-src ([^;]+)', csp)
    allowed = {'https://gateway.umami.is'}
    if cn and set(cn.group(1).split()) - allowed:
        fail('R2', 'index.html', f'connect-src autorise un domaine non examiné : {set(cn.group(1).split()) - allowed}')

# R3 — Aucune ressource chargée depuis l'extérieur (polices, scripts, images, styles).
for n, l in enumerate(lines(APP), 1):
    for mm in re.finditer(r'<(script|link|img|iframe|video|audio|source)\b[^>]*\b(src|href)\s*=\s*"(https?:)?//', l):
        fail('R3', f'src/app.html:{n}', f'ressource externe <{mm.group(1)}> : intégrer le fichier dans src/')
    if re.search(r'url\(\s*["\']?https?://', l):
        fail('R3', f'src/app.html:{n}', 'url() externe dans le CSS : intégrer le fichier')

# R4 — Pas d'exécution de code fabriqué à partir de texte.
for n, l in enumerate(lines(APP), 1):
    if re.search(r'\beval\s*\(|new\s+Function\s*\(|document\.write\s*\(|set(Timeout|Interval)\s*\(\s*[\'"`]', l):
        fail('R4', f'src/app.html:{n}', 'eval, new Function, document.write ou minuterie en texte interdits')

# R5 — Rien de variable dans innerHTML, sauf les valeurs examinées ci-dessous (constantes de l'app).
SAFE = {
    "svg('pastel')", "svg('ok')", "svg('lumiere')", "svg('ajouter')", "svg(k)", "IC[k]", "playIcon()", "svg('musique')",
    "TITLES[panel]", "i === 0 ? 'fond' : MODES[L.mode]", "n", "th", "label", "min", "max", "val", "fmt(val)",
    "Math.round(S.light.hour * 1000)", "BR.color", "e.th", "cls || ''", "a / D * 100", "Math.max(0, Math.min(b, D) - a) / D * 100",
    "t / D * 100", "fmtT(t)", "vmime ? '' : 'disabled'", "hasMediaTime() ? ', son compris' : ''", "kind === 'img' ? 'Image' : 'Vidéo'",
    "info ? `<p class=\"note\">${info}</p>` : ''", "info", "burl", "label",
    "kind === 'img' ? `<img class=\"res\" alt=\"Composition exportée\" src=\"${burl}\">` : `<video class=\"res\" src=\"${burl}\" autoplay loop muted playsinline controls></video>`",
    "e.th ? `<img alt=\"\" src=\"${e.th}\">` : '<span style=\"display:block;height:70px;background:#1b1b1a\"></span>'",
}
for n, l in enumerate(lines(APP), 1):
    for mm in re.finditer(r'(innerHTML|insertAdjacentHTML\([^,]+,)\s*=?\s*`', l):
        seg = l[mm.end():]
        depth, i, exprs = 0, 0, []
        while i < len(seg):
            if seg.startswith('${', i):
                j, d = i + 2, 1
                while j < len(seg) and d:
                    d += seg[j] == '{'
                    d -= seg[j] == '}'
                    j += 1
                exprs.append(seg[i + 2:j - 1].strip())
                i = j
                continue
            if seg[i] == '`':
                break
            i += 1
        for e in exprs:
            if e not in SAFE:
                fail('R5', f'src/app.html:{n}', f'valeur insérée dans du HTML : ${{{e}}}. Utiliser textContent, ou l\'ajouter à SAFE après examen')

# R6 — Stockage local toujours protégé (peut être absent ou plein).
for n, l in enumerate(lines(APP), 1):
    if 'localStorage' in l and 'try' not in l:
        fail('R6', f'src/app.html:{n}', 'accès à localStorage hors try/catch')

# R7 — Aucun secret dans le dépôt.
SECRET = re.compile(r'(ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----|xox[abp]-[A-Za-z0-9-]{10,})')
for p in ROOT.rglob('*'):
    if p.is_file() and '.git' not in p.parts and p.suffix in {'.html', '.js', '.py', '.md', '.yml', '.yaml', '.json', '.txt'}:
        for n, l in enumerate(p.read_text(encoding='utf-8', errors='ignore').splitlines(), 1):
            if SECRET.search(l):
                fail('R7', f'{p.relative_to(ROOT)}:{n}', 'ressemble à une clé secrète : la retirer et la révoquer')

# R8 — La mesure d'audience ne vise que le domaine examiné (Umami) et respecte « Ne pas me suivre ».
if "navigator.doNotTrack !== '1'" not in src or 'globalPrivacyControl' not in src:
    fail('R8', 'src/app.html', 'la mesure d\'audience doit respecter DNT et GPC')
for n, l in enumerate(lines(APP), 1):
    for host in re.findall(r'https://([a-z0-9.-]+)', l):
        if host not in {'www.w3.org'} and 'AUDIENCE' not in l:
            fail('R8', f'src/app.html:{n}', f'adresse externe {host} hors de la configuration AUDIENCE')

# R9 — Taille raisonnable pour un téléphone.
if idx and len(idx.encode()) > 2_000_000:
    fail('R9', 'index.html', f'{len(idx.encode()) // 1024} Ko : dépasse 2 Mo')

# R10 — Les actions GitHub sont épinglées par empreinte, et les droits sont limités.
for p in (ROOT / '.github' / 'workflows').glob('*.yml'):
    t = p.read_text(encoding='utf-8')
    for n, l in enumerate(t.splitlines(), 1):
        mm = re.search(r'uses:\s*([^\s@]+)@(\S+)', l)
        if mm and not re.fullmatch(r'[0-9a-f]{40}', mm.group(2)):
            fail('R10', f'{p.relative_to(ROOT)}:{n}', f'{mm.group(1)} doit être épinglée par empreinte complète (40 caractères)')
    if 'permissions:' not in t:
        fail('R10', str(p.relative_to(ROOT)), 'déclarer des permissions minimales')

if fails:
    print('Garde-fou : ÉCHEC\n' + '\n'.join(fails))
    sys.exit(1)
print('Garde-fou : tout est conforme (R1 à R10)')
