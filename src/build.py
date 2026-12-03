"""Builds the Gator Chemical site.

    python3 src/build.py

Writes every page to the project root. Shared pieces (menu, footer, styles,
scripts) live in this folder; page text comes from Gator Chemical's own site.
index.html loads its animation frames from frames/; index-preview.html is a
single self-contained copy of the home page for previewing on a phone.
"""
import base64, glob, html, io, json, os, re
from PIL import Image

SRC = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(SRC)
F = "https://www.gatorchemical.com/_files/ugd/"
FORM = "https://docs.google.com/forms/d/e/1FAIpQLSeeCgfqGlB_LKS8SyM5Wv5TJw0bgS9M9l3Zmou4RweK7MrPBQ/viewform"
# The live address of the site, used for search engines and link previews.
# While the site is a preview, PREVIEW = True keeps every page out of Google.
# At launch: set SITE_URL = "https://www.gatorchemical.com" and PREVIEW = False, then rebuild.
SITE_URL = "https://gator-chemical-redesign.netlify.app"
PREVIEW = True
# Where forms send submissions. Empty = forms open a pre-filled email to EMAIL instead.
# Set this to a form service address (for example a Web3Forms or Formspree endpoint) to send directly.
FORM_ENDPOINT = ""
EMAIL = "custserv@gatorchemical.com"
PHONE, TEL = "1-800-224-9199", "tel:+18002249199"
NEW = 'target="_blank" rel="noopener"'
e = html.escape

def data(name): return json.load(open(f"{SRC}/data/{name}"))
SDS, LINES, LEGAL, TDS = data("sds.json"), data("product_lines.json"), data("legal.json"), data("tds.json")
def nkey(s): return re.sub(r"allpurpose", "ap", re.sub(r"[^a-z0-9]", "", s.lower().replace("&", "and")))
TDS_BY_LINE = {}
TDS_ANY = {}
for _r in TDS:
    TDS_BY_LINE.setdefault((_r["line"], nkey(_r["name"])), _r["file"])
    TDS_ANY.setdefault(nkey(_r["name"]), _r["file"])
def photo_for(name, line=None):
    """Studio shot made from the product photo inside that product's own Technical Data Sheet."""
    f = TDS_BY_LINE.get((line, nkey(name))) or TDS_ANY.get(nkey(name))
    if f and os.path.exists(f"{ROOT}/assets/products/{f[:-4]}.jpg"): return f"assets/products/{f[:-4]}.jpg"
    return None
def tds_for(name, line=None):
    """Gator's Technical Data Sheet for a product, using the sheet linked from that product line's page when there is one."""
    f = TDS_BY_LINE.get((line, nkey(name))) or TDS_ANY.get(nkey(name))
    return F + f if f else None

def uri(path, box=None, q=82):
    im = Image.open(path).convert("RGB")
    if box: im.thumbnail(box)
    b = io.BytesIO(); im.save(b, "JPEG", quality=q, optimize=True, progressive=True)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()
LOGO = uri(f"{ROOT}/assets/gator-logo.jpg")
STILL = {k: uri(f"{ROOT}/assets/{k}.jpg", (600, 800)) for k in ["s32", "opal", "duo", "dcs"]}

# ---------------------------------------------------------------- navigation
LIT = [  # title, file, note
    ("Kitchens", "d0fde7_444bf147b7544267afc121b9dae51e00.pdf", "Kitchen product literature"),
    ("Housekeeping & Laundry", "d0fde7_d3d3af3b65ea40dfb0a4d29ea9b3bf62.pdf", "Housekeeping and laundry literature"),
    ("Foaming Hand Soaps", "8def6c_2414c1a0ae714f2d98ed875dc9fcdfd9.pdf", "Foaming hand soap line"),
    ("Linecard", "8def6c_4914bc816db84abda31c612b6a8c11ed.pdf", "Full product linecard"),
    ("Kitchen Map", "8def6c_fff9064fd66240929db565c62f2230d0.pdf", "Kitchen product map"),
    ("Laundry Literature", "8def6c_bd17279c6a9942598f6b16c9d84ed2c1.pdf", "Laundry program literature"),
    ("Foam Soap", "8def6c_2ec6e17d1f644eac96093cfc794b475f.pdf", "Foam soap literature"),
    ("Gator Solutions Linecard", "5ed53d_45fc608a47884958b8188cdd3c569cb7.pdf", "Gator cleaning solutions and Gator Green linecard (2 pages)"),
]
COVID_PDF = "5ed53d_71d39f73cb854447992cfdeef14aa1c3.pdf"
def pdf(name, file): return f'<a href="{F}{file}" {NEW}>{e(name)}<em>PDF</em></a>'

MENU = [  # (label, href, key, children)
    ("Products", "our-products.html", "products", [("Laundry", "laundry.html"), ("Housekeeping", "housekeeping.html"), ("Kitchen", "kitchen.html"), ("Floor Care", "floor-care.html"), ("S-32 Spot & Stain Remover", "s32-spot-stain-remover.html"), ("COVID-Effective Products", "covid-products.html")]),
    ("Literature", "literature.html", "literature", [pdf(n, f) for n, f, _ in LIT[:4]] + [("COVID Products", "covid-products.html")]),
    ("SDS", "sds.html", "sds", None),
    ("TDS", "tds.html", "tds", None),
    ("Private Label", "private-label-co.html", "private", [("Expertise", "private-label-co.html#expertise"), ("Services", "inquiry-services-page.html"), ("FAQs", "private-label-co.html#faqs"), ("Request Consult", "private-label-co.html#consult")]),
    ("Dishmachines", "dish-machines-dish-washers.html", "dish", None),
    ("Contact", "contact-us.html", "contact", [(f"Call {PHONE}", TEL), (f"Email {EMAIL}", f"mailto:{EMAIL}"), ("Contact form", "contact-us.html#form")]),
]
def child(c): return c if isinstance(c, str) else f'<a href="{c[1]}">{e(c[0])}</a>'

def nav(active):
    top, mob = [], []
    for label, href, key, kids in MENU:
        cur = ' aria-current="page"' if key == active else ""
        if kids:
            top.append(f'<li class="dd"><a href="{href}"{cur}>{e(label)}</a><div class="drop">{"".join(child(c) for c in kids)}</div></li>')
            mob.append(f'<details><summary>{e(label)}</summary><a href="{href}">All {e(label.lower())}</a>{"".join(child(c) for c in kids)}</details>')
        else:
            top.append(f'<li><a href="{href}"{cur}>{e(label)}</a></li>')
            mob.append(f'<a class="top" href="{href}">{e(label)}</a>')
    return f'''<nav id="nav"><div class="wrap">
  <a class="logo" href="index.html"><img src="{LOGO}" alt="Gator Chemical Company"></a>
  <ul class="menu-main">{"".join(top)}</ul>
  <a class="btn pri install" href="{FORM}" {NEW}>Installation Request</a>
  <button class="burger" id="burger" aria-label="Open menu" aria-expanded="false" aria-controls="mnav"><span></span><span></span><span></span></button>
</div>
<div class="mnav" id="mnav" hidden>
  <a class="top" href="index.html">Home</a>{"".join(mob)}
  <div class="mcta"><a class="btn pri" href="{FORM}" {NEW}>Installation Request</a><a class="btn ghost" href="{TEL}">Call {PHONE}</a><a class="btn ghost" href="mailto:{EMAIL}">Email us</a></div>
</div></nav>'''

