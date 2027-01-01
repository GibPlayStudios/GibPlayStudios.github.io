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
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://gibplay.com"
EMAIL = "info@gibplay.com"
YEAR = "2026"
RELEASE = json.loads((ROOT / "config/release.json").read_text())
if RELEASE["status"] != "available":
    raise SystemExit("config/release.json: the only supported status is 'available' (docs/RELEASE_BUTTON.md).")
# Apple's badges share a height of 40; the Turkish wording is wider.
BADGE_WIDTH = {"en": 120, "tr": 151, "de": 120, "fr": 127}
ASSET_VERSION = "15"
# The studio homepage has its own version, so homepage-only changes never touch the Bitz pages.
STUDIO_ASSET_VERSION = "s22"
# The Christmas version (assets/js/xmas.js) turns itself on from 1 December to 6 January.
XMAS_ASSET_VERSION = "x13"
# The short game that ads open (/Bitz/play/).
PLAY_ASSET_VERSION = "p16"

# Social media accounts. The footer of every page links to SOCIAL_SHOWN.
# GibPlay's own account is kept here for later: to use it, set SOCIAL_SHOWN = "GibPlay" and rebuild.
SOCIAL = {
    "Bitz": {
        "Instagram": "https://www.instagram.com/meetbitz/",
        "TikTok": "https://www.tiktok.com/@meetbitz",
        "Facebook": "https://www.facebook.com/profile.php?id=61597751632832",
        "YouTube": "https://www.youtube.com/@GibPlayStudios",
    },
    "GibPlay": {
        "Instagram": "https://www.instagram.com/gibplay/",
    },
}
SOCIAL_SHOWN = "Bitz"
# Whose account it is, where that isn't SOCIAL_SHOWN's own (for screen readers).
SOCIAL_OWNER = {"YouTube": "GibPlay Studios"}
SOCIAL_ICONS = {
    "Instagram": '<g fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="5"/>'
                 '<circle cx="12" cy="12" r="4.2"/></g><circle cx="17.2" cy="6.8" r="1.3" fill="currentColor"/>',
    "TikTok": '<path fill="currentColor" d="M12.525.02c1.31-.02 2.61-.01 3.91-.02.08 1.53.63 3.09 1.75 4.17 1.12 1.11 2.7 1.62 4.24 1.79v4.03'
              'c-1.44-.05-2.89-.35-4.2-.97-.57-.26-1.1-.59-1.62-.93-.01 2.92.01 5.84-.02 8.75-.08 1.4-.54 2.79-1.35 3.94-1.31 1.92-3.58 3.17-5.91 3.21'
              '-1.43.08-2.86-.31-4.08-1.03-2.02-1.19-3.44-3.37-3.65-5.71-.02-.5-.03-1-.01-1.49.18-1.9 1.12-3.72 2.58-4.96 1.66-1.44 3.98-2.13 6.15-1.72'
              '.02 1.48-.04 2.96-.04 4.44-.99-.32-2.15-.23-3.02.37-.63.41-1.11 1.04-1.36 1.75-.21.51-.15 1.07-.14 1.61.24 1.64 1.82 3.02 3.5 2.87'
              ' 1.12-.01 2.19-.66 2.77-1.61.19-.33.4-.67.41-1.06.1-1.79.06-3.57.07-5.36.01-4.03-.01-8.05.02-12.07z"/>',
    "Facebook": '<path fill="currentColor" d="M14 13.5h2.5l1-4H14v-2c0-1.03 0-2 2-2h1.5V2.14C17.174 2.097 15.943 2 14.643 2 11.928 2 10 3.657 10 6.7'
                'v2.8H7v4h3V22h4z"/>',
    "YouTube": '<rect x="2" y="5" width="20" height="14" rx="4.2" fill="none" stroke="currentColor" stroke-width="2"/>'
               '<path fill="currentColor" d="M10 8.8v6.4l5.4-3.2z"/>',
}

LANGS = ("en", "tr", "de", "fr")
LANG_NAMES = {"en": "English", "tr": "Türkçe", "de": "Deutsch", "fr": "Français"}
OG_LOCALES = {"en": "en_US", "tr": "tr_TR", "de": "de_DE", "fr": "fr_FR"}


