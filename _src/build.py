# -*- coding: utf-8 -*-
"""
ARCHITALIA — statik site üretici
Kullanım:  python3 _src/build.py            (çıktı: site/)
Ayarlar:   SITE_URL ortam değişkeni ile alan adı değiştirilebilir.
"""
import os, sys, json, html, importlib.util, datetime, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "site")
SITE_URL = os.environ.get("SITE_URL", "https://architalia-design.netlify.app").rstrip("/")
WHATSAPP = "905399175489"
PHONE_DISPLAY = "+90 539 917 54 89"
EXTRA_PROJECTS = os.environ.get("EXTRA_PROJECTS")  # yalnızca test için

def load(name, path=None):
    spec = importlib.util.spec_from_file_location(name, path or os.path.join(HERE, name + ".py"))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

LANGS = [load("content_en").T, load("content_tr").T, load("content_ar").T]
EN = LANGS[0]
PROJECTS = load("projects").PROJECTS
if EXTRA_PROJECTS:
    PROJECTS = PROJECTS + load("extra", EXTRA_PROJECTS).PROJECTS
PREFIX = {"en": "", "tr": "tr/", "ar": "ar/"}
HREFLANG = {"en": "en", "tr": "tr", "ar": "ar"}

# sayfa anahtarı → klasör
PAGES = {"home": "", "about": "about/", "services": "services/", "projects": "projects/",
         "intl": "saudi-arabia-qatar/", "contact": "contact/", "thanks": "thanks/"}

def h(s):
    """İçerik metni: <em> veya &amp; içeriyorsa güvenilir HTML, yoksa kaçışlanır."""
    s = str(s)
    return s if ("<em>" in s or "&amp;" in s) else html.escape(s, quote=False)

def a(s):
    return html.escape(str(s), quote=True)

def plain(s):
    return html.unescape(str(s).replace("<em>", "").replace("</em>", ""))

# ---------------------------------------------------------------- ikonlar
ARROW = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M4 12h16M14 6l6 6-6 6"/></svg>'
CHECK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M4 12.5l5 5L20 6.5"/></svg>'
WA_SVG = '<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M16.04 3C8.86 3 3.03 8.82 3.03 16c0 2.29.6 4.53 1.74 6.5L3 29l6.68-1.75A12.95 12.95 0 0 0 16.04 29C23.2 29 29.03 23.18 29.03 16S23.2 3 16.04 3zm0 23.62c-1.98 0-3.92-.53-5.62-1.54l-.4-.24-3.96 1.04 1.06-3.86-.26-.4A10.6 10.6 0 0 1 5.4 16c0-5.87 4.77-10.64 10.64-10.64 5.86 0 10.63 4.77 10.63 10.64 0 5.86-4.77 10.62-10.63 10.62zm5.83-7.96c-.32-.16-1.89-.93-2.18-1.04-.3-.1-.5-.16-.72.16-.21.32-.82 1.04-1.01 1.25-.18.21-.37.24-.69.08-.32-.16-1.35-.5-2.57-1.59-.95-.85-1.59-1.9-1.78-2.22-.18-.32-.02-.49.14-.65.14-.14.32-.37.48-.56.16-.18.21-.32.32-.53.1-.21.05-.4-.03-.56-.08-.16-.72-1.73-.98-2.37-.26-.62-.52-.54-.72-.55h-.61c-.21 0-.56.08-.85.4-.29.32-1.12 1.09-1.12 2.66s1.14 3.08 1.3 3.3c.16.2 2.25 3.43 5.44 4.81.76.33 1.35.52 1.81.67.76.24 1.46.2 2.01.12.61-.09 1.89-.77 2.15-1.52.27-.74.27-1.38.19-1.52-.08-.13-.29-.21-.61-.37z"/></svg>'
I = lambda d: f'<svg viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.2" aria-hidden="true">{d}</svg>'
WHY_ICONS = [
    I('<circle cx="16" cy="16" r="11"/><path d="M5 16h22M16 5c3.5 3.2 3.5 18.8 0 22M16 5c-3.5 3.2-3.5 18.8 0 22"/>'),
    I('<path d="M8 25V11l8-5 8 5v14"/><path d="M13 25v-7h6v7"/><path d="M5 25h22"/>'),
    I('<rect x="5" y="8" width="22" height="16" rx="1"/><path d="M5 20l6-5 5 4 4-3 7 5"/><circle cx="21" cy="13" r="2"/>'),
    I('<path d="M6 10l10-5 10 5-10 5-10-5z"/><path d="M6 16l10 5 10-5M6 22l10 5 10-5"/>'),
    I('<circle cx="9" cy="9" r="3"/><circle cx="23" cy="9" r="3"/><circle cx="16" cy="23" r="3"/><path d="M11.5 10.5l3 10M20.5 10.5l-3 10M12 9h8"/>'),
]
PARTNER_ICONS = [
    I('<path d="M6 27V9l9-4v22M15 27V12l11 4v11M3 27h26"/><path d="M9 13h2M9 17h2M9 21h2M19 19h3M19 23h3"/>'),
    I('<path d="M5 25l7-8 5 4 10-12"/><path d="M21 9h6v6"/>'),
    I('<path d="M5 27V8h22v19M3 27h26"/><path d="M9 12h3M14.5 12h3M20 12h3M9 17h3M14.5 17h3M20 17h3M14 27v-5h4v5"/>'),
    I('<path d="M6 19h20v4H6zM8 23v4M24 23v4M8 19v-6a3 3 0 0 1 3-3h10a3 3 0 0 1 3 3v6"/>'),
    I('<path d="M4 27h24M7 27V15h18v12M7 15l9-8 9 8"/><path d="M13 27v-6h6v6"/>'),
]

# ---------------------------------------------------------------- yardımcılar
def rel_root(path):
    """sayfa yolundan site köküne göreli önek"""
    depth = path.count("/")
    return "../" * depth

def seq_version():
    """Hero karelerinin içeriğinden kısa bir sürüm etiketi üretir.
    Kare dosyaları uzun süre önbelleğe alındığı için, kareler değişince adresleri de
    değişmeli; aksi hâlde eski ziyaretçiler eski ve yeni kareleri karışık görür."""
    import hashlib
    hsh = hashlib.sha1()
    root = os.path.join(OUT, "assets", "seq")
    for dp, _dn, fn in sorted(os.walk(root)):
        for f in sorted(fn):
            with open(os.path.join(dp, f), "rb") as fh:
                hsh.update(f.encode()); hsh.update(fh.read())
    return hsh.hexdigest()[:10]

SEQ_VER = seq_version()

def url_of(lang, page_key, slug=None):
    p = PREFIX[lang] + PAGES[page_key]
    if slug: p += slug + "/"
    return p

def link(cur_path, lang, page_key, slug=None, query="", frag=""):
    return rel_root(cur_path) + url_of(lang, page_key, slug) + "index.html" + query + frag

def content_img(key):
    for ext in ("jpg", "jpeg", "webp", "png"):
        p = os.path.join(OUT, "assets", "img", "content", f"{key}.{ext}")
        if os.path.exists(p):
            return f"assets/img/content/{key}.{ext}"
    return None

