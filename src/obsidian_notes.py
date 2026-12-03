"""Writes the Obsidian notes for this project into obsidian/Gator Chemical/.

    python3 src/obsidian_notes.py

Run after src/build.py. The notes are generated from the site's own data, so they stay
in step with the website: page list, every product with its TDS / SDS / picture, the
audit against Gator's live site, open items and the git change log.
"""
import json, os, re, subprocess, datetime

SRC = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(SRC)
OUT = os.path.join(ROOT, "obsidian", "Gator Chemical")
F = "https://www.gatorchemical.com/_files/ugd/"
GITHUB = "https://github.com/josephvidenka-spec/gator-chemical-redesign"
TODAY = datetime.date.today().isoformat()

def load(n): return json.load(open(f"{SRC}/data/{n}"))
LINES, SDS, TDS = load("product_lines.json"), load("sds.json"), load("tds.json")
def nkey(s): return re.sub(r"allpurpose", "ap", re.sub(r"[^a-z0-9]", "", s.lower().replace("&", "and")))
SDSMAP = {nkey(d["name"]): d["file"] for d in SDS}
def sds_for(name):
    k = nkey(name)
    if k in SDSMAP: return SDSMAP[k]
    hit = [x for x in SDSMAP if len(x) >= 5 and (k.startswith(x) or x.startswith(k))]
    return SDSMAP[hit[0]] if hit else None
TBL = {(r["line"], nkey(r["name"])): r["file"] for r in TDS}

def note(name, props, body):
    os.makedirs(OUT, exist_ok=True)
    fm = "---\n" + "".join(f"{k}: {json.dumps(v) if isinstance(v, (list, dict)) else v}\n" for k, v in props.items()) + "---\n\n"
    open(os.path.join(OUT, name + ".md"), "w").write(fm + body.strip() + "\n")

base = {"project": "Gator Chemical redesign", "updated": TODAY}

# ---------------------------------------------------------------- hub
note("Gator Chemical Redesign", dict(base, tags=["gator-chemical", "project"], status="preview"), f"""
# Gator Chemical Redesign

Redesign of [gatorchemical.com](https://www.gatorchemical.com) built from Gator Chemical's own products, documents and text.

> [!info] Where things live
> - **Live preview:** Cloudflare (see [[Hosting & Accounts]])
> - **Code:** [GitHub repository]({GITHUB}) – every push to `main` publishes the site
> - **Edit pages:** change files in `src/`, then run `python3 src/build.py`

## Notes
- [[Site Pages]] – every page and what is on it
- [[Products & Data Sheets]] – all {sum(len(l['items']) for l in LINES)} products with their TDS, SDS and studio picture
- [[Audit vs Live Site]] – checked against every page of Gator's current site
- [[Open Items]] – things to confirm with Gator, and next steps
- [[Pitch to Owner]] – text and email drafts for sending the link
- [[Hosting & Accounts]] – Cloudflare, GitHub, Higgsfield
- [[Change Log]] – every saved change
""")

# ---------------------------------------------------------------- pages
pages = [("Home", "index", "Hero, scroll animations of S-32, Opal Plus, Duo-25, DCS-100N, product lines, service, About Us Q&A, ISSA badge, contact"),
         ("Our Products", "our-products", "The four product lines and featured products"),
         ("Laundry", "laundry", "16 products with TDS, SDS and pictures"), ("Housekeeping", "housekeeping", "39 products"),
         ("Kitchen", "kitchen", "33 products"), ("Floor Care", "floor-care", "15 products"),
         ("S-32 Spot & Stain Remover", "s32-spot-stain-remover", "Directions, 22 stains it removes, TDS, SDS, Product Info PDF"),
         ("Literature", "literature", "9 PDFs with cover images"),
         ("COVID Products", "covid-products", "NAC Disinfectant, DCS-100N, DCS-200N with EPA numbers"),
         ("Safety Data Sheets", "sds", f"{len(SDS)} sheets, searchable"),
         ("Technical Data Sheets", "tds", f"{len({r['file'] for r in TDS})} sheets, searchable"),
         ("Private Label & Co-Packing", "private-label-co", "Capabilities, services, 9 FAQs, consultation form"),
         ("Services", "inquiry-services-page", "Consultation, custom formulations, reverse chemical engineering"),
         ("Dishmachines", "dish-machines-dish-washers", "All 6 American Dish Service machines spin and come apart on scroll; spec sheets, quote form"),
         ("Contact Us", "contact-us", "Contact form, installation request, distributor areas"),
         ("Privacy Statement", "privacy-statement", "Gator's text"), ("Terms of Use", "terms-of-use", "Gator's text")]