def tx(lang, en, tr, de, fr):
    """The text for one language. Every string has all four, so none can be forgotten."""
    return {"en": en, "tr": tr, "de": de, "fr": fr}[lang]


def urls(base):
    """The address of a page in every language; English has no suffix."""
    return {code: base if code == "en" else f"{base}{code}/" for code in LANGS}


def localized(name, base, section, texts, **extra):
    """One page per language from src/pages/<name>.<lang>.html. texts: language -> (title, description)."""
    paths = urls(base)
    return [{"src": f"{name}.{code}.html", "out": (paths[code] + "index.html").lstrip("/"), "path": paths[code],
             "lang": code, "section": section, "alternates": paths, "title": title, "description": description, **extra}
            for code, (title, description) in texts.items()]


def doc_urls(base):
    """Support and privacy: English and Turkish share one page (imported from Bitz); German and French have their own."""
    return {"en": base, "tr": base + "#tr", "de": base + "de/", "fr": base + "fr/"}


PAGES = (
    localized("home", "/", "home", {
        "en": ("GibPlay Studios: thoughtful games, distinctive worlds", "GibPlay Studios is an independent game studio designing and building original games for iPhone, iPad and Android."),
        "tr": ("GibPlay Studios: özenli oyunlar, kendine özgü dünyalar", "GibPlay Studios, iPhone, iPad ve Android için özgün oyunlar tasarlayıp geliştiren bağımsız bir oyun stüdyosu."),
        "de": ("GibPlay Studios: durchdachte Spiele, eigene Welten",
               "GibPlay Studios ist ein unabhängiges Spielestudio, das eigene Spiele für iPhone, iPad und Android entwirft und entwickelt."),
        "fr": ("GibPlay Studios\u00a0: des jeux soignés, des mondes à part",
               "GibPlay Studios est un studio de jeux indépendant qui conçoit et développe ses propres jeux pour iPhone, iPad et Android."),
    }, theme="studio", scripts=["hero"])
    + localized("bitz", "/Bitz/", "bitz", {
        "en": ("Bitz: a pixel cat for iPhone and iPad", "Bitz is a tiny pixel cat who moves into your iPhone and iPad. Free to download on the App Store, with optional in-app purchases. Coming soon to Google Play."),
        "tr": ("Bitz: iPhone ve iPad için piksel kedi", "Bitz, iPhone ve iPad'ine taşınan minik bir piksel kedi. App Store'dan ücretsiz indir; uygulama içi satın alımlar isteğe bağlı. Yakında Google Play'de."),
        "de": ("Bitz: eine Pixelkatze für iPhone und iPad",
               "Bitz ist eine kleine Pixelkatze, die auf dein iPhone und iPad zieht. Kostenlos im App Store, mit optionalen In-App-Käufen. Demnächst bei Google Play."),
        "fr": ("Bitz\u00a0: un chat en pixels pour iPhone et iPad",
               "Bitz est un petit chat en pixels qui s’installe sur ton iPhone et ton iPad. Gratuit sur l’App Store, avec des achats intégrés facultatifs. Bientôt sur Google Play."),
    }, icon="bitz", scripts=["stage", "carousel"])
    + localized("planet", "/PlanetTheory/", "planet", {
        "en": ("Planet Theory: coming soon", "Planet Theory by GibPlay Studios. Coming soon."),
        "tr": ("Planet Theory: yakında", "GibPlay Studios'tan Planet Theory. Yakında."),
        "de": ("Planet Theory: demnächst", "Planet Theory von GibPlay Studios. Demnächst."),
        "fr": ("Planet Theory\u00a0: bientôt", "Planet Theory, de GibPlay Studios. Bientôt."),
    }, theme="studio")
    + [
        {"src": "support.html", "out": "Bitz/support/index.html", "path": "/Bitz/support/", "lang": "en", "section": "support",
         "alternates": doc_urls("/Bitz/support/"), "bilingual": True, "icon": "bitz",
         "title": "Bitz Support", "description": "Help and contact for Bitz: purchases, restoring packs, your cat's save, widgets, the Charging Room, Health and Nearby Friends. Türkçe destek de bu sayfada."},
        {"src": "support.de.html", "out": "Bitz/support/de/index.html", "path": "/Bitz/support/de/", "lang": "de", "section": "support",
         "alternates": doc_urls("/Bitz/support/"), "icon": "bitz", "title": "Bitz-Support",
         "description": "Hilfe und Kontakt zu Bitz: Käufe, Pakete wiederherstellen, Spielstand, Widgets, Ladezimmer, Health und Freunde in der Nähe."},
        {"src": "support.fr.html", "out": "Bitz/support/fr/index.html", "path": "/Bitz/support/fr/", "lang": "fr", "section": "support",
         "alternates": doc_urls("/Bitz/support/"), "icon": "bitz", "title": "Assistance Bitz",
         "description": "Aide et contact pour Bitz\u00a0: achats, restauration des packs, sauvegarde, widgets, Coin recharge, Santé et Amis à proximité."},
        {"src": "privacy.html", "out": "Bitz/privacy/index.html", "path": "/Bitz/privacy/", "lang": "en", "section": "privacy",
         "alternates": doc_urls("/Bitz/privacy/"), "bilingual": True, "icon": "bitz",
         "title": "GibPlay Studios Privacy Policy", "description": "How GibPlay Studios games, including Bitz, and our web pages handle information. Türkçe gizlilik politikası da bu sayfada."},
        {"src": "privacy.de.html", "out": "Bitz/privacy/de/index.html", "path": "/Bitz/privacy/de/", "lang": "de", "section": "privacy",
         "alternates": doc_urls("/Bitz/privacy/"), "icon": "bitz", "title": "Datenschutzerklärung von GibPlay Studios",
         "description": "Wie die Spiele von GibPlay Studios, darunter Bitz, und unsere Webseiten mit Informationen umgehen."},
        {"src": "privacy.fr.html", "out": "Bitz/privacy/fr/index.html", "path": "/Bitz/privacy/fr/", "lang": "fr", "section": "privacy",
         "alternates": doc_urls("/Bitz/privacy/"), "icon": "bitz", "title": "Politique de confidentialité de GibPlay Studios",
         "description": "Comment les jeux de GibPlay Studios, dont Bitz, et nos pages web traitent les informations."},
        {"src": "404.html", "out": "404.html", "path": "/404.html", "lang": "en", "section": "404", "noindex": True,
         "alternates": {}, "scripts": ["notfound"],
         "title": "Page not found · GibPlay Studios",
         "description": "This page doesn't exist on gibplay.com."},
    ]
)

