#!/usr/bin/env python3
"""Builds gibplay.com's static pages (standard library only).

Page bodies live in src/pages/. This script wraps each one in the shared
<head>, header and footer, fills in the release call to action from
config/release.json, and writes plain HTML to the published routes
(/, /tr/, /Bitz/, /Bitz/tr/, /Bitz/support/, /Bitz/privacy/, /404.html) plus
sitemap.xml. GitHub Pages then serves those files as they are.

Usage: python3 tools/build.py
"""
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://gibplay.com"
EMAIL = "info@gibplay.com"
YEAR = "2026"
RELEASE = json.loads((ROOT / "config/release.json").read_text())
if RELEASE["status"] != "available":
    raise SystemExit("config/release.json: the only supported status is 'available' (docs/RELEASE_BUTTON.md).")
# Apple's badges share a height of 40; the Turkish wording is wider.
BADGE_WIDTH = {"en": 120, "tr": 151}
ASSET_VERSION = "12"
# The studio homepage has its own version, so homepage-only changes never touch the Bitz pages.
STUDIO_ASSET_VERSION = "s18"

PAGES = [
    {"src": "home.en.html", "out": "index.html", "path": "/", "lang": "en", "section": "home", "scripts": ["hero"],
     "alternates": {"en": "/", "tr": "/tr/"}, "theme": "studio",
     "title": "GibPlay Studios: thoughtful games, distinctive worlds",
     "description": "GibPlay Studios is an independent game studio designing and building original games for iPhone, iPad and Android."},
    {"src": "home.tr.html", "out": "tr/index.html", "path": "/tr/", "lang": "tr", "section": "home", "scripts": ["hero"],
     "alternates": {"en": "/", "tr": "/tr/"}, "theme": "studio",
     "title": "GibPlay Studios: özenli oyunlar, kendine özgü dünyalar",
     "description": "GibPlay Studios, iPhone, iPad ve Android için özgün oyunlar tasarlayıp geliştiren bağımsız bir oyun stüdyosu."},
    {"src": "bitz.en.html", "out": "Bitz/index.html", "path": "/Bitz/", "lang": "en", "section": "bitz",
     "alternates": {"en": "/Bitz/", "tr": "/Bitz/tr/"}, "icon": "bitz", "scripts": ["stage", "carousel"],
     "title": "Bitz: a pixel cat for iPhone and iPad",
     "description": "Bitz is a tiny pixel cat who moves into your iPhone and iPad. Free to download on the App Store, with optional in-app purchases. Coming soon to Google Play."},
    {"src": "bitz.tr.html", "out": "Bitz/tr/index.html", "path": "/Bitz/tr/", "lang": "tr", "section": "bitz",
     "alternates": {"en": "/Bitz/", "tr": "/Bitz/tr/"}, "icon": "bitz", "scripts": ["stage", "carousel"],
     "title": "Bitz: iPhone ve iPad için piksel kedi",
     "description": "Bitz, iPhone ve iPad'ine taşınan minik bir piksel kedi. App Store'dan ücretsiz indir; uygulama içi satın alımlar isteğe bağlı. Yakında Google Play'de."},
    {"src": "planet.en.html", "out": "PlanetTheory/index.html", "path": "/PlanetTheory/", "lang": "en", "section": "planet",
     "alternates": {"en": "/PlanetTheory/", "tr": "/PlanetTheory/tr/"}, "theme": "studio",
     "title": "Planet Theory: coming soon",
     "description": "Planet Theory by GibPlay Studios. Coming soon."},
    {"src": "planet.tr.html", "out": "PlanetTheory/tr/index.html", "path": "/PlanetTheory/tr/", "lang": "tr", "section": "planet",
     "alternates": {"en": "/PlanetTheory/", "tr": "/PlanetTheory/tr/"}, "theme": "studio",
     "title": "Planet Theory: yakında",
     "description": "GibPlay Studios'tan Planet Theory. Yakında."},
    {"src": "support.html", "out": "Bitz/support/index.html", "path": "/Bitz/support/", "lang": "en", "section": "support",
     "alternates": {"en": "/Bitz/support/", "tr": "/Bitz/support/#tr"}, "bilingual": True, "icon": "bitz",
     "title": "Bitz Support",
     "description": "Help and contact for Bitz: purchases, restoring packs, your cat's save, widgets, the Charging Room, Health and Nearby Friends. Türkçe destek de bu sayfada."},
    {"src": "privacy.html", "out": "Bitz/privacy/index.html", "path": "/Bitz/privacy/", "lang": "en", "section": "privacy",
     "alternates": {"en": "/Bitz/privacy/", "tr": "/Bitz/privacy/#tr"}, "bilingual": True, "icon": "bitz",
     "title": "Bitz Privacy Policy",
     "description": "How the Bitz app, its widgets and the Bitz web pages handle information. Türkçe gizlilik politikası da bu sayfada."},
    {"src": "404.html", "out": "404.html", "path": "/404.html", "lang": "en", "section": "404", "noindex": True,
     "alternates": {}, "scripts": ["notfound"],
     "title": "Page not found · GibPlay Studios",
     "description": "This page doesn't exist on gibplay.com."},
]