# Dikey fotoğraflarda kırpmanın odak noktası (object-position)
FOCUS = {
    "service-interior-architecture": "center 72%",
    "service-concept-design": "center 74%",
    "service-3d-visualization": "center 48%",
    "service-bespoke-furniture": "center 66%",
    "service-material-selection": "center 62%",
    "service-design-coordination": "center 50%",
}

def media(cur, key, label, cls="", tone=""):
    src = content_img(key)
    if src:
        pos = f' style="object-position:{FOCUS[key]}"' if key in FOCUS else ""
        return f'<div class="media {cls}"><img src="{rel_root(cur)}{src}" alt="{a(plain(label))}" loading="lazy" decoding="async"{pos}></div>'
    if not label:
        return f'<div class="media ph {tone} {cls}" aria-hidden="true"></div>'
    return f'<div class="media ph {tone} {cls}" data-label="{a(plain(label))}" role="img" aria-label="{a(plain(label))}"></div>'

# ---------------------------------------------------------------- <head>
FONTS_LATIN = "family=Cormorant+Garamond:ital,wght@0,300;0,400;0,500;1,300;1,400&family=Manrope:wght@400;500;600"
FONTS_AR = "&family=Amiri:wght@400;700&family=IBM+Plex+Sans+Arabic:wght@400;500;600"

def head(T, cur, page_key, title, desc, alt_paths, extra_ld=None, noindex=False, home=False):
    r = rel_root(cur)
    canon = SITE_URL + "/" + alt_paths[T["lang"]]
    alts = "".join(f'<link rel="alternate" hreflang="{HREFLANG[l]}" href="{SITE_URL}/{p}">' for l, p in alt_paths.items())
    alts += f'<link rel="alternate" hreflang="x-default" href="{SITE_URL}/{alt_paths["en"]}">'
    fonts = FONTS_LATIN + (FONTS_AR if T["lang"] == "ar" else "")
    og_locales = "".join(f'<meta property="og:locale:alternate" content="{L["locale"]}">' for L in LANGS if L["lang"] != T["lang"])
    org = {
        "@context": "https://schema.org", "@type": "ProfessionalService", "@id": SITE_URL + "/#studio",
        "name": "Architalia Design", "url": SITE_URL + "/", "logo": SITE_URL + "/assets/img/logo-emblem.png",
        "image": SITE_URL + "/assets/img/og-image.jpg", "telephone": "+" + WHATSAPP,
        "description": plain(EN["meta"]["home"][1]),
        "address": {"@type": "PostalAddress", "addressLocality": "Istanbul", "addressCountry": "TR"},
        "areaServed": [{"@type": "Country", "name": "Saudi Arabia"}, {"@type": "Country", "name": "Qatar"}, {"@type": "Country", "name": "Türkiye"}],
        "knowsLanguage": ["en", "tr", "ar"],
        "makesOffer": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": plain(s[1]) if T["lang"] != "en" else s[1]}} for s in EN["services"]["items"]],
    }
    lds = [org]
    if home:
        lds.append({"@context": "https://schema.org", "@type": "WebSite", "name": "Architalia Design", "url": SITE_URL + "/", "inLanguage": ["en", "tr", "ar"]})
    if extra_ld: lds.extend(extra_ld)
    ld = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in lds)
    return f'''<!DOCTYPE html>
<html lang="{T["lang"]}" dir="{T["dir"]}" class="no-js" data-root="{r}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{a(title)}</title>
<meta name="description" content="{a(desc)}">
{'<meta name="robots" content="noindex, follow">' if noindex else '<meta name="robots" content="index, follow, max-image-preview:large">'}
<link rel="canonical" href="{canon}">
{alts}
<meta property="og:type" content="website">
<meta property="og:site_name" content="Architalia Design">
<meta property="og:title" content="{a(title)}">
<meta property="og:description" content="{a(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{SITE_URL}/assets/img/og-image.jpg">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:locale" content="{T["locale"]}">{og_locales}
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#2A2A2C">
<link rel="icon" type="image/png" sizes="64x64" href="{r}assets/img/favicon-64.png">
<link rel="apple-touch-icon" sizes="180x180" href="{r}assets/img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?{fonts}&display=swap">
<link rel="stylesheet" href="{r}assets/css/site.css">
{ld}
</head>
'''

# ---------------------------------------------------------------- header / footer
NAV_KEYS = ["home", "about", "services", "projects", "intl", "contact"]

def lang_switch(T, cur, alt_paths, cls="lang"):
    out = []
    for L in LANGS:
        target = rel_root(cur) + alt_paths[L["lang"]] + "index.html"
        cur_attr = ' aria-current="true"' if L["lang"] == T["lang"] else ""
        out.append(f'<a href="{target}" lang="{L["lang"]}" hreflang="{L["lang"]}" data-lang-link{cur_attr} title="{a(L["name"])}">{L["lang"].upper()}</a>')
    return f'<nav class="{cls}" aria-label="Language">{"".join(out)}</nav>'

def header(T, cur, page_key, alt_paths):
    N = T["nav"]
    items = ""
    for k in NAV_KEYS:
        cur_attr = ' aria-current="page"' if k == page_key else ""
        items += f'<li><a href="{link(cur, T["lang"], k)}"{cur_attr}>{h(N[k])}</a></li>'
    mitems = ""
    for i, k in enumerate(NAV_KEYS, 1):
        sub = EN["nav"][k] if T["lang"] != "en" else ""
        mitems += f'<a href="{link(cur, T["lang"], k)}"><small>{i:02d}</small><span>{h(N[k])}{f"<span class=mmenu__sub>{h(sub)}</span>" if sub else ""}</span></a>'
    return f'''<a class="skip" href="#main">{h(N["skip"])}</a>
<header class="header">
  <a class="brand" href="{link(cur, T["lang"], "home")}" aria-label="Architalia Design">
    <img src="{rel_root(cur)}assets/img/logo-emblem.png" alt="" width="60" height="88"><span>Architalia Design</span>
  </a>
  <nav class="nav" aria-label="Main"><ul>{items}</ul></nav>
  <div class="tools">
    {lang_switch(T, cur, alt_paths)}
    <a class="btn cta" href="{link(cur, T["lang"], "contact")}">{h(N["cta"])}</a>
    <button class="burger" aria-label="{a(N["menu"])}" aria-expanded="false" aria-controls="mmenu"><span></span><span></span></button>
  </div>
</header>
<div class="mmenu" id="mmenu">
  <nav aria-label="Mobile">{mitems}</nav>
  <div class="mmenu__foot">
    {lang_switch(T, cur, alt_paths)}
    <a class="btn btn--solid" href="{link(cur, T["lang"], "contact")}">{h(N["cta"])} {ARROW}</a>
  </div>
</div>
'''