T = {
    "en": {
        "skip": "Skip to content", "home": "/", "bitz": "/Bitz/", "support": "/Bitz/support/", "privacy": "/Bitz/privacy/",
        "planet": "/PlanetTheory/", "nav_label": "Main", "nav_support": "Support", "nav_privacy": "Privacy",
        "brand_label": "GibPlay Studios home", "menu": "Menu", "language": "Language: English",
        "games": "Games", "about": "About", "contact": "Contact", "soon": "Coming soon", "out_now": "Out now",
        "footer_about": "An independent game studio making games for iPhone, iPad and Android.",
        "footer_bitz": "Bitz, the pixel cat", "footer_store": "Bitz on the App Store", "footer_play": "Bitz on Google Play: coming soon",
        "footer_help": "Support", "footer_support": "Bitz support", "footer_privacy": "Privacy policy", "footer_language": "Language",
        "marks_title": "Trademarks",
        "marks": "Apple, the Apple logo, App Store, iPhone, iPad and iPadOS are trademarks of Apple Inc. "
                 "Google Play and Android are trademarks of Google LLC.",
    },
    "tr": {
        "skip": "İçeriğe geç", "home": "/tr/", "bitz": "/Bitz/tr/", "support": "/Bitz/support/#tr", "privacy": "/Bitz/privacy/#tr",
        "planet": "/PlanetTheory/tr/", "nav_label": "Ana menü", "nav_support": "Destek", "nav_privacy": "Gizlilik",
        "brand_label": "GibPlay Studios ana sayfa", "menu": "Menü", "language": "Dil: Türkçe",
        "games": "Oyunlar", "about": "Hakkında", "contact": "İletişim", "soon": "Yakında", "out_now": "Yayında",
        "footer_about": "iPhone, iPad ve Android için oyunlar yapan bağımsız bir oyun stüdyosu.",
        "footer_bitz": "Bitz, piksel kedi", "footer_store": "Bitz App Store'da", "footer_play": "Bitz Google Play'de: yakında",
        "footer_help": "Destek", "footer_support": "Bitz destek", "footer_privacy": "Gizlilik politikası", "footer_language": "Dil",
        "marks_title": "Ticari markalar",
        "marks": "Apple, Apple logosu, App Store, iPhone, iPad ve iPadOS, Apple Inc.'in ticari markalarıdır. "
                 "Google Play ve Android, Google LLC'nin ticari markalarıdır.",
    },
    "de": {
        "skip": "Zum Inhalt", "home": "/de/", "bitz": "/Bitz/de/", "support": "/Bitz/support/de/", "privacy": "/Bitz/privacy/de/",
        "planet": "/PlanetTheory/de/", "nav_label": "Hauptmenü", "nav_support": "Support", "nav_privacy": "Datenschutz",
        "brand_label": "GibPlay Studios Startseite", "menu": "Menü", "language": "Sprache: Deutsch",
        "games": "Spiele", "about": "Über uns", "contact": "Kontakt", "soon": "Demnächst", "out_now": "Jetzt erhältlich",
        "footer_about": "Ein unabhängiges Spielestudio, das Spiele für iPhone, iPad und Android macht.",
        "footer_bitz": "Bitz, die Pixelkatze", "footer_store": "Bitz im App Store", "footer_play": "Bitz bei Google Play: demnächst",
        "footer_help": "Hilfe", "footer_support": "Bitz-Support", "footer_privacy": "Datenschutzerklärung", "footer_language": "Sprache",
        "marks_title": "Marken",
        "marks": "Apple, das Apple Logo, App Store, iPhone, iPad und iPadOS sind Marken von Apple Inc. "
                 "Google Play und Android sind Marken von Google LLC.",
    },
    "fr": {
        "skip": "Aller au contenu", "home": "/fr/", "bitz": "/Bitz/fr/", "support": "/Bitz/support/fr/", "privacy": "/Bitz/privacy/fr/",
        "planet": "/PlanetTheory/fr/", "nav_label": "Menu principal", "nav_support": "Assistance", "nav_privacy": "Confidentialité",
        "brand_label": "Accueil GibPlay Studios", "menu": "Menu", "language": "Langue\u00a0: français",
        "games": "Jeux", "about": "À propos", "contact": "Contact", "soon": "Bientôt", "out_now": "Disponible",
        "footer_about": "Un studio de jeux indépendant qui crée des jeux pour iPhone, iPad et Android.",
        "footer_bitz": "Bitz, le chat en pixels", "footer_store": "Bitz sur l’App Store", "footer_play": "Bitz sur Google Play\u00a0: bientôt",
        "footer_help": "Aide", "footer_support": "Assistance Bitz", "footer_privacy": "Politique de confidentialité", "footer_language": "Langue",
        "marks_title": "Marques",
        "marks": "Apple, le logo Apple, App Store, iPhone, iPad et iPadOS sont des marques d’Apple Inc. "
                 "Google Play et Android sont des marques de Google LLC.",
    },
}