T = {
    "en": {
        "skip": "Skip to content", "home": "/", "bitz": "/Bitz/", "support": "/Bitz/support/", "privacy": "/Bitz/privacy/",
        "nav_label": "Main", "nav_bitz": "Bitz", "nav_support": "Support", "nav_privacy": "Privacy",
        "brand_label": "GibPlay Studios home",
        "footer_about": "An independent game studio making games for iPhone, iPad and Android.",
        "footer_game": "Games", "footer_contact": "Contact", "footer_language": "Language",
        "footer_support_text": "Questions about Bitz? Start with", "footer_support_link": "Bitz Support",
        "legal": "Apple, the Apple logo, iPhone and iPad are trademarks of Apple Inc., registered in the U.S. and other countries. "
                 "App Store is a service mark of Apple Inc., registered in the U.S. and other countries. iPadOS is a trademark of Apple Inc. "
                 "IOS is a trademark or registered trademark of Cisco in the U.S. and other countries and is used under license. "
                 "Google Play and Android are trademarks of Google LLC.",
        "footer_store": "Bitz on the App Store",
        "home_name": "Studio",
    },
    "tr": {
        "skip": "İçeriğe geç", "home": "/tr/", "bitz": "/Bitz/tr/", "support": "/Bitz/support/#tr", "privacy": "/Bitz/privacy/#tr",
        "nav_label": "Ana menü", "nav_bitz": "Bitz", "nav_support": "Destek", "nav_privacy": "Gizlilik",
        "brand_label": "GibPlay Studios ana sayfa",
        "footer_about": "iPhone, iPad ve Android için oyunlar yapan bağımsız bir oyun stüdyosu.",
        "footer_game": "Oyunlar", "footer_contact": "İletişim", "footer_language": "Dil",
        "footer_support_text": "Bitz hakkında bir sorun mu var? Önce şuraya bak:", "footer_support_link": "Bitz Destek",
        "legal": "Apple, Apple logosu, iPhone ve iPad, Apple Inc.'in ABD'de ve diğer ülkelerde tescilli ticari markalarıdır. "
                 "App Store, Apple Inc.'in ABD'de ve diğer ülkelerde tescilli hizmet markasıdır. iPadOS, Apple Inc.'in ticari markasıdır. "
                 "IOS, Cisco'nun ABD'de ve diğer ülkelerde ticari markası veya tescilli ticari markasıdır ve lisansla kullanılmaktadır. "
                 "Google Play ve Android, Google LLC'nin ticari markalarıdır.",
        "footer_store": "Bitz App Store'da",
        "home_name": "Stüdyo",
    },
}


def email_link(address=EMAIL, label=None):
    return f'<a href="mailto:{address}">{html.escape(label or address)}</a>'


def app_store_url(lang):
    """The listing in the storefront that matches the page's language."""
    return RELEASE["appStoreUrl"] if lang == "en" else RELEASE["appStoreUrlTr"]


