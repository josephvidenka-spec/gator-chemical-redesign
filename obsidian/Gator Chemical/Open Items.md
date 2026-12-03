---
project: Gator Chemical redesign
updated: 2026-12-03
tags: ["gator-chemical", "todo"]
---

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