def email_link(address=EMAIL, label=None):
    return f'<a href="mailto:{address}">{html.escape(label or address)}</a>'


def app_store_url(lang):
    """The listing in the storefront that matches the page's language."""
    return RELEASE["appStoreUrl" + tx(lang, "", "Tr", "De", "Fr")]


def store_badge(lang):
    """Apple's official localized badge, unmodified (docs/RELEASE_BUTTON.md). The English one stands in until a
    language's own badge has been added."""
    code = lang if (ROOT / f"assets/img/app-store-badge-{lang}.svg").exists() else "en"
    badge = f"/assets/img/app-store-badge-{code}.svg"
    if not (ROOT / badge.lstrip("/")).exists():
        raise SystemExit(f"{badge} is missing. Add Apple's official badge first (docs/RELEASE_BUTTON.md).")
    alt = tx(lang, "Download on the App Store", "App Store'dan İndirin", "Laden im App Store", "Télécharger dans l’App Store")
    return (f'<a class="store-badge" href="{app_store_url(lang)}">'
            f'<img src="{badge}" alt="{alt}" width="{BADGE_WIDTH[code]}" height="40"></a>')


def availability_note(lang):
    r = RELEASE
    return tx(
        lang,
        f"Free to download, with optional in-app purchases. For {r['devices']} with {r['minimumOS']} or later. Coming soon to Google Play.",
        f"Ücretsiz indirilir; uygulama içi satın alımlar isteğe bağlıdır. "
        f"{r['minimumOSTr']} ya da sonrası yüklü {r['devicesTr']} için. Yakında Google Play'de.",
        "Kostenlos, mit optionalen In-App-Käufen. Für iPhone und iPad ab iOS 17 oder iPadOS 17. Demnächst bei Google Play.",
        "Gratuit, avec des achats intégrés facultatifs. Pour iPhone et iPad avec iOS 17 ou iPadOS 17 et versions ultérieures. "
        "Bientôt sur Google Play.")