FOOTER = f'''<footer><div class="wrap fgrid">
  <div><img class="flogo" src="{LOGO}" alt="Gator Chemical Company"><p>Leading provider of cleaning solutions since 1975.</p><p class="fissa"><img src="assets/issa.jpg" alt="ISSA member" width="120" loading="lazy"></p><p>2202 Industrial Blvd.<br>Sarasota, FL 34234</p><p><a href="{TEL}">{PHONE}</a><br><a href="mailto:{EMAIL}">{EMAIL}</a></p></div>
  <div><h4>Products</h4><a href="our-products.html">All products</a><a href="laundry.html">Laundry</a><a href="housekeeping.html">Housekeeping</a><a href="kitchen.html">Kitchen</a><a href="floor-care.html">Floor Care</a><a href="s32-spot-stain-remover.html">S-32 Spot &amp; Stain Remover</a></div>
  <div><h4>Resources</h4><a href="sds.html">Safety Data Sheets</a><a href="tds.html">Technical Data Sheets</a><a href="literature.html">Literature</a><a href="covid-products.html">COVID Products</a><a href="{F}{LIT[3][1]}" {NEW}>Linecard (PDF)</a></div>
  <div><h4>Services</h4><a href="dish-machines-dish-washers.html">Dishmachines</a><a href="private-label-co.html">Private Label &amp; Co-Packing</a><a href="{FORM}" {NEW}>Installation Request</a><a href="contact-us.html">Contact Us</a></div>
</div><div class="wrap fbase"><span>Copyright by Gator Chemical</span><span><button class="sndbtn" type="button" aria-label="Turn hover sounds on or off">🔊 Sound on</button> · <a href="privacy-statement.html">Privacy Statement</a> · <a href="terms-of-use.html">Terms of Use</a></span></div></footer>'''

CSS = open(f"{SRC}/styles.css").read()
COMMON_JS = open(f"{SRC}/common.js").read()
def _sds_file(name):
    k = nkey(name); m = {nkey(d["name"]): d["file"] for d in SDS}
    if k in m: return m[k]
    hit = [x for x in m if len(x) >= 5 and (k.startswith(x) or x.startswith(k))]
    return m[hit[0]] if hit else None
_sds_img = {}
for _L in LINES:
    for _it in _L["items"]:
        _f, _ph = _sds_file(_it["name"]), photo_for(_it["name"], _L["name"])
        if _f and _ph: _sds_img.setdefault(_f, _ph)
SDS_JS = "const SDSDATA=" + json.dumps([dict(d, img=_sds_img.get(d["file"], "")) for d in SDS], separators=(",", ":")) + ";\n"
SDS_JS += "const TDSMAP=" + json.dumps({k: F + v for k, v in TDS_ANY.items()}, separators=(",", ":")) + ";\n"

PAGES = []  # pages listed in sitemap.xml
def page(slug, title, desc, active, body, extra_js="", head_extra="", index=True):
    full = "Gator Chemical | Commercial Cleaning Chemicals, Sarasota FL" if slug == "index" else f"{title} | Gator Chemical"
    url = SITE_URL + ("/" if slug == "index" else f"/{slug}")
    if index: PAGES.append(url)
    robots = "" if (index and not PREVIEW) else '<meta name="robots" content="noindex">\n'
    seo = f'''{robots}<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Gator Chemical">
<meta property="og:title" content="{e(full)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE_URL}/assets/og-image.jpg">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#000000">
<link rel="icon" type="image/png" sizes="32x32" href="assets/favicon-32.png">
<link rel="icon" type="image/png" sizes="512x512" href="assets/icon-512.png">
<link rel="apple-touch-icon" href="assets/apple-touch-icon.png">
{head_extra}'''
    doc = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full)}</title>
<meta name="description" content="{e(desc)}">
{seo}<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<style>
{CSS}</style>
</head>
<body class="pg-{slug}">
{nav(active)}
<main>
{body}
</main>
{FOOTER}
<script>
{SDS_JS}{COMMON_JS}
{extra_js}
</script>
</body>
</html>
'''
    open(f"{ROOT}/{slug}.html", "w").write(doc)
    return doc

# ---------------------------------------------------------------- helpers
def phead(eyebrow, h1, lede="", crumbs=None, extra=""):
    c = ""
    if crumbs:
        c = '<div class="crumbs" role="navigation" aria-label="Breadcrumb"><a href="index.html">Home</a>' + "".join(f' / <a href="{h}">{e(t)}</a>' for t, h in crumbs) + "</div>"
    return f'<header class="phead"><div class="wrap">{c}<div class="eyebrow">{eyebrow}</div><h1>{h1}</h1>{f"<p class=lede>{lede}</p>" if lede else ""}{extra}</div></header>'

def faq(items): return '<div class="faq">' + "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in items) + "</div>"
def checks(items): return '<ul class="checks">' + "".join(f"<li>{e(i)}</li>" for i in items) + "</ul>"
def section(inner, id_="", cls=""): return f'<section class="blk {cls}"{f" id={id_}" if id_ else ""}><div class="wrap">{inner}</div></section>'

def mailform(subject, fields, button, note=""):
    fname = re.sub(r"[^a-z0-9]+", "-", subject.lower()).strip("-")
    out = []
    for name, label, typ, req, *opt in fields:
        r = " required" if req else ""
        lab = f'<span>{e(label)}{" *" if req else ""}</span>'
        if typ == "textarea":
            ctl = f'<textarea name="{name}" data-label="{e(label)}" rows="5"{r}></textarea>'
        elif typ == "select":
            ctl = f'<select name="{name}" data-label="{e(label)}"{r}><option value="">Choose…</option>' + "".join(f"<option>{e(o)}</option>" for o in opt[0]) + "</select>"
        else:
            ctl = f'<input name="{name}" type="{typ}" data-label="{e(label)}"{r}>'
        wide = " wide" if typ == "textarea" else ""
        out.append(f'<label class="fld{wide}">{lab}{ctl}</label>')
    return f'''<form class="form" name="{fname}" method="POST"{f' data-endpoint="{FORM_ENDPOINT}"' if FORM_ENDPOINT else ""} data-mailto="{EMAIL}" data-subject="{e(subject)}">
  <input type="hidden" name="form-name" value="{fname}"><input type="hidden" name="subject" data-remove-prefix value="{e(subject)}">
  <p class="hp" aria-hidden="true"><label>Leave this empty <input name="bot-field" tabindex="-1" autocomplete="off"></label></p>{"".join(out)}
  <div class="fsub"><button class="btn pri" type="submit">{e(button)}</button><small>{note or (f"Goes straight to our customer service team. Prefer to talk? Call {PHONE}." if FORM_ENDPOINT else f"Opens your email app with your details filled in, addressed to {EMAIL}. Prefer to talk? Call {PHONE}.")}</small></div>
  <p class="sent ok" hidden>Thank you! Your message was sent to our customer service team, and we will follow up as soon as possible.</p>
  <p class="sent mail" hidden>Your email app should have opened with the message ready to send. If it didn't, email us at <a href="mailto:{EMAIL}">{EMAIL}</a> or call <a href="{TEL}">{PHONE}</a>.</p>