def store_badge(lang):
    """Apple's official localized badge, unmodified (docs/RELEASE_BUTTON.md)."""
    badge = f"/assets/img/app-store-badge-{lang}.svg"
    if not (ROOT / badge.lstrip("/")).exists():
        raise SystemExit(f"{badge} is missing. Add Apple's official badge first (docs/RELEASE_BUTTON.md).")
    alt = "Download on the App Store" if lang == "en" else "App Store'dan İndirin"
    return (f'<a class="store-badge" href="{app_store_url(lang)}">'
            f'<img src="{badge}" alt="{alt}" width="{BADGE_WIDTH[lang]}" height="40"></a>')


def availability_note(lang):
    r = RELEASE
    if lang == "en":
        return f"Free to download, with optional in-app purchases. For {r['devices']} with {r['minimumOS']} or later. Coming soon to Google Play."
    return (f"Ücretsiz indirilir; uygulama içi satın alımlar isteğe bağlıdır. "
            f"{r['minimumOSTr']} ya da sonrası yüklü {r['devicesTr']} için. Yakında Google Play'de.")


def release_block(lang):
    """The download call to action on the Bitz pages."""
    return f'<div class="release">{store_badge(lang)}<p class="release-note">{availability_note(lang)}</p></div>'


def release_compact(lang):
    """The download call to action for game cards (the homepage)."""
    return f'{store_badge(lang)}<p class="game-status-note">{availability_note(lang)}</p>'


def release_short(lang):
    label = "Available on the App Store" if lang == "en" else "App Store'da yayında"
    soon = "Coming soon to Google Play" if lang == "en" else "Yakında Google Play'de"
    return f'<a href="{app_store_url(lang)}">{label}</a> <span class="sep" aria-hidden="true">·</span> {soon}'


PLANET_IMAGE = "/assets/planet-theory/planet-theory.jpg"
PLANET_SATELLITE = "/assets/planet-theory/satellite.png"
PLANET_IMAGE_MISSING = False


def planet_art(lang):
    """The Planet Theory card art (the game's app icon art), or a visible slot if the file is missing."""
    global PLANET_IMAGE_MISSING
    alt = ("A small green planet with lakes, two trees, a house and a golden ring with a satellite." if lang == "en"
           else "Gölleri, iki ağacı, bir evi ve uydulu altın halkası olan küçük yeşil bir gezegen.")
    if (ROOT / PLANET_IMAGE.lstrip("/")).exists() and (ROOT / PLANET_SATELLITE.lstrip("/")).exists():
        sat = f'<img src="{PLANET_SATELLITE}" alt="" width="900" height="900">'
        return (f'<div class="game-art soon-art"><div class="orbit">'
                f'<img src="{PLANET_IMAGE}" alt="{alt}" width="900" height="900">'
                f'<span class="sat sat-back" aria-hidden="true">{sat}</span>'
                f'<span class="sat sat-front" aria-hidden="true">{sat}</span></div></div>')
    PLANET_IMAGE_MISSING = True
    return (f'<!-- PLANET THEORY IMAGE MISSING: add {PLANET_IMAGE} (docs/PLANET_THEORY.md) -->'
            f'<div class="game-art soon-art soon-slot" data-pending-image><span>Planet Theory</span></div>')