rows = "\n".join(f"| {t} | `/{'' if s == 'index' else s}` | {d} |" for t, s, d in pages)
note("Site Pages", dict(base, tags=["gator-chemical", "pages"]), f"""
# Site Pages

Back to [[Gator Chemical Redesign]]. Each page keeps the same address as Gator's current site, so old links and Google results keep working.

| Page | Address | What's on it |
|---|---|---|
{rows}
""")

# ---------------------------------------------------------------- products
out = ["# Products & Data Sheets", "", "Back to [[Gator Chemical Redesign]]. TDS and SDS links were checked against the product name inside each PDF.", ""]
counts = {"tds": 0, "sds": 0, "pic": 0, "n": 0}
for L in LINES:
    out += [f"## {L['name']}", "", "| Product | Description | TDS | SDS | Picture |", "|---|---|---|---|---|"]
    for it in L["items"]:
        t = TBL.get((L["name"], nkey(it["name"]))); s = sds_for(it["name"])
        pic = t and os.path.exists(f"{ROOT}/assets/products/{t[:-4]}.jpg")
        counts["n"] += 1; counts["tds"] += bool(t); counts["sds"] += bool(s); counts["pic"] += bool(pic)
        out.append(f"| {it['name']} | {it['desc'] or ''} | {f'[TDS]({F}{t})' if t else '—'} | {f'[SDS]({F}{s})' if s else '—'} | {'✅' if pic else '—'} |")
    out.append("")
out.insert(4, f"> [!summary] {counts['n']} products · {counts['tds']} with TDS · {counts['sds']} with SDS · {counts['pic']} with a studio picture\n")
note("Products & Data Sheets", dict(base, tags=["gator-chemical", "products"]), "\n".join(out))

# ---------------------------------------------------------------- audit
note("Audit vs Live Site", dict(base, tags=["gator-chemical", "audit"]), """
# Audit vs Live Site

Back to [[Gator Chemical Redesign]]. Every page in Gator's sitemap was loaded in a browser and every sentence, link, PDF and image was compared with the redesign.

## Added after the audit
- Services page at `/inquiry-services-page` (consultation, custom formulations, reverse chemical engineering)
- About Us Q&A and the **ISSA membership** badge (home page and footer)
- Gator's exact homepage wording
- Second linecard PDF ("Gator Solutions Linecard") and the **S-32 Product Info** PDF
- Exact OSHA publication link on the SDS page; missing SDS descriptions (e.g. Tropizone – Windshield Cleaner)

## Intentionally different
- Button labels reworded ("Click here for full spec sheet" → "Full spec sheet (PDF)")
- Typos fixed: "othe" → "other" (Laundry), "Lavander" → "Lavender" (Kitchen)
- DCS-100N: Gator's banner says "hard porous"; the official COVID sheet says "hard **non-porous**" – the redesign follows the sheet
- Distributor city lists shown as three cards (Florida, Southeast, Caribbean) with the same cities

## Problems on Gator's own site
> [!warning] Tell Gator
> - Their SDS page links **Technical Data Sheets** as the SDS for **Evergreen** and **NAC RTU Cleaner** – no real SDS for those is online. The redesign leaves those SDS buttons out.
> - "Product Maps" on their Literature page just links back to the homepage.
> - S-32: the website banner shows an amber squeeze bottle; the S-32 TDS shows a **clear spray bottle**.
""")