</form>'''

# small studio-shot thumbnails for products that have a photo on Gator's site: name -> (image, link or "")
THUMBS = {"s32": ("s32", "s32-spot-stain-remover.html"), "opalplus": ("opal", "index.html#prod-opal"), "duo25": ("duo", "index.html#prod-duo"),
          "sd25": ("sd25", ""), "dcs100n": ("dcs100n", "covid-products.html#dcs100n"), "dcs200n": ("dcs200n", "covid-products.html#dcs200n")}
def thumb(name, line=None):
    t = THUMBS.get(re.sub(r"[^a-z0-9]", "", name.lower()))
    ph = photo_for(name, line)
    if not t and not ph: return ""
    if not t: t = ("", "")
    src = ph or f"assets/thumbs/{t[0]}.jpg"
    img = f'<img src="{src}" alt="{e(name)}" width="60" height="80" loading="lazy">'
    return f'<a class="pthumb" href="{t[1]}" title="See {e(name)}">{img}</a>' if t[1] else f'<span class="pthumb">{img}</span>'
def tdsbtn(name, line=None):
    u = tds_for(name, line)
    return f'<a class="sdsbtn tdsbtn" href="{u}" {NEW} title="Technical Data Sheet">TDS <em>PDF ↗</em></a>' if u else ""
def pname(name, line=None):
    """Product name; like Gator's own site, it opens the product's Technical Data Sheet."""
    u = tds_for(name, line)
    return f'<a class="pname" href="{u}" {NEW} title="Open the {e(name)} Technical Data Sheet"><b>{e(name)}</b></a>' if u else f"<b>{e(name)}</b>"
def product_list(items, list_id, line=None):
    lis = []
    for it in items:
        txt = it["name"] + " " + it["desc"]
        d = f"<span>{e(it['desc'])}</span>" if it["desc"] else ""
        th = thumb(it["name"], line)
        lis.append(f'<li data-text="{e(txt)}"{' class="has-thumb"' if th else ''}>{th}<div class="ptxt">{pname(it["name"], line)}{d}</div><div class="pbtns">{tdsbtn(it["name"], line)}<a class="sdsbtn" data-sds="{e(it["name"])}">SDS <em>PDF ↗</em></a></div></li>')
    return (f'<div class="pfilter"><input type="search" placeholder="Search {len(items)} products…" aria-label="Search products" data-filter="#{list_id}" data-count="#{list_id}-c"><span class="sds-count" id="{list_id}-c"></span></div>'
            f'<ul class="plist" id="{list_id}">{"".join(lis)}</ul>')

def featured(ids):
    names = {"s32": ("S-32", "Spot & Stain Remover", "s32-spot-stain-remover.html"), "opal": ("Opal Plus", "Pearlized Hand Soap", "index.html#prod-opal"),
             "duo": ("Duo-25", "Disinfectant & Sanitizer", "index.html#prod-duo"), "dcs": ("DCS-100N", "Germicidal Detergent & Deodorant", "index.html#prod-dcs")}
    return '<div class="feat">' + "".join(f'<a class="fcard" href="{names[i][2]}"><img src="{STILL[i]}" alt="{e(names[i][0])} {e(names[i][1])}"><span><small>Featured</small><b>{e(names[i][0])}</b>{e(names[i][1])}<i>See it in action →</i></span></a>' for i in ids) + "</div>"

LINE = {l["name"]: l for l in LINES}
CONTACT_CTA = section(f'''<div class="contact"><div><div class="eyebrow">Contact us</div><h2>Need assistance finding the right product?</h2><p class="lede">Our knowledgeable customer service representatives can help you find the right solution for your distribution needs.</p>
<div class="btnrow"><a class="btn pri" href="contact-us.html#form">Contact us</a><a class="btn ghost" href="{TEL}">Call {PHONE}</a><a class="btn ghost" href="{FORM}" {NEW}>Installation Request ↗</a></div></div>
<dl><div><dt>Address</dt><dd>2202 Industrial Blvd.<br>Sarasota, FL 34234</dd></div><div><dt>Phone</dt><dd><a href="{TEL}">{PHONE}</a></dd></div><div><dt>Email</dt><dd><a href="mailto:{EMAIL}">{EMAIL}</a></dd></div></dl></div>''', "contact")

# ---------------------------------------------------------------- category pages
CATS = {
 "laundry": ("Laundry", "Laundry Cleaning Products", ["s32"],
   ["Gator Chemical produces a complete line of commercial cleaning chemicals. We also service and maintain laundry dispensers at hotels, resorts, senior residences and other commercial facilities across the southeast.",
    "Discover Gator Chemical's comprehensive line of commercial laundry products that cater to all your cleaning needs. Our high-performance detergents are formulated to effectively remove dirt and stains, while our bleaches brighten and whiten fabrics without compromising quality. For those stubborn spots, our powerful stain removers are here to rescue your garments. Plus, our convenient dispensers ensure you get the right amount every time, making laundry day more efficient. Experience the difference with our trusted laundry solutions designed for superior cleaning results!"], ""),
 "housekeeping": ("Housekeeping", "Housekeeping Cleaning Products", ["opal", "dcs"],
   ["Gator Chemical produces a complete line of concentrated and ready to use cleaning chemicals. From heavy duty de-greasers to neutral cleaners and disinfectant, we have it all. We also offer a no charge dispenser program (minimums apply) and will install and maintain housekeeping dispensers at no charge in your facility."],
   "“EPA/Safer Choice recognition does not constitute endorsement of this product. The Safer Choice logo signifies that the products formula, as Gator Chemicals has represented it to the EPA, contains ingredients with more positive human health and environment characteristics than conventional products of the same type. EPA/Safer Choice relies solely on the Gator Chemical name, its integrity and good faith, for information on the products composition, ingredients and attributes, EPA/Safer Choice has not independently identified that is, via chemical analysis, the ingredients on the product formula, not evaluated any of the Gator Chemicals non ingredient claims. EPA/Safer Choice provides its evaluation only as to the products human health and environmental characteristics, as specified in the Standard and based on currently available information and scientific understanding.”"),
 "kitchen": ("Kitchen", "Kitchen Cleaning Products", ["duo"],
   ["Gator Chemical produces a complete line of concentrated and ready to use kitchen cleaning chemicals. From heavy duty de-greasers to neutral cleaners and disinfectant, we have it all. We sell and service <a href=\"dish-machines-dish-washers.html\">dishmachines</a>. We also offer a no charge dispenser program (minimums apply) and will install and maintain housekeeping dispensers at no charge in your facility."], ""),
 "floor-care": ("Floor Care", "Floor Care Cleaning Products", [],
   ["Gator Chemical produces a complete line of floor care products, engineered for effective maintenance of diverse surfaces."], ""),
}
for slug, (line, h1, feats, paras, fine) in CATS.items():
    items = LINE[line]["items"]
    body = phead(f"{line} · {len(items)} products", h1, "", [("Products", "our-products.html"), (line, f"{slug}.html")],
                 "".join(f'<p class="lede">{p}</p>' for p in paras) + f'<div class="btnrow"><a class="btn pri" href="contact-us.html#form">Contact us for more information</a><a class="btn ghost" href="{FORM}" {NEW}>Request a dispenser install ↗</a></div>')
    if feats: body += section(featured(feats), cls="tight")
    body += section(f'<h2>All {e(line.lower())} products</h2><p class="lede">Tap a product name or <b>TDS</b> for its Technical Data Sheet (specs, directions and packaging), or <b>SDS</b> for its Safety Data Sheet.</p>' + product_list(items, "plist", line) + (f'<p class="fine">{fine}</p>' if fine else ""), "list")
    body += CONTACT_CTA
    page(slug, h1, f"Gator Chemical {line.lower()} products: " + ", ".join(i["name"] for i in items[:8]) + " and more. Manufactured in Sarasota, FL.", "products", body)

# ---------------------------------------------------------------- products overview
cards = "".join(f'''<a class="card cat" href="{s}.html" style="--c:{LINE[l]['color']}"><div class="dot"></div><h3>{l}</h3><p>{d}</p><i>{len(LINE[l]['items'])} products →</i></a>''' for s, l, d in [
    ("housekeeping", "Housekeeping", "Gator Chemical produces a complete line of commercial chemical cleaning products and dispensers."),
    ("kitchen", "Kitchen", "Concentrated and ready-to-use cleaning product chemicals designed for commercial kitchens."),
    ("floor-care", "Floor Care", "Discover our industrial floor care cleaning products, engineered for effective maintenance of diverse surfaces."),
    ("laundry", "Laundry", "Our top-of-the-line commercial laundry products and dispensers are designed for functionality & reliability.")])
page("our-products", "Our Products", "Explore the complete Gator Chemical product lines: housekeeping, kitchen, floor care and laundry cleaning chemicals.", "products",
     phead("Our products", "Our Products", "Gator Chemical, based in Sarasota, FL, is a leading manufacturer of commercial cleaning products and an EPA-established company. Our distributors specialize in food service, hospitality, health care, industrial, and institutional facility maintenance.", [("Products", "our-products.html")])
     + section('<h2>Explore the complete product lines by category</h2><div class="grid4">' + cards + "</div>")
     + section('<h2>Featured products</h2>' + featured(["s32", "opal", "duo", "dcs"]), cls="tight")
     + CONTACT_CTA)

# ---------------------------------------------------------------- S-32
REMOVES = ["Grease", "Baby Formula", "Oil", "Blood", "Perspiration", "Medicines", "Tar", "Lipsticks", "Shoe Polish", "Cosmetics", "Most inks", "Crayons", "Pencil", "Smoke", "Film", "Pet Stains", "Beverages", "Food", "Juices", "Glue & Adhesives", "Tobacco", "Mildew Stains"]
page("s32-spot-stain-remover", "S-32 Spot & Stain Remover", "S-32 Spot and Stain Remover safely removes spots and stains from garments, upholstery, draperies, carpets, and vinyl materials. Our best spot and stain remover.", "products",
     f'''<header class="phead s32"><div class="wrap s32grid"><div>