def footer(T, cur, alt_paths):
    N, F = T["nav"], T["footer"]
    nav = "".join(f'<li><a href="{link(cur, T["lang"], k)}">{h(N[k])}</a></li>' for k in NAV_KEYS)
    svcs = "".join(f'<li><a href="{link(cur, T["lang"], "services", frag="#" + s[0])}">{h(s[1])}</a></li>' for s in T["services"]["items"])
    year = datetime.date.today().year
    return f'''<footer class="footer">
  <div class="wrap">
    <div class="footer__top">
      <div>
        <a class="brand" href="{link(cur, T["lang"], "home")}"><img src="{rel_root(cur)}assets/img/logo-emblem.png" alt="" width="60" height="88"><span>Architalia Design</span></a>
        <p class="footer__tag">{h(F["tag"])}</p>
      </div>
      <div><h4>{h(F["h_nav"])}</h4><ul>{nav}</ul></div>
      <div><h4>{h(F["h_services"])}</h4><ul>{svcs}</ul></div>
      <div><h4>{h(F["h_contact"])}</h4><ul>
        <li>{h(T["contact"]["info"][0][1])}</li>
        <li><a href="https://wa.me/{WHATSAPP}" target="_blank" rel="noopener"><span dir="ltr">{PHONE_DISPLAY}</span></a></li>
        <li>{h(T["contact"]["info"][1][1])}</li>
      </ul></div>
    </div>
    <div class="footer__locs" aria-hidden="true">{h(T["common"]["locs"])}</div>
    <div class="footer__bot"><span>© {year} Architalia Design. {h(F["rights"])}</span>{lang_switch(T, cur, alt_paths)}</div>
  </div>
</footer>
<a class="wa" href="https://wa.me/{WHATSAPP}" target="_blank" rel="noopener" aria-label="{a(T["common"]["whatsapp_label"])}">{WA_SVG}<span class="wa__tip">{h(T["common"]["whatsapp_tip"])}</span></a>
'''

def page(T, cur, page_key, title, desc, alt_paths, body, extra_ld=None, noindex=False, home=False, scripts=""):
    return (head(T, cur, page_key, title, desc, alt_paths, extra_ld, noindex, home)
            + f'<body{" class=is-loading" if home else ""}>\n' + header(T, cur, page_key, alt_paths)
            + f'<main id="main">\n{body}\n</main>\n' + footer(T, cur, alt_paths)
            + scripts + f'<script src="{rel_root(cur)}assets/js/site.js" defer></script>\n</body>\n</html>\n')

def banner(T, cur, eyebrow, title, sub, crumb_key=None, cls=""):
    crumbs = ""
    if crumb_key:
        crumbs = f'<nav class="crumbs" aria-label="Breadcrumb"><a href="{link(cur, T["lang"], "home")}">{h(T["nav"]["home"])}</a><span aria-hidden="true">/</span><span>{h(T["nav"][crumb_key])}</span></nav>'
    return f'''<section class="banner {cls}"><div class="wrap">
  {crumbs}<span class="eyebrow rv">{h(eyebrow)}</span>
  <h1 class="h1 rv rv-d1">{title}</h1>
  {f'<p class="lead rv rv-d2">{h(sub)}</p>' if sub else ''}
</div></section>'''

