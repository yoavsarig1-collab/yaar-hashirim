#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate every artist/song page from the authoritative Wix CSV export.
Real data: dedication, full lyrics, working direct YouTube link, external links.
Slugs match the live Wix URLs so the field QR codes keep working."""

import csv, json, os, re, html
from urllib.parse import unquote

CSV   = os.path.expanduser('~/Downloads/Artists.csv')
ROOT  = os.path.dirname(os.path.abspath(__file__))
ARTD  = os.path.join(ROOT, 'artists')
PHOTO = os.path.join(ARTD, 'photos')

def clean(u):
    return (u or '').strip()

def slug_from(path):
    # '/artists/%D7%90...-%D7%9E...'  ->  'אהוד-מנור'
    p = clean(path)
    if not p:
        return None
    name = p.rstrip('/').split('/')[-1]
    return unquote(name)

# ── grove taxonomy (single source of truth) ──────────────────────────
# Maps the raw Wix TypeOfArtist value to a canonical grove key.
GROVE_LABEL = {
    'israel':          'חורשת ישראל',
    'poets':           'חורשת המשוררים',
    'composers':       'חורשת המלחינים',
    'poets-composers': 'חורשת המשוררים והמלחינים',
    'avenue':          'שדרת שירים לזכרם',
    'songs':           'שיר ביער',
    'other':           'יער השירים',
}
# The 5 standalone grove pages → directory name (mirrors the live Wix routes).
GROVE_WIXPATH = {
    'israel':          'israel',
    'poets':           'poets',
    'composers':       'composers',
    'poets-composers': 'poets-composers',
    'avenue':          'copy-of-composers',
}
# Order the groves appear in the directory tabs.
GROVE_TABS = ['israel', 'poets', 'composers', 'poets-composers', 'avenue', 'songs']

def class_of(typ):
    try:
        vals = json.loads(typ) if typ else []
    except Exception:
        vals = []
    v = (vals[0] if vals else '').strip()
    return {
        'ישראל':    'israel',
        'משוררים':  'poets',
        'מלחינים':  'composers',
        'גם וגם':   'poets-composers',
        'שדרת-שירים':'avenue',
        'שירים':    'songs',
    }.get(v, 'other')

def grove(typ):
    return GROVE_LABEL[class_of(typ)]

def media_url(wix):
    # wix:image://v1/<id>/<file>#...  ->  https://static.wixstatic.com/media/<id>
    w = clean(wix)
    m = re.match(r'wix:image://v1/([^/]+)/', w)
    if not m:
        return None
    return 'https://static.wixstatic.com/media/' + m.group(1)

def first_title(html_str):
    if not html_str:
        return ''
    for pat in (r'<h[1-6][^>]*>(.*?)</h[1-6]>', r'<strong>(.*?)</strong>'):
        m = re.search(pat, html_str, re.S)
        if m:
            t = re.sub(r'<[^>]+>', '', m.group(1))
            t = html.unescape(t).strip()
            if t:
                return t
    return ''

YT  = '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22.5 7a2.7 2.7 0 0 0-1.9-1.9C18.9 4.6 12 4.6 12 4.6s-6.9 0-8.6.5A2.7 2.7 0 0 0 1.5 7 28 28 0 0 0 1 12a28 28 0 0 0 .5 5 2.7 2.7 0 0 0 1.9 1.9c1.7.5 8.6.5 8.6.5s6.9 0 8.6-.5A2.7 2.7 0 0 0 22.5 17 28 28 0 0 0 23 12a28 28 0 0 0-.5-5z"/><path d="M9.75 15.5l5.75-3.5-5.75-3.5z" fill="currentColor"/></svg>'
WIKI= '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><path d="M2 12h20M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg>'
NOTE= '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M9 18V5l12-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="16" r="3"/></svg>'
BOOK= '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg>'
GLOBE='<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><path d="M2 12h20M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg>'
PIN = '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/></svg>'

def ext_links(row):
    out = []
    def add(url, label, icon):
        u = clean(url)
        if u and 'results?search_query' not in u and 'google.com/search' not in u:
            out.append(f'    <a class="ext-link" href="{u}" target="_blank" rel="noopener">{icon} {label}</a>')
    add(row.get('LinkToWikidepedia'),            'ויקיפדיה', WIKI)
    add(row.get('LinkToShironetWebSite'),        'שירונט', NOTE)
    add(row.get('LinkToZamreshet'),              'זמרשת', NOTE)
    add(row.get('LinkTheNationalLibraryOfIsrael'),'הספרייה הלאומית', BOOK)
    add(row.get('ArtistWebSite'),                'האתר הרשמי', GLOBE)
    add(row.get('LinkToYouTubePage'),            'ערוץ יוטיוב', YT)
    out.append('    <a class="ext-link" href="../../index.html#map" target="_blank" rel="noopener">' + PIN + ' מצא את העץ במפה</a>')
    return '\n'.join(out)

PAGE = '''<!DOCTYPE html>
<html lang="he" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{name} — יער השירים</title>
<link rel="stylesheet" href="../artist.css">
</head>
<body>

<div class="topbar">
  <img class="topbar-logo" src="../../media/logo.avif" alt="יער השירים">
  <span class="topbar-grove">יער השירים</span>
</div>

<section class="artist-hero">
  <div class="artist-hero-inner">
    <div class="artist-hero-text">
      <div class="grove-tag">{grove}</div>
      <h1 class="artist-name">{name}</h1>
      <p class="artist-years">{years}</p>
    </div>
    <div class="artist-portrait">
      <img src="../photos/{photo}" alt="{name}" onerror="this.onerror=null;this.src='../photos/_placeholder.svg'">
    </div>
  </div>
</section>

<hr class="branch-divider">
{dedication}
<section class="song-block">
  <div class="song-label">השיר המוקדש</div>
  <div class="lyrics">{lyrics}</div>{playbtn}
</section>

<hr class="branch-divider">

<section class="links-block">
  <div class="links-label">עוד על {name}</div>
  <div class="ext-links">
{links}
  </div>
</section>

<footer class="page-footer">
  <a href="../../index.html">
    <img src="../../media/logo.avif" alt="יער השירים">
    יער השירים
  </a>
</footer>

</body>
</html>
'''

def years_str(b, d):
    b, d = clean(b), clean(d)
    if b and d:
        return f'{b}–{d}'
    if b:
        return b
    return ''

# ── directory + grove pages ───────────────────────────────────────────
# Shared CSS for artists.html and the 5 grove pages. Nav/footer match the
# rest of the site (about.html); grid/cards keep the existing artists design.
DIR_CSS = '''
:root{--cream:#faf6ef;--cream-warm:#f3ede0;--forest:#1e4d2b;--forest-mid:#2a6038;--bark:#2a1a0a;--amber:#c47c2b;--sage:#4a7c59;--line:rgba(42,26,10,.1);--r-pill:9999px;--font-he-d:'Frank Ruhl Libre',serif;--font-he-b:'Heebo',sans-serif;}
*,*::before,*::after{box-sizing:border-box;margin:0;padding:0;}html{scroll-behavior:smooth;}
body{background:var(--cream);color:var(--bark);font-family:var(--font-he-b);line-height:1.65;overflow-x:hidden;}
img{display:block;max-width:100%;}a{color:inherit;text-decoration:none;}
nav{position:sticky;top:0;left:0;right:0;z-index:200;padding:0 36px;height:68px;display:flex;align-items:center;justify-content:space-between;background:var(--forest);transition:background .35s,box-shadow .35s;}
nav.scrolled{background:rgba(250,246,239,.96);backdrop-filter:blur(18px);box-shadow:0 2px 20px rgba(42,26,10,.06);}
.nav-logo img{height:36px;width:auto;filter:brightness(0) invert(1);transition:filter .35s;}
nav.scrolled .nav-logo img{filter:brightness(0);}
.nav-links{display:flex;align-items:center;gap:20px;list-style:none;}
.nav-links a{font-size:12.5px;font-weight:600;letter-spacing:.04em;color:rgba(250,246,239,.72);text-decoration:none;transition:color .2s;}
nav.scrolled .nav-links a{color:rgba(42,26,10,.6);}
.nav-links a:hover,.nav-links a.active-page{color:#a0d3a6!important;}
nav.scrolled .nav-links a.active-page{color:var(--forest)!important;font-weight:700;}
.lang-pill{display:flex;align-items:center;gap:5px;background:rgba(255,255,255,.12);border:1.5px solid rgba(255,255,255,.3);border-radius:var(--r-pill);padding:.3rem .85rem;cursor:pointer;font-family:inherit;}
.lp-he{font-size:.78rem;font-weight:700;color:#fff;}.lp-sep{font-size:.72rem;color:rgba(255,255,255,.35);}.lp-en{font-size:.78rem;font-weight:400;color:rgba(255,255,255,.45);}
nav.scrolled .lp-he{color:var(--forest);}nav.scrolled .lp-sep{color:rgba(30,77,43,.25);}nav.scrolled .lp-en{color:rgba(30,77,43,.4);}
.nav-hamburger{display:none;flex-direction:column;justify-content:center;align-items:center;gap:5px;width:44px;height:44px;background:none;border:none;cursor:pointer;padding:0;}
.nav-hamburger span{display:block;width:22px;height:1.5px;background:#fff;transition:transform .25s ease,opacity .25s ease;transform-origin:center;}
nav.scrolled .nav-hamburger span{background:var(--bark);}
.nav-hamburger.open span:nth-child(1){transform:translateY(6.5px) rotate(45deg);}
.nav-hamburger.open span:nth-child(2){opacity:0;}
.nav-hamburger.open span:nth-child(3){transform:translateY(-6.5px) rotate(-45deg);}
#mobile-menu-backdrop{display:none;position:fixed;inset:0;z-index:198;background:rgba(0,0,0,.38);}
#mobile-menu-backdrop.open{display:block;}
#mobile-menu{position:fixed;top:0;bottom:0;right:0;width:min(300px,82vw);z-index:199;background:var(--cream);padding:88px 28px 3rem;overflow-y:auto;transform:translateX(100%);transition:transform .32s cubic-bezier(.4,0,.2,1);box-shadow:-6px 0 40px rgba(42,26,10,.13);pointer-events:none;}
#mobile-menu.open{transform:translateX(0);pointer-events:auto;}
.mobile-nav-links{list-style:none;}.mobile-nav-links li{border-bottom:1px solid var(--line);}
.mobile-nav-links a{display:block;font-family:var(--font-he-d);font-size:1.6rem;font-weight:700;color:var(--forest);padding:.7rem 0;text-decoration:none;transition:color .2s;}
.mobile-nav-links a:hover{color:var(--amber);}
.mobile-menu-cta{display:block;margin-top:2rem;text-align:center;background:var(--forest);color:#fff;padding:14px 24px;border-radius:var(--r-pill);font-size:1rem;font-weight:700;text-decoration:none;}
.page-header{background:var(--forest);color:#fff;padding:72px 32px 56px;text-align:center;}
.page-header-label{font-size:.72rem;font-weight:700;letter-spacing:.22em;text-transform:uppercase;color:rgba(160,211,166,.6);margin-bottom:16px;}
.page-header h1{font-family:var(--font-he-d);font-size:clamp(2.5rem,6vw,4.2rem);font-weight:900;line-height:1;margin-bottom:14px;}
.page-header-sub{font-size:1rem;color:rgba(255,255,255,.65);max-width:560px;margin:0 auto;line-height:1.6;}
.grove-tabs{background:var(--cream);border-bottom:2px solid var(--line);position:sticky;top:68px;z-index:50;overflow-x:auto;-webkit-overflow-scrolling:touch;scrollbar-width:none;}
.grove-tabs::-webkit-scrollbar{display:none;}
.grove-tabs-inner{display:flex;min-width:max-content;padding:0 24px;margin:0 auto;width:max-content;}
.grove-tab{padding:16px 18px;font-size:.88rem;font-weight:700;color:rgba(42,26,10,.42);cursor:pointer;border:none;border-bottom:2.5px solid transparent;margin-bottom:-2px;white-space:nowrap;transition:color .15s,border-color .15s;background:none;font-family:var(--font-he-b);display:flex;align-items:center;gap:8px;}
.grove-tab .tab-count{font-size:.72rem;background:rgba(42,26,10,.08);border-radius:99px;padding:1px 7px;font-weight:600;transition:background .15s;}
.grove-tab.active{color:var(--forest);border-bottom-color:var(--forest);}
.grove-tab.active .tab-count{background:rgba(30,77,43,.12);color:var(--forest);}
.grove-tab:hover:not(.active){color:var(--bark);}
.dir-wrap{padding:40px 24px 80px;max-width:1120px;margin:0 auto;}
.dir-back{display:inline-flex;align-items:center;gap:6px;color:var(--sage);font-size:.85rem;font-weight:700;margin-bottom:28px;}
.dir-back:hover{color:var(--forest);}
.artist-grid{display:grid;grid-template-columns:repeat(2,1fr);gap:16px;}
@media(min-width:560px){.artist-grid{grid-template-columns:repeat(3,1fr);}}
@media(min-width:800px){.artist-grid{grid-template-columns:repeat(4,1fr);}}
@media(min-width:1060px){.artist-grid{grid-template-columns:repeat(5,1fr);}}
.artist-card{display:flex;flex-direction:column;align-items:center;text-align:center;padding:24px 16px 20px;background:var(--cream-warm);border:1px solid var(--line);border-radius:12px;transition:background .15s,transform .18s,box-shadow .18s;}
.artist-card:hover{background:#ede3d0;transform:translateY(-3px);box-shadow:0 8px 24px rgba(42,26,10,.1);}
.artist-card-photo{width:104px;height:104px;border-radius:50%;overflow:hidden;border:2.5px solid rgba(30,77,43,.2);box-shadow:0 2px 12px rgba(0,0,0,.12);margin-bottom:14px;flex-shrink:0;background:var(--cream);}
.artist-card-photo img{width:100%;height:100%;object-fit:cover;display:block;}
.artist-card-grove{font-size:8px;font-weight:700;letter-spacing:.14em;color:var(--sage);margin-bottom:6px;}
.artist-card-name{font-family:var(--font-he-d);font-size:1.05rem;font-weight:700;color:var(--forest);line-height:1.2;margin-bottom:4px;}
.artist-card-years{font-size:.72rem;color:rgba(42,26,10,.4);}
.dir-empty{padding:60px 0;text-align:center;color:rgba(42,26,10,.35);font-size:.95rem;}
footer.page-footer{background:var(--forest);padding:36px 32px;text-align:center;}
footer.page-footer a{display:inline-flex;align-items:center;gap:10px;color:rgba(255,255,255,.7);font-size:.88rem;font-weight:600;text-decoration:none;}
footer.page-footer img{height:28px;width:auto;filter:brightness(0) invert(1);}
@media(max-width:640px){.nav-links{display:none;}.nav-hamburger{display:flex;}.page-header{padding:56px 24px 44px;}.artist-card-photo{width:92px;height:92px;}}
@media(min-width:800px){.artist-card-photo{width:118px;height:118px;}.dir-wrap{padding:48px 32px 80px;}}
'''

def nav_block(P):
    """Nav + mobile menu, identical to the rest of the site. P = path prefix."""
    return f'''<nav id="nav">
  <a href="{P}index.html" class="nav-logo"><img src="{P}media/logo.avif" alt="יער השירים"></a>
  <ul class="nav-links">
    <li><a href="{P}artists.html" class="active-page">האמנים</a></li>
    <li><a href="{P}songs.html">שירי יער</a></li>
    <li><a href="{P}tours.html">סיורים</a></li>
    <li><a href="{P}about.html">אודות</a></li>
    <li><a href="{P}mi-anachnu.html">מי אנחנו</a></li>
    <li><a href="{P}gallery.html">גלריה</a></li>
  </ul>
  <div style="display:flex;align-items:center;gap:12px;">
    <button class="lang-pill"><span class="lp-he">עב</span><span class="lp-sep">|</span><span class="lp-en">EN</span></button>
    <button class="nav-hamburger" id="navHamburger" aria-label="תפריט" aria-expanded="false"><span></span><span></span><span></span></button>
  </div>
</nav>
<div id="mobile-menu-backdrop"></div>
<div id="mobile-menu" role="dialog">
  <ul class="mobile-nav-links">
    <li><a href="{P}artists.html">האמנים</a></li>
    <li><a href="{P}songs.html">שירי יער</a></li>
    <li><a href="{P}tours.html">סיורים</a></li>
    <li><a href="{P}about.html">אודות</a></li>
    <li><a href="{P}mi-anachnu.html">מי אנחנו</a></li>
    <li><a href="{P}gallery.html">גלריה</a></li>
    <li><a href="{P}contact.html">צרו קשר</a></li>
  </ul>
  <a href="{P}tours.html" class="mobile-menu-cta">הזמן סיור ←</a>
</div>'''

FOOTER_JS = '''<script>
const navEl=document.getElementById('nav');
window.addEventListener('scroll',()=>navEl.classList.toggle('scrolled',window.scrollY>40),{passive:true});
const btn=document.getElementById('navHamburger'),menu=document.getElementById('mobile-menu'),backdrop=document.getElementById('mobile-menu-backdrop');
function closeMenu(){btn.classList.remove('open');btn.setAttribute('aria-expanded','false');menu.classList.remove('open');backdrop.classList.remove('open');document.body.style.overflow='';}
btn.addEventListener('click',function(){const o=btn.classList.contains('open');if(o){closeMenu();}else{btn.classList.add('open');btn.setAttribute('aria-expanded','true');menu.classList.add('open');backdrop.classList.add('open');document.body.style.overflow='hidden';}});
backdrop.addEventListener('click',closeMenu);
menu.querySelectorAll('a').forEach(a=>a.addEventListener('click',closeMenu));
document.addEventListener('keydown',e=>{if(e.key==='Escape')closeMenu();});
</script>'''

def footer_block(P):
    return f'''<footer class="page-footer">
  <a href="{P}index.html"><img src="{P}media/logo.avif" alt="יער השירים">יער השירים</a>
</footer>'''

def card_html(c, P):
    photo = f'{P}artists/photos/{c["slug"]}.jpg' if c['photo'] else f'{P}artists/photos/_placeholder.svg'
    ph    = f'{P}artists/photos/_placeholder.svg'
    years = f'\n      <p class="artist-card-years">{html.escape(c["years"])}</p>' if c['years'] else ''
    name  = html.escape(c['name'])
    return (f'    <a href="{P}artists/{c["slug"]}/" class="artist-card" data-grove="{c["grove"]}">\n'
            f'      <div class="artist-card-photo"><img src="{photo}" alt="{name}" loading="lazy" '
            f'onerror="this.onerror=null;this.src=\'{ph}\'"></div>\n'
            f'      <p class="artist-card-grove">{html.escape(c["label"])}</p>\n'
            f'      <p class="artist-card-name">{name}</p>{years}\n'
            f'    </a>')

PLACEHOLDER_SVG = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120">'
    '<rect width="120" height="120" fill="#f3ede0"/>'
    '<path d="M60 26c-19 8-31 25-31 45 0 14 9 25 23 27-4-17 2-35 19-47-11 14-14 31-10 47 '
    '17-3 30-20 30-41 0-17-12-27-31-31z" fill="#4a7c59" opacity=".5"/></svg>')

def write_directory(cards):
    by_name = sorted(cards, key=lambda c: c['name'])
    counts = {g: sum(1 for c in cards if c['grove'] == g) for g in GROVE_TABS}
    # Tabs are real links to the standalone grove pages (so the Wix routes
    # stay reachable + SEO), intercepted by JS for instant in-page filtering.
    tabs = [f'    <a class="grove-tab active" href="artists.html" data-grove="all">כל היוצרים <span class="tab-count">{len(cards)}</span></a>']
    tab_label = dict(GROVE_LABEL, songs='שירים')  # cleaner as a filter chip
    for g in GROVE_TABS:
        if counts[g]:
            href = GROVE_WIXPATH[g] + '/' if g in GROVE_WIXPATH else '#' + g
            tabs.append(f'    <a class="grove-tab" href="{href}" data-grove="{g}">{html.escape(tab_label[g])} '
                        f'<span class="tab-count">{counts[g]}</span></a>')
    grid = '\n'.join(card_html(c, '') for c in by_name)
    doc = f'''<!DOCTYPE html>
<html lang="he" dir="rtl">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>היוצרים — יער השירים</title>
<link href="https://fonts.googleapis.com/css2?family=Frank+Ruhl+Libre:wght@300;400;700;900&family=Heebo:wght@300;400;500;700&display=swap" rel="stylesheet">
<style>{DIR_CSS}</style>
</head>
<body>
{nav_block('')}
<header class="page-header">
  <p class="page-header-label">יער השירים</p>
  <h1>היוצרים</h1>
  <p class="page-header-sub">{len(cards)} יוצרים ושירים · חמש חורשות</p>
</header>
<div class="grove-tabs" role="tablist">
  <div class="grove-tabs-inner">
{chr(10).join(tabs)}
  </div>
</div>
<div class="dir-wrap">
  <div class="artist-grid" id="grid">
{grid}
  </div>
  <p class="dir-empty" id="empty" style="display:none;">אין יוצרים בחורשה זו עדיין.</p>
</div>
{footer_block('')}
{FOOTER_JS}
<script>
const tabs=document.querySelectorAll('.grove-tab');
const cards=Array.from(document.querySelectorAll('.artist-card'));
const empty=document.getElementById('empty');
function applyGrove(g){{
  tabs.forEach(t=>t.classList.toggle('active',t.dataset.grove===g));
  let shown=0;
  cards.forEach(c=>{{const ok=(g==='all'||c.dataset.grove===g);c.style.display=ok?'':'none';if(ok)shown++;}});
  empty.style.display=shown?'none':'block';
}}
tabs.forEach(t=>t.addEventListener('click',e=>{{e.preventDefault();applyGrove(t.dataset.grove);history.replaceState(null,'',t.dataset.grove==='all'?location.pathname:'#'+t.dataset.grove);}}));
const h=location.hash.replace('#','');
if(h&&document.querySelector('.grove-tab[data-grove="'+h+'"]'))applyGrove(h);
</script>
</body>
</html>
'''
    with open(os.path.join(ROOT, 'artists.html'), 'w', encoding='utf-8') as fh:
        fh.write(doc)

def write_groves(cards):
    P = '../'
    for gkey, dirname in GROVE_WIXPATH.items():
        members = sorted([c for c in cards if c['grove'] == gkey], key=lambda c: c['name'])
        label = GROVE_LABEL[gkey]
        sub = f'{len(members)} {"שירים" if gkey == "avenue" else "יוצרים"}'
        grid = '\n'.join(card_html(c, P) for c in members) or \
               '    <p class="dir-empty">אמנים יתווספו בקרוב.</p>'
        doc = f'''<!DOCTYPE html>
<html lang="he" dir="rtl">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{html.escape(label)} — יער השירים</title>
<link href="https://fonts.googleapis.com/css2?family=Frank+Ruhl+Libre:wght@300;400;700;900&family=Heebo:wght@300;400;500;700&display=swap" rel="stylesheet">
<style>{DIR_CSS}</style>
</head>
<body>
{nav_block(P)}
<header class="page-header">
  <p class="page-header-label">יער השירים</p>
  <h1>{html.escape(label)}</h1>
  <p class="page-header-sub">{sub}</p>
</header>
<div class="dir-wrap">
  <a href="{P}artists.html" class="dir-back">← כל היוצרים</a>
  <div class="artist-grid">
{grid}
  </div>
</div>
{footer_block(P)}
{FOOTER_JS}
</body>
</html>
'''
        d = os.path.join(ROOT, dirname)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, 'index.html'), 'w', encoding='utf-8') as fh:
            fh.write(doc)

def main():
    with open(CSV, encoding='utf-8-sig') as f:
        rows = list(csv.DictReader(f))

    img_map = []  # (slug, url)
    cards = []    # directory + grove-page entries
    built = 0
    skipped = []
    for row in rows:
        slug = slug_from(row.get('יוצרים ') or row.get('יוצרים'))
        name = clean(row['ArtistName'])
        if not slug or not name:
            skipped.append(name or '(no name)')
            continue

        lyrics = clean(row.get('ChosenSongToDisplay'))
        if not lyrics:
            lyrics = '<p style="color:#9a8a76">מילות השיר יתווספו בקרוב.</p>'

        # dedication
        ded = clean(row.get('CreditDonante'))
        ded_html = ''
        if ded:
            ded_html = ('\n<div class="dedication"><span class="ded-label">הקדשה</span>'
                        + html.escape(ded) + '</div>')

        # play button (direct youtube)
        def good(u):
            u = clean(u)
            return u if (u and 'results?search_query' not in u and 'google.com/search' not in u) else ''
        song_link = good(row.get('SongLInk')) or good(row.get('LinkToYouTubePage'))
        title = first_title(lyrics) or name
        playbtn = ''
        if song_link:
            playbtn = f'''
  <div class="audio-wrap">
    <a class="play-btn" href="{song_link}" target="_blank" rel="noopener"><svg width="16" height="16" viewBox="0 0 16 16"><path d="M3 2.5l10 5.5-10 5.5V2.5z"/></svg></a>
    <div class="audio-info">
      <div class="audio-name">{html.escape(title)}</div>
      <div class="audio-sub">האזן ביוטיוב</div>
    </div>
  </div>'''

        photo = slug + '.jpg'
        page = PAGE.format(
            name=html.escape(name),
            grove=html.escape(grove(row.get('TypeOfArtist'))),
            years=html.escape(years_str(row.get('YearOfBirth'), row.get('DeathYear'))),
            photo=photo,
            dedication=ded_html,
            lyrics=lyrics,
            playbtn=playbtn,
            links=ext_links(row),
        )

        d = os.path.join(ARTD, slug)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, 'index.html'), 'w', encoding='utf-8') as fh:
            fh.write(page)
        built += 1

        gkey = class_of(row.get('TypeOfArtist'))
        cards.append({
            'slug':  slug,
            'name':  name,
            'years': years_str(row.get('YearOfBirth'), row.get('DeathYear')),
            'grove': gkey,
            'label': GROVE_LABEL[gkey],
            'photo': os.path.exists(os.path.join(PHOTO, photo)),
        })

        mu = media_url(row.get('Image'))
        if mu:
            img_map.append((photo, mu))

    # write image download list
    with open(os.path.join(ROOT, 'image_map.tsv'), 'w', encoding='utf-8') as fh:
        for photo, url in img_map:
            fh.write(f'{photo}\t{url}\n')

    # placeholder for the 12 entries without a photo (bands / festivals)
    with open(os.path.join(PHOTO, '_placeholder.svg'), 'w', encoding='utf-8') as fh:
        fh.write(PLACEHOLDER_SVG)

    # directory (artists.html) + 5 grove pages — same source of truth
    write_directory(cards)
    write_groves(cards)

    no_photo = sum(1 for c in cards if not c['photo'])
    print(f'Built: {built} artist pages')
    print(f'Directory: artists.html ({len(cards)} cards, {no_photo} using placeholder)')
    print(f'Grove pages: {", ".join(GROVE_WIXPATH.values())}')
    print(f'Images to fetch: {len(img_map)}')
    if skipped:
        print(f'Skipped (no slug/name): {len(skipped)}')

if __name__ == '__main__':
    main()