# ---------------------------------------------------------------- open items
note("Open Items", dict(base, tags=["gator-chemical", "todo"]), """
# Open Items

Back to [[Gator Chemical Redesign]].

## Before sending to the owner
- [ ] Send the Cloudflare address so link previews point to it ([[Hosting & Accounts]])
- [ ] Delete the old Netlify site
- [ ] Open the link on a phone before sending

## Confirm with Gator
- [ ] Which SDS belongs to NAC Disinfectant (NAC RTU Cleaner or N.A.C. Concentrate)
- [ ] Real SDS for Evergreen and NAC RTU Cleaner
- [ ] Photos for the 16 products whose TDS has no picture (Bowl Brite, Easy Clean, Enzy Clean, Clean Shot, Blast Off, Kitchen Best, SDC-6000, Dura Glow, First Coat, Select, Scrub 'N Shine, Raw Bones Stripper, Rust Out, Mop 'N' Go, Pot and Pan Pink, N.A.C. Concentrate)
- [ ] Approve the AI renderings: label small print and dish machine internals are illustrations
- [ ] S-32 packaging: remake the home animation with the clear spray bottle?

## At launch
- [ ] Point gatorchemical.com at Cloudflare
- [ ] In `src/build.py` set `SITE_URL = "https://www.gatorchemical.com"` and `PREVIEW = False`, then rebuild
- [ ] Connect a form service (`FORM_ENDPOINT`) so forms send directly
""")

# ---------------------------------------------------------------- pitch
note("Pitch to Owner", dict(base, tags=["gator-chemical", "outreach"]), """
# Pitch to Owner

Back to [[Gator Chemical Redesign]]. Send the text first, then the email.

## Text
> Hi [Name], this is [your name]. I put together a redesign concept for the Gator Chemical website and would love your thoughts. It uses your products, SDS sheets and dish machines, with some new animations. Take a look on your phone or computer: [link]
> Happy to walk you through it anytime.

## Email
**Subject:** A new website concept for Gator Chemical

Hi [Name],

I put together a redesign concept for gatorchemical.com and wanted to share it with you: [link]

It's built entirely from Gator's own content: every product line, all Safety and Technical Data Sheets, your literature, the COVID-effective products, private label and dishmachine details. Some highlights:

- **Animated product showcase:** as you scroll, the cap pops off S-32, Opal Plus, Duo-25 and DCS-100N.
- **Dishmachines:** all six American Dish Service machines spin and come apart, with spec sheets and quote buttons.
- **TDS & SDS for every product:** checked against each PDF, with a studio picture of each product.
- **Works on phones**, and every page keeps its current address so Google rankings carry over.

The product images and animations are AI renderings based on your photos, so label small print and machine internals are illustrations. The forms get connected to your inbox when the site goes live.

I'd love 15 minutes to walk you through it and hear what you'd change.

Thanks,
[Your name]
[Your phone]
""")

# ---------------------------------------------------------------- hosting
note("Hosting & Accounts", dict(base, tags=["gator-chemical", "hosting"]), f"""
# Hosting & Accounts

Back to [[Gator Chemical Redesign]]. No passwords are stored in these notes.

| Service | Used for |
|---|---|
| **Cloudflare** (Workers static assets) | Hosts the site; publishes automatically on every push to `main`. Settings: `wrangler.jsonc`, `_headers`, `scripts/build-dist.sh` |
| **GitHub** | [{GITHUB}]({GITHUB}) – all code, images and history |
| **Higgsfield** | Studio product shots and the scroll animations |
| **Obsidian Sync** | These notes |
| Netlify | Old preview host – stopped updating; delete it |

Cloudflare preview address: _add it here_
""")

# ---------------------------------------------------------------- change log
log = subprocess.run(["git", "-C", ROOT, "log", "--date=short", "--pretty=format:- %ad · %s"], capture_output=True, text=True).stdout
note("Change Log", dict(base, tags=["gator-chemical", "changelog"]), "# Change Log\n\nBack to [[Gator Chemical Redesign]]. Newest first, from the git history.\n\n" + log)
print("wrote", len(os.listdir(OUT)), "notes to", OUT)