def crumb_ld(T, items):
    return [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": plain(n), "item": SITE_URL + "/" + u} for i, (n, u) in enumerate(items)]}]

# ---------------------------------------------------------------- bölümler (bileşenler)
def sec_services_grid(T, cur):
    S = T["services"]
    cards = ""
    for i, (key, name, text, _b) in enumerate(S["items"], 1):
        cards += f'''<a class="svc rv rv-d{(i-1)%3+1}" href="{link(cur, T["lang"], "services", frag="#" + key)}">
  {media(cur, "service-" + key, name, tone="t" + str((i % 5) + 2))}
  <span class="svc__n">{i:02d}</span><h3 class="h3">{h(name)}</h3><p>{h(text)}</p></a>'''
    return f'''<section class="section light" id="services"><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow rv">{h(S["eyebrow"])}</span><h2 class="h2 rv rv-d1">{S["title"]}</h2></div>
  <div><p class="lead rv rv-d2">{h(S["text"])}</p></div></div>
  <div class="svc-grid">{cards}</div>
  <p style="margin-top:56px" class="rv"><a class="link" href="{link(cur, T["lang"], "services")}">{h(S["link"])} {ARROW}</a></p>
</div></section>'''

def sec_packages(T, cur, cls="beige"):
    P = T["packages"]
    cards = ""
    for i, (key, name, tagline, bullets) in enumerate(P["items"]):
        mod = " pack--featured" if key == "premium" else (" pack--top" if key == "ultra" else "")
        lis = "".join(f"<li>{CHECK}<span>{h(b)}</span></li>" for b in bullets)
        btn_cls = "btn btn--solid" if key == "premium" else "btn btn--dark"
        cards += f'''<article class="pack{mod} rv rv-d{i+1}">
  <span class="pack__tier">{h(P["tier"])} {i+1:02d}</span><h3>{h(name)}</h3><p>{h(tagline)}</p>
  <ul>{lis}</ul>
  <a class="{btn_cls}" href="{link(cur, T["lang"], "contact", query="?package=" + key, frag="#request")}">{h(P["btn"])} {ARROW}</a>
</article>'''
    return f'''<section class="section {cls}" id="packages"><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow rv">{h(P["eyebrow"])}</span><h2 class="h2 rv rv-d1">{P["title"]}</h2></div>
  <div><p class="lead rv rv-d2">{h(P["text"])}</p></div></div>
  <div class="packs">{cards}</div>
  <p class="pack-note rv">{h(P["note"])}</p>
</div></section>'''

def sec_why(T, cur, cls="black"):
    W = T["why"]
    items = "".join(f'<li class="rv rv-d{i%5+1}">{WHY_ICONS[i]}<h3>{h(t)}</h3><p>{h(d)}</p></li>' for i, (t, d) in enumerate(W["items"]))
    return f'''<section class="section {cls} dark" id="why"><div class="wrap">
  <div class="sec-head single"><div><span class="eyebrow rv">{h(W["eyebrow"])}</span><h2 class="h2 rv rv-d1">{W["title"]}</h2></div></div>
  <ul class="why">{items}</ul>
</div></section>'''

def sec_process(T, cur, cls="light"):
    P = T["process"]
    steps = "".join(f'<div class="step"><span class="step__n">{i:02d}</span><h3>{h(t)}</h3><p>{h(d)}</p></div>' for i, (t, d) in enumerate(P["steps"], 1))
    return f'''<section class="section {cls}" id="process"><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow rv">{h(P["eyebrow"])}</span><h2 class="h2 rv rv-d1">{P["title"]}</h2></div>
  <div><p class="lead rv rv-d2">{h(P["text"])}</p></div></div>
  <div class="process">{steps}</div>
</div></section>'''

def sec_cta(T, cur, cls="beige"):
    C = T["cta"]
    return f'''<section class="section {cls}" id="consultation"><div class="wrap cta-band">
  <div><span class="eyebrow rv">{h(C["eyebrow"])}</span><h2 class="h2 rv rv-d1">{C["title"]}</h2><p class="lead rv rv-d2">{h(C["text"])}</p></div>
  <div class="cta-side rv rv-d2">
    <a class="btn btn--dark" href="{link(cur, T["lang"], "contact", frag="#request")}">{h(C["btn1"])} {ARROW}</a>
    <a class="btn" href="https://wa.me/{WHATSAPP}" target="_blank" rel="noopener">{h(C["btn2"])}</a>
  </div>
</div></section>'''

def cat_tiles(T, cur):
    tiles = ""
    for i, (key, name) in enumerate(T["cats"], 1):
        tiles += f'''<a class="cat rv rv-d{(i-1)%3+1}" href="{link(cur, T["lang"], "projects", frag="#" + key)}">
  {media(cur, "category-" + key, name, tone="t3")}
  <span class="cat__n">{i:02d}</span><h3>{h(name)}</h3><p>{h(T["common"]["coming"])}</p></a>'''
    return f'<div class="cats">{tiles}</div>'

def status_legend(T):
    C = T["common"]
    return f'''<div class="status-legend rv"><span><i class="dot dot--done"></i>{h(C["status_done"])}</span>
<span><i class="dot dot--progress"></i>{h(C["status_progress"])}</span><span><i class="dot dot--concept"></i>{h(C["status_concept"])}</span></div>'''

# ---------------------------------------------------------------- sayfalar
def alt_paths_for(page_key, slug=None):
    return {L["lang"]: url_of(L["lang"], page_key, slug) for L in LANGS}

def build_home(T):
    cur = url_of(T["lang"], "home") + "index.html"
    H, In, Se, IH = T["hero"], T["intro"], T["selected"], T["intl_home"]
    nums = list(range(1, 191))  # tüm kareler (akıcılık için)
    caps = "".join(f'<div class="hero__cap" aria-hidden="true"><small>{i:02d}</small><b>{h(t)}</b><span>{h(d)}</span></div>' for i, (t, d) in enumerate(H["caps"], 1))
    focus = "".join(f"<li><b>{i:02d}</b><span>{h(f)}</span></li>" for i, f in enumerate(In["focus"], 1))
    cities = "".join(f'<div class="city rv rv-d{i+1}"><small>{h(c)}</small><div><b>{h(n)}</b><span>{h(d)}</span></div></div>' for i, (c, n, d) in enumerate(IH["cities"]))
    locs_t = h(T["common"]["locs"]).replace(" · ", "<i></i>")
    ticker_items = "".join(f"<span>{h(x[2])}</span>" for x in T["intl"]["locs"]) + f"<span>{'İstanbul' if T['lang']=='tr' else ('إسطنبول' if T['lang']=='ar' else 'Istanbul')}</span>"
    body = f'''<div class="loader" id="loader" role="status" aria-live="polite">
  <img src="{rel_root(cur)}assets/img/logo-emblem.png" alt="Architalia Design" width="60" height="88">
  <div class="loader__pct" dir="ltr"><span id="pct">0</span><small>%</small></div>
  <div class="loader__bar"><i id="bar"></i></div>
  <div class="loader__meta">{h(T["common"]["locs"])}</div>
</div>
<div class="hero-wrap" id="heroWrap">
<section class="hero" id="home" aria-label="{a(plain(H["title"]))}">
  <canvas id="seq" aria-hidden="true" data-seq='{json.dumps({"nums": nums, "thumb": {"per": 48, "cols": 8, "w": 480, "h": 270}, "thumbV": {"per": 48, "cols": 12, "w": 270, "h": 480}, "v": SEQ_VER})}'></canvas>
  <div class="hero__shade"></div>
  <div class="hero__content">
    <p class="hero__loc">{locs_t}</p>
    <h1 class="h1">{H["title"]}</h1>
    <p class="hero__sub">{h(H["sub"])}</p>
    <div class="btn-row">
      <a class="btn btn--solid" href="{link(cur, T["lang"], "projects")}">{h(H["btn1"])} {ARROW}</a>
      <a class="btn btn--ghost-inv" href="{link(cur, T["lang"], "contact", frag="#request")}">{h(H["btn2"])}</a>
    </div>
  </div>
  {caps}
  <div class="hero__rail" aria-hidden="true"><span id="frameNow" dir="ltr">001</span><div class="track"><i id="railFill"></i></div><span dir="ltr">190</span></div>
  <div class="hero__hint" aria-hidden="true">{h(T["common"]["scroll"])}<i></i></div>
</section>
</div>

<section class="section light" id="about"><div class="wrap intro">
  <div><span class="eyebrow rv">{h(In["eyebrow"])}</span><h2 class="h2 rv rv-d1">{In["title"]}</h2><p class="lead rv rv-d2">{h(In["text"])}</p>
  <a class="link rv rv-d3" href="{link(cur, T["lang"], "about")}">{h(In["link"])} {ARROW}</a></div>
  <ul class="focus rv rv-d2">{focus}</ul>
</div></section>

<div class="ticker" aria-hidden="true"><div class="ticker__track">{ticker_items}{ticker_items}</div></div>

<section class="section dark" id="projects"><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow rv">{h(Se["eyebrow"])}</span><h2 class="h2 rv rv-d1">{Se["title"]}</h2></div>
  <div><p class="lead rv rv-d2">{h(Se["text"])}</p></div></div>
  {cat_tiles(T, cur)}
  {status_legend(T)}
  <p class="note rv">{h(Se["note"])}</p>
  <p style="margin-top:40px" class="rv"><a class="link" href="{link(cur, T["lang"], "projects")}">{h(Se["btn"])} {ARROW}</a></p>
</div></section>

{sec_services_grid(T, cur)}
{sec_packages(T, cur)}
{sec_why(T, cur)}
{sec_process(T, cur)}

<section class="section dark" id="international"><div class="wrap intl">
  <div><span class="eyebrow rv">{h(IH["eyebrow"])}</span><h2 class="h2 rv rv-d1">{IH["title"]}</h2><p class="lead rv rv-d2">{h(IH["text"])}</p>
  <a class="btn btn--ghost-inv rv rv-d3" href="{link(cur, T["lang"], "intl")}">{h(IH["btn"])} {ARROW}</a></div>
  <div class="cities">{cities}</div>
</div></section>

{sec_cta(T, cur)}'''
    scripts = ('<script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/gsap.min.js" defer></script>\n'
               '<script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/ScrollTrigger.min.js" defer></script>\n')
    t, d = T["meta"]["home"]
    return cur, page(T, cur, "home", t, d, alt_paths_for("home"), body, home=True, scripts=scripts)

def build_about(T):
    cur = url_of(T["lang"], "about") + "index.html"
    A = T["about"]
    def area(lst): return "".join(f"<li><b>{h(t)}</b><span>{h(d)}</span></li>" for t, d in lst)
    pillars = ""
    for i, (name, sub, text) in enumerate(A["philo"]):
        key = ["identity", "functionality", "materiality", "atmosphere"][i]
        pillars += f'''<article class="pillar rv rv-d{i+1}">{media(cur, "philosophy-" + key, name, tone=["t4","t2","t6","t3"][i])}
<small>{i+1:02d}{(" — " + h(sub)) if sub else ""}</small><h3>{h(name)}</h3><p>{h(text)}</p></article>'''
    body = banner(T, cur, A["eyebrow"], A["title"], A["sub"], "about") + f'''
<section class="section light"><div class="wrap about-split">
  <div><p class="lead rv">{h(A["p1"])}</p><p class="lead rv rv-d1">{h(A["p2"])}</p></div>
  <div class="areas">
    <div class="rv rv-d1"><h3>{h(A["areas_title_1"])}</h3><ul>{area(A["areas_1"])}</ul></div>
    <div class="rv rv-d2"><h3>{h(A["areas_title_2"])}</h3><ul>{area(A["areas_2"])}</ul></div>
  </div>
</div></section>
<section class="section beige" id="philosophy"><div class="wrap">
  <div class="sec-head single"><div><span class="eyebrow rv">{h(A["philo_eyebrow"])}</span><h2 class="h2 rv rv-d1">{A["philo_title"]}</h2></div></div>
  <div class="philo">{pillars}</div>
</div></section>
{sec_why(T, cur)}
{sec_cta(T, cur, "light")}'''
    t, d = T["meta"]["about"]
    ld = crumb_ld(T, [(T["nav"]["home"], url_of(T["lang"], "home")), (T["nav"]["about"], url_of(T["lang"], "about"))])
    return cur, page(T, cur, "about", t, d, alt_paths_for("about"), body, extra_ld=ld)

def build_services(T):
    cur = url_of(T["lang"], "services") + "index.html"
    S, SP = T["services"], T["services_page"]
    rows = ""
    for i, (key, name, text, bullets) in enumerate(S["items"], 1):
        lis = "".join(f"<li>{h(b)}</li>" for b in bullets)
        rows += f'''<article class="svc-row" id="{key}">
  <div class="rv">{media(cur, "service-" + key, name, "media--wide", "t" + str((i % 5) + 2))}</div>
  <div class="rv rv-d1"><span class="svc__n">{i:02d} —</span><h2 class="h2">{h(name)}</h2><p class="lead">{h(text)}</p><ul>{lis}</ul>
  <p style="margin-top:28px"><a class="link" href="{link(cur, T["lang"], "contact", query="?service=" + key, frag="#request")}">{h(SP["cta_service"])} {ARROW}</a></p></div>
</article>'''
    body = banner(T, cur, S["eyebrow"], SP["title"], SP["sub"], "services") + f'''
<section class="section light"><div class="wrap svc-rows">{rows}</div></section>
{sec_packages(T, cur)}
{sec_process(T, cur)}
{sec_cta(T, cur, "stone")}'''
    t, d = T["meta"]["services"]
    ld = crumb_ld(T, [(T["nav"]["home"], url_of(T["lang"], "home")), (T["nav"]["services"], url_of(T["lang"], "services"))])
    ld.append({"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "item": {"@type": "Service", "name": plain(s[1]), "description": plain(s[2]), "provider": {"@id": SITE_URL + "/#studio"}}}
        for i, s in enumerate(S["items"])]})
    return cur, page(T, cur, "services", t, d, alt_paths_for("services"), body, extra_ld=ld)