def head(page):
    lang, t = page["lang"], T[page["lang"]]
    url = SITE + page["path"]
    bitz_icon = page.get("icon") == "bitz"
    studio = page.get("theme") == "studio"
    light_bg, dark_bg = ("#fdfbf8", "#fdfbf8") if studio else ("#f9efe1", "#211820")
    lines = [
        "<!doctype html>",
        f'<html lang="{lang}">',
        "<head>",
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        "<meta http-equiv=\"Content-Security-Policy\" content=\"default-src 'self'; img-src 'self'; "
        "style-src 'self'; script-src 'self'; font-src 'self'; connect-src 'self'; base-uri 'self'; "
        "form-action 'none'; object-src 'none'\">",
        '<meta name="referrer" content="strict-origin-when-cross-origin">',
        f"<title>{html.escape(page['title'])}</title>",
        f'<meta name="description" content="{html.escape(page["description"])}">',
        f'<meta name="color-scheme" content="{"light" if studio else "light dark"}">',
        f'<meta name="theme-color" content="{light_bg}" media="(prefers-color-scheme: light)">',
        f'<meta name="theme-color" content="{dark_bg}" media="(prefers-color-scheme: dark)">',
    ]
    if page.get("noindex"):
        lines.append('<meta name="robots" content="noindex">')
    else:
        lines.append(f'<link rel="canonical" href="{url}">')
        for alt_lang, alt_path in page["alternates"].items():
            if "#" in alt_path:
                continue  # one bilingual page: no separate alternate URL
            lines.append(f'<link rel="alternate" hreflang="{alt_lang}" href="{SITE + alt_path}">')
        if "en" in page["alternates"] and "#" not in page["alternates"].get("tr", ""):
            lines.append(f'<link rel="alternate" hreflang="x-default" href="{SITE + page["alternates"]["en"]}">')
    og_image = SITE + "/assets/bitz/art/og-bitz.png"
    lines += [
        f'<meta property="og:type" content="website">',
        f'<meta property="og:site_name" content="GibPlay Studios">',
        f'<meta property="og:title" content="{html.escape(page["title"])}">',
        f'<meta property="og:description" content="{html.escape(page["description"])}">',
        f'<meta property="og:url" content="{url}">',
        f'<meta property="og:locale" content="{"en_US" if lang == "en" else "tr_TR"}">',
        f'<meta property="og:image" content="{og_image}">',
        '<meta property="og:image:width" content="1200">',
        '<meta property="og:image:height" content="630">',
        f'<meta property="og:image:alt" content="{"Bitz the pixel cat sitting on the rug in a cozy autumn living room" if lang == "en" else "Bitz adlı piksel kedi, sonbahar renklerindeki sıcacık salonda halının üstünde oturuyor"}">',
        '<meta name="twitter:card" content="summary_large_image">',
    ]
    if bitz_icon:
        lines += ['<link rel="icon" type="image/png" sizes="64x64" href="/assets/bitz/art/icon-64.png">',
                  '<link rel="apple-touch-icon" href="/assets/bitz/art/icon-192.png">']
    else:
        lines += ['<link rel="icon" href="/favicon.ico" sizes="32x32 48x48">',
                  '<link rel="icon" type="image/png" sizes="160x160" href="/assets/img/gibplay-logo-160.png">',
                  '<link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">']
    if page.get("theme") == "studio":
        lines.append(f'<link rel="stylesheet" href="/assets/css/studio.css?v={STUDIO_ASSET_VERSION}">')
    else:
        lines.append(f'<link rel="stylesheet" href="/assets/css/site.css?v={ASSET_VERSION}">')
    if page["section"] == "home" and lang == "en":
        lines.append('<script type="application/ld+json">' + json.dumps({
            "@context": "https://schema.org", "@type": "Organization", "name": "GibPlay Studios",
            "url": SITE + "/", "logo": SITE + "/assets/img/gibplay-logo-512.png", "email": EMAIL,
        }) + "</script>")
    lines.append(f'<script src="/assets/js/header.js?v={ASSET_VERSION}"></script>')
    for script in page.get("scripts", []):
        if script == "stage":
            lines.append(f'<script src="/assets/bitz/art/stage.js?v={ASSET_VERSION}" defer></script>')
        lines.append(f'<script src="/assets/js/{script}.js?v={ASSET_VERSION}" defer></script>')

    theme = page.get("theme", "bitz")
    lines += ["</head>", f'<body class="theme-{theme} page-{page["section"]}">']
    return "\n".join(lines)


GLOBE_ICON = ('<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.8" '
              'stroke-linecap="round" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="9"/>'
              '<path d="M3.5 9h17M3.5 15h17M12 3c2.6 2.7 3.9 5.7 3.9 9s-1.3 6.3-3.9 9c-2.6-2.7-3.9-5.7-3.9-9S9.4 5.7 12 3z"/></svg>')
