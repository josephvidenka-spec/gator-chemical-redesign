/* Home page: featured products with scroll-scrubbed bottle animations. FRAMES and optional FRAMEDATA are injected by build.py. */
const products=[
  {id:"s32",page:"s32-spot-stain-remover.html",lineName:"Laundry",sdsName:"S-32",name:"S-32",type:"Spot & Stain Remover",line:"Laundry",liq:"#d98a3a",
   tag:"Cult Classic. Pre-wash or dry cleaning stain remover, great for gum & stubborn stains!",
   what:"Our BEST spot & stain remover, and a cult classic. Safely removes spots and stains from garments, upholstery, draperies, carpets, and vinyl materials.",
   how:"Use as a pre-wash or dry cleaning stain remover. Apply full strength, rub into fabric, then wash or dry clean as normal. For gum and stubborn stains, apply and let soak 4 hours. Gum balls up into small pieces for easy removal.",
   caution:"Do not use on suede or silk.",
   removes:["Grease","Baby Formula","Oil","Blood","Perspiration","Medicines","Tar","Lipsticks","Shoe Polish","Cosmetics","Most inks","Crayons","Pencil","Smoke","Film","Pet Stains","Beverages","Food","Juices","Glue & Adhesives","Tobacco","Mildew Stains"]},
  {id:"opal",page:"housekeeping.html",lineName:"Housekeeping",sdsName:"Opal Plus",name:"Opal Plus",type:"Pearlized Hand Soap",line:"Housekeeping & Hand Care",liq:"#d9d2ea",
   tag:"New product alert!",
   what:"Effective hand cleansing that not only moisturizes but also feels clean, soft, and pleasant!",
   how:"Pairs with our no-charge dispenser program (minimums apply). We install and maintain housekeeping dispensers in your facility at no charge.",
   family:["Frosty Foam: Foaming Hand Soap","Frosty Pearl: Lotionized Hand Soap","Snow White: Lotionized Hand Soap","Shield: Antimicrobial Hand Soap","Skin Soft: Antibacterial Skin Cleanser","Gator Foaming Hand Sanitizer 62%"]},
  {id:"duo",page:"kitchen.html",lineName:"Kitchen",sdsName:"DUO-25",name:"Duo-25",type:"Disinfectant & Sanitizer",line:"Kitchen",liq:"#e8306e",
   tag:"EPA sanitizers: Duo-25 & SD-25.",
   what:"Disinfectants & sanitizers equipped for restaurants, care facilities, schools, institutions and more!",
   how:"Part of our concentrated and ready-to-use kitchen program for commercial kitchens. Pairs with SD-25 Sanitizer.",
   family:["SD-25: Sanitizer","SD-200: Sanitizer-Deodorizer for Countertops","Sani-Sol: EPA Registered Dishmachine Sanitizing Solution","Fresh Choice: Fruit and Vegetable Wash"]},
  {id:"dcs",page:"housekeeping.html",lineName:"Housekeeping",sdsName:"DCS 100N",name:"DCS-100N",type:"Germicidal Detergent & Deodorant",line:"Housekeeping",liq:"#2fcf6a",
   tag:"EPA approved. Available for purchase in gallons.",
   what:"Antibacterial multi-purpose cleaner, germicidal detergent & deodorant.",
   how:"EPA approved disinfectant that kills SARS-CoV-2, which causes COVID-19, on hard non-porous surfaces in just 60 seconds when used according to disinfection directions. <a href=\"covid-products.html\">See all COVID-effective products →</a>",
   family:["DCS-200N: Germicidal Detergent & Deodorant","Dual: Disinfectant & Deodorant Aerosol","Nature's Way: Hydrogen Peroxide Based Cleaner","Green AP: All Purpose Cleaner"]}
];

document.getElementById("prods").innerHTML=products.map((p,i)=>{
  const rows=[
    `<div class="row"><h4>What it is</h4><p>${p.what}</p></div>`,
    `<div class="row mhide"><h4>${p.removes?"How to use":"Where it's used"}</h4><p>${p.how}${p.caution?` <b>${p.caution}</b>`:""}</p></div>`,
    p.removes
      ? `<div class="row mhide"><h4>Safely removes</h4><div class="chips">${p.removes.map(r=>`<span>${r}</span>`).join("")}</div></div>`
      : `<div class="row mhide"><h4>Also in the ${p.line} line</h4><div class="chips">${p.family.map(r=>`<span>${r}</span>`).join("")}</div></div>`,
    `<div class="row"><h4>Specs &amp; safety</h4><p>${tdsFor(p.name)?`<a href="${tdsFor(p.name)}" target="_blank" rel="noopener">Technical Data Sheet ↗</a> · `:""}<a href="${sdsFor(p.sdsName)}" target="_blank" rel="noopener">Safety Data Sheet ↗</a></p></div>`,
    `<div class="row"><p><a href="${p.page}">See the full ${p.lineName} line →</a></p></div>`
  ].join("");
  return `<div class="prod" id="prod-${p.id}" data-id="${p.id}" style="--liq:${p.liq}"><div class="stage"><div class="glow"></div>
    <div class="cwrap"><img class="poster" src="${(window.STILLS&&STILLS[p.id])||"assets/"+p.id+".jpg"}" alt="${p.name} ${p.type}"><canvas width="720" height="960"></canvas></div>
    <div class="info"><div class="counter"><b>0${i+1}</b> / 0${products.length} · ${p.line}</div>
      <h3>${p.name}</h3><div class="type">${p.type}</div><div class="tag">${p.tag}</div>
      <div class="hint"><i></i>Keep scrolling to pop the cap</div>
      <div class="rows">${rows}</div></div>
    <div class="bar"><span></span></div>
  </div></div>`;
}).join("");