def status_label(T, st):
    return T["common"]["status_" + st]

# ---------------------------------------------------------------- portfolyo (projeler) galerisi
# Kaynak: _src/projects.py — her proje bir kart + kendi detay sayfası.
PROJ_IMG = os.path.join(OUT, "assets", "img", "projects")
STATUSES = ("done", "progress", "concept")

def proj_img(p, f):
    """(ızgara görseli, tam ekran görseli, genişlik, yükseklik)"""
    stem, ext = os.path.splitext(f)
    d = os.path.join(PROJ_IMG, p["slug"])
    lg = stem + "-lg" + ext if os.path.exists(os.path.join(d, stem + "-lg" + ext)) else f
    w = hgt = None
    try:
        from PIL import Image
        with Image.open(os.path.join(d, f)) as im:
            w, hgt = im.size
    except Exception:
        pass
    return f, lg, w, hgt

def fact(T, v):
    return v if v else T["project"]["tba"]

def pf_rows(n):
    """Kartları sıralara böler: 3'lü (büyük + iki küçük) ve 2'li (geniş + dar) düzenler."""
    rows, i = [], 0
    while i < n:
        rem = n - i
        k = 2 if rem in (2, 4) else (1 if rem == 1 else 3)
        rows.append(k)
        i += k
    return rows

PF_ARROW = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'

def pf_card(T, cur, p, j):
    L, PR = p[T["lang"]], T["project"]
    r = rel_root(cur)
    src, _lg, w, hgt = proj_img(p, p["images"][0])
    dims = f' width="{w}" height="{hgt}"' if w else ""
    st = p["status"]
    return (f'<a class="pf-item" href="{link(cur, T["lang"], "projects", p["slug"])}" data-status="{st}" style="--d:{j * 0.14:.2f}s">'
            f'<span class="pf-img"><img src="{r}assets/img/projects/{p["slug"]}/{src}" alt="{a(L["name"])}" loading="lazy" decoding="async"{dims}></span>'
            f'<span class="pf-badge pf-badge--{st}"><i class="dot dot--{st}"></i>{h(status_label(T, st))}</span>'
            f'<span class="pf-cap"><span class="pf-cap__txt"><span class="pf-cap__t">{h(L["name"])}</span>'
            f'<span class="pf-cap__s">{h(PR["view"])}</span></span>'
            f'<span class="pf-cap__i" aria-hidden="true">{PF_ARROW}</span></span></a>')

def sec_portfolio(T, cur):
    P = T["projects_page"]
    by = [(k, n, [p for p in PROJECTS if p["category"] == k]) for k, n in T["cats"]]
    by = [c for c in by if c[2]]
    if not by:
        return ""
    total = len(PROJECTS)
    chips = f'<button type="button" data-value="all" aria-pressed="true">{h(P["pf_all"])} <sup dir="ltr">{total}</sup></button>' + "".join(
        f'<button type="button" data-value="{k}" aria-pressed="false">{h(n)} <sup dir="ltr">{len(ps)}</sup></button>' for k, n, ps in by)
    sc = {s: sum(1 for p in PROJECTS if p["status"] == s) for s in STATUSES}
    schips = f'<button type="button" data-value="all" aria-pressed="true">{h(P["pf_status_all"])}</button>' + "".join(
        f'<button type="button" data-value="{s}" aria-pressed="false"><i class="dot dot--{s}"></i>{h(status_label(T, s))} <sup dir="ltr">{sc[s]}</sup></button>' for s in STATUSES)
    blocks = ""
    for ci, (k, name, ps) in enumerate(by, 1):
        rows, idx = "", 0
        for ri, size in enumerate(pf_rows(len(ps))):
            items = []
            for j in range(size):
                items.append(pf_card(T, cur, ps[idx], j))
                idx += 1
            inner = items[0] + '<span class="pf-stack">' + items[1] + items[2] + '</span>' if size == 3 else "".join(items)
            flip = " pf-row--flip" if (ri + ci) % 2 == 0 else ""
            rows += f'<div class="pf-row pf-row--{size}{flip}">{inner}</div>'
        blocks += (f'<section class="pf-cat" id="{k}" data-pf-cat="{k}" aria-labelledby="pf-h-{k}">'
                   f'<header class="pf-head"><span class="pf-head__n" dir="ltr">{ci:02d}</span><h3 class="pf-head__t" id="pf-h-{k}">{h(name)}</h3>'
                   f'<i class="pf-head__line" aria-hidden="true"></i><span class="pf-head__c">{h(P["pf_count"].format(n=len(ps)))}</span></header>'
                   f'<div class="pf-rows">{rows}</div></section>')
    return f'''<section class="section dark pf" id="portfolio"><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow rv">{h(P["pf_eyebrow"])}</span><h2 class="h2 rv rv-d1">{P["pf_title"]}</h2></div>
  <div><p class="lead rv rv-d2">{h(P["pf_text"])}</p></div></div>
  <div class="pf-bar">
    <div class="filters pf-filters" data-pf-filter role="group" aria-label="{a(P["filter_cat"])}">{chips}</div>
    <div class="filters pf-filters pf-filters--status" data-pf-status role="group" aria-label="{a(P["filter_status"])}">{schips}</div>
  </div>
  <div class="pf-list">{blocks}</div>
  <p class="pf-empty" data-pf-empty hidden>{h(P["none_match"])}</p>
  <div class="pf-legend rv"><span class="eyebrow">{h(P["legend"])}</span>{status_legend(T)}<p class="note">{h(P["legend_text"])}</p></div>
</div></section>'''