def release_block(lang):
    """The download call to action on the Bitz pages."""
    return f'<div class="release">{store_badge(lang)}<p class="release-note">{availability_note(lang)}</p></div>'


def release_compact(lang):
    """The download call to action for game cards (the homepage)."""
    return f'{store_badge(lang)}<p class="game-status-note">{availability_note(lang)}</p>'


def release_short(lang):
    label = tx(lang, "Available on the App Store", "App Store'da yayında", "Im App Store erhältlich", "Disponible sur l’App Store")
    soon = tx(lang, "Coming soon to Google Play", "Yakında Google Play'de", "Demnächst bei Google Play", "Bientôt sur Google Play")
    return f'<a href="{app_store_url(lang)}">{label}</a> <span class="sep" aria-hidden="true">·</span> {soon}'


PLANET_IMAGE = "/assets/planet-theory/planet-theory.jpg"
PLANET_SATELLITE = "/assets/planet-theory/satellite.png"
PLANET_IMAGE_MISSING = False


def planet_art(lang):
    """The Planet Theory card art (the game's app icon art), or a visible slot if the file is missing."""
    global PLANET_IMAGE_MISSING
    alt = tx(lang, "A small green planet with lakes, two trees, a house and a golden ring with a satellite.",
             "Gölleri, iki ağacı, bir evi ve uydulu altın halkası olan küçük yeşil bir gezegen.",
             "Ein kleiner grüner Planet mit Seen, zwei Bäumen, einem Haus und einem goldenen Ring mit Satellit.",
             "Une petite planète verte avec des lacs, deux arbres, une maison et un anneau doré avec un satellite.")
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
        if "en" in page["alternates"]:
            lines.append(f'<link rel="alternate" hreflang="x-default" href="{SITE + page["alternates"]["en"]}">')
    og_image = SITE + "/assets/bitz/art/og-bitz.png"
    og_alt = tx(lang, "Bitz the pixel cat sitting on the rug in a cozy autumn living room",
                "Bitz adlı piksel kedi, sonbahar renklerindeki sıcacık salonda halının üstünde oturuyor",
                "Die Pixelkatze Bitz sitzt auf dem Teppich eines gemütlichen herbstlichen Wohnzimmers",
                "Bitz, le chat en pixels, assis sur le tapis d’un salon douillet en automne")
    lines += [
        f'<meta property="og:type" content="website">',
        f'<meta property="og:site_name" content="GibPlay Studios">',
        f'<meta property="og:title" content="{html.escape(page["title"])}">',
        f'<meta property="og:description" content="{html.escape(page["description"])}">',
        f'<meta property="og:url" content="{url}">',
        f'<meta property="og:locale" content="{OG_LOCALES[lang]}">',
        f'<meta property="og:image" content="{og_image}">',
        '<meta property="og:image:width" content="1200">',
        '<meta property="og:image:height" content="630">',
        f'<meta property="og:image:alt" content="{og_alt}">',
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
    lines.append(f'<link rel="stylesheet" href="/assets/css/xmas.css?v={XMAS_ASSET_VERSION}">')
    lines.append(f'<script src="/assets/js/header.js?v={ASSET_VERSION}"></script>')
    lines.append(f'<script src="/assets/js/xmas.js?v={XMAS_ASSET_VERSION}"></script>')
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
        items = [("#games", t["games"]), ("#about", t["about"]), ("#contact", t["contact"])]
        base = "" if section == "home" else t["home"]
        nav_items = "\n        ".join(f'<li><a href="{base}{href}">{label}</a></li>' for href, label in items)
    else:
        nav_items = "\n        ".join([link('bitz', 'Bitz'), link('support', t['nav_support']), link('privacy', t['nav_privacy'])])

    lang_html = ""
    if page["alternates"]:
        # A bilingual page holds both languages: English from the top (#main), Turkish from #tr.
        hrefs = dict(page["alternates"])
        if page.get("bilingual"):
            hrefs.update({"en": "#main", "tr": "#tr"})
        current = {code: ' aria-current="true"' if code == lang else "" for code in LANGS}
        options = "\n          ".join(
            f'<li><a href="{hrefs[code]}" hreflang="{code}" lang="{code}" data-lang="{code}"{current[code]}>'
            f'<span>{LANG_NAMES[code]}</span>{CHECK_ICON}</a></li>' for code in LANGS)
        labels = {code: T[code]["language"] for code in LANGS}
        bilingual = " data-bilingual" if page.get("bilingual") else ""
        lang_html = f"""<div class="lang-menu"{bilingual}>
        <button class="icon-btn lang-btn" type="button" aria-expanded="false" aria-controls="lang-list"
                aria-label="{labels[lang]}" data-label-en="{labels['en']}" data-label-tr="{labels['tr']}">{GLOBE_ICON}</button>
        <ul class="lang-list" id="lang-list">
          {options}
        </ul>
      </div>"""
    menu_label = t["menu"]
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


def social_links(lang):
    name = SOCIAL_SHOWN
    title = tx(lang, f"Follow {name}", f"{name}'i takip edin", f"{name} folgen", f"Suivre {name}")
    def label(site):
        owner = SOCIAL_OWNER.get(site, name)
        return tx(lang, f"{owner} on {site}", f"{owner} {site} hesabı", f"{owner} auf {site}", f"{owner} sur {site}")

    items = "\n        ".join(
        f'<li><a href="{url}" aria-label="{label(site)}">'
        f'<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true">{SOCIAL_ICONS[site]}</svg></a></li>'
        for site, url in SOCIAL[name].items())
    return f"""<h2 class="footer-title footer-follow">{title}</h2>
      <ul class="footer-social">
        {items}
      </ul>"""


def footer(page):
    lang, t = page["lang"], T[page["lang"]]
    languages = "\n        ".join(
        f'<li><a href="{page["alternates"].get(code, T[code]["home"])}" hreflang="{code}" lang="{code}"'
        f'{" aria-current=" + chr(34) + "true" + chr(34) if code == lang else ""}>{LANG_NAMES[code]}</a></li>' for code in LANGS)
    return f"""<footer class="site-footer">
  <div class="wrap footer-grid">
    <div class="footer-brand">
      <a class="brand" href="{t['home']}" aria-label="{t['brand_label']}">
        <img src="/assets/img/gibplay-logo-160.png" alt="" width="40" height="40">
        <span class="brand-name">GibPlay <span>Studios</span></span>
      </a>
      <p>{t['footer_about']}</p>
      {social_links(lang)}
    </div>
    <div>
      <h2 class="footer-title">{t['games']}</h2>
      <ul class="footer-links">
        <li><a href="{t['bitz']}">{t['footer_bitz']}</a></li>
        <li><a href="{app_store_url(lang)}">{t['footer_store']}</a></li>
        <li>{t['footer_play']}</li>
        <li><a href="{t['planet']}">Planet Theory</a></li>
      </ul>
    </div>
    <div>
      <h2 class="footer-title">{t['footer_help']}</h2>
      <ul class="footer-links">
        <li>{email_link()}</li>
        <li><a href="{t['support']}">{t['footer_support']}</a></li>
        <li><a href="{t['privacy']}">{t['footer_privacy']}</a></li>
      </ul>
    </div>
    <div>
      <h2 class="footer-title">{t['footer_language']}</h2>
      <ul class="footer-links">
        {languages}
      </ul>
    </div>
  </div>
  <div class="wrap footer-legal">
    <p>© {YEAR} GibPlay Studios</p>
    <details><summary>{t['marks_title']}</summary><p>{t['marks']}</p></details>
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
    out_now, soon, planet_url = T[lang]["out_now"], T[lang]["soon"], T[lang]["planet"]
    our_games = tx(lang, "Our games", "Oyunlarımız", "Unsere Spiele", "Nos jeux")

    def show(name):
        return tx(lang, f"Show {name}", f"{name} görselini göster", f"{name} zeigen", f"Afficher {name}")

    return f"""<div class="hero-carousel" data-hero role="group" aria-roledescription="carousel" aria-label="{our_games}">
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
        "{{devices}}": RELEASE["devicesTr" if lang == "tr" else "devices"],
        "{{min_os}}": RELEASE["minimumOSTr" if lang == "tr" else "minimumOS"],
    }
    for key, value in replacements.items():
        text = text.replace(key, value)
    if "{{" in text:
        raise SystemExit(f"Unknown placeholder in {page['src']}: " + text[text.index("{{"):text.index("{{") + 40])
    return text