<div class="crumbs" role="navigation" aria-label="Breadcrumb"><a href="index.html">Home</a> / <a href="our-products.html">Products</a> / <a href="laundry.html">Laundry</a> / <a href="s32-spot-stain-remover.html">S-32</a></div>
<div class="eyebrow">Cult classic</div><h1>S-32</h1><p class="big">Our BEST Spot &amp; Stain Remover</p>
<p class="lede">S-32 Spot and Stain Remover safely removes spots and stains from garments, upholstery, draperies, carpets, and vinyl materials. Our best spot and stain remover and a cult classic!</p>
<div class="btnrow"><a class="btn pri" href="{tds_for('S32', 'Laundry')}" {NEW}>S-32 Technical Data Sheet (PDF) ↗</a><a class="btn ghost" data-sds="S-32">Safety Data Sheet (PDF) ↗</a><a class="btn ghost" href="{F}5ed53d_47ef6520e3e145608c7a54a33ac82c24.pdf" {NEW}>S-32 Product Info (PDF) ↗</a><a class="btn ghost" href="index.html#prod-s32">See it in action</a></div></div>
<img class="s32img" src="{STILL['s32']}" alt="S-32 Spot & Stain Remover bottle"></div></header>'''
     + section(f'''<div class="split"><div><h2>How to use</h2><p class="lede">Use S-32 Spot and Stain Remover as a Pre-Wash or Dry Cleaning Stain Remover. Apply full strength to soiled area. Rub into fabric and put garment into normal wash or dry cleaning cycles. <b>Do not use on suede or silk.</b></p>
<p class="lede">For Gum and Stubborn stains, apply S-32 to spots and let soak 4 hours. Some spots and stains may require additional soaking. Apply S-32 to gum, working liberally into fabric. Gum will ball up into small pieces for easy removal.</p>
<p class="lede">S-32 Spot and Stain Remover is manufactured by Gator Chemical Company and is available for purchase through our distributors. <a href="contact-us.html#form">Contact us</a> for more information.</p></div>
<div><h2>Use S-32 to safely remove</h2><div class="chips big">{"".join(f"<span>{e(r)}</span>" for r in REMOVES)}</div></div></div>''')
     + CONTACT_CTA)

# ---------------------------------------------------------------- literature, covid
docs = "".join(f'<a class="doc" href="{F}{f}" {NEW}><img class="cover" src="assets/covers/{f[:-4]}.jpg" alt="" loading="lazy"><b>{e(n)}</b><span>{e(d)}</span><i>Open PDF ↗</i></a>' for n, f, d in LIT)
docs += f'<a class="doc" href="covid-products.html"><img class="cover" src="assets/covers/{COVID_PDF[:-4]}.jpg" alt="" loading="lazy"><b>COVID Products</b><span>Products that eliminate COVID-19 on hard non-porous surfaces.</span><i>View →</i></a>'
page("literature", "Literature", "Gator Chemical product literature, product maps and linecards, available as PDF downloads.", "literature",
     phead("Literature", "Gator Chemical Literature", "Please click the link below for details of that product. Each document opens as a PDF.", [("Literature", "literature.html")])
     + section(f'<div class="doc-grid">{docs}</div><p class="fine">Looking for a Safety Data Sheet? <a href="sds.html">Search all SDS →</a></p>') + CONTACT_CTA)
COVID = [  # from Gator Chemical's "COVID-Effective Products" sheet
    ("nac", "NAC Disinfectant", "EPA Reg. No. 1839-83-12661", "Quarts or gallons", None,
     "NAC is designed for use where housekeeping is a prime importance. When used as directed, this powerful, ready-to-use formula will clean and disinfect hard, non-porous surfaces such as walls, sink tops, furniture, telephones, shower stalls, bathtubs, hampers, cabinets, and bedsprings. In addition, NAC will deodorize those areas that are generally hard to keep fresh smelling such as garbage storage areas, empty garbage bins and cans, basements, and restrooms."),
    ("dcs100n", "DCS-100N", "EPA Reg. No. 1839-166-12661", "1, 2.5, 5, 15 and 55 gallons", "DCS 100N",
     "A multi-purpose, pH neutral, germicidal detergent and deodorant. Effective in 400 ppm hard water with the presence of 5% organic soil load. Its no-rinse formula makes it safe for all hard floor surfaces. For use on hard, non-porous surfaces such as floors, walls, metal surfaces, porcelain, and plastic."),
    ("dcs200n", "DCS-200N", "EPA Reg. No. 1839-169-12661", "1, 2.5, 5, 15 and 55 gallons", "DCS 200N",
     "A multi-purpose, pH neutral, germicidal detergent and deodorant. Effective in 400 ppm hard water with the presence of 5% organic soil load. Its no-rinse formula makes it safe for all hard floor surfaces. For use on hard, non-porous surfaces such as floors, walls, metal surfaces, porcelain, and plastic."),
]
KILLS = ["Pseudomonacidal", "Staphylocidal", "Salmonellacidal", "Bactericidal", "Fungicidal", "Mildewstat", "Virucidal"]
def covid_card(k, name, reg, sizes, sds, desc):
    sdsbtn = f'<a class="btn ghost" data-sds="{sds}">{e(name)} SDS (PDF) ↗</a>' if sds else '<a class="btn ghost" href="sds.html?q=NAC">Find the NAC SDS →</a>'
    t = tds_for(name, "Housekeeping")
    if t: sdsbtn = f'<a class="btn ghost" href="{t}" {NEW}>{e(name)} TDS (PDF) ↗</a>' + sdsbtn
    chips = f'<div class="chips cv">{"".join(f"<span>{c}</span>" for c in KILLS)}</div>' if k.startswith("dcs") else ""
    return f'''<article class="cvcard" id="{k}"><figure><img src="assets/covid/{k}.jpg" alt="{e(name)} bottle" loading="lazy"></figure>