def build_projects(T):
    cur = url_of(T["lang"], "projects") + "index.html"
    P = T["projects_page"]
    if PROJECTS:
        main = sec_portfolio(T, cur)
    else:
        main = f'''<section class="section light"><div class="wrap">
<div class="empty rv"><div class="empty__mark"><img src="{rel_root(cur)}assets/img/logo-emblem.png" alt=""></div>
<div><h2 class="h3">{h(P["empty_title"])}</h2><p class="muted">{h(P["empty_text"])}</p>
<p style="margin-top:24px"><a class="btn btn--dark" href="{link(cur, T["lang"], "contact", frag="#request")}">{h(P["empty_btn"])} {ARROW}</a></p></div></div>
<div style="margin-top:56px">{cat_ids(T)}</div>
</div></section>'''
    body = banner(T, cur, T["nav"]["projects"], P["title"], P["sub"], "projects") + f'''
{main}
{sec_cta(T, cur)}'''
    t, d = T["meta"]["projects"]
    ld = crumb_ld(T, [(T["nav"]["home"], url_of(T["lang"], "home")), (T["nav"]["projects"], url_of(T["lang"], "projects"))])
    if PROJECTS:
        ld = ld + [{"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": p[T["lang"]]["name"], "url": SITE_URL + "/" + url_of(T["lang"], "projects", p["slug"])}
            for i, p in enumerate(PROJECTS)]}]
    return cur, page(T, cur, "projects", t, d, alt_paths_for("projects"), body, extra_ld=ld)

def cat_ids(T):
    """Proje yokken kategori bağlantılarının (#luxury-villas vb.) bir hedefi olsun diye kategori listesi."""
    out = "".join(f'<li id="{k}" class="rv"><b>{i:02d}</b><span>{h(n)} — {h(T["common"]["coming"])}</span></li>' for i, (k, n) in enumerate(T["cats"], 1))
    return f'<ul class="focus">{out}</ul>'

def build_project_detail(T, p):
    cur = url_of(T["lang"], "projects", p["slug"]) + "index.html"
    L, PR = p[T["lang"]], T["project"]
    cats = dict(T["cats"])
    st = p["status"]
    base = f'{rel_root(cur)}assets/img/projects/{p["slug"]}/'
    imgs = [proj_img(p, f) for f in p.get("images", [])]
    hero = ""
    if imgs:
        src, lg, w, hgt = imgs[0]
        dims = f' width="{w}" height="{hgt}"' if w else ""
        hero = (f'<a class="pd-hero" href="{base}{lg}" data-lightbox="pd" data-caption="{a(L["name"])}" aria-label="{a(PR["open"])}">'
                f'<img src="{base}{src}" alt="{a(L["name"])}" decoding="async" fetchpriority="high"{dims}>'
                f'<span class="pd-hero__badge pf-badge pf-badge--{st}"><i class="dot dot--{st}"></i>{h(status_label(T, st))}</span></a>')
    more = "".join(f'<a href="{base}{lg}" data-lightbox="pd" data-caption="{a(L["name"])}" aria-label="{a(PR["open"])}"><img src="{base}{src}" alt="{a(L["name"])} — {i}" loading="lazy" decoding="async"></a>'
                   for i, (src, lg, _w, _h) in enumerate(imgs[1:], 2))
    gallery = f'<h2 class="h3" style="margin-top:80px">{h(PR["gallery"])}</h2><div class="gallery">{more}</div>' if more else ""
    mats = "".join(f"<li>{h(m)}</li>" for m in L.get("materials", []))
    loc = fact(T, L.get("location"))
    area = p.get("area")
    facts = f'''<dl class="pd-facts rv">
<div><dt>{h(PR["location"])}</dt><dd>{h(loc)}</dd></div>
<div><dt>{h(PR["category"])}</dt><dd>{h(cats.get(p["category"], ""))}</dd></div>
<div><dt>{h(PR["area"])} <span class="unit">({"م²" if T["lang"] == "ar" else "m²"})</span></dt><dd{' dir="ltr"' if area else ''}>{h(fact(T, area))}</dd></div>
<div><dt>{h(PR["status"])}</dt><dd><i class="dot dot--{st}"></i> {h(status_label(T, st))}</dd></div></dl>'''
    # aynı kategoride önceki / sonraki proje
    same = [q for q in PROJECTS if q["category"] == p["category"]]
    i = same.index(p)
    nav = ""
    if len(same) > 1:
        pv, nx = same[i - 1], same[(i + 1) % len(same)]
        la, ra = ("→", "←") if T["lang"] == "ar" else ("←", "→")
        nav = f'''<nav class="pd-nav" aria-label="{a(PR["back"])}">
  <a class="pd-nav__a" href="{link(cur, T["lang"], "projects", pv["slug"])}"><small>{la} {h(PR["prev"])}</small><span>{h(pv[T["lang"]]["name"])}</span></a>
  <a class="pd-nav__a pd-nav__a--next" href="{link(cur, T["lang"], "projects", nx["slug"])}"><small>{h(PR["next"])} {ra}</small><span>{h(nx[T["lang"]]["name"])}</span></a>
</nav>'''
    body = f'''<section class="banner banner--pd"><div class="wrap">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="{link(cur, T["lang"], "home")}">{h(T["nav"]["home"])}</a><span aria-hidden="true">/</span><a href="{link(cur, T["lang"], "projects")}">{h(T["nav"]["projects"])}</a><span aria-hidden="true">/</span><a href="{link(cur, T["lang"], "projects", frag="#" + p["category"])}">{h(cats.get(p["category"], ""))}</a></nav>
  <span class="eyebrow rv"><i class="dot dot--{st}"></i> {h(status_label(T, st))} · {h(cats.get(p["category"], ""))}</span>
  <h1 class="h1 rv rv-d1">{h(L["name"])}</h1>
  <p class="pd-note pd-note--{st} rv rv-d2">{h(PR["note_" + st])}</p>
</div></section>
<section class="section light pd"><div class="wrap">
  {hero}
  {facts}
  <div class="pd-body">
    <div class="rv"><h2>{h(PR["concept"])}</h2><p class="lead">{h(L.get("concept", ""))}</p><h2 style="margin-top:36px">{h(PR["scope"])}</h2><p class="muted">{h(L.get("scope", ""))}</p></div>
    <div class="rv rv-d1"><h2>{h(PR["materials"])}</h2><ul>{mats}</ul></div>
  </div>
  {gallery}
  {nav}
  <p style="margin-top:56px"><a class="link" href="{link(cur, T["lang"], "projects", frag="#" + p["category"])}">{h(PR["back"])} {ARROW}</a></p>
</div></section>
{sec_cta(T, cur)}'''
    title = f'{L["name"]} — {cats.get(p["category"], "")} | Architalia Design'
    desc = f'{status_label(T, st)} · {cats.get(p["category"], "")}. {L.get("concept", "")}'
    if len(desc) > 158:
        desc = desc[:155].rsplit(" ", 1)[0] + "…"
    ld = crumb_ld(T, [(T["nav"]["home"], url_of(T["lang"], "home")), (T["nav"]["projects"], url_of(T["lang"], "projects")),
                      (L["name"], url_of(T["lang"], "projects", p["slug"]))])
    ld = ld + [{"@context": "https://schema.org", "@type": "CreativeWork", "name": L["name"], "genre": plain(cats.get(p["category"], "")),
                "creativeWorkStatus": plain(status_label(T, st)), "description": L.get("concept", ""),
                "image": SITE_URL + "/assets/img/projects/" + p["slug"] + "/" + p["images"][0] if p.get("images") else None,
                "creator": {"@id": SITE_URL + "/#studio"}, "inLanguage": T["lang"]}]
    return cur, page(T, cur, "projects", title, desc, alt_paths_for("projects", p["slug"]), body, extra_ld=ld)