def play_page(lang):
    """The landing page for ads: a very short game, then the App Store. It stands alone (no site header, footer
    or Christmas version) so it loads fast inside social apps. Not in the sitemap or search results."""
    paths = urls("/Bitz/play/")
    words = {
        "start": tx(lang, "Pet Bitz", "Bitz'i sev", "Bitz kraulen", "Caresser Bitz"),
        "purr": tx(lang, "Purrr… more!", "Mırrr… biraz daha!", "Schnurr … noch mal!", "Rrron… encore\u00a0!"),
        "jump": tx(lang, "Off to your Home Screen!", "Ana ekranına geliyor!", "Ab auf deinen Home-Bildschirm!",
                   "Direction ton écran d’accueil\u00a0!"),
        "end": tx(lang, "Bitz can live on your Home Screen.", "Bitz ana ekranında yaşayabilir.",
                  "Bitz kann auf deinem Home-Bildschirm wohnen.", "Bitz peut vivre sur ton écran d’accueil."),
        "sound-on": tx(lang, "Purring sound: on", "Mırlama sesi: açık", "Schnurrton: an", "Ronronnement : activé"),
        "sound-off": tx(lang, "Purring sound: off", "Mırlama sesi: kapalı", "Schnurrton: aus", "Ronronnement : désactivé"),
    }
    data = " ".join(f'data-{key}="{html.escape(value)}"' for key, value in words.items())
    title = tx(lang, "Play with Bitz, the pixel cat", "Piksel kedi Bitz ile oyna", "Spiel mit der Pixelkatze Bitz",
               "Joue avec Bitz, le chat en pixels")
    alt = tx(lang, "Bitz, an orange pixel cat, in a cozy living room.", "Sıcacık bir salonda turuncu piksel kedi Bitz.",
             "Bitz, eine orange Pixelkatze, in einem gemütlichen Wohnzimmer.",
             "Bitz, un chat en pixels orange, dans un salon douillet.")
    adopt = tx(lang, "Adopt Bitz for free", "Bitz'i ücretsiz sahiplen", "Bitz gratis adoptieren", "Adopte Bitz gratuitement")
    free = tx(lang, "Free on the App Store, optional in-app purchases · iPhone and iPad",
              "App Store'da ücretsiz, uygulama içi satın alımlar isteğe bağlı · iPhone ve iPad",
              "Kostenlos im App Store, optionale In-App-Käufe · iPhone und iPad",
              "Gratuit sur l’App Store, achats intégrés facultatifs · iPhone et iPad")
    pet = words["start"]
    again = tx(lang, "Play again", "Tekrar oyna", "Nochmal spielen", "Rejouer")
    t = T[lang]
    marks = tx(lang, "Apple, App Store, iPhone and iPad are trademarks of Apple Inc.",
               "Apple, App Store, iPhone ve iPad, Apple Inc.'in ticari markalarıdır.",
               "Apple, App Store, iPhone und iPad sind Marken der Apple Inc.",
               "Apple, App Store, iPhone et iPad sont des marques d’Apple Inc.")
    speaker = ('<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="2" '
               'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 9h4l5-4v14l-5-4H4z"/>'
               '<path class="on" d="M16.5 9a4 4 0 0 1 0 6M19 6.5a8 8 0 0 1 0 11"/><path class="off" d="M17 9l5 6M22 9l-5 6"/></svg>')
    # A pixel heart drawn inline, so it is there as soon as the page is.
    heart = ('<svg viewBox="-0.5 -0.5 10 9" shape-rendering="crispEdges" aria-hidden="true">'
             '<path d="M1 0h2v1h1v1h1V1h1V0h2v1h1v1h0v2H8v1H7v1H6v1H5v1H4V7H3V6H2V5H1V4H0V2h0V1h1z"/></svg>')
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; img-src 'self'; style-src 'self'; script-src 'self'; font-src 'self'; connect-src 'self'; base-uri 'self'; form-action 'none'; object-src 'none'">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="robots" content="noindex">
<title>{title}</title>
<meta name="color-scheme" content="light">
<meta name="theme-color" content="#4a3a68">
<meta property="og:title" content="{title}">
<meta property="og:url" content="{SITE + paths[lang]}">
<meta property="og:image" content="{SITE}/assets/bitz/art/og-bitz.png">
<link rel="icon" type="image/png" sizes="64x64" href="/assets/bitz/art/icon-64.png">
<link rel="stylesheet" href="/assets/play/play.css?v={PLAY_ASSET_VERSION}">
<script src="/assets/play/play.js?v={PLAY_ASSET_VERSION}" defer></script>
</head>
<body>
<main class="play" data-play {data}>
  <div class="top">
    <img src="/assets/bitz/art/icon-192.png" alt="" width="36" height="36">
    <strong>Bitz</strong>
    <button type="button" class="sound" data-sound aria-pressed="false" aria-label="{words['sound-off']}" hidden>{speaker}</button>
  </div>
  <div class="area">
    <div class="group">
      <h1 aria-live="polite">{words['end']}</h1>
      <img class="still pixel" src="/assets/play/play-still.png?v={PLAY_ASSET_VERSION}" width="160" height="112" alt="{alt}">
      <div class="stage" hidden>
        <canvas class="room" width="48" height="48" role="img" aria-label="{alt}"></canvas>
        <span class="tap" aria-hidden="true"></span>
        <div class="home" aria-hidden="true" hidden>
          <i></i><i></i><i></i><i></i><div class="slot"><canvas width="36" height="36"></canvas></div>
          <i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i>
        </div>
        <a class="open" href="{app_store_url(lang)}" aria-label="{adopt}" hidden></a>
      </div>
      <div class="meter" aria-hidden="true" hidden>{heart * 5}</div>
      <a class="cta" href="{app_store_url(lang)}" data-skip>{adopt}</a>
      <button type="button" class="again" hidden>{again}</button>
      <button type="button" class="pet" data-pet hidden>{pet}</button>
    </div>
  </div>
  <footer>
    <p>{free}</p>
    <p>{marks} <a href="{t['privacy']}">{t['nav_privacy']}</a></p>
  </footer>