<div><div class="eyebrow">EPA approved disinfectant</div><h2>{e(name)}</h2>
<dl class="cvfacts"><div><dt>Kills SARS-CoV-2</dt><dd>In just 60 seconds*</dd></div><div><dt>EPA registration</dt><dd>{reg.replace("EPA Reg. No. ", "")}</dd></div><div><dt>Sizes</dt><dd>{sizes}</dd></div></dl>
<p class="lede">{e(desc)}</p>{chips}<div class="btnrow">{sdsbtn}<a class="btn ghost" href="contact-us.html#form">Ask about pricing</a></div></div></article>'''
page("covid-products", "COVID Effective Products", "Gator Chemical produces 3 EPA approved disinfectants effective against COVID-19: NAC Disinfectant, DCS-100N and DCS-200N kill SARS-CoV-2 on hard non-porous surfaces in 60 seconds.", "literature",
     phead("COVID-effective products", "COVID Effective Products", "Gator Chemical Company currently produces 3 EPA approved disinfectants effective against COVID-19. NAC Disinfectant, DCS-100N, and DCS-200N kill SARS-CoV-2, which causes COVID-19**, on hard non-porous surfaces in just 60 seconds.*", [("Literature", "literature.html"), ("COVID Products", "covid-products.html")],
           f'<div class="btnrow"><a class="btn pri" href="#nac">See the 3 products</a><a class="btn ghost" href="{F}{COVID_PDF}" {NEW}>Download the product sheet (PDF) ↗</a></div>')
     + section("".join(covid_card(*c) for c in COVID) + '<p class="fine">*When used according to disinfection directions. **SARS-Related Coronavirus 2. Always read and follow the product label and Safety Data Sheet.</p>', cls="tight")
     + CONTACT_CTA)

# ---------------------------------------------------------------- SDS
page("sds", "Safety Data Sheets", "Download Safety Data Sheets (SDS) for every Gator Chemical product.", "sds",
     phead("Hazard Communication Standard", "Safety Data Sheets", f"Every Gator Chemical Safety Data Sheet in one place. Type a product name to filter, then tap to open the PDF. Can't find a sheet? Call <a href=\"{TEL}\">{PHONE}</a>.", [("SDS", "sds.html")],
           '<div class="sds-search"><input id="sdsq" type="search" placeholder="Search e.g. S-32, Duo-25, degreaser…" aria-label="Search safety data sheets" autofocus><span class="sds-count" id="sdsc"></span></div>')
     + section('<ul class="sds-list" id="sdsl"></ul><p class="fine">Looking for specs, directions or packaging? See our <a href="tds.html">Technical Data Sheets</a>. · <a href="https://www.osha.gov/Publications/OSHA3514.html" ' + NEW + '>About the OSHA Hazard Communication Standard ↗</a></p>', cls="tight"))

# ---------------------------------------------------------------- TDS
_seen, _rows = set(), []
for _r in sorted(TDS, key=lambda r: r["name"].lower()):
    if _r["file"] in _seen: continue
    _seen.add(_r["file"])
    _lines = sorted({x["line"] for x in TDS if x["file"] == _r["file"]})
    _img = f"assets/products/{_r['file'][:-4]}.jpg"
    _pic = f'<img class="lthumb" src="{_img}" alt="" width="45" height="60" loading="lazy">' if os.path.exists(f"{ROOT}/{_img}") else '<span class="lthumb none"></span>'
    _rows.append(f'<li data-text="{e(_r["name"])} {" ".join(_lines)}"><a href="{F}{_r["file"]}" {NEW}>{_pic}<span><b>{e(_r["name"])}</b><small>{" · ".join(_lines)}</small></span><em>PDF ↗</em></a></li>')
page("tds", "Technical Data Sheets", "Technical Data Sheets (TDS) for Gator Chemical products: color, scent, pH, density, flash point, directions for use and packaging.", "tds",
     phead("Product specifications", "Technical Data Sheets", f"Specs, directions for use and packaging for each Gator Chemical product: color, scent, foaming, pH, density and flash point. Type a product name to filter, then tap to open the PDF. For safety information, see our <a href=\"sds.html\">Safety Data Sheets</a>.", [("TDS", "tds.html")],
           f'<div class="sds-search"><input type="search" placeholder="Search e.g. S-32, Hot Shot, floor finish…" aria-label="Search technical data sheets" data-filter="#tdsl" data-count="#tdsc"><span class="sds-count" id="tdsc"></span></div>')
     + section(f'<ul class="sds-list" id="tdsl">{"".join(_rows)}</ul>', cls="tight"))

# ---------------------------------------------------------------- private label
PL_FAQ = [
 ("Do you offer private-label manufacturing of cleaning chemicals?", "Yes. Gator Chemical provides private label and co-packing services for professional cleaning chemical brands. Looking to partner? Request a consultation today!"),
 ("What services are included in co-packing?", "Our co-packing services can include formulation, manufacturing, filling, labeling, and regulatory support. Request a quote today to learn more!"),
 ("Can you create custom formulations?", "Yes. We develop custom formulations based on performance requirements, compliance needs, and branding goals. Contact us to speak directly with one of our experts today!"),
 ("What is the minimum order quantity for private label products?", "The MOQ is 250 gallons per item for existing formulas and 500 gallons per item for custom formulas. All quantities are for the packaged product."),
 ("What packaging sizes are available?", "Round gallons, quarts, pints, pails, drums, and totes are all stock packaging and are readily available. Non-stock packaging may have different MOQs — just send us a photo of the required packaging along with specifications and we'll put together a quote."),
 ("Are labels included in the price?", "Standard labels for round bottles are included in all pricing. If you need a custom label designed, that service is available for a set fee per label. In some cases, customers may be required to purchase their labels upfront. Contact us to learn more."),
 ("Do you handle GHS and SDS compliance?", "Yes. Safety Data Sheet (SDS) creation and registration are available for a set fee per SDS. Contact us to get a quote!"),
 ("Can you match or recreate an existing product?", "Absolutely. We offer reverse engineering of existing products and creation of custom formulations. Custom dyes and colors are also available — note that customers may be required to purchase raw materials upfront."),
 ("What are the payment terms?", "First orders require 50% with the purchase order and 50% at shipment. Credit terms are available for corporations that have been in business for 2 or more years. Credit cards are accepted."),
]
CAPS = ["Competitive analysis and product development", "Custom formulation", "Testing of incoming raw materials", "Computerized batch retention system", "Automated production processing and coding", "Environmental certifications and registrations", "EPA sub-registrations", "SDS authoring", "Regulatory label expertise and compliance", "Certificates of analysis of finished goods", "Quality assurance"]
SERV = [("In-House Consultation", "Not sure where to start? Our team offers in-house consultation to walk you through product selection, label design, packaging options, and regulatory requirements. Whether you're launching a new brand or expanding an existing product line, we'll help you build a strategy that fits your business goals and budget."),
        ("Custom Formulations", "Every brand has unique needs. Our chemists develop custom cleaning chemical formulas from the ground up based on your performance requirements, target industry, and compliance standards. From heavy-duty degreasers to gentle hand soaps, we formulate products that perform — and represent your brand with confidence."),
        ("Reverse Engineering", "Already have a product you love but need a manufacturer you can trust? Gator Chemical's reverse engineering service analyzes and reproduces existing formulas so you get the same consistent product every time, under your own label."),
        ("Flexible Packaging Solutions", "From small retail-ready bottles to bulk totes for industrial use, we fill and package products in virtually any volume. Our in-house digital label printing means your branded packaging comes together under one roof — faster turnaround, fewer vendors, less hassle.")]
page("private-label-co", "Private Label & Co-Packing", "Private label cleaning chemical manufacturing and co-packing since 1975: custom formulation, flexible packaging and full regulatory support from our EPA-registered Sarasota facility.", "private",
     phead("Private label &amp; co-packing", "Private Label &amp; Co-Packing Services", "Private label cleaning chemical manufacturing is what Gator Chemical does best — and we've been doing it since 1975. Whether you're building your own brand from scratch or need a reliable co-packing partner, we offer custom formulation, flexible packaging, and full regulatory support for laundry, warewash, kitchen, housekeeping, floor care, and hand-care products. Reasonable minimums, straightforward lead times, and the technical expertise to back it all up.", [("Private Label", "private-label-co.html")],
           '<div class="btnrow"><a class="btn pri" href="#consult">Request a consultation</a><a class="btn ghost" href="#faqs">FAQs</a></div>')
     + section('<figure class="photo wide"><img src="assets/photos/lab.jpg" alt="Chemist testing cleaning chemical samples in a laboratory" loading="lazy"></figure>', cls="tight")
     + section(f'''<div class="split"><div><div class="eyebrow">At a glance</div><h2>Why distributors choose Gator Chemical</h2><p class="lede">Founded in 1975, Gator Chemical is a Sarasota, Florida–based manufacturer of commercial cleaning products, supporting distributors across the United States and the Caribbean.</p><p class="lede">Our EPA-Registered facility is located in Sarasota, FL. We have state-of-the-art water systems, digital label printers, precise filling equipment, and top-notch testing and quality control capabilities.</p></div>
{checks(["FDA & EPA registered facility for compliant, consistent production", "Private label + co‑packing capabilities across key commercial cleaning categories", "Broad product portfolio (disinfectants, sanitizers, hand soaps, laundry, kitchen, housekeeping, floor care)", "Field service support with technicians for laundry/kitchen installations and dish machine service", "Reliable fulfillment with reasonable lead times for distribution partners."])}</div>
<div class="facts"><div class="card"><b>250 gal</b><p>Minimum per item for existing formulas</p></div><div class="card"><b>500 gal</b><p>Minimum per item for custom formulas</p></div><div class="card"><b>Since 1975</b><p>Private label manufacturing experience</p></div></div>''', "expertise")
     + section('<div class="eyebrow">Technical expertise</div><h2>A full range of technical capabilities &amp; services</h2><ul class="caps">' + "".join(f"<li>{e(c)}</li>" for c in CAPS) + "</ul>")
     + section('<div class="eyebrow">Our services</div><h2>How we help you grow</h2><div class="grid2">' + "".join(f'<div class="card"><h3>{e(t)}</h3><p>{e(d)}</p></div>' for t, d in SERV) + "</div>", "services")
     + section("<h2>Private Label Solutions FAQs</h2>" + faq(PL_FAQ), "faqs")
     + section('<div class="split"><div><div class="eyebrow">Ready to grow?</div><h2>Request a consultation</h2><p class="lede">Learn how Gator Chemical can help expand your business with a private brand, co-packing, or our extensive in-house product catalog. Schedule a consult with our expert team today!</p></div>'
               + mailform("Private label consultation request", [("name", "Name", "text", True), ("company", "Company", "text", True), ("email", "Email", "email", True), ("phone", "Phone", "tel", False),
                   ("interest", "Interested in", "select", True, ["Private label", "Co-packing", "Custom formulation", "Reverse engineering", "Our in-house product catalog"]), ("message", "Tell us about your products, volumes and packaging", "textarea", False)], "Request consultation") + "</div>", "consult"))

# ---------------------------------------------------------------- services (Gator's /inquiry-services-page)
SVC = [("In-House Consultation", "consult.jpg", "Not sure where to start? Our team offers in-house consultation to walk you through product selection, label design, packaging options, and regulatory requirements. Whether you're launching a new brand or expanding an existing product line, we'll help you build a strategy that fits your business goals and budget."),
       ("Custom Formulations", "lab.jpg", "Every brand has unique needs. Our chemists develop custom cleaning chemical formulas from the ground up based on your performance requirements, target industry, and compliance standards. From heavy-duty degreasers to gentle hand soaps, we formulate products that perform — and represent your brand with confidence."),
       ("Reverse Chemical Engineering", "lab2.jpg", "Already have a product you love but need a manufacturer you can trust? Gator Chemical's reverse engineering service analyzes and reproduces existing formulas so you get the same consistent product every time, under your own label.")]
page("inquiry-services-page", "Our Services", "Gator Chemical services: in-house consultation, custom formulations and reverse chemical engineering for private label cleaning chemical brands.", "private",
     phead("Our services", "Explore our services and get in touch", "Consultation, custom formulation and reverse chemical engineering from Gator Chemical's EPA-registered Sarasota facility.", [("Private Label", "private-label-co.html"), ("Services", "inquiry-services-page.html")],
           '<div class="btnrow"><a class="btn pri" href="#inquiry">Get in touch</a><a class="btn ghost" href="private-label-co.html">Private label &amp; co-packing</a></div>')
     + section('<div class="svc3">' + "".join(f'<article class="card svccard"><img src="assets/photos/{img}" alt="" loading="lazy"><small>0{i + 1}.</small><h3>{e(t)}</h3><p>{e(d)}</p></article>' for i, (t, img, d) in enumerate(SVC)) + "</div>")
     + section('<div class="split"><div><div class="eyebrow">Inquiry</div><h2>Tell us about your project</h2><p class="lede">Our team will follow up to talk through your products, formulas, packaging and regulatory needs.</p></div>'
               + mailform("Services inquiry", [("name", "Name", "text", True), ("company", "Company", "text", True), ("email", "Email", "email", True), ("phone", "Phone", "tel", False),
                   ("service", "Service", "select", True, ["In-House Consultation", "Custom Formulations", "Reverse Chemical Engineering", "Private label / co-packing", "Other"]), ("message", "Project details", "textarea", False)], "Send inquiry") + "</div>", "inquiry"))

# ---------------------------------------------------------------- dishmachines
MACH = [("AF-3-DS", "Tall Low Temp", "8def6c_068bbe89b9a44320bf8dc0cc3b561862.pdf"), ("5AG-S", "Double Rack Low Temp", "8def6c_12da0520764142f881006895def2c814.pdf"),
        ("ADC-44", "Low Temp Conveyor", "8def6c_7622e93585dc4cd5994196fa31d8e213.pdf"), ("ET-AF-3-PH", "ET Glass Undercounter", "8def6c_015f5527e1c644a89c534541b3cc21c6.pdf"),
        ("ET-AF-3-PH", "ET Plate Undercounter", "8def6c_015f5527e1c644a89c534541b3cc21c6.pdf"), ("HT-25", "High Temp Sanitizer", "8def6c_9196a4a918314e45800da93e97cba3e3.pdf")]
DISH_FAQ = [
 ("What types of operations do you serve?", "We work with restaurants, hotels, cafeterias, healthcare facilities, schools, and food service operations of all sizes. If you're washing dishes commercially, we have a solution that fits."),
 ("What's included with dish machine rental or lease?", "Our dish machine rentals come with expert installation, on-going support, and a full suite of warewashing chemicals and sanitation packages tailored for your needs."),
 ("What's the difference between renting and leasing?", "Renting offers the lowest upfront cost with flexible terms — great if you need equipment quickly or want to keep things month-to-month. Leasing (including lease-to-own) gives you predictable monthly payments and builds toward ownership over time. Not sure which fits your situation? Fill out a consult form, and we'll help you figure it out!"),
 ("Do you service machines you didn't sell or install?", "Reach out, and we'll let you know what's possible. Our team is experienced with a wide range of commercial warewashing equipment."),
 ("Are your dish machines NSF certified?", "Yes. All equipment we offer meets commercial foodservice standards. Spec sheets for each machine are available for download on this page."),
 ("Where do you provide service?", "We serve operations throughout Florida, including Tampa, Sarasota, Miami, Jacksonville, Naples, Fort Myers, and more — as well as parts of Georgia, the Southeast, and the Caribbean."),
 ("How do I get started?", "You can request a quote or fill out an installation request form right on this page. Someone from our team will follow up to assess your volume, space, and needs before recommending the right equipment."),
]
MCOUNT = {os.path.basename(d.rstrip("/")): len(glob.glob(d + "*.jpg")) for d in glob.glob(f"{ROOT}/frames-m/*/")}
ANIM = [("af3ds", 0), ("5ags", 1), ("adc44", 2), ("etglass", 3), ("etplate", 4), ("ht25", 5)]  # (frames folder, index in MACH)
DSTILL = {k: uri(f"{ROOT}/assets/dish/{k}.jpg", (900, 900)) for k, _ in ANIM}
DCOUNT = {k: len(glob.glob(f"{ROOT}/frames/{k}/*.jpg")) for k, _ in ANIM}
def machine_stage(k, i, n):
    m, t, f = MACH[i]
    rows = "".join([
        f'<div class="row"><h4>Model</h4><p>American Dish Service {m} · {t}. NSF-certified commercial dishwashing equipment.</p></div>',
        '<div class="row mhide"><h4>Included with Gator Chemical</h4><p>Expert installation, on-going support, and a full suite of warewashing chemicals and sanitation packages: high-performance detergent, rinse additive, and sanitizer, matched specifically to your machine type and water conditions.</p></div>',
        '<div class="row"><h4>Ways to get it</h4><div class="chips"><span>Rent</span><span>Purchase</span><span>Lease to own</span></div></div>',
        f'<div class="row"><h4>Specifications</h4><p><a href="{F}{f}" {NEW}>Full {m} spec sheet (PDF) ↗</a></p></div>',
        f'<div class="row"><div class="btnrow" style="margin-top:4px"><a class="btn pri" href="#quote">Request a quote</a><a class="btn ghost" href="{FORM}" {NEW}>Request an install ↗</a></div></div>'])
    return f'''<div class="prod long" id="m-{k}" data-id="{k}" data-vp=".7" data-reveal=".55" style="--liq:#8fb6d0"><div class="stage"><div class="glow"></div>
  <div class="cwrap sq"><img class="poster" src="{DSTILL[k]}" alt="American Dish Service {m} {t}"><canvas width="800" height="800"></canvas></div>
  <div class="info"><div class="counter"><b>0{n}</b> / {len(ANIM):02d} · American Dish Service</div><h3>{m}</h3><div class="type">{t}</div>
    <div class="hint"><i></i>Keep scrolling to spin it and take it apart</div><div class="rows">{rows}</div></div>
  <div class="bar"><span></span></div></div></div>'''
others = "".join(f'<div class="card machine"><small>American Dish Service</small><h3>{m}</h3><p>{t}</p><a href="{F}{f}" {NEW}>Full spec sheet (PDF) ↗</a></div>' for m, t, f in MACH[3:])
DISH_MACHINES = (section('<div class="eyebrow">Dishmachines</div><h2>Durable, certified, commercial dishwashing equipment</h2><p class="lede">Scroll to spin each machine and see it come apart, down to the screws.</p>', "machines", "tight")
    + "".join(machine_stage(k, i, n + 1) for n, (k, i) in enumerate(ANIM)))
DISH_JS = "const FRAMES=" + json.dumps(DCOUNT) + ";\nconst FRAMES_M=" + json.dumps(MCOUNT) + ";\n" + open(f"{SRC}/scrub.js").read()
page("dish-machines-dish-washers", "Commercial Dish Machines", "NSF-certified commercial dish machines to rent, lease or purchase, bundled with Gator Chemical warewashing chemicals, expert installation and ongoing service.", "dish",
     phead("Commercial dish machines", "Complete Solutions: Commercial Dishwashing Machines &amp; Warewashing Bundles", "Finding the right commercial dishwasher for your operation is about more than just the machine. At Gator Chemical, in conjunction with our distributors, we pair NSF-certified warewashing equipment with our professional-grade chemical programs, expert installation, and ongoing service support — so you're not just buying a dish machine; you're getting a complete solution. Whether you need to rent, lease, or purchase outright, we'll match you with the right equipment for your kitchen's volume and workflow.", [("Dishmachines", "dish-machines-dish-washers.html")],
           f'<div class="btnrow"><a class="btn pri" href="#quote">Request a quote</a><a class="btn ghost" href="{FORM}" {NEW}>Request an install ↗</a><a class="btn ghost" href="{F}8def6c_dd4bc85a52104a22825f7ea9d39834fc.pdf" {NEW}>Lease to Own application (PDF) ↗</a></div>')
     + section(f'''<div class="split"><div><div class="eyebrow">At a glance</div><h2>Dishmachine programs</h2><p class="lede">As a USA-based manufacturer with over 50 years in the industry, we serve restaurants, hotels, cafeterias, healthcare facilities, and food service operations across Florida, the Southeast, the rest of the USA, and the Caribbean. Our team knows this equipment inside and out — and we're established enough to show up when it matters.</p></div>
{checks(["NSF-certified commercial dish machines, dispensers and warewashing equipment — rent, lease, or purchase", "Bundled chemical programs: detergent, rinse aid & EPA-registered sanitizer", "Matched to your machine type and water conditions", "Expert installation + ongoing service support", "Single-source accountability — manufacturer and distributor in one", "Serving restaurants, hotels, cafeterias, healthcare & foodservice operations", "Florida, Southeast U.S. & Caribbean", "Nearly 50 years in commercial cleaning"])}</div>''')
     + section(f'''<div class="eyebrow">Flexible dish machine solutions</div><h2>Rent, purchase, or lease to own</h2><p class="lede">Choose the right equipment solution based on your volume, budget, and operational needs. Not sure which option is best? Talk it through with one of our experts!</p>