def build_intl(T):
    cur = url_of(T["lang"], "intl") + "index.html"
    X = T["intl"]
    locs = "".join(f'''<article class="loc rv rv-d{i+1}">{media(cur, "location-" + k, n, tone=["t6","t4","t2","t5"][i])}
<small>{h(c)}</small><h3>{h(n)}</h3><p>{h(d)}</p></article>''' for i, (k, c, n, d) in enumerate(X["locs"]))
    sectors = "".join(f'<div class="sector rv rv-d{i+1}"><h3>{h(t)}</h3><p>{h(d)}</p></div>' for i, (t, d) in enumerate(X["sectors"]))
    countries = "".join(f"<li><b>{h(n)}</b><span>{h(d)}</span></li>" for n, d in X["countries"])
    partners = "".join(f'<div class="partner rv rv-d{i%5+1}">{PARTNER_ICONS[i]}<h3>{h(t)}</h3><p>{h(d)}</p></div>' for i, (t, d) in enumerate(X["partners"]))
    title = f'<bdi dir="ltr">{h(X["title_1"])}</bdi> <span><bdi dir="ltr">{h(X["title_2"])}</bdi></span>'
    body = banner(T, cur, X["eyebrow"], title, X["sub"], "intl", "banner--intl") + f'''
<section class="section light"><div class="wrap">
  <div class="sec-head single"><div><span class="eyebrow rv">{h(X["loc_eyebrow"])}</span><h2 class="h2 rv rv-d1">{X["loc_title"]}</h2></div></div>
  <div class="loc-grid">{locs}</div>
</div></section>
<section class="section dark"><div class="wrap">
  <div class="sec-head single"><div><span class="eyebrow rv">{h(X["sec_eyebrow"])}</span><h2 class="h2 rv rv-d1">{X["sec_title"]}</h2></div></div>
  <div class="sectors">{sectors}</div>
</div></section>
<section class="section beige"><div class="wrap supply">
  <div><span class="eyebrow rv">{h(X["sup_eyebrow"])}</span><h2 class="h2 rv rv-d1" style="margin:20px 0 22px">{X["sup_title"]}</h2><p class="lead rv rv-d2">{h(X["sup_text"])}</p></div>
  <ul class="countries rv rv-d2">{countries}</ul>
</div></section>
<section class="section light" id="partner"><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow rv">{h(X["col_eyebrow"])}</span><h2 class="h2 rv rv-d1">{X["col_title"]}</h2></div><div><p class="lead rv rv-d2">{h(X["col_text"])}</p></div></div>
  <div class="partners">{partners}</div>
  <div class="partner-cta rv"><h2 class="h3">{X["cta_title"]}</h2>
  <a class="btn btn--solid" href="{link(cur, T["lang"], "contact", query="?type=partnership", frag="#request")}">{h(X["cta_btn"])} {ARROW}</a></div>
</div></section>'''
    t, d = T["meta"]["intl"]
    ld = crumb_ld(T, [(T["nav"]["home"], url_of(T["lang"], "home")), (T["nav"]["intl"], url_of(T["lang"], "intl"))])
    return cur, page(T, cur, "intl", t, d, alt_paths_for("intl"), body, extra_ld=ld)