MENU_ICON = ('<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="2" '
             'stroke-linecap="round" aria-hidden="true" focusable="false"><path class="i-open" d="M4 7h16M4 12h16M4 17h16"/>'
             '<path class="i-close" d="M6 6l12 12M18 6 6 18"/></svg>')
CHECK_ICON = ('<svg class="check" viewBox="0 0 20 20" width="18" height="18" fill="none" stroke="currentColor" '
              'stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">'
              '<path d="M4.5 10.5l3.5 3.5 7.5-8"/></svg>')


def header(page):
    """Brand, main navigation, the globe language menu and the compact-menu button.
    Without JavaScript the links simply wrap and both languages stay visible as links;
    assets/js/header.js turns the globe and the menu button into disclosures."""
    lang, t = page["lang"], T[page["lang"]]
    section = page["section"]

    def link(key, label):
        current = ' aria-current="page"' if key == section else ""
        return f'<li><a href="{t[key]}"{current}>{label}</a></li>'

    if page.get("theme") == "studio":
        items = [("#games", "Games" if lang == "en" else "Oyunlar"), ("#about", "About" if lang == "en" else "Hakkında"),
                 ("#contact", "Contact" if lang == "en" else "İletişim")]
        base = "" if section == "home" else t["home"]
        nav_items = "\n        ".join(f'<li><a href="{base}{href}">{label}</a></li>' for href, label in items)
    else:
        nav_items = "\n        ".join([link('bitz', t['nav_bitz']), link('support', t['nav_support']), link('privacy', t['nav_privacy'])])

    lang_html = ""
    if page["alternates"]:
        # A bilingual page holds both languages: English from the top (#main), Turkish from #tr.
        hrefs = ({"en": "#main", "tr": "#tr"} if page.get("bilingual")
                 else {"en": page["alternates"]["en"], "tr": page["alternates"]["tr"]})
        current = {code: ' aria-current="true"' if code == lang else "" for code in ("en", "tr")}
        options = "\n          ".join(
            f'<li><a href="{hrefs[code]}" hreflang="{code}" lang="{code}" data-lang="{code}"{current[code]}>'
            f'<span>{name}</span>{CHECK_ICON}</a></li>'
            for code, name in (("en", "English"), ("tr", "Türkçe")))
        labels = {"en": "Language: English", "tr": "Dil: Türkçe"}
        bilingual = " data-bilingual" if page.get("bilingual") else ""
        lang_html = f"""<div class="lang-menu"{bilingual}>
        <button class="icon-btn lang-btn" type="button" aria-expanded="false" aria-controls="lang-list"
                aria-label="{labels[lang]}" data-label-en="{labels['en']}" data-label-tr="{labels['tr']}">{GLOBE_ICON}</button>
        <ul class="lang-list" id="lang-list">
          {options}
        </ul>
      </div>"""
    menu_label = "Menu" if lang == "en" else "Menü"
    return f"""<a class="skip" href="#main">{t['skip']}</a>
<header class="site-header">
  <div class="wrap header-row">
    <a class="brand" href="{t['home']}" aria-label="{t['brand_label']}">
      <img src="/assets/img/gibplay-logo-160.png" alt="" width="40" height="40">
      <span class="brand-name">GibPlay <span>Studios</span></span>
    </a>
    <div class="header-tools">
      <nav class="site-nav" id="site-nav" aria-label="{t['nav_label']}">
        <ul>
        {nav_items}
        </ul>
      </nav>
      {lang_html}
      <button class="icon-btn menu-btn" type="button" aria-expanded="false" aria-controls="site-nav" aria-label="{menu_label}">{MENU_ICON}</button>
    </div>
  </div>
</header>"""