<div class="grid3"><div class="card"><h3>Rent</h3><p>The lowest upfront cost with flexible terms — great if you need equipment quickly or want to keep things month-to-month.</p></div><div class="card"><h3>Purchase</h3><p>Own your equipment outright, with Gator Chemical installation, chemical programs and service support.</p></div><div class="card"><h3>Lease to Own</h3><p>Predictable monthly payments that build toward ownership over time.</p><a class="more" href="{F}8def6c_dd4bc85a52104a22825f7ea9d39834fc.pdf" {NEW}>Download the Lease to Own application (PDF) ↗</a></div></div>''')
     + section('''<div class="eyebrow">What's included</div><h2>Your machine and your chemistry from one accountable source</h2><p class="lede">Our dish machine rentals come with expert installation, on-going support, and a full suite of warewashing chemicals and sanitation packages tailored for your needs. Unlike equipment-only vendors, Gator Chemical is a manufacturer, which means your machine and your chemistry come from a single, accountable source with 50 years of experience in commercial cleaning.</p>
<p class="lede">Gator Chemical Commercial Dishmachine &amp; Chemical packages include everything needed for a complete warewashing system: high-performance detergent, rinse additive, and sanitizer — matched specifically to your machine type and water conditions. No sourcing products separately. No guessing on compatibility.</p>
<div class="grid3"><div class="card"><h3>Ongoing Support</h3><p>Enjoy continuous service support from our dedicated team, ensuring your equipment runs smoothly and efficiently at all times.</p></div><div class="card"><h3>Managed Solutions</h3><p>With Gator Chemical, you receive more than just equipment; you gain a comprehensive solution that simplifies your operations.</p></div><div class="card"><h3>Chemical Program</h3><p>Access our specialized warewashing chemical program, designed to enhance cleaning performance and maintain equipment longevity.</p></div></div>''')
     + DISH_MACHINES
     + section(f'<div class="split"><div><div class="eyebrow">Professional installations</div><h2>Dishwashing machines &amp; dispensers</h2><p class="lede">Ready to put your dishwasher to use? Request a professional installation.</p><div class="btnrow"><a class="btn pri" href="{FORM}" {NEW}>Request an install ↗</a></div></div><div><h2>Dishmachine FAQs</h2>{faq(DISH_FAQ)}</div></div>')
     + section('<div class="split"><div><div class="eyebrow">Request a quote</div><h2>Find the right dish machine and sanitizer package</h2><p class="lede">Contact us to find the right commercial dishwashing machine and sanitizer package for your kitchen. Someone from our team will follow up to assess your volume, space, and needs before recommending the right equipment.</p></div>'
               + mailform("Dish machine quote request", [("name", "Name", "text", True), ("company", "Business name", "text", True), ("email", "Email", "email", True), ("phone", "Phone", "tel", True),
                   ("option", "Interested in", "select", True, ["Rent", "Purchase", "Lease to own", "Not sure yet"]), ("type", "Operation type", "select", False, ["Restaurant", "Hotel", "Cafeteria", "Healthcare facility", "School", "Other food service"]),
                   ("city", "City / State", "text", False), ("message", "Volume, space or anything else we should know", "textarea", False)], "Request a quote") + "</div>", "quote"), extra_js=DISH_JS)

# ---------------------------------------------------------------- contact
FL = "Sarasota, Destin, Ocala, Tampa, St Petersburg, Gainesville, Orlando, Miami, Naples, Ft Lauderdale, Ft Myers, Daytona Beach, Jacksonville, Tallahassee, Key West, Pensacola, Panama City"
SE = "Atlanta Georgia; Savannah Georgia; Charlotte North Carolina; Wilmington North Carolina; Myrtle Beach South Carolina; Macon Georgia; Valdosta Georgia; Thomasville Georgia; Columbus Georgia; Montgomery Alabama; Birmingham Alabama; Enterprise Alabama; Dothan Alabama; Jackson Mississippi; Nashville Tennessee; Knoxville Tennessee; Chattanooga Tennessee; Charleston South Carolina; Columbia South Carolina; New Orleans Louisiana; Mobile Alabama; Gulfport Mississippi; Richmond Virginia; Kentucky; Memphis Tennessee; Huntsville Alabama; Biloxi Mississippi"
CB = "Tobago, Jamaica, Dominican Republic, Puerto Rico, St Thomas, the Virgin Islands and beyond"
page("contact-us", "Contact Us", f"Contact Gator Chemical in Sarasota, FL: {PHONE}, {EMAIL}. Distributors throughout Florida, the Southeast and the Caribbean.", "contact",
     phead("Contact us", "Contact Us", "Our knowledgeable customer service representatives can assist you in finding the right solution to your distribution needs! Use the form below, and we will follow up with you as soon as possible.", [("Contact", "contact-us.html")])
     + section('<div class="split"><div>' + mailform("Website inquiry", [("name", "Name", "text", True), ("company", "Company", "text", False), ("email", "Email", "email", True), ("phone", "Phone", "tel", False),
                 ("country", "Country", "select", False, ["United States", "Puerto Rico", "U.S. Virgin Islands", "Jamaica", "Dominican Republic", "Trinidad and Tobago", "Other"]), ("message", "How can we help?", "textarea", True)], "Send message")
               + f'''</div><div class="side"><div class="card"><h3>Need to schedule an installation?</h3><p>For a dish machine or dispenser installation, use our installation request form.</p><a class="btn pri" href="{FORM}" {NEW}>Request an Installation ↗</a></div>