def build_contact(T):
    cur = url_of(T["lang"], "contact") + "index.html"
    C = T["contact"]; F = C["f"]; ENC = EN["contact"]
    thanks = "/" + url_of(T["lang"], "thanks")
    def opt(value, label, key=""): return f'<option value="{a(value)}"{f" data-key={chr(34)}{key}{chr(34)}" if key else ""}>{h(label)}</option>'
    choose = f'<option value="">{h(F["choose"])}</option>'
    cat_opts = choose + "".join(opt(EN["cats"][i][1], n, k) for i, (k, n) in enumerate(T["cats"])) + opt(ENC["cat_other"], C["cat_other"], "other-cat")
    svc_opts = choose + "".join(opt(EN["services"]["items"][i][1], s[1], s[0]) for i, s in enumerate(T["services"]["items"]))
    svc_opts += "".join(opt("Package: " + EN["packages"]["items"][i][1], T["packages"]["tier"] + ": " + p[1], p[0]) for i, p in enumerate(T["packages"]["items"]))
    svc_opts += "".join(opt(ENC["svc_extra"][i][1], lbl, k) for i, (k, lbl) in enumerate(C["svc_extra"]))
    bud_opts = choose + "".join(opt(ENC["budgets"][i], b) for i, b in enumerate(C["budgets"]))
    req = '<i aria-hidden="true">*</i>'
    info = "".join(f"<li><small>{h(k)}</small><div>{h(v)}</div></li>" for k, v in C["info"])
    info += f'<li><small>{h(C["wa_label"])}</small><div><a href="https://wa.me/{WHATSAPP}" target="_blank" rel="noopener"><span dir="ltr">{PHONE_DISPLAY}</span></a></div></li>'
    lang_hidden = f'<input type="hidden" name="language" value="{T["lang"].upper()}">'
    body = banner(T, cur, C["eyebrow"], C["title"], C["sub"], "contact") + f'''
<section class="section light" id="request"><div class="wrap contact-grid">
  <aside><ul class="cinfo rv">{info}</ul></aside>
  <div class="rv rv-d1">
    <div class="tabs" role="tablist">
      <button type="button" role="tab" id="tab-req" aria-controls="panel-req" aria-selected="true">{h(C["tab1"])}</button>
      <button type="button" role="tab" id="tab-quick" aria-controls="panel-quick" aria-selected="false" tabindex="-1">{h(C["tab2"])}</button>
    </div>
    <form class="form" id="panel-req" role="tabpanel" aria-labelledby="tab-req" name="project-request" method="POST" action="{thanks}"
      data-netlify="true" netlify-honeypot="bot-field" enctype="multipart/form-data" data-validate
      data-msg-required="{a(F["required"])}" data-msg-size="{a(F["size"])}" novalidate>
      <input type="hidden" name="form-name" value="project-request">{lang_hidden}
      <p class="hp"><label>Leave empty <input name="bot-field" tabindex="-1" autocomplete="off"></label></p>
      <div class="field"><label for="pr-name">{h(F["name"])} {req}</label><input id="pr-name" name="name" autocomplete="name" required></div>
      <div class="field"><label for="pr-company">{h(F["company"])}</label><input id="pr-company" name="company" autocomplete="organization"></div>
      <div class="field"><label for="pr-email">{h(F["email"])} {req}</label><input id="pr-email" name="email" type="email" autocomplete="email" required dir="ltr"></div>
      <div class="field"><label for="pr-phone">{h(F["phone"])} {req}</label><input id="pr-phone" name="phone" type="tel" autocomplete="tel" required dir="ltr"></div>
      <div class="field"><label for="pr-location">{h(F["location"])} {req}</label><input id="pr-location" name="location" autocomplete="address-level2" required></div>
      <div class="field"><label for="pr-category">{h(F["category"])} {req}</label><select id="pr-category" name="category" required>{cat_opts}</select></div>
      <div class="field"><label for="pr-area">{h(F["area"])}</label><input id="pr-area" name="area" inputmode="numeric" dir="ltr"></div>
      <div class="field"><label for="pr-service">{h(F["service"])} {req}</label><select id="pr-service" name="service" required>{svc_opts}</select></div>
      <div class="field full"><label for="pr-budget">{h(F["budget"])}</label><select id="pr-budget" name="budget">{bud_opts}</select></div>
      <div class="field full"><label for="pr-message">{h(F["message"])} {req}</label><textarea id="pr-message" name="message" required></textarea></div>
      <div class="field full"><label for="pr-file">{h(F["file"])} <span class="hint">({h(F["optional"])})</span></label><input id="pr-file" name="file" type="file" accept=".pdf,.jpg,.jpeg,.png,.dwg,.zip"><span class="hint">{h(F["file_hint"])}</span></div>
      <label class="consent"><input type="checkbox" name="consent" value="yes" required> <span>{h(F["consent"])}</span></label>
      <div class="form-foot"><p class="form-msg" role="alert"></p><button class="btn btn--dark" type="submit">{h(F["submit"])} {ARROW}</button></div>
    </form>
    <form class="form" id="panel-quick" role="tabpanel" aria-labelledby="tab-quick" name="quick-contact" method="POST" action="{thanks}"
      data-netlify="true" netlify-honeypot="bot-field" data-validate data-msg-required="{a(F["required"])}" data-msg-size="{a(F["size"])}" novalidate hidden>
      <input type="hidden" name="form-name" value="quick-contact">{lang_hidden}
      <p class="hp"><label>Leave empty <input name="bot-field" tabindex="-1" autocomplete="off"></label></p>
      <div class="field"><label for="qc-name">{h(F["name"])} {req}</label><input id="qc-name" name="name" autocomplete="name" required></div>
      <div class="field"><label for="qc-email">{h(F["email"])} {req}</label><input id="qc-email" name="email" type="email" autocomplete="email" required dir="ltr"></div>
      <div class="field full"><label for="qc-phone">{h(F["phone"])} <span class="hint">({h(F["optional"])})</span></label><input id="qc-phone" name="phone" type="tel" autocomplete="tel" dir="ltr"></div>
      <div class="field full"><label for="qc-message">{h(F["quick_message"])} {req}</label><textarea id="qc-message" name="message" required></textarea></div>
      <label class="consent"><input type="checkbox" name="consent" value="yes" required> <span>{h(F["consent"])}</span></label>
      <div class="form-foot"><p class="form-msg" role="alert"></p><button class="btn btn--dark" type="submit">{h(F["submit_quick"])} {ARROW}</button></div>
    </form>
  </div>
</div></section>'''
    t, d = T["meta"]["contact"]
    ld = crumb_ld(T, [(T["nav"]["home"], url_of(T["lang"], "home")), (T["nav"]["contact"], url_of(T["lang"], "contact"))])
    return cur, page(T, cur, "contact", t, d, alt_paths_for("contact"), body, extra_ld=ld)

def build_thanks(T):
    cur = url_of(T["lang"], "thanks") + "index.html"
    X = T["thanks"]
    body = banner(T, cur, T["nav"]["contact"], X["title"], X["text"]) + f'''
<section class="section light"><div class="wrap btn-row">
  <a class="btn btn--dark" href="{link(cur, T["lang"], "home")}">{h(X["btn"])} {ARROW}</a>
  <a class="btn" href="https://wa.me/{WHATSAPP}" target="_blank" rel="noopener">WhatsApp</a>
</div></section>'''
    t, d = T["meta"]["thanks"]
    return cur, page(T, cur, "thanks", t, d, alt_paths_for("thanks"), body, noindex=True)

def build_404():
    T = EN; cur = "404.html"
    X = T["notfound"]
    langs = " · ".join(f'<a class="link" href="{url_of(L["lang"], "home")}index.html">{h(L["notfound"]["btn"])}</a>' for L in LANGS)
    body = banner(T, cur, "404", X["title"], X["text"]) + f'<section class="section light"><div class="wrap btn-row">{langs}</div></section>'
    t, d = T["meta"]["404"]
    html_ = page(T, cur, "home", t, d, alt_paths_for("home"), body, noindex=True)
    # 404 kök dışındaki yollarda da açılabildiği için mutlak yollar kullan
    html_ = html_.replace('data-root=""', 'data-root="/"').replace('href="assets/', 'href="/assets/').replace('src="assets/', 'src="/assets/')
    for L in LANGS:
        for k, p in PAGES.items():
            html_ = html_.replace(f'href="{PREFIX[L["lang"]]}{p}index.html', f'href="/{PREFIX[L["lang"]]}{p}')
    return cur, html_

# ---------------------------------------------------------------- yaz
def write(path, content):
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)

def main():
    # eski üretilmiş sayfaları temizle (assets korunur)
    for L in LANGS:
        for p in PAGES.values():
            d = os.path.join(OUT, PREFIX[L["lang"]], p)
            idx = os.path.join(d, "index.html")
            if os.path.exists(idx): os.remove(idx)
        pd = os.path.join(OUT, PREFIX[L["lang"]], "projects")
        if os.path.isdir(pd):
            for name in os.listdir(pd):
                sub = os.path.join(pd, name)
                if os.path.isdir(sub): shutil.rmtree(sub)
    urls = []
    for T in LANGS:
        for fn in (build_home, build_about, build_services, build_projects, build_intl, build_contact, build_thanks):
            path, content = fn(T); write(path, content)
        for p in PROJECTS:
            path, content = build_project_detail(T, p); write(path, content)
    path, content = build_404(); write(path, content)

    # sitemap + robots
    today = datetime.date.today().isoformat()
    entries = []
    keys = [k for k in PAGES if k != "thanks"]
    groups = [(k, None) for k in keys] + [("projects", p["slug"]) for p in PROJECTS]
    for k, slug in groups:
        alts = alt_paths_for(k, slug)
        links = "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{SITE_URL}/{p}"/>' for l, p in alts.items())
        links += f'<xhtml:link rel="alternate" hreflang="x-default" href="{SITE_URL}/{alts["en"]}"/>'
        for l, p in alts.items():
            pr = "1.0" if k == "home" else ("0.9" if k in ("intl", "services", "projects") else "0.7")
            entries.append(f"<url><loc>{SITE_URL}/{p}</loc><lastmod>{today}</lastmod><priority>{pr}</priority>{links}</url>")
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "\n".join(entries) + "\n</urlset>\n")
    write("robots.txt", f"User-agent: *\nAllow: /\nDisallow: /thanks/\nDisallow: /tr/thanks/\nDisallow: /ar/thanks/\n\nSitemap: {SITE_URL}/sitemap.xml\n")
    print(f"OK — {len(LANGS)} dil, {len(PROJECTS)} proje, site: {SITE_URL}")

if __name__ == "__main__":
    main()