def footer(page):
    lang, t = page["lang"], T[page["lang"]]
    other = "tr" if lang == "en" else "en"
    en_url = page["alternates"].get("en", "/")
    tr_url = page["alternates"].get("tr", "/tr/")
    return f"""<footer class="site-footer">
  <div class="wrap footer-grid">
    <div class="footer-brand">
      <a class="brand" href="{t['home']}" aria-label="{t['brand_label']}">
        <img src="/assets/img/gibplay-logo-160.png" alt="" width="40" height="40">
        <span class="brand-name">GibPlay <span>Studios</span></span>
      </a>
      <p>{t['footer_about']}</p>
    </div>
    <div>
      <h2 class="footer-title">{t['footer_game']}</h2>
      <ul class="footer-links">
        <li><a href="{t['bitz']}">{"Bitz, the pixel cat" if lang == "en" else "Bitz, piksel kedi"}</a></li>
        <li><a href="{"/PlanetTheory/" if lang == "en" else "/PlanetTheory/tr/"}">Planet Theory</a></li>
        <li><a href="{app_store_url(lang)}">{t['footer_store']}</a></li>
        <li>{"Bitz on Google Play: coming soon" if lang == "en" else "Bitz Google Play'de: yakında"}</li>
        <li><a href="{t['support']}">{"Bitz support" if lang == "en" else "Bitz destek"}</a></li>
        <li><a href="{t['privacy']}">{"Bitz privacy policy" if lang == "en" else "Bitz gizlilik politikası"}</a></li>
      </ul>
    </div>
    <div>
      <h2 class="footer-title">{t['footer_contact']}</h2>
      <ul class="footer-links">
        <li>{email_link()}</li>
        <li>{t['footer_support_text']} <a href="{t['support']}">{t['footer_support_link']}</a></li>
      </ul>
    </div>
    <div>
      <h2 class="footer-title">{t['footer_language']}</h2>
      <ul class="footer-links">
        <li><a href="{en_url}" hreflang="en" lang="en"{' aria-current="true"' if lang == 'en' else ''}>English</a></li>
        <li><a href="{tr_url}" hreflang="tr" lang="tr"{' aria-current="true"' if lang == 'tr' else ''}>Türkçe</a></li>
      </ul>
    </div>
  </div>
  <div class="wrap footer-legal">
    <p>© {YEAR} GibPlay Studios. {t['legal']}</p>
  </div>
</footer>"""


# Decorative hero artwork for the studio homepage: the logo's play shape, a warm
# circle and a few small forms in the logo's pink, coral, peach and yellow, framing
# real Bitz pixel art. All decorative (the same content is in the game card below).
STUDIO_SHAPES = """<svg class="hero-shapes" viewBox="0 0 520 440" aria-hidden="true" focusable="false">
    <defs>
      <linearGradient id="g-play" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ef7ba5"/><stop offset="1" stop-color="#f2867f"/></linearGradient>
      <linearGradient id="g-sun" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f6a57a"/><stop offset="1" stop-color="#f7c46a"/></linearGradient>
      <pattern id="g-dots" width="18" height="18" patternUnits="userSpaceOnUse"><circle cx="3" cy="3" r="2.2" fill="#2a2523" opacity=".14"/></pattern>
    </defs>
    <rect class="shape s-dots" x="20" y="286" width="126" height="108" fill="url(#g-dots)"/>
    <g class="shape s-play"><path d="M300 52 L300 268 L486 160 Z" fill="url(#g-play)" stroke="url(#g-play)" stroke-width="44" stroke-linejoin="round"/></g>
    <circle class="shape s-sun" cx="92" cy="96" r="62" fill="url(#g-sun)" opacity=".9"/>
    <rect class="shape s-square" x="440" y="352" width="40" height="40" rx="10" fill="#f7c46a" transform="rotate(14 460 372)"/>
    <circle class="shape s-dot" cx="232" cy="414" r="12" fill="#ef7ba5"/>
    <circle class="shape s-ring" cx="214" cy="26" r="16" fill="none" stroke="#f2867f" stroke-width="6"/>
  </svg>"""


