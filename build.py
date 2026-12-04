import base64, re, pathlib, json, sys, subprocess, shutil
R = pathlib.Path(__file__).resolve().parent
B = R / 'build'
B.mkdir(exist_ok=True)
sys.path.insert(0, str(R))
sys.path.insert(0, str(R / 'src'))
import i18n_extract as X
import importlib, i18n_zh
importlib.reload(i18n_zh)
from bs4 import BeautifulSoup

soup = X.load()
units, attrs = X.units(soup)
EN = dict(i18n_zh.EN_META)
serif_keys = set()
n = 0
for u in units:
    if u.has_attr('data-k'):
        k = u['data-k']; del u['data-k']
    else:
        k = f'u{n:03d}'; n += 1
        print('WARN no data-k, used', k, u.name)
    u['data-i18n'] = k
    EN[k] = u.decode_contents()
    cls = ' '.join(u.get('class', []))
    if u.name in ('h1', 'h2') or 'lede' in cls or 'big' in cls or (u.name == 'h3' and u.find_parent(id=re.compile('disclaimer|disc|yutu|offer'))):
        serif_keys.add(k)
n = 0
for a in attrs:
    if a.has_attr('data-ka'):
        k = a['data-ka']; del a['data-ka']
    else:
        k = f'a{n:03d}'; n += 1
        print('WARN no data-ka, used', k, a.name)
    a['data-i18n-a'] = k
    EN[k] = {n: a[n] for n in X.ATTRS if a.has_attr(n) and a[n].strip()}

D = {'en': EN, 'zh-Hant-HK': dict(i18n_zh.HANT), 'zh-Hans': dict(i18n_zh.HANS)}

# coverage
placeholders = []
for L in ('zh-Hant-HK', 'zh-Hans'):
    miss = [k for k in EN if k not in D[L] and not re.fullmatch(r'\s*(\d|NAYA|drink@herbxtea\.com)\s*', str(EN[k]))]
    extra = [k for k in D[L] if k not in EN]
    if miss or extra:
        print(L, 'missing', miss, 'extra', extra)
    for k, v in D[L].items():
        if v == '[placeholder]' or (isinstance(v, dict) and '[placeholder]' in v.values()):
            placeholders.append((L, k))

def text_of(v):
    if isinstance(v, dict):
        return ''.join(v.values())
    return v

PUNCT = '，。、：；？！「」『』（）【】“”‘’…·⋯⋮→©'
def cjk(s):
    return ''.join(sorted(set(c for c in s if ord(c) > 0x2E7F or c in PUNCT)))

FN = '/usr/share/fonts/opentype/noto/'
for L, code, idx in (('zh-Hant-HK', 'hk', 4), ('zh-Hans', 'sc', 2)):
    d = D[L]
    allt = ''.join(text_of(v) for v in d.values()) + '繁體中文简体中文語言语言養生养生'
    # also include English-page CJK (养生) and placeholder marker so it renders
    allt += text_of(EN.get('hero.lede', '')) + text_of(EN.get('food.h2', '')) + text_of(EN.get('food.support', '')) + '[placeholder]占位預留'
    sans = cjk(allt)
    serif = cjk(''.join(text_of(d[k]) for k in serif_keys if k in d) + d.get('meta.title', '') + '養生养生NAYA')
    for name, ttc, chars in ((f'zh-{code}-sans', 'NotoSansCJK-Regular.ttc', sans),
                             (f'zh-{code}-sans-bold', 'NotoSansCJK-Bold.ttc', sans),
                             (f'zh-{code}-serif', 'NotoSerifCJK-Bold.ttc', serif)):
        (B / 'chars.txt').write_text(chars, encoding='utf-8')
        subprocess.run([
            'pyftsubset', FN + ttc, f'--font-number={idx}',
            f'--text-file={B / "chars.txt"}', '--flavor=woff2',
            '--layout-features=kern,vert,halt,palt,locl',
            f'--output-file={B / (name + ".woff2")}'
        ], check=True)
    print(L, 'sans chars', len(sans), 'serif chars', len(serif))

# Latin fonts from assets
LATIN = {
    'Cormorant-600': R / 'assets/fonts/Cormorant-600.woff2',
    'Cormorant-500': R / 'assets/fonts/Cormorant-500.woff2',
    'Mulish-500': R / 'assets/fonts/Mulish-500.woff2',
    'Mulish-600': R / 'assets/fonts/Mulish-600.woff2',
    'Mulish-700': R / 'assets/fonts/Mulish-700.woff2',
}
for name, src in LATIN.items():
    shutil.copyfile(src, B / f'{name}.woff2')

def b64(p, mime):
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()

def font_file(name):
    p = B / f'{name}.woff2'
    if not p.exists():
        raise SystemExit(f'missing font {p}')
    return p

def img_file(name):
    p = R / 'assets' / 'img' / f'{name}.webp'
    if not p.exists():
        raise SystemExit(f'missing image {p}')
    return p

def svg_file(name):
    p = R / 'assets' / 'badges' / f'{name}.svg'
    if not p.exists():
        raise SystemExit(f'missing badge {p}')
    return p

def sub(s):
    s = re.sub(r'%%FONT:([\w-]+)%%', lambda m: b64(font_file(m.group(1)), 'font/woff2'), s)
    s = re.sub(r'%%IMG:([\w-]+)%%', lambda m: b64(img_file(m.group(1)), 'image/webp'), s)
    s = re.sub(r'%%SVG:([\w.-]+)%%', lambda m: b64(svg_file(m.group(1)), 'image/svg+xml'), s)
    return s

css = sub((R / 'src' / 'naya.css').read_text(encoding='utf-8'))
body = sub(str(soup))
js = (R / 'src' / 'naya.js').read_text(encoding='utf-8')
i18n = json.dumps(D, ensure_ascii=False).replace('</', '<\\/')
html = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#FCE5B2">
<meta name="description" content="{EN['meta.desc']}">
<meta name="robots" content="noindex">
<title>{EN['meta.title']}</title>
<link rel="icon" href="assets/forms/logo.webp" type="image/webp">
<!-- NAYA marketing site. Self-contained: no external requests. EN / zh-Hant-HK / zh-Hans in one file. -->
<style>
{css}
</style>
</head>
<body>
{body}
<script type="application/json" id="i18n">{i18n}</script>
<script>
{js}
</script>
</body>
</html>
'''
# GitHub Pages serves index.html. Keep naya-beta.html in sync so old bookmarks do not show the previous beta draft.
for name in ('index.html', 'naya-beta.html'):
    (R / name).write_text(html, encoding='utf-8')
json.dump(D, open(B / 'i18n.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('index.html', len(html.encode()) // 1024, 'KB')
for f in sorted(B.glob('zh-*.woff2')):
    print(' ', f.name, f.stat().st_size // 1024, 'KB')
# unique placeholder keys for the PR list
uniq = sorted({k for _, k in placeholders})
print('placeholder keys', len(uniq))
(B / 'placeholders.txt').write_text('\n'.join(uniq) + '\n', encoding='utf-8')
