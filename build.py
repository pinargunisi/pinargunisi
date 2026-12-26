#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Pınar Isı / Antalya Günısı – statik site üreticisi.
Kullanım:  python3 build.py            -> docs/ klasörüne tüm siteyi üretir.
Yalnızca Python standart kütüphanesi kullanır (GitHub Actions'ta ek kurulum gerekmez).
"""
import json, os, re, shutil, html, datetime, urllib.parse
from content_ui import LANGS, LANG_NAMES, LOCALES, UI, CATEGORIES, SERVICE_TYPES, SYSTEM_TYPES
from content_services import SERVICES
from content_price import PRICE
PRICE_LINK = {"tr": "Günısı fiyatını neler belirler?", "en": "What affects the price?",
              "ru": "От чего зависит цена?", "de": "Wovon hängt der Preis ab?"}
def price_link(lang, cur):
    return f'<a class="price-link" href="{rel(cur, lp(lang, "price"))}">{E(PRICE_LINK[lang])} &rarr;</a>'
from content_pages import (PRODUCTS, PRODUCTS_PAGE, HOME, GALLERY, ABOUT, SERVICES_HUB, FAQ, FAQ_PAGE,
                           CONTACT, REQUEST_PAGE, REGIONS, LEGAL, UPDATED, LEGAL_UPDATED_LABEL, LEGAL_TRACKING)

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "docs")
CFG = json.load(open(os.path.join(ROOT, "config", "site.json"), encoding="utf-8"))
B = CFG["business"]
SITE = CFG["site_url"].rstrip("/")
BASE = urllib.parse.urlparse(SITE).path.rstrip("/")  # alt klasör (github.io/<repo>) için önek
YEAR = datetime.date.today().year
import hashlib
def _asset_hash():
    """Önbellek sürümü dosya içeriğinden: CSS/JS değişmedikçe sayfalar değişmez."""
    h = hashlib.sha256()
    base = os.path.dirname(os.path.abspath(__file__))
    cfg = sorted(os.path.join("config", f) for f in os.listdir(os.path.join(base, "config")) if f.endswith(".json"))
    for f in ["assets/css/style.css", "assets/js/main.js"] + cfg:  # regions.js config'ten üretilir
        fp = os.path.join(os.path.dirname(os.path.abspath(__file__)), f)
        if os.path.exists(fp): h.update(open(fp, "rb").read())
    return h.hexdigest()[:10]
ASSET_V = _asset_hash()
E = html.escape
GTM = (CFG.get("analytics", {}).get("gtm_id") or "").strip()
if GTM and not re.fullmatch(r"GTM-[A-Z0-9]{4,12}", GTM): raise SystemExit("gtm_id hatalı: " + GTM)

TR_MAP = str.maketrans({"ç": "c", "ğ": "g", "ı": "i", "İ": "i", "ö": "o", "ş": "s", "ü": "u",
                        "Ç": "c", "Ğ": "g", "Ö": "o", "Ş": "s", "Ü": "u", "â": "a", "î": "i", "û": "u"})
def slugify(s):
    s = s.translate(TR_MAP).lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")

DISTRICTS = CFG["districts"]
DIST_BY_KEY = {d["key"]: d for d in DISTRICTS}
KEPEZ = DIST_BY_KEY["kepez"]
NCONTENT = {k: v for k, v in CFG.get("neighborhood_content", {}).items() if not k.startswith("_")}
SVC_BY_KEY = {s["key"]: s for s in SERVICES}

# ---------------- yol yardimcilari ----------------
P = {  # sayfa anahtarı -> dil içi yol
    "home": "", "about": "hakkimizda/", "services": "hizmetlerimiz/", "products": "urunlerimiz/",
    "regions": "hizmet-bolgeleri/", "antalya": "antalya-gunisi/", "faq": "sik-sorulan-sorular/",
    "contact": "iletisim/", "request": "servis-talebi/", "price": "gunisi-fiyatlari/",
    "privacy": "gizlilik-politikasi/", "kvkk": "kvkk-aydinlatma-metni/", "cookies": "cerez-politikasi/",
}
for s in SERVICES: P["svc:" + s["key"]] = s["slug"] + "/"
for d in DISTRICTS: P["dist:" + d["key"]] = f"antalya-{slugify(d['name'])}-gunisi/"
for p in PRODUCTS: P["prod:" + p["key"]] = f"urunler/{p['slug']}/"
NAV_PATH = {"home": "home", "about": "about", "systems": "svc:systems", "products": "products", "water": "svc:water",
            "service": "svc:maintenance", "regions": "regions", "faq": "faq", "contact": "contact"}

def neigh_path(name): return f"kepez-{slugify(name)}-gunisi/"
def lp(lang, key): return f"{lang}/{P[key]}"
def rel(cur, target):
    """cur ve target site köküne göre yollar ('tr/iletisim/'). Göreli bağlantı döndürür."""
    cur_dir = cur if cur.endswith("/") or cur == "" else os.path.dirname(cur) + "/"
    if target.endswith("/") or target == "":
        r = os.path.relpath(target or ".", cur_dir or ".")
        return "./" if r == "." else r + "/"
    return os.path.relpath(target, cur_dir or ".")
def absu(path): return f"{SITE}/{path}"

def wa_link(text): return f"https://wa.me/{B['whatsapp_number']}?text=" + urllib.parse.quote(text)

# ---------------- ikonlar ----------------
ICONS = {
    "mail": '<path d="M3 5h18a1 1 0 0 1 1 1v12a1 1 0 0 1-1 1H3a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1zm1 2.2V17h16V7.2l-8 5.3-8-5.3zM5.6 7l6.4 4.2L18.4 7H5.6z"/>',
    "star": '<path d="M12 3.2l2.7 5.5 6.1.9-4.4 4.3 1 6-5.4-2.9-5.4 2.9 1-6-4.4-4.3 6.1-.9z" fill="currentColor" stroke="none"/>',
 "phone": '<path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.46.57 3.6a1 1 0 0 1-.25 1z"/>',
 "wa": '<path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.2-.4.3-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6.5-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.2-1.2-.1-.1-.3-.2-.5-.3z"/>',
 "sun": '<circle cx="12" cy="12" r="4.5"/><path d="M12 1.5v3M12 19.5v3M1.5 12h3M19.5 12h3M4.6 4.6l2.1 2.1M17.3 17.3l2.1 2.1M4.6 19.4l2.1-2.1M17.3 6.7l2.1-2.1" stroke="currentColor" stroke-width="2" stroke-linecap="round" fill="none"/>',
 "panel": '<path d="M4 6h16l-2 12H2z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><path d="M8.7 6 7 18M13.3 6 12.3 18M3 12h16" stroke="currentColor" stroke-width="1.6" fill="none"/>',
 "tank": '<rect x="2.5" y="6" width="19" height="10" rx="5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M7 16v5M17 16v5M12 2v4" stroke="currentColor" stroke-width="2" fill="none" stroke-linecap="round"/>',
 "wrench": '<path d="M14.7 6.3a4 4 0 0 0-5.2 5.2L3 18l3 3 6.5-6.5a4 4 0 0 0 5.2-5.2l-2.5 2.5-2.5-.5-.5-2.5z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/>',
 "parts": '<circle cx="12" cy="12" r="3" fill="none" stroke="currentColor" stroke-width="2"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M5 5l2 2M17 17l2 2M5 19l2-2M17 7l2-2" stroke="currentColor" stroke-width="2" stroke-linecap="round" fill="none"/>',
 "drop": '<path d="M12 2.5s7 7.6 7 12.5a7 7 0 0 1-14 0C5 10.1 12 2.5 12 2.5z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><path d="M9 15a3 3 0 0 0 3 3" stroke="currentColor" stroke-width="2" fill="none" stroke-linecap="round"/>',
 "pipe": '<path d="M3 7h9a4 4 0 0 1 4 4v10M3 11h9v10" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><path d="M1.5 5.5v7M14 21h4" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>',
 "check": '<path d="M5 12.5l4.2 4.2L19 7" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>',
 "pin": '<path d="M12 22s7-6.6 7-12a7 7 0 0 0-14 0c0 5.4 7 12 7 12z" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="10" r="2.6" fill="none" stroke="currentColor" stroke-width="2"/>',
 "clock": '<circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="2"/><path d="M12 7v5l3 2" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>',
 "family": '<circle cx="8" cy="7" r="3" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="17" cy="9" r="2.4" fill="none" stroke="currentColor" stroke-width="2"/><path d="M2.5 20a5.5 5.5 0 0 1 11 0M13.5 20a4 4 0 0 1 8 0" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>',
 "menu": '<path d="M3 6h18M3 12h18M3 18h18" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/>',
 "close": '<path d="M5 5l14 14M19 5 5 19" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/>',
 "insta": '<rect x="3" y="3" width="18" height="18" rx="5" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="12" r="4" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="17.3" cy="6.7" r="1.2"/>',
 "fb": '<path d="M14 8h3V4h-3a4 4 0 0 0-4 4v2H7v4h3v8h4v-8h3l1-4h-4V8.5a.5.5 0 0 1 .5-.5z"/>',
 "yt": '<path d="M22 8.2a3 3 0 0 0-2.1-2.1C18 5.6 12 5.6 12 5.6s-6 0-7.9.5A3 3 0 0 0 2 8.2 31 31 0 0 0 1.6 12 31 31 0 0 0 2 15.8a3 3 0 0 0 2.1 2.1c1.9.5 7.9.5 7.9.5s6 0 7.9-.5a3 3 0 0 0 2.1-2.1 31 31 0 0 0 .4-3.8 31 31 0 0 0-.4-3.8zM10 15V9l5.2 3z"/>',
 "play": '<path d="M8 5v14l11-7z"/>',
 "arrow": '<path d="M5 12h14M13 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>',
}
def icon(name, cls="ic"):
    return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true" fill="currentColor">{ICONS[name]}</svg>'

# ---------------- görseller ----------------
FOTO_DIR = os.path.join(ROOT, "assets", "img", "foto")
def _exists(fn): return os.path.exists(os.path.join(FOTO_DIR, fn))
def picture(cur, img, alt, kind="card", eager=False, cls="", sizes=None):
    """Duyarlı <img>. kind: card(4:3) / wide(16:9) / tall(3:4). img 'svg:ad' ise SVG çizim."""
    if img.startswith("svg:"):
        src = rel(cur, f"assets/img/{img[4:]}.svg")
        return f'<img class="{cls}" src="{src}" alt="{E(alt)}" width="640" height="480" loading="{"eager" if eager else "lazy"}" decoding="async">'
    if kind == "wide":
        cands = [(f"{img}-wide-900.webp", 900), (f"{img}-wide-1600.webp", 1600)]; w, h = 1600, 900
    elif kind == "tall":
        cands = [(f"{img}-tall-600.webp", 600)]; w, h = 600, 800
    else:
        cands = [(f"{img}-640.webp", 640), (f"{img}-1024.webp", 1024)]; w, h = 1024, 768
    cands = [c for c in cands if _exists(c[0])]
    if not cands:  # yedek: kart görseli
        return picture(cur, img, alt, "card", eager, cls, sizes)
    srcset = ", ".join(f"{rel(cur, 'assets/img/foto/' + f)} {cw}w" for f, cw in cands)
    src = rel(cur, "assets/img/foto/" + cands[0][0])
    sizes = sizes or ("100vw" if kind == "wide" else "(max-width: 700px) 100vw, (max-width: 1100px) 50vw, 400px")
    fp = ' fetchpriority="high"' if eager else ""
    return (f'<img class="{cls}" src="{src}" srcset="{srcset}" sizes="{sizes}" alt="{E(alt)}" '
            f'width="{w}" height="{h}" loading="{"eager" if eager else "lazy"}" decoding="async"{fp}>')

# ---------------- form ----------------
def opt_label(lst, key, lang):
    for k, d in lst:
        if k == key: return d[lang]
    return ""

def form_html(lang, cur, preset=None, form_id="talep"):
    u = UI[lang]; preset = preset or {}
    def sel(name, lst, pkey):
        o = [f'<option value="">{E(u["f_select"])}</option>']
        for k, d in lst:
            s = " selected" if preset.get(pkey) == k else ""
            o.append(f'<option value="{k}"{s}>{E(d[lang])}</option>')
        return "".join(o)
    dopts = [f'<option value="">{E(u["f_select"])}</option>'] + [
        f'<option value="{E(d["name"])}"{" selected" if preset.get("district") == d["name"] else ""}>{E(d["name"])}</option>' for d in DISTRICTS
    ] + [f'<option value="__other">{E(u["f_outside"])}</option>']
    kvkk_link = f'<a href="{rel(cur, lp(lang, "kvkk"))}" target="_blank" rel="noopener">{E(u["f_kvkk_link"])}</a>'
    req = '<span class="req" aria-hidden="true">*</span>'
    opt = f' <span class="opt">({E(u["f_optional"])})</span>'
    today = datetime.date.today().isoformat()
    return f'''
<section class="form-wrap" id="{form_id}" aria-labelledby="{form_id}-h">
 <div class="form-head">
  <h2 id="{form_id}-h">{icon("wa","ic ic-wa")} {E(u["form_title"])}</h2>
  <p>{E(u["form_lead"])}</p>
  <p class="media-note">{icon("check")} {E(u["form_media"])}</p>
 </div>
 <form class="wa-form" novalidate data-preset-neigh="{E(preset.get("neigh",""))}" data-lang="{lang}">
  <div class="err-summary" role="alert" hidden></div>
  <div class="grid2">
   <div class="field"><label for="{form_id}-name">{E(u["f_name"])}{req}</label>
    <input id="{form_id}-name" name="name" type="text" autocomplete="name" required minlength="3" maxlength="80"><p class="ferr" hidden></p></div>
   <div class="field"><label for="{form_id}-phone">{E(u["f_phone"])}{req}</label>
    <input id="{form_id}-phone" name="phone" type="tel" inputmode="tel" autocomplete="tel" required placeholder="{E(u["f_phone_ph"])}" maxlength="20"><p class="ferr" hidden></p></div>
   <div class="field"><label for="{form_id}-category">{E(u["f_category"])}{req}</label>
    <select id="{form_id}-category" name="category" required>{sel("category", CATEGORIES, "category")}</select><p class="ferr" hidden></p></div>
   <div class="field"><label for="{form_id}-service">{E(u["f_service"])}{req}</label>
    <select id="{form_id}-service" name="service" required>{sel("service", SERVICE_TYPES, "service")}</select><p class="ferr" hidden></p></div>
   <div class="field"><label for="{form_id}-system">{E(u["f_system"])}{req}</label>
    <select id="{form_id}-system" name="system" required>{sel("system", SYSTEM_TYPES, "system")}</select><p class="ferr" hidden></p></div>
   <div class="field"><label for="{form_id}-date">{E(u["f_date"])}{opt}</label>
    <input id="{form_id}-date" name="date" type="date" min="{today}"><p class="ferr" hidden></p></div>
   <div class="field"><label for="{form_id}-district">{E(u["f_district"])}{req}</label>
    <select id="{form_id}-district" name="district" required>{"".join(dopts)}</select><p class="ferr" hidden></p></div>
   <div class="field neigh-field"><label for="{form_id}-neigh">{E(u["f_neigh"])}{req}</label>
    <select id="{form_id}-neigh" name="neigh" required disabled><option value="">{E(u["f_select_district_first"])}</option></select><p class="ferr" hidden></p></div>
   <div class="field other-field" hidden><label for="{form_id}-other">{E(u["f_neigh_other"])}{req}</label>
    <input id="{form_id}-other" name="other" type="text" maxlength="100"><p class="ferr" hidden></p>
    <p class="hint">{E(u["f_outside_note"])}</p></div>
  </div>
  <div class="field"><label for="{form_id}-address">{E(u["f_address"])}{req}</label>
   <input id="{form_id}-address" name="address" type="text" autocomplete="street-address" required maxlength="200" placeholder="{E(u["f_address_ph"])}"><p class="ferr" hidden></p></div>
  <div class="field"><label for="{form_id}-desc">{E(u["f_desc"])}{req}</label>
   <textarea id="{form_id}-desc" name="desc" rows="4" required minlength="10" maxlength="1000" placeholder="{E(u["f_desc_ph"])}">{E(preset.get("desc",""))}</textarea><p class="ferr" hidden></p></div>
  <div class="field"><label for="{form_id}-extra">{E(u["f_extra"])}{opt}</label>
   <textarea id="{form_id}-extra" name="extra" rows="2" maxlength="500" placeholder="{E(u["f_extra_ph"])}"></textarea></div>
  <div class="field check"><input id="{form_id}-kvkk" name="kvkk" type="checkbox" required>
   <label for="{form_id}-kvkk">{u["f_kvkk"].replace("{link}", kvkk_link)}</label><p class="ferr" hidden></p></div>
  <button type="submit" class="btn btn-wa btn-lg btn-block">{icon("wa")} {E(u["f_submit"])}</button>
  <p class="form-note">{E(u["f_note"])}</p>
  <div class="form-ok" role="status" hidden><p>{E(u["ok_opened"])}</p><a class="btn btn-wa" target="_blank" rel="noopener" href="#">{icon("wa")} {E(u["ok_link"])}</a></div>
 </form>
</section>'''

def js_i18n(lang):
    u = UI[lang]
    return {"e_required": u["e_required"], "e_phone": u["e_phone"], "e_name": u["e_name"], "e_desc": u["e_desc"],
            "e_kvkk": u["e_kvkk"], "e_date": u["e_date"], "e_summary": u["e_summary"], "msg_intro": u["msg_intro"],
            "msg": u["msg"], "select": u["f_select"], "first": u["f_select_district_first"], "wa": B["whatsapp_number"]}

# ---------------- şema ----------------
BIZ_ID = f"{SITE}/#business"
def business_schema(lang):
    s = B["social"]
    return {"@context": "https://schema.org", "@type": "HomeAndConstructionBusiness", "@id": BIZ_ID,
            "name": f'{B["brand"]} – {B["legal_name"]}', "alternateName": ["Pınar Isı", "Antalya Günısı", B["brand_sub"]],
            "url": absu(f"{lang}/"), "telephone": B["phone_tel"], "email": B["email"], "image": [absu("assets/img/og-pinar-isi.jpg"), absu("assets/img/foto/pinar-isi-magaza-kepez-640.webp")],
            "logo": absu("assets/img/logo.svg"), "foundingDate": str(B["founded"]),
            "address": {"@type": "PostalAddress", "streetAddress": "Esentepe Mah. Şehitler Cad. No:39A",
                        "addressLocality": "Kepez", "addressRegion": "Antalya", "postalCode": B["address"]["postal_code"],
                        "addressCountry": "TR"},
            "hasMap": B["maps_listing_url"],
            "openingHoursSpecification": [{"@type": "OpeningHoursSpecification",
                "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
                "opens": "00:00", "closes": "23:59"}] if B.get("open_24_7") else [],
            "areaServed": [{"@type": "City", "name": "Antalya"}] + [{"@type": "AdministrativeArea", "name": f'{d["name"]}, Antalya'} for d in DISTRICTS],
            "sameAs": [s["instagram"], s["facebook"], s["youtube"]],
            "knowsLanguage": ["tr"]}

def video_schemas():
    """Ana sayfadaki YouTube videoları için VideoObject (Google video zengin sonuçları)."""
    meta = CFG.get("youtube_video_meta", {}); out = []
    for v in CFG.get("youtube_videos", []):
        m = meta.get(v)
        if not m: continue
        out.append({"@context": "https://schema.org", "@type": "VideoObject", "name": m["name"], "description": m["description"],
                    "thumbnailUrl": [f"https://i.ytimg.com/vi/{v}/hqdefault.jpg"], "uploadDate": m["uploadDate"],
                    "duration": m["duration"], "embedUrl": f"https://www.youtube-nocookie.com/embed/{v}",
                    "contentUrl": f"https://www.youtube.com/shorts/{v}", "publisher": {"@id": BIZ_ID}})
    return out

def breadcrumb_schema(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": absu(p)} for i, (n, p) in enumerate(items)]}

# ---------------- sayfa kaydı ----------------
PAGES = []      # tüm sayfalar
GROUPS = {}     # hreflang grubu -> {dil: yol}

def add_page(**kw):
    kw.setdefault("noindex", False); kw.setdefault("schemas", []); kw.setdefault("crumbs", [])
    kw.setdefault("preset", None); kw.setdefault("form", True); kw.setdefault("og_image", "assets/img/og-pinar-isi.jpg")
    kw.setdefault("redirect", None); kw.setdefault("nav", None); kw.setdefault("hero", None)
    PAGES.append(kw)
    if kw.get("group") and not kw["noindex"] and not kw["redirect"]:
        GROUPS.setdefault(kw["group"], {})[kw["lang"]] = kw["path"]

# ---------------- ortak parçalar ----------------
# ---------------- yılbaşı şeridi ----------------
SEASON_TXT = {
    "tr": ("Mutlu Yıllar 2027!", "Yeni yılda da 7/24 hizmetinizdeyiz.", "Kapat"),
    "en": ("Merry Christmas & Happy New Year 2027!", "We're here for you 24/7.", "Close"),
    "ru": ("С Рождеством и Новым 2027 годом!", "Мы на связи 24/7.", "Закрыть"),
    "de": ("Frohe Weihnachten & ein gutes neues Jahr 2027!", "Wir sind 24/7 für Sie da.", "Schließen"),
}
SEASON_SVG_TREE = ('<svg class="xm-tree" viewBox="0 0 28 36" width="22" height="28" aria-hidden="true" focusable="false">'
    '<path d="M14 5 6 16h4l-6 8h5l-6 8h22l-6-8h5l-6-8h4z" fill="none" stroke="#f5c451" stroke-width="1.4" stroke-linejoin="round"/>'
    '<path class="xm-star" d="m14 0 1.3 2.8 3 .3-2.3 2 .7 3L14 6.6l-2.7 1.5.7-3-2.3-2 3-.3z" fill="#f5c451"/>'
    '<circle class="xm-l" cx="12" cy="14" r="1.2" fill="#fff"/><circle class="xm-l d2" cx="16.5" cy="20" r="1.2" fill="#f5c451"/>'
    '<circle class="xm-l d3" cx="10" cy="26" r="1.2" fill="#fff"/><circle class="xm-l" cx="18" cy="28" r="1.2" fill="#f5c451"/></svg>')

def _deer(x, y):
    return (f'<g transform="translate({x} {y})"><path d="M4 18C8 14 18 13 26 14L30 9C31 7 34 6 36 7L38 8 36 10 33 11 31 16C30 19 28 20 26 20L34 24 33 26 24 21C20 22 15 22 12 21L4 26 2 25 9 20C6 20 4 19 4 18Z"/>'
            f'<path d="M33 7 31 2M32 4 29 3M34 6 36 1M35 3 38 2" stroke="#f5c451" stroke-width="1.1" fill="none" stroke-linecap="round"/></g>')
SEASON_SVG_SLEIGH = ('<svg class="xm-sleigh" viewBox="0 0 200 50" width="150" height="38" aria-hidden="true" focusable="false"><g fill="#f5c451">'
    + _deer(0, 14) + _deer(36, 10) + _deer(72, 6) +
    '<path d="M108 13Q118 16 124 24" stroke="#f5c451" stroke-width=".9" fill="none"/>'
    '<path d="M122 24h46c4 0 6 4 4 8l-4 4h-40c-4 0-6-4-6-8z"/><path d="M118 41h58c6 0 8-4 6-8" stroke="#f5c451" stroke-width="1.8" fill="none" stroke-linecap="round"/>'
    '<path d="M144 15h14v10h-14z"/><circle cx="151" cy="11" r="4"/><path d="M146 9q5-9 11-1z"/><circle cx="159" cy="6" r="1.3"/>'
    '<circle cx="164" cy="19" r="6"/></g>'
    '<g class="xm-trail" fill="#fff"><circle cx="186" cy="30" r="1.2"/><circle cx="194" cy="26" r=".9"/><circle cx="190" cy="36" r=".8"/></g></svg>')
SEASON_SNOW = "".join(f'<i style="left:{l}%;animation-delay:{d}s;animation-duration:{t}s;width:{w}px;height:{w}px"></i>'
    for l, d, t, w in [(3,0,7,3),(9,2.5,9,2),(15,1,8,4),(22,4,10,2),(28,0.5,7.5,3),(35,3,9,2),(41,1.8,8,3),(48,5,10,2),
                       (54,0.8,7,4),(61,2.2,9.5,2),(67,4.4,8,3),(73,1.2,10,2),(80,3.6,7.5,3),(86,0.3,9,2),(92,2.8,8,4),(97,5.2,9,2)])

def season_banner(lang):
    sb = CFG.get("seasonal_banner") or {}
    until = sb.get("until")
    if not until or datetime.date.today().isoformat() >= until:
        return ""
    t1, t2, close = SEASON_TXT[lang]
    # Şerit sunucudan görünür gelir; hemen ardındaki küçük betik tarih geçtiyse veya ziyaretçi kapattıysa
    # boyamadan önce kaldırır (yerleşim kayması olmaz).
    return (f'<div class="xmas" id="xmas" role="region" aria-label="{E(t1)}">'
            f'<div class="xm-snow" aria-hidden="true">{SEASON_SNOW}</div><div class="xm-fly" aria-hidden="true">{SEASON_SVG_SLEIGH}</div>'
            f'<div class="wrap xmas-in">{SEASON_SVG_TREE}<p><strong class="xm-gold">{E(t1)}</strong> <span>{E(t2)}</span></p>'
            f'<button type="button" class="xmas-x" aria-label="{E(close)}">&times;</button></div></div>'
            f'<script>(function(){{var b=document.getElementById("xmas");var k="pi_xmas_off";var off=false;'
            f'try{{off=sessionStorage.getItem(k)==="1"}}catch(e){{}}'
            f'if(off||new Date()>=new Date("{until}T00:00:00+03:00")){{b.remove();return}}'
            f'b.querySelector(".xmas-x").addEventListener("click",function(){{try{{sessionStorage.setItem(k,"1")}}catch(e){{}}b.remove()}})}})();</script>')

def header(lang, cur, page):
    u = UI[lang]; navkey = page.get("nav")
    alt_links = []
    group = GROUPS.get(page.get("group"), {}) if page.get("group") else {}
    for L in LANGS:
        target = group.get(L) or page.get("lang_fallback", {}).get(L) or f"{L}/"
        cls = ' aria-current="true" class="on"' if L == lang else ""
        alt_links.append(f'<a href="{rel(cur, target)}" hreflang="{L}" lang="{L}"{cls} title="{LANG_NAMES[L]}">{L.upper()}</a>')
    nav = []
    for k, label in u["nav"].items():
        if k == "services": continue
        target = lp(lang, NAV_PATH[k])
        cur_attr = ' aria-current="page"' if navkey == k else ""
        nav.append(f'<li><a href="{rel(cur, target)}"{cur_attr}>{E(label)}</a></li>')
    req = rel(cur, lp(lang, "request"))
    return f'''<a class="skip" href="#main">{E(u["skip"])}</a>
{season_banner(lang)}<div class="topbar"><div class="wrap topbar-in">
 <a class="tb-item" href="tel:{B["phone_tel"]}">{icon("phone")} <span>{B["phone_display"]}</span></a>
 <a class="tb-item hide-sm" href="{wa_link(u["wa_default"])}" target="_blank" rel="noopener">{icon("wa")} <span>{E(u["whatsapp"])}: {B["whatsapp_display"]}</span></a>
 <span class="tb-item hide-sm">{icon("sun")} {E(u["since"])}</span>
 <nav class="langs" aria-label="{E(u["lang_label"])}">{"".join(alt_links)}</nav>
</div></div>
<header class="site-header"><div class="wrap hdr-in">
 <a class="brand" href="{rel(cur, f"{lang}/")}" aria-label="Antalya Günısı – Pınar Isı">
  <img src="{rel(cur, "assets/img/logo.svg")}" alt="" width="44" height="44">
  <span class="brand-txt"><strong>ANTALYA GÜNISI</strong><small>Pınar Güneş Enerjili Sıcak Su Sistemleri</small></span>
 </a>
 <a class="hdr-phone" href="tel:{B["phone_tel"]}">{icon("phone")} {B["phone_display"]}</a>
 <a class="btn btn-wa hdr-cta" href="{req}#talep">{icon("wa")} {E(u["wa_request"])}</a>
 <button class="menu-btn" type="button" aria-expanded="false" aria-controls="mainnav" aria-label="{E(u["menu"])}">{icon("menu","ic i-open")}{icon("close","ic i-close")}</button>
 <nav id="mainnav" class="mainnav" aria-label="{E(u["menu"])}"><ul>{"".join(nav)}</ul>
  <a class="btn btn-wa nav-cta" href="{req}#talep">{icon("wa")} {E(u["wa_request"])}</a></nav>
</div></header>'''

def footer(lang, cur):
    u = UI[lang]; s = B["social"]
    svc = "".join(f'<li><a href="{rel(cur, lp(lang, "svc:" + x["key"]))}">{E(x[lang]["name"])}</a></li>' for x in SERVICES)
    reg = "".join(f'<li><a href="{rel(cur, lp(lang, "dist:" + d["key"]))}">{E(u["district_page"].format(d=d["name"]))}</a></li>' for d in DISTRICTS)
    reg += f'<li><a href="{rel(cur, lp(lang, "regions"))}">{E(u["all_regions"])}</a></li>'
    corp = "".join(f'<li><a href="{rel(cur, lp(lang, k))}">{E(u["nav"][n])}</a></li>' for k, n in [("about", "about"), ("services", "services"), ("products", "products"), ("faq", "faq"), ("contact", "contact")])
    corp += f'<li><a href="{rel(cur, lp(lang, "price"))}">{E(PRICE[lang]["footer_label"])}</a></li>'
    legal = "".join(f'<a href="{rel(cur, lp(lang, k))}">{E(u[k])}</a>' for k in ["privacy", "kvkk", "cookies"])
    if GTM: legal += f'<button type="button" class="link-btn cookie-settings">{E(u["consent_settings"])}</button>'
    return f'''<footer class="site-footer"><div class="wrap">
 <div class="f-grid">
  <div class="f-col f-about">
   <a class="brand brand-f" href="{rel(cur, f"{lang}/")}"><img src="{rel(cur, "assets/img/logo.svg")}" alt="" width="40" height="40" loading="lazy"><span class="brand-txt"><strong>ANTALYA GÜNISI</strong><small>{E(B["legal_name"])}</small></span></a>
   <p>{E(u["footer_about"])}</p>
   <div class="social">
    <a href="{s["instagram"]}" target="_blank" rel="noopener" aria-label="Instagram">{icon("insta")}</a>
    <a href="{s["facebook"]}" target="_blank" rel="noopener" aria-label="Facebook">{icon("fb")}</a>
    <a href="{s["youtube"]}" target="_blank" rel="noopener" aria-label="YouTube">{icon("yt")}</a>
   </div>
  </div>
  <div class="f-col"><h2 class="f-h">{E(u["footer_services"])}</h2><ul>{svc}</ul></div>
  <div class="f-col"><h2 class="f-h">{E(u["footer_regions"])}</h2><ul>{reg}</ul></div>
  <div class="f-col"><h2 class="f-h">{E(u["footer_contact"])}</h2>
   <address>
    <p>{icon("pin")} {E(B["address"]["full"])}</p>
    <p>{icon("phone")} <a href="tel:{B["phone_tel"]}">{B["phone_display"]}</a></p>
    <p>{icon("wa")} <a href="{wa_link(u["wa_default"])}" target="_blank" rel="noopener">{B["whatsapp_display"]}</a></p>
    <p>{icon("mail")} <a href="mailto:{B["email"]}">{B["email"]}</a></p>
    <p>{icon("clock")} {E(u["open247"])}</p>
   </address>
   <ul class="f-corp">{corp}</ul>
  </div>
 </div>
 <div class="f-bottom"><p>© {YEAR} {E(B["legal_name"])} · {E(u["rights"])}</p><nav class="f-legal" aria-label="{E(u["footer_legal"])}">{legal}</nav></div>
</div></footer>'''

def floating(lang, cur, page):
    u = UI[lang]
    text = u["wa_page"].format(page=page["h1"]) if page["key"] != "home" else u["wa_default"]
    req = rel(cur, lp(lang, "request")) + "#talep"
    return f'''<a class="wa-float" href="{wa_link(text)}" target="_blank" rel="noopener" aria-label="{E(u["whatsapp"])}">{icon("wa")}<span>{E(u["whatsapp"])}</span></a>
<div class="mobile-bar">
 <a href="tel:{B["phone_tel"]}" class="mb-call">{icon("phone")} {E(u["call_short"])}</a>
 <a href="{wa_link(text)}" target="_blank" rel="noopener" class="mb-wa">{icon("wa")} {E(u["whatsapp"])}</a>
 <a href="{req}" class="mb-req">{icon("wrench")} {E(u["wa_request_short"])}</a>
</div>
{cookie_banner(lang, cur)}'''

def cookie_banner(lang, cur):
    u = UI[lang]; link = f'<a href="{rel(cur, lp(lang, "cookies"))}">{E(u["cookie_link"])}</a>'
    if GTM:
        return (f'<div class="cookie cookie-consent" role="dialog" aria-label="{E(u["consent_settings"])}" hidden><p>{E(u["consent_text"])} {link}.</p>'
                f'<div class="ck-btns"><button type="button" class="btn btn-sm btn-ghost" data-consent="denied">{E(u["consent_reject"])}</button>'
                f'<button type="button" class="btn btn-sm" data-consent="granted">{E(u["consent_accept"])}</button></div></div>')
    return (f'<div class="cookie" role="region" aria-label="Cookies" hidden><p>{E(u["cookie_text"])} {link}.</p>'
            f'<button type="button" class="btn btn-sm" data-consent="ok">{E(u["cookie_ok"])}</button></div>')

def breadcrumbs_html(lang, cur, crumbs):
    if not crumbs: return ""
    items = []
    for i, (name, path) in enumerate(crumbs):
        if i == len(crumbs) - 1: items.append(f'<li aria-current="page">{E(name)}</li>')
        else: items.append(f'<li><a href="{rel(cur, path)}">{E(name)}</a></li>')
    return f'<nav class="crumbs wrap" aria-label="Breadcrumb"><ol>{"".join(items)}</ol></nav>'

def gtm_head():
    if not GTM: return ""
    return ("<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}"
            "gtag('consent','default',{ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied',analytics_storage:'denied',"
            "functionality_storage:'granted',security_storage:'granted',wait_for_update:500});"
            "gtag('set','ads_data_redaction',true);gtag('set','url_passthrough',true);"
            "try{if(localStorage.getItem('pi_consent')==='granted'){gtag('consent','update',{ad_storage:'granted',ad_user_data:'granted',ad_personalization:'granted',analytics_storage:'granted'});}}catch(e){}"
            "</script>\n"
            "<script>(function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({'gtm.start':new Date().getTime(),event:'gtm.js'});var f=d.getElementsByTagName(s)[0],"
            "j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);"
            f"}})(window,document,'script','dataLayer','{GTM}');</script>\n")

def gtm_body():
    if not GTM: return ""
    return (f'\n<noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM}" height="0" width="0" '
            'style="display:none;visibility:hidden" title="GTM"></iframe></noscript>')

def render(page):
    lang, cur = page["lang"], page["path"]
    u = UI[lang]
    if page["redirect"]:
        tgt = page["redirect"]
        return f'''<!DOCTYPE html><html lang="{lang}"><head><meta charset="utf-8"><title>{E(page["title"])}</title>
<meta name="robots" content="noindex,follow"><link rel="canonical" href="{absu(tgt)}">
<meta http-equiv="refresh" content="0; url={rel(cur, tgt)}"></head>
<body><p><a href="{rel(cur, tgt)}">{E(page["title"])}</a></p></body></html>'''
    canonical = absu(cur)
    alts = ""
    group = GROUPS.get(page.get("group"), {}) if (page.get("group") and not page["noindex"]) else {}
    for L, pth in group.items():
        alts += f'\n<link rel="alternate" hreflang="{L}" href="{absu(pth)}">'
    if "tr" in group:
        alts += f'\n<link rel="alternate" hreflang="x-default" href="{absu(group["tr"])}">'
    schemas = list(page["schemas"])
    if page["crumbs"]:
        schemas.append(breadcrumb_schema(page["crumbs"]))
    ld = "".join(f'\n<script type="application/ld+json">{json.dumps(s, ensure_ascii=False, separators=(",", ":"))}</script>' for s in schemas)
    gsv = CFG.get("analytics", {}).get("google_site_verification", "")
    gsv_tag = f'\n<meta name="google-site-verification" content="{E(gsv)}">' if gsv else ""
    msv = CFG.get("analytics", {}).get("bing_site_verification", "")
    if msv:
        gsv_tag += f'\n<meta name="msvalidate.01" content="{E(msv)}">'
    robots = "noindex,follow" if page["noindex"] else "index,follow,max-image-preview:large"
    og_img = absu(page["og_image"])
    css = rel(cur, "assets/css/style.css") + f"?v={ASSET_V}"
    js = rel(cur, "assets/js/main.js") + f"?v={ASSET_V}"
    regjs = rel(cur, "assets/js/regions.js") + f"?v={ASSET_V}"
    font = rel(cur, "assets/fonts/inter-latin-wght-normal.woff2")
    form = form_html(lang, cur, page["preset"]) if page["form"] else ""
    i18n = json.dumps(js_i18n(lang), ensure_ascii=False)
    return f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{E(page["title"])}</title>
<meta name="description" content="{E(page["meta"])}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{canonical}">{alts}
<meta name="theme-color" content="#0b2545">
<meta name="format-detection" content="telephone=no">{gsv_tag}
<meta property="og:type" content="website">
<meta property="og:site_name" content="Antalya Günısı – Pınar Isı">
<meta property="og:locale" content="{LOCALES[lang]}">
<meta property="og:title" content="{E(page["title"])}">
<meta property="og:description" content="{E(page["meta"])}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{og_img}">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{E(page["title"])}">
<meta name="twitter:description" content="{E(page["meta"])}">
<meta name="twitter:image" content="{og_img}">
<link rel="icon" href="{rel(cur, "assets/img/favicon.svg")}" type="image/svg+xml">
<link rel="icon" href="{rel(cur, "favicon.ico")}" sizes="32x32">
<link rel="apple-touch-icon" href="{rel(cur, "assets/img/apple-touch-icon.png")}">
<link rel="preload" href="{font}" as="font" type="font/woff2" crossorigin>
{gtm_head()}<link rel="stylesheet" href="{css}">{ld}
</head>
<body class="pg-{page["key"].replace(":", "-")}">{gtm_body()}
{header(lang, cur, page)}
<main id="main">
{page.get("hero") or ""}
{breadcrumbs_html(lang, cur, page["crumbs"])}
{page["body"]}
{f'<div class="wrap form-section">{form}</div>' if form else ""}
</main>
{footer(lang, cur)}
{floating(lang, cur, page)}
<script id="pi-i18n" type="application/json">{i18n}</script>
<script src="{regjs}" defer></script>
<script src="{js}" defer></script>
</body>
</html>'''

# ---------------- içerik blokları ----------------
def section(inner, cls="", sid=""):
    return f'<section class="sec {cls}"{f" id={chr(34)}{sid}{chr(34)}" if sid else ""}><div class="wrap">{inner}</div></section>'

def svc_cards(lang, cur, keys=None, qs=""):
    out = []
    for s in SERVICES:
        if keys and s["key"] not in keys: continue
        t = s[lang]; href = rel(cur, lp(lang, "svc:" + s["key"])) + qs
        badge = ' card-water' if s["key"] == "water" else ""
        out.append(f'''<article class="card{badge}"><a href="{href}" class="card-link">
 <div class="card-img">{picture(cur, s["img"], t["name"] + " – Pınar Isı Antalya")}</div>
 <div class="card-body"><span class="card-ic">{icon(s["icon"])}</span><h3>{E(t["name"])}</h3><p>{E(t["short"])}</p>
 <span class="more">{E(UI[lang]["read_more"])} {icon("arrow")}</span></div></a></article>''')
    return f'<div class="cards">{"".join(out)}</div>'

def faq_html(items, open_first=False):
    return '<div class="faq">' + "".join(
        f'<details{" open" if (open_first and i == 0) else ""}><summary>{E(q)}</summary><div class="ans"><p>{E(a)}</p></div></details>'
        for i, (q, a) in enumerate(items)) + "</div>"

def cta_band(lang, cur, text=None):
    u = UI[lang]
    return f'''<div class="cta-band"><p>{E(text or u["product_lead"])}</p><div class="btns">
<a class="btn btn-wa" href="#talep">{icon("wa")} {E(u["request_service"])}</a>
<a class="btn btn-ghost" href="tel:{B["phone_tel"]}">{icon("phone")} {E(u["call"])}</a></div></div>'''

def district_chips(lang, cur, active=None):
    out = []
    for d in DISTRICTS:
        a = ' aria-current="page"' if d["key"] == active else ""
        out.append(f'<a class="chip" href="{rel(cur, lp(lang, "dist:" + d["key"]))}"{a}>{icon("pin")} {E(d["name"])} <small>{len(d["neighborhoods"])}</small></a>')
    return f'<div class="chips">{"".join(out)}</div>'

def neigh_list_html(lang, cur, d, linked=False):
    items = []
    for n in d["neighborhoods"]:
        if linked and lang == "tr":
            items.append(f'<li><a href="{rel(cur, "tr/" + neigh_path(n))}">{E(n)}</a></li>')
        else:
            items.append(f"<li>{E(n)}</li>")
    return f'<ul class="neigh-list">{"".join(items)}</ul>'

def gallery_html(lang, cur):
    items = "".join(f'<figure class="g-item">{picture(cur, img, alts[lang], sizes="(max-width:700px) 50vw, 300px")}<figcaption>{E(alts[lang])}</figcaption></figure>' for img, alts in GALLERY)
    return f'<div class="gallery">{items}</div>'

def videos_html(lang):
    vids = CFG.get("youtube_videos", [])
    if not vids: return ""
    items = "".join(f'''<div class="yt" data-id="{v}"><button type="button" class="yt-btn" aria-label="YouTube video {i+1} – Pınar Isı">
<img src="https://i.ytimg.com/vi/{v}/hqdefault.jpg" alt="Pınar Isı YouTube video {i+1}" loading="lazy" width="480" height="360">
<span class="yt-play">{icon("play")}</span></button></div>''' for i, v in enumerate(vids))
    return f'<div class="yt-grid">{items}</div>'

SHOP_CAP = {'tr': 'Dükkânımız: Esentepe Mah. Şehitler Cad. No:39A, Kepez/Antalya', 'en': 'Our shop: Esentepe Mah. Şehitler Cad. No:39A, Kepez/Antalya', 'ru': 'Наш магазин: Esentepe Mah. Şehitler Cad. No:39A, Кепез/Анталья', 'de': 'Unser Geschäft: Esentepe Mah. Şehitler Cad. Nr. 39A, Kepez/Antalya'}
MAP_TITLE = {"tr": "Pınar Isı konumu – Google Haritalar", "en": "Pınar Isı location – Google Maps",
             "ru": "Pınar Isı на карте – Google Карты", "de": "Pınar Isı Standort – Google Maps"}

def map_block(lang):
    u = UI[lang]
    # Harita kodu aynen kullanılır; yalnızca ekran okuyucular için title eklenir.
    frame = re.sub(r"<iframe\b", f'<iframe title="{E(MAP_TITLE[lang])}"', B["maps_iframe"], count=1)
    return f'''<div class="map-box">{frame}</div>
<div class="map-links"><a class="btn btn-navy" href="{B["maps_directions_url"]}" target="_blank" rel="noopener">{icon("pin")} {E(u["directions"])}</a>
<a class="btn btn-ghost" href="{B["maps_listing_url"]}" target="_blank" rel="noopener">{E(u["open_maps"])}</a>
<a class="btn btn-review" href="{B["google_review_url"]}" target="_blank" rel="noopener">{icon("star")} {E(u["review_us"])}</a></div>'''

def contact_cards(lang, cur):
    u = UI[lang]; s = B["social"]
    return f'''<div class="contact-cards">
 <div class="cc">{icon("pin")}<div><h3>{E(u["address"])}</h3><p>{E(B["address"]["full"])}</p></div></div>
 <div class="cc">{icon("phone")}<div><h3>{E(u["phone"])}</h3><p><a href="tel:{B["phone_tel"]}">{B["phone_display"]}</a></p></div></div>
 <div class="cc">{icon("wa")}<div><h3>WhatsApp</h3><p><a href="{wa_link(u["wa_default"])}" target="_blank" rel="noopener">{B["whatsapp_display"]}</a></p><p class="small">{E(u["open247"])}</p></div></div>
 <div class="cc">{icon("mail")}<div><h3>{E(u["email_corp"])}</h3><p><a href="mailto:{B["email"]}">{B["email"]}</a></p></div></div>
 <div class="cc">{icon("insta")}<div><h3>{E(u["social"])}</h3><p class="social-inline"><a href="{s["instagram"]}" target="_blank" rel="noopener">Instagram</a> · <a href="{s["facebook"]}" target="_blank" rel="noopener">Facebook</a> · <a href="{s["youtube"]}" target="_blank" rel="noopener">YouTube</a></p></div></div>
</div>'''

def page_head(h1, lead=None, img=None, cur=None, alt=None):
    if img:
        return f'''<section class="phead phead-img"><div class="wrap phead-in"><div class="phead-txt"><h1>{E(h1)}</h1>{f"<p class=lead>{E(lead)}</p>" if lead else ""}</div>
<div class="phead-pic">{picture(cur, img, alt or h1, "card", eager=True, sizes="(max-width:900px) 100vw, 520px")}</div></div></section>'''
    return f'<section class="phead"><div class="wrap"><h1>{E(h1)}</h1>{f"<p class=lead>{E(lead)}</p>" if lead else ""}</div></section>'

# ---------------- sayfa üreticileri ----------------
def build_pages():
    for lang in LANGS:
        u = UI[lang]; H = HOME[lang]; home = f"{lang}/"
        crumb_home = (u["breadcrumb_home"], home)
        # ---- ANA SAYFA ----
        cur = home
        trust_ic = ["sun", "family", "wrench", "drop"]
        trust = "".join(f'<div class="trust-item">{icon(trust_ic[i])}<div><strong>{E(a)}</strong><span>{E(b)}</span></div></div>' for i, (a, b) in enumerate(H["trust"]))
        hero = f'''<section class="hero">
 <div class="hero-bg">{picture(cur, "kollektor-ve-depo-montaji", H["h1"] + " – Pınar Isı çatı montajı", "wide", eager=True)}</div>
 <div class="wrap hero-in">
  <p class="eyebrow">{icon("sun")} {E(u["slogan"])}</p>
  <h1>{E(H["h1"])}</h1>
  <p class="lead">{E(H["lead"])}</p>
  <div class="btns">
   <a class="btn btn-wa btn-lg" href="#talep">{icon("wa")} {E(u["request_service"])}</a>
   <a class="btn btn-light btn-lg" href="{rel(cur, lp(lang, "products"))}">{E(H["btn_products"])}</a>
   <a class="btn btn-outline btn-lg" href="tel:{B["phone_tel"]}">{icon("phone")} {E(u["call"])}</a>
  </div>
 </div>
</section>
<section class="trust"><div class="wrap trust-in">{trust}</div></section>'''
        why = "".join(f'<li>{icon("check")}<div><strong>{E(a)}</strong><span>{E(b)}</span></div></li>' for a, b in H["why"])
        regions_preview = district_chips(lang, cur) + f'<p class="kepez-line"><strong>Kepez</strong> – {E(u["neighborhoods_of"].format(d="Kepez"))}: ' + ", ".join(E(n) for n in KEPEZ["neighborhoods"]) + "</p>"
        water_pts = "".join(f"<li>{icon('check')} {E(x)}</li>" for x in H["water_points"])
        body = (
            section(f'<div class="sec-h"><h2>{E(H["services_h"])}</h2><p>{E(H["services_lead"])}</p></div>{svc_cards(lang, cur)}', "sec-services")
            + section(f'''<div class="why-grid"><div><h2>{E(H["why_h"])}</h2><ul class="why">{why}</ul></div>
<div class="why-pic">{picture(cur, "gunisi-montaj-ekibi-cati", H["why_h"], sizes="(max-width:900px) 100vw, 520px")}</div></div>''', "sec-alt")
            + section(f'''<div class="water-band"><div class="water-txt"><span class="tag">{icon("drop")} {E(u["nav"]["water"])}</span><h2>{E(H["water_h"])}</h2><p>{E(H["water_lead"])}</p><ul class="ticks">{water_pts}</ul>
<a class="btn btn-water" href="{rel(cur, lp(lang, "svc:water"))}">{E(u["read_more"])} {icon("arrow")}</a></div>
<div class="water-pic">{picture(cur, "su-aritma-tezgah-alti-cihaz", H["water_h"] + " – Pınar Isı montajı")}</div></div>''', "sec-water")
            + section(f'<div class="sec-h"><h2>{E(H["gallery_h"])}</h2><p>{E(H["gallery_lead"])}</p></div>{gallery_html(lang, cur)}')
            + section(f'<div class="sec-h"><h2>{E(H["videos_h"])}</h2><p>{E(H["videos_lead"])}</p></div>{videos_html(lang)}', "sec-alt")
            + section(f'<div class="sec-h"><h2>{E(H["regions_h"])}</h2><p>{E(H["regions_lead"])}</p></div>{regions_preview}<p><a class="link-arrow" href="{rel(cur, lp(lang, "regions"))}">{E(u["all_regions"])} {icon("arrow")}</a></p>')
            + section(f'<div class="sec-h"><h2>{E(H["faq_h"])}</h2></div>{faq_html(FAQ[lang][:6])}<p><a class="link-arrow" href="{rel(cur, lp(lang, "faq"))}">{E(H["faq_more"])} {icon("arrow")}</a></p>', "sec-alt")
            + section(f'<div class="sec-h"><h2>{E(H["contact_h"])}</h2></div>{contact_cards(lang, cur)}{map_block(lang)}')
        )
        website = {"@context": "https://schema.org", "@type": "WebSite", "name": "Antalya Günısı – Pınar Isı", "url": absu(home), "inLanguage": lang, "publisher": {"@id": BIZ_ID}}
        add_page(lang=lang, path=home, key="home", group="home", nav="home", title=H["title"], meta=H["meta"], h1=H["h1"],
                 hero=hero, body=body, schemas=[business_schema(lang), website] + video_schemas(), preset={})

        # ---- HAKKIMIZDA ----
        A = ABOUT[lang]; cur = lp(lang, "about")
        vals = "".join(f"<li>{icon('check')} {E(v)}</li>" for v in A["values"])
        body = section(f'''<div class="prose-grid"><div class="prose">{"".join(f"<p>{E(p)}</p>" for p in A["body"])}
<h2>{E(A["values_h"])}</h2><ul class="ticks">{vals}</ul></div>
<div class="side-pics">{picture(cur, "pinar-isi-magaza-kepez", "Pınar Isı Günısı & Su Arıtma dükkânı – Kepez Esentepe, Şehitler Cad. 39A", "tall")}{picture(cur, "pinar-isi-servis-araci", "Pınar Isı servis aracı")}</div></div>''') \
            + section(f'<div class="sec-h"><h2>{E(HOME[lang]["gallery_h"])}</h2></div>{gallery_html(lang, cur)}', "sec-alt") \
            + section(f'<div class="sec-h"><h2>{E(HOME[lang]["services_h"])}</h2></div>{svc_cards(lang, cur)}')
        add_page(lang=lang, path=cur, key="about", group="about", nav="about", title=A["title"], meta=A["meta"], h1=A["h1"],
                 hero=page_head(A["h1"], u["slogan"]), body=body, crumbs=[crumb_home, (A["h1"], cur)],
                 schemas=[business_schema(lang)], preset={})

        # ---- FİYAT REHBERİ ----
        F = PRICE[lang]; cur = lp(lang, "price")
        factors = "".join(f'<li>{icon("check")}<div><strong>{E(a)}</strong><span>{E(b)}</span></div></li>' for a, b in F["factors"])
        steps = "".join(f"<li>{E(x)}</li>" for x in F["steps"])
        body = section(f'''<div class="prose-grid"><div class="prose">{"".join(f"<p>{E(p)}</p>" for p in F["intro"])}
<h2>{E(F["factors_h"])}</h2><ul class="why">{factors}</ul></div>
<div class="side-pics">{picture(cur, "krom-depo-iki-kollektor", F["h1"] + " – Pınar Isı", "tall")}{picture(cur, "kepez-cati-gunisi-depolari", "Kepez çatı günısı montajı – Pınar Isı")}</div></div>''') \
            + section(f'''<div class="prose"><h2>{E(F["steps_h"])}</h2><ol class="steps-list">{steps}</ol>
<h2>{E(F["repair_h"])}</h2><p>{E(F["repair"])}</p></div>{cta_band(lang, cur, F["cta"])}''', "sec-alt") \
            + section(f'<div class="sec-h"><h2>{E(F["faq_h"])}</h2></div>{faq_html(F["faq"], open_first=True)}')
        add_page(lang=lang, path=cur, key="price", group="price", title=F["title"], meta=F["meta"], h1=F["h1"],
                 hero=page_head(F["h1"], F["lead"]), body=body, crumbs=[crumb_home, (F["h1"], cur)],
                 schemas=[business_schema(lang)], preset={})

        # ---- HİZMETLER HUB ----
        t, m, h1, lead = SERVICES_HUB[lang]; cur = lp(lang, "services")
        add_page(lang=lang, path=cur, key="services", group="services", title=t, meta=m, h1=h1,
                 hero=page_head(h1, lead), body=section(svc_cards(lang, cur)), crumbs=[crumb_home, (h1, cur)], preset={})

        # ---- HİZMET SAYFALARI ----
        for s in SERVICES:
            t = s[lang]; cur = lp(lang, "svc:" + s["key"])
            scope = "".join(f"<li>{icon('check')} {E(x)}</li>" for x in t["scope"])
            systems = "".join(f'<li>{E(x)}</li>' for x in t["systems"])
            rel_cards = svc_cards(lang, cur, s["related"])
            intro = "".join(f"<p>{E(p)}</p>" for p in t["intro"])
            pic = (f'<img src="{rel(cur, "assets/img/su-aritma.svg")}" alt="{E(t["name"])}" width="640" height="480">'
                   if s["img"].startswith("svg:") else picture(cur, s["img"], t["h1"] + " – Pınar Isı", eager=True, sizes="(max-width:900px) 100vw, 520px"))
            head = f'''<section class="phead phead-img{' phead-water' if s["key"]=="water" else ''}"><div class="wrap phead-in"><div class="phead-txt">
<span class="tag">{icon(s["icon"])} {E(t["name"])}</span><h1>{E(t["h1"])}</h1><p class="lead">{E(t["short"])}</p>
<div class="btns"><a class="btn btn-wa" href="#talep">{icon("wa")} {E(u["request_service"])}</a><a class="btn btn-ghost" href="tel:{B["phone_tel"]}">{icon("phone")} {E(u["call"])}</a></div></div>
<div class="phead-pic">{pic}</div></div></section>'''
            extra_water = ""
            if s["key"] == "water":
                prods = [p for p in PRODUCTS if p["key"] in ("water_device", "softener", "filters")]
                extra_water = section(f'<div class="sec-h"><h2>{E(u["nav"]["products"])}</h2></div>' + product_cards(lang, cur, prods), "sec-alt")
            body = section(f'''<div class="svc-grid"><div class="prose">{intro}
<h2>{E(u["scope"])}</h2><ul class="ticks cols2">{scope}</ul>
<h2>{E(u["systems_used"])}</h2><ul class="pills">{systems}</ul>
<p class="price-note">{E(u["price_note"])}</p></div>
<aside class="svc-aside">{cta_band(lang, cur)}</aside></div>''') + extra_water \
                + section(f'<h2>{E(u["faq_title"])}</h2>{faq_html(t["faq"], True)}', "sec-alt") \
                + section(f'<h2>{E(u["related"])}</h2>{rel_cards}')
            schema = {"@context": "https://schema.org", "@type": "Service", "name": t["name"], "serviceType": t["name"],
                      "description": t["meta"], "provider": {"@id": BIZ_ID}, "url": absu(cur),
                      "areaServed": [{"@type": "AdministrativeArea", "name": f'{d["name"]}, Antalya'} for d in DISTRICTS]}
            nav = {"systems": "systems", "water": "water", "maintenance": "service"}.get(s["key"])
            add_page(lang=lang, path=cur, key="svc:" + s["key"], group="svc:" + s["key"], nav=nav, title=t["title"], meta=t["meta"],
                     h1=t["h1"], hero=head, body=body, crumbs=[crumb_home, (u["nav"]["services"], lp(lang, "services")), (t["name"], cur)],
                     schemas=[business_schema(lang), schema], preset=s["preset"])

        # ---- ÜRÜNLER ----
        PP = PRODUCTS_PAGE[lang]; cur = lp(lang, "products")
        add_page(lang=lang, path=cur, key="products", group="products", nav="products", title=PP["title"], meta=PP["meta"], h1=PP["h1"],
                 hero=page_head(PP["h1"], PP["lead"]), body=section(product_cards(lang, cur, PRODUCTS)) + section(f'<p class="price-note">{E(u["price_note"])} {price_link(lang, cur)}</p>'),
                 crumbs=[crumb_home, (PP["h1"], cur)], preset={"category": "quote"})
        for p in PRODUCTS:
            name, desc = p[lang]; cur = lp(lang, "prod:" + p["key"])
            pic = (f'<img src="{rel(cur, "assets/img/" + p["img"][4:] + ".svg")}" alt="{E(name)}" width="640" height="480">'
                   if p["img"].startswith("svg:") else picture(cur, p["img"], name + " – Pınar Isı montajı", eager=True, sizes="(max-width:900px) 100vw, 560px"))
            msg = PP["msg_desc"].format(p=name)
            svc = SVC_BY_KEY["water" if p["service"].startswith("water") else ("tank" if p["service"] == "tank" else ("collectors" if p["service"] == "collector" else "systems"))]
            body = section(f'''<div class="prod-detail"><div class="prod-pic">{pic}<p class="small muted">{E(u["illustration_note"]) if p["img"].startswith("svg:") else E(PP["lead"].split(". ")[-1])}</p></div>
<div class="prose"><h2>{E(PP["detail_h"])}</h2><p>{E(desc)}</p><h2>{E(PP["suits"])}</h2><p>{E(PP["suits_text"])}</p>
<p class="price-note">{E(u["price_note"])} {price_link(lang, cur)}</p>
<div class="btns"><a class="btn btn-wa btn-lg" href="#talep">{icon("wa")} {E(u["ask_price"])}</a><a class="btn btn-ghost" href="tel:{B["phone_tel"]}">{icon("phone")} {E(u["call"])}</a></div>
<p><a class="link-arrow" href="{rel(cur, lp(lang, "svc:" + svc["key"]))}">{E(svc[lang]["name"])} {icon("arrow")}</a></p></div></div>''') \
                + section(f'<h2>{E(PP["h1"])}</h2>' + product_cards(lang, cur, [x for x in PRODUCTS if x["key"] != p["key"]][:3]), "sec-alt")
            # Fiyat yayınlanmadığı için Product yerine Service (Google ürün snippet'i offers/review ister)
            pimg = absu("assets/img/og-pinar-isi.jpg") if p["img"].startswith("svg:") else absu(f"assets/img/foto/{p['img']}-640.webp")
            pschema = {"@context": "https://schema.org", "@type": "Service", "name": name, "description": desc,
                       "serviceType": name, "image": pimg, "url": absu(cur),
                       "provider": {"@id": BIZ_ID}, "areaServed": {"@type": "City", "name": "Antalya"}}
            add_page(lang=lang, path=cur, key="prod:" + p["key"], group="prod:" + p["key"], nav="products",
                     title=f"{name} | Antalya – Pınar Isı", meta=f"{desc[:120].rsplit(' ',1)[0]}… {u['product_lead']}"[:158],
                     h1=name, hero=page_head(name), body=body,
                     crumbs=[crumb_home, (PP["h1"], lp(lang, "products")), (name, cur)], schemas=[pschema],
                     preset={"category": "quote", "service": p["service"], "system": p["system"], "desc": msg})

        # ---- HİZMET BÖLGELERİ ----
        R = REGIONS[lang]; cur = lp(lang, "regions")
        blocks = ""
        for d in DISTRICTS:
            blocks += f'''<article class="region-block" id="{d["key"]}"><div class="rb-head"><h2>{E(d["name"])} <small>({len(d["neighborhoods"])})</small></h2>
<a class="link-arrow" href="{rel(cur, lp(lang, "dist:" + d["key"]))}">{E(u["district_page"].format(d=d["name"]))} {icon("arrow")}</a></div>
<p>{E(R["district_intro"][d["key"]])}</p>{neigh_list_html(lang, cur, d, linked=(d["key"] == "kepez"))}</article>'''
        add_page(lang=lang, path=cur, key="regions", group="regions", nav="regions", title=R["hub_title"], meta=R["hub_meta"], h1=R["hub_h1"],
                 hero=page_head(R["hub_h1"], R["hub_lead"]),
                 body=section(district_chips(lang, cur) + f'<p class="hint">{E(u["outside_cta"])}</p>') + section(blocks, "sec-alt"),
                 crumbs=[crumb_home, (R["hub_h1"], cur)], preset={})
        # Antalya genel
        cur = lp(lang, "antalya")
        add_page(lang=lang, path=cur, key="antalya", group="antalya", nav="regions", title=R["antalya_title"], meta=R["antalya_meta"], h1=R["antalya_h1"],
                 hero=page_head(R["antalya_h1"], u["slogan"], "cami-yaninda-cati-gunes-enerjisi", cur),
                 body=section('<div class="prose">' + "".join(f"<p>{E(x)}</p>" for x in R["antalya_body"]) + "</div>" + district_chips(lang, cur))
                 + section(f'<h2>{E(HOME[lang]["services_h"])}</h2>' + svc_cards(lang, cur), "sec-alt"),
                 crumbs=[crumb_home, (R["hub_h1"], lp(lang, "regions")), (R["antalya_h1"], cur)], schemas=[business_schema(lang)], preset={})
        # İlçeler
        for d in DISTRICTS:
            cur = lp(lang, "dist:" + d["key"]); dn = d["name"]
            qs = "#ilce=" + urllib.parse.quote(dn)  # parça (#): Google ayrı URL olarak taramaz
            h1 = R["d_h1"].format(d=dn)
            note = f'<p class="hint">{E(R["kepez_note"])}</p>' if (d["key"] == "kepez" and lang == "tr") else ""
            body = section(f'''<div class="prose"><p>{E(R["district_intro"][d["key"]])}</p></div>
<h2>{E(R["services_here"].format(p=dn))}</h2>
<div class="tri"><div class="tri-i">{icon("sun")}<h3>{E(R["sales"])}</h3><p>{E(SVC_BY_KEY["systems"][lang]["short"])}</p></div>
<div class="tri-i">{icon("wrench")}<h3>{E(R["repair"])}</h3><p>{E(SVC_BY_KEY["maintenance"][lang]["short"])}</p></div>
<div class="tri-i tri-water">{icon("drop")}<h3>{E(R["water"])}</h3><p>{E(SVC_BY_KEY["water"][lang]["short"])}</p></div></div>
{svc_cards(lang, cur, qs=qs)}''') \
                + section(f'<h2>{E(R["neigh_list"].format(d=dn))}</h2>{note}{neigh_list_html(lang, cur, d, linked=(d["key"] == "kepez"))}<p class="hint">{E(u["outside_cta"])}</p>', "sec-alt") \
                + section(f'<h2>{E(R["other_districts"])}</h2>' + district_chips(lang, cur, d["key"]))
            add_page(lang=lang, path=cur, key="dist:" + d["key"], group="dist:" + d["key"], nav="regions",
                     title=R["d_title"].format(d=dn), meta=R["d_meta"].format(d=dn, n=len(d["neighborhoods"])), h1=h1,
                     hero=page_head(h1, u["slogan"]), body=body,
                     crumbs=[crumb_home, (R["hub_h1"], lp(lang, "regions")), (h1, cur)],
                     schemas=[business_schema(lang)], preset={"district": dn})
        # kepez-gunisi -> yönlendirme
        add_page(lang=lang, path=f"{lang}/kepez-gunisi/", key="redir", group=None, title=R["d_h1"].format(d="Kepez"), meta="", h1="",
                 body="", redirect=lp(lang, "dist:kepez"), form=False)
        # yanlış paylaşılmış /fiyatlar/ adresi -> fiyat sayfası
        add_page(lang=lang, path=f"{lang}/fiyatlar/", key="redir", group=None, title=PRICE[lang]["h1"], meta="", h1="",
                 body="", redirect=lp(lang, "price"), form=False)

        # ---- SSS ----
        t, m, h1 = FAQ_PAGE[lang]; cur = lp(lang, "faq")
        faq_schema = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ[lang]]}
        add_page(lang=lang, path=cur, key="faq", group="faq", nav="faq", title=t, meta=m, h1=h1, hero=page_head(h1),
                 body=section(faq_html(FAQ[lang], True)), crumbs=[crumb_home, (h1, cur)], schemas=[faq_schema], preset={})

        # ---- İLETİŞİM ----
        t, m, h1, lead = CONTACT[lang]; cur = lp(lang, "contact")
        add_page(lang=lang, path=cur, key="contact", group="contact", nav="contact", title=t, meta=m, h1=h1, hero=page_head(h1, lead),
                 body=section(contact_cards(lang, cur) + f'<figure class="shop-photo">{picture(cur, "pinar-isi-magaza-kepez", SHOP_CAP[lang])}<figcaption>{E(SHOP_CAP[lang])}</figcaption></figure>' + map_block(lang)), crumbs=[crumb_home, (h1, cur)],
                 schemas=[business_schema(lang)], preset={})

        # ---- SERVİS TALEBİ ----
        t, m, h1 = REQUEST_PAGE[lang]; cur = lp(lang, "request")
        add_page(lang=lang, path=cur, key="request", group="request", title=t, meta=m, h1=h1, hero=page_head(h1, u["form_lead"]),
                 body="", crumbs=[crumb_home, (h1, cur)], preset={})

        # ---- YASAL ----
        for k in ["privacy", "kvkk", "cookies"]:
            title, secs = LEGAL[k][lang]; cur = lp(lang, k)
            if GTM and k in ("cookies", "privacy"): secs = list(secs) + [LEGAL_TRACKING[lang]]
            body = section('<div class="prose legal">' + "".join(f"<h2>{E(h)}</h2><p>{E(p)}</p>" for h, p in secs)
                           + f'<p class="muted small">{E(LEGAL_UPDATED_LABEL[lang])}: {UPDATED}</p></div>')
            add_page(lang=lang, path=cur, key=k, group=k, title=f"{title} | Pınar Isı", meta=f"{title} – {B['legal_name']}, Kepez / Antalya.",
                     h1=title, hero=page_head(title), body=body, crumbs=[crumb_home, (title, cur)], form=False)

    # ---- KEPEZ MAHALLE SAYFALARI (yalnızca TR) ----
    R = REGIONS["tr"]; u = UI["tr"]
    for n in KEPEZ["neighborhoods"]:
        cur = "tr/" + neigh_path(n)
        custom = NCONTENT.get(n)
        h1 = R["n_h1"].format(m=n)
        paras = ([custom] if custom else []) + [x.format(m=n) for x in R["n_generic"]]
        qs = "#ilce=Kepez&mahalle=" + urllib.parse.quote(n)
        body = section(f'''<div class="prose">{"".join(f"<p>{E(p)}</p>" for p in paras)}</div>
<div class="tri"><div class="tri-i">{icon("sun")}<h3>{E(R["sales"])}</h3><p>{E(SVC_BY_KEY["systems"]["tr"]["short"])}</p></div>
<div class="tri-i">{icon("wrench")}<h3>{E(R["repair"])}</h3><p>{E(SVC_BY_KEY["maintenance"]["tr"]["short"])}</p></div>
<div class="tri-i tri-water">{icon("drop")}<h3>{E(R["water"])}</h3><p>{E(SVC_BY_KEY["water"]["tr"]["short"])}</p></div></div>
<p><a class="link-arrow" href="{rel(cur, lp("tr", "dist:kepez"))}">{E(R["d_h1"].format(d="Kepez"))} {icon("arrow")}</a></p>''') \
            + section(f'<h2>{E(R["services_here"].format(p=n))}</h2>' + svc_cards("tr", cur, qs=qs), "sec-alt")
        fallback = {L: lp(L, "dist:kepez") for L in LANGS}
        add_page(lang="tr", path=cur, key="neigh", group=("neigh:" + n) if custom else None, nav="regions",
                 title=R["n_title"].format(m=n), meta=R["n_meta"].format(m=n), h1=h1, hero=page_head(h1, u["slogan"]), body=body,
                 crumbs=[(u["breadcrumb_home"], "tr/"), (R["hub_h1"], lp("tr", "regions")), ("Kepez", lp("tr", "dist:kepez")), (n, cur)],
                 noindex=not bool(custom), lang_fallback=fallback, preset={"district": "Kepez", "neigh": n})

def product_cards(lang, cur, prods):
    u = UI[lang]; out = []
    for p in prods:
        name, desc = p[lang]
        href = rel(cur, lp(lang, "prod:" + p["key"]))
        pic = (f'<img src="{rel(cur, "assets/img/" + p["img"][4:] + ".svg")}" alt="{E(name)}" width="640" height="480" loading="lazy">'
               if p["img"].startswith("svg:") else picture(cur, p["img"], name + " – Pınar Isı"))
        out.append(f'''<article class="card prod"><a class="card-link" href="{href}"><div class="card-img">{pic}</div>
<div class="card-body"><h3>{E(name)}</h3><p>{E(desc)}</p><span class="more">{E(u["read_more"])} {icon("arrow")}</span></div></a>
<div class="card-foot"><a class="btn btn-wa btn-sm" href="{href}#talep">{icon("wa")} {E(u["ask_price"])}</a></div></article>''')
    return f'<div class="cards">{"".join(out)}</div>'

# ---------------- yazma ----------------
def write(path, content):
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f: f.write(content)

def build():
    if os.path.exists(OUT): shutil.rmtree(OUT)
    os.makedirs(OUT)
    shutil.copytree(os.path.join(ROOT, "assets"), os.path.join(OUT, "assets"))
    build_pages()
    for p in PAGES:
        write(p["path"] + "index.html", render(p))
    # bölge verisi (JS)
    regions = {d["name"]: d["neighborhoods"] for d in DISTRICTS}
    write("assets/js/regions.js", "window.PI_REGIONS=" + json.dumps(regions, ensure_ascii=False) + ";")
    # kök: Türkçe'ye yönlendirme
    write("index.html", f'''<!DOCTYPE html><html lang="tr"><head><meta charset="utf-8">
<title>Antalya Günısı – Pınar Isı</title><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="Antalya Günısı – Pınar Isı: 1987'den beri Antalya'da günısı satışı, montajı, tamiri ve su arıtma. Türkçe, English, Русский, Deutsch.">
<link rel="canonical" href="{absu("tr/")}"><meta http-equiv="refresh" content="0; url=tr/">{('<meta name="msvalidate.01" content="' + E(CFG.get("analytics", {}).get("bing_site_verification", "")) + '">') if CFG.get("analytics", {}).get("bing_site_verification") else ""}
<link rel="alternate" hreflang="x-default" href="{absu("tr/")}">
{"".join(f'<link rel="alternate" hreflang="{L}" href="{absu(L + "/")}">' for L in LANGS)}
</head><body><h1>Antalya Günısı – Pınar Isı</h1><p><a href="tr/" hreflang="tr">Türkçe</a> · <a href="en/" hreflang="en">English</a> · <a href="ru/" hreflang="ru">Русский</a> · <a href="de/" hreflang="de">Deutsch</a></p></body></html>''')
    # 404 (GitHub Pages kökteki 404.html'i kullanır; bağlantılar köke göre mutlak)
    blocks = "".join(f'<section lang="{L}"><h2>{E(UI[L]["notfound_title"])}</h2><p>{E(UI[L]["notfound_text"])}</p><p><a class="btn" href="{BASE}/{L}/">{E(UI[L]["notfound_home"])}</a></p></section>' for L in LANGS)
    write("404.html", f'''<!DOCTYPE html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>404 – Sayfa bulunamadı | Pınar Isı</title><meta name="robots" content="noindex">
<link rel="icon" href="{BASE}/assets/img/favicon.svg"><link rel="stylesheet" href="{BASE}/assets/css/style.css?v={ASSET_V}"></head>
<body class="nf"><main class="wrap nf-in"><a class="brand" href="{BASE}/tr/"><img src="{BASE}/assets/img/logo.svg" alt="" width="56" height="56"><span class="brand-txt"><strong>ANTALYA GÜNISI</strong><small>Pınar Isı</small></span></a>
<p class="nf-code">404</p><div class="nf-grid">{blocks}</div>
<p class="nf-contact"><a class="btn btn-wa" href="{wa_link(UI["tr"]["wa_default"])}">WhatsApp {B["whatsapp_display"]}</a> <a class="btn btn-ghost" href="tel:{B["phone_tel"]}">{B["phone_display"]}</a></p></main></body></html>''')
    # sitemap
    today = datetime.date.today().isoformat()
    urls = []
    for p in PAGES:
        if p["noindex"] or p["redirect"]: continue
        alts = ""
        g = GROUPS.get(p.get("group"), {})
        for L, pth in g.items(): alts += f'\n  <xhtml:link rel="alternate" hreflang="{L}" href="{absu(pth)}"/>'
        if "tr" in g: alts += f'\n  <xhtml:link rel="alternate" hreflang="x-default" href="{absu(g["tr"])}"/>'
        pr = "1.0" if p["key"] == "home" else ("0.9" if p["key"].startswith(("svc:", "dist:")) else "0.7")
        urls.append(f"<url>\n  <loc>{absu(p['path'])}</loc>\n  <lastmod>{today}</lastmod>\n  <priority>{pr}</priority>{alts}\n</url>")
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "\n".join(urls) + "\n</urlset>\n")
    write("robots.txt", f"User-agent: *\nAllow: /\n\nUser-agent: Yandex\nAllow: /\nClean-param: utm_source&utm_medium&utm_campaign&utm_content&utm_term&gclid&gbraid&wbraid&fbclid&yclid&igsh\n\nSitemap: {SITE}/sitemap.xml\n")
    host = urllib.parse.urlparse(SITE).netloc
    # Yandex Webmaster site doğrulama dosyası
    write("yandex_01cd31670c5e4727.html", '<html>\n<head>\n<meta http-equiv="Content-Type" content="text/html; charset=UTF-8">\n</head>\n<body>Verification: 01cd31670c5e4727</body>\n</html>\n')
    ink = CFG.get("analytics", {}).get("indexnow_key")
    if ink:   # IndexNow anahtar dosyası (Bing/Yandex'e değişen sayfaları bildirmek için)
        write(f"{ink}.txt", ink)
    if not host.endswith("github.io"):   # yalnızca özel alan adında CNAME yaz
        write("CNAME", host + "\n")
    write(".nojekyll", "")
    # favicon.ico
    ico = os.path.join(ROOT, "assets", "img", "favicon.ico")
    if os.path.exists(ico): shutil.copy(ico, os.path.join(OUT, "favicon.ico"))
    n_index = sum(1 for p in PAGES if not p["noindex"] and not p["redirect"])
    print(f"Tamam: {len(PAGES)} sayfa üretildi ({n_index} indekslenebilir) -> {OUT}")

if __name__ == "__main__":
    build()