<dl class="cdl"><div><dt>Address</dt><dd>2202 Industrial Blvd.<br>Sarasota, FL 34234</dd></div><div><dt>Phone</dt><dd><a href="{TEL}">{PHONE}</a></dd></div><div><dt>Email</dt><dd><a href="mailto:{EMAIL}">{EMAIL}</a></dd></div></dl></div></div>''', "form")
     + section(f'''<div class="eyebrow">Where we serve</div><div class="split mapsplit"><div><h2>Our distributors</h2><p class="lede">Our Distributors supply our products and services throughout Florida. We also lease, sell and rent dishmachines, install commercial laundry dispensers, install housekeeping dispensers and mop sink dispensers.</p></div><figure class="photo map"><img src="assets/photos/florida-map.jpg" alt="Map of Florida showing Gator Chemical service areas" loading="lazy"></figure></div>
<div class="grid3 areas"><div class="card"><h3>Florida</h3><p>{FL}, etc.</p></div><div class="card"><h3>The Southeast</h3><p>We have distributors that supply laundry chemicals, kitchen chemicals, warewash chemicals, dishmachines, housekeeping chemicals and hand care products in {SE.replace("; ", ", ")}.</p></div><div class="card"><h3>The Caribbean</h3><p>Our distributors also sell our laundry, kitchen, warewash, and dishmachine chemical products throughout the Caribbean including {CB}.</p></div></div>''', "distributors"))

# ---------------------------------------------------------------- legal
def legal(blocks, numbered_heads=()):
    out, inlist = [], False
    for tag, txt in blocks:
        is_head = tag.startswith("h") or (tag == "p" and (txt.isupper() or len(txt) < 45 and not txt.endswith(".") and not txt.startswith("Effective")))
        if tag == "li":
            if not inlist: out.append("<ul>"); inlist = True
            out.append(f"<li>{e(txt)}</li>"); continue
        if inlist: out.append("</ul>"); inlist = False
        if tag == "h1": continue
        out.append(f"<h2>{e(txt)}</h2>" if is_head else f"<p>{e(txt)}</p>")
    if inlist: out.append("</ul>")
    return '<div class="legal">' + "\n".join(out) + "</div>"
page("privacy-statement", "Privacy Statement", "How Gator Chemical Company collects, uses and shares information when you visit our website.", "",
     phead("Legal", "Privacy Statement", "", [("Privacy Statement", "privacy-statement.html")]) + section(legal(LEGAL["privacy"]), cls="tight"))
page("terms-of-use", "Terms of Use", "Terms of use for the Gator Chemical website.", "",
     phead("Legal", "Terms of Use", "", [("Terms of Use", "terms-of-use.html")]) + section(legal(LEGAL["terms"]), cls="tight"))

# ---------------------------------------------------------------- 404
page("404", "Page Not Found", "The page you were looking for could not be found.", "", index=False, body=
     phead("404", "Page not found", "Sorry, we couldn't find that page. It may have moved when our website was updated.", None,
           f'<div class="btnrow"><a class="btn pri" href="index.html">Go to the home page</a><a class="btn ghost" href="our-products.html">Our products</a><a class="btn ghost" href="sds.html">Safety Data Sheets</a><a class="btn ghost" href="contact-us.html">Contact us</a></div>'))
# the 404 page can be shown at any address, so make its links start from the site root
_p = f"{ROOT}/404.html"; _t = open(_p).read(); open(_p, "w").write(_t.replace("<head>", "<head>\n<base href=\"/\">", 1))

# ---------------------------------------------------------------- home
HOME = open(f"{SRC}/home.html").read().replace("{STILL_s32}", STILL["s32"]).replace("{STILL_opal}", STILL["opal"]).replace("{STILL_duo}", STILL["duo"]).replace("{STILL_dcs}", STILL["dcs"]).replace("{FORM}", FORM)
HOME = HOME.replace("{LINE_CARDS}", cards)
HOME_JS = open(f"{SRC}/home.js").read() + "\n" + open(f"{SRC}/scrub.js").read()
counts = {p: len(glob.glob(f"{ROOT}/frames/{p}/*.jpg")) for p in ["s32", "opal", "duo", "dcs"]}
stills_js = "const STILLS=" + json.dumps(STILL) + ";\n"
desc = "Gator Chemical, Sarasota FL: manufacturer of commercial cleaning chemicals since 1975 for food service, hospitality, healthcare and institutional markets. EPA-registered facility."
LD = {"@context": "https://schema.org", "@type": "Organization", "name": "Gator Chemical Company", "url": SITE_URL + "/", "logo": SITE_URL + "/assets/gator-logo.jpg",
      "email": EMAIL, "telephone": "+1-800-224-9199", "foundingDate": "1975",
      "address": {"@type": "PostalAddress", "streetAddress": "2202 Industrial Blvd.", "addressLocality": "Sarasota", "addressRegion": "FL", "postalCode": "34234", "addressCountry": "US"}}
page("index", "Home", desc, "home", HOME, stills_js + "const FRAMES=" + json.dumps(counts) + ";\nconst FRAMES_M=" + json.dumps(MCOUNT) + ";\n" + HOME_JS,
     head_extra='<script type="application/ld+json">' + json.dumps(LD) + "</script>")

# single-file preview of the home page (frames embedded at reduced size)
def furi(path):
    im = Image.open(path).convert("RGB").resize((540, 720), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, "JPEG", quality=72, optimize=True, progressive=True)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()
fd = {}
for p in counts:
    fs = sorted(glob.glob(f"{ROOT}/frames/{p}/*.jpg"))
    fd[p] = [furi(f) for f in fs[:: 2 if len(fs) > 70 else 1]]
doc = page("index-preview", "Home", desc, "home", HOME, index=False, extra_js= stills_js + "const FRAMEDATA=" + json.dumps(fd) + ";\nconst FRAMES=" + json.dumps({k: len(v) for k, v in fd.items()}) + ";\n" + HOME_JS)

# search engine files
open(f"{ROOT}/sitemap.xml", "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url><loc>{u}</loc></url>\n" for u in PAGES) + "</urlset>\n")
open(f"{ROOT}/robots.txt", "w").write(f"User-agent: *\nDisallow: /media/\nDisallow: /src/\nDisallow: /index-preview\n\nSitemap: {SITE_URL}/sitemap.xml\n")
print("built", len(glob.glob(f"{ROOT}/*.html")), "pages; preview", round(len(doc) / 1e6, 1), "MB")