def studio_art(lang):
    """The hero carousel: one slide per game, rotated by assets/js/hero.js. Without JavaScript the first stays."""
    en = lang == "en"
    out_now, soon = ("Out now", "Coming soon") if en else ("Yayında", "Yakında")
    planet_url = "/PlanetTheory/" if en else "/PlanetTheory/tr/"
    show = (lambda name: f"Show {name}") if en else (lambda name: f"{name} görselini göster")
    return f"""<div class="hero-carousel" data-hero role="group" aria-roledescription="carousel" aria-label="{"Our games" if en else "Oyunlarımız"}">
  <div class="hero-slides">
    <a class="hero-slide is-active" href="{T[lang]['bitz']}" aria-label="Bitz: {out_now}">
      <div class="hero-visual">
        {STUDIO_SHAPES}
        <div class="shot shot-back"><img class="pixel" src="/assets/bitz/art/theme-lanternNight.png" width="160" height="112" alt=""></div>
        <div class="shot shot-front"><img class="pixel" src="/assets/bitz/art/scene-autumn-day.png" width="160" height="112" alt=""></div>
        <div class="hero-chip"><img class="pixel" src="/assets/bitz/art/icon-192.png" width="48" height="48" alt=""><span><strong>Bitz</strong><small>{out_now}</small></span></div>
        <img class="sprite sprite-heart pixel" src="/assets/bitz/art/heart.png" width="5" height="5" alt="">
        <img class="sprite sprite-petal pixel" src="/assets/bitz/art/souvenir-cherryPetal.png" width="16" height="16" alt="">
      </div>
    </a>
    <a class="hero-slide" href="{planet_url}" aria-label="Planet Theory: {soon}">
      <div class="hero-visual">
        {STUDIO_SHAPES.replace('id="g-', 'id="p-').replace('url(#g-', 'url(#p-')}
        <div class="shot shot-planet">{planet_art(lang)}</div>
        <div class="hero-chip"><img src="{PLANET_IMAGE}" width="48" height="48" alt=""><span><strong>Planet Theory</strong><small>{soon}</small></span></div>
      </div>
    </a>
  </div>
  <div class="hero-dots" hidden>
    <button type="button" aria-label="{show("Bitz")}" aria-current="true"></button>
    <button type="button" aria-label="{show("Planet Theory")}"></button>
  </div>
</div>"""


def fill(text, page):
    lang = page["lang"]
    replacements = {
        "{{studio_art}}": studio_art(lang),
        "{{release}}": release_block(lang),
        "{{planet_art}}": planet_art(lang),
        "{{release_short}}": release_short(lang),
        "{{release_compact}}": release_compact(lang),
        "{{email}}": email_link(),
        "{{devices}}": RELEASE["devices"] if lang == "en" else RELEASE["devicesTr"],
        "{{min_os}}": RELEASE["minimumOS"] if lang == "en" else RELEASE["minimumOSTr"],
    }
    for key, value in replacements.items():
        text = text.replace(key, value)
    if "{{" in text:
        raise SystemExit(f"Unknown placeholder in {page['src']}: " + text[text.index("{{"):text.index("{{") + 40])
    return text


def build():
    for page in PAGES:
        body = fill((ROOT / "src/pages" / page["src"]).read_text(), page)
        out = ROOT / page["out"]
        out.parent.mkdir(parents=True, exist_ok=True)
        # Cloudflare's Email Address Obfuscation (on for gibplay.com) would turn every
        # address into "[email protected]" plus a script; email_off keeps them readable.
        out.write_text("\n".join([head(page), "<!--email_off-->", header(page),
                                  f'<main id="main">\n{body.strip()}\n</main>', footer(page),
                                  "<!--/email_off-->", "</body>", "</html>", ""]))
        print("wrote", page["out"])

    urls = []
    for page in PAGES:
        if page.get("noindex"):
            continue
        alts = "".join(f'\n    <xhtml:link rel="alternate" hreflang="{l}" href="{SITE + p}"/>'
                       for l, p in page["alternates"].items() if "#" not in p)
        urls.append(f"  <url>\n    <loc>{SITE + page['path']}</loc>{alts}\n  </url>")
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        + "\n".join(urls) + "\n</urlset>\n")
    print("wrote sitemap.xml")
    if PLANET_IMAGE_MISSING:
        print("\n*** NOT READY TO PUBLISH: " + PLANET_IMAGE + " is missing (docs/PLANET_THEORY.md). ***")


if __name__ == "__main__":
    build()