</main>
</body>
</html>
"""


def build():
    for lang, path in urls("/Bitz/play/").items():
        out = ROOT / (path + "index.html").lstrip("/")
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(play_page(lang))
        print("wrote", out.relative_to(ROOT))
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

    entries = []
    for page in PAGES:
        if page.get("noindex"):
            continue
        alts = "".join(f'\n    <xhtml:link rel="alternate" hreflang="{l}" href="{SITE + p}"/>'
                       for l, p in page["alternates"].items() if "#" not in p)
        entries.append(f"  <url>\n    <loc>{SITE + page['path']}</loc>{alts}\n  </url>")
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        + "\n".join(entries) + "\n</urlset>\n")
    print("wrote sitemap.xml")
    sources = {item["file"]: item["sha256"] for item in json.loads((ROOT / "config/bitz-docs-source.json").read_text())["sources"]}
    for path in sorted((ROOT / "src/pages").glob("*.html")):
        made_from = re.match(r"<!-- translated-from: (\S+) (\w+)", path.read_text())
        if made_from and sources.get(made_from[1]) != made_from[2]:
            print(f"\n*** {path.name} translates an older {made_from[1]}: update it, then its first line. ***")
    if PLANET_IMAGE_MISSING:
        print("\n*** NOT READY TO PUBLISH: " + PLANET_IMAGE + " is missing (docs/PLANET_THEORY.md). ***")


if __name__ == "__main__":
    build()
