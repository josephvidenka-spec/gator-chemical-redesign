# Gator Chemical website redesign

A full redesign of gatorchemical.com, built from Gator Chemical's own text, products, documents and logo.

## Pages
Every page on the current site has a matching page here, with the same file name so existing links and Google results keep working once it is hosted (most hosts serve `/laundry` from `laundry.html`).

| Page | File |
|---|---|
| Home, with scroll-animated bottles | `index.html` |
| Our Products | `our-products.html` |
| Laundry, Housekeeping, Kitchen, Floor Care | `laundry.html`, `housekeeping.html`, `kitchen.html`, `floor-care.html` |
| S-32 Spot & Stain Remover | `s32-spot-stain-remover.html` |
| Literature, COVID Products | `literature.html`, `covid-products.html` |
| Safety Data Sheets (searchable, 120 sheets) | `sds.html` |
| Private Label & Co-Packing | `private-label-co.html` |
| Dishmachines, with machines that spin and come apart as you scroll | `dish-machines-dish-washers.html` |
| Contact Us | `contact-us.html` |
| Privacy Statement, Terms of Use | `privacy-statement.html`, `terms-of-use.html` |

`index-preview.html` is a single self-contained copy of the home page (animations built in) for previewing on a phone. It is not part of the live site.

## Editing
Pages are generated. Change the sources in `src/`, then run:

    python3 src/build.py

- `src/build.py`: page content, menu and footer
- `src/home.html`, `src/home.js`: home page and bottle animations
- `src/styles.css`, `src/common.js`: shared styles and scripts
- `src/data/`: product lines, SDS list, legal text
- `src/scrub.js`: the scroll animation engine shared by the home and Dishmachines pages
- `src/make_frames.py`: turns the videos in `media/` into the scroll frames in `frames/` (needs ffmpeg)

Requires Python 3 with Pillow (`pip install pillow`).

## Forms
Contact, quote and consultation forms open the visitor's email app with a message to custserv@gatorchemical.com already filled in. Installation requests use Gator's existing Google Form. A form service (for example Netlify Forms) can replace the email step once the site is hosted.

## Notes
- PDFs (SDS, literature, spec sheets) link to Gator Chemical's current file host, so they need an internet connection.
- The dish machine spin-and-disassemble animations (AF-3-DS, 5AG-S, ADC-44) were generated with Higgsfield from Gator's machine photos. The outsides match the real machines; the internal parts shown in the exploded views are the generator's interpretation, not factory drawings.
- Bottle images and animations were generated with Higgsfield from Gator's product photos. Small print on the generated labels (such as ingredient percentages) was made up by the image generator and is not real product data.
