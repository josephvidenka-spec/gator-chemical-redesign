/* Scroll-scrubbed frame sequences, shared by the home page and the Dishmachines page.
   Each .prod section: data-id (folder in frames/), optional data-vp (share of the scroll that plays the video, default .62)
   and data-reveal (scroll point where the info rows start appearing, default .42). FRAMES (+ optional FRAMEDATA) come from build.py. */
const clamp=(v,a=0,b=1)=>Math.min(b,Math.max(a,v));
const secs=[...document.querySelectorAll(".prod")].map(el=>{
  const id=el.dataset.id, n=FRAMES[id]||0;
  return {el,id,n,cv:el.querySelector("canvas"),ctx:el.querySelector("canvas").getContext("2d"),
    poster:el.querySelector(".poster"),vpEnd:+(el.dataset.vp||.62),revStart:+(el.dataset.reveal||.42),imgs:new Array(n),loaded:false,last:-1,rows:[...el.querySelectorAll(".row")],hint:el.querySelector(".hint")};
});
function load(s){
  if(s.loaded||!s.n) return; s.loaded=true;
  for(let i=0;i<s.n;i++){const im=new Image();im.decoding="async";im.src=window.FRAMEDATA?FRAMEDATA[s.id][i]:`frames/${s.id}/${String(i+1).padStart(3,"0")}.jpg`;
    im.onload=()=>{s.imgs[i]=im; s.last=-1; schedule()};}
}
function draw(s,f,force){
  if(f===s.last&&!force) return;
  let k=f; while(k>0&&!s.imgs[k]) k--;   // nearest loaded frame
  const im=s.imgs[k]; if(!im) return;
  s.ctx.drawImage(im,0,0,s.cv.width,s.cv.height); s.last=f; s.poster.style.opacity=0;
}
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting) load(secs.find(s=>s.el===e.target))}),{rootMargin:"150% 0px"});
secs.forEach(s=>io.observe(s.el));
function update(){
  const vh=innerHeight;
  for(const s of secs){
    const r=s.el.getBoundingClientRect();
    if(r.bottom<0||r.top>vh) continue;
    const p=clamp(-r.top/(r.height-vh));
    const vp=clamp(p/s.vpEnd);                   // video plays over the first part of the scroll
    if(s.n) draw(s,Math.round(vp*(s.n-1)));
    const reveal=clamp((p-s.revStart)/(.92-s.revStart));
    s.el.style.setProperty("--p",p);
    s.el.style.setProperty("--burst",clamp((vp-.2)*2.5).toFixed(2));
    if(s.hint) s.hint.style.opacity=1-clamp(p*6);
    s.rows.forEach((row,i,all)=>row.classList.toggle("on",reveal>(i/all.length)*.85+.02));
  }
}
let ticking=false;
function schedule(){if(!ticking){ticking=true;requestAnimationFrame(()=>{update();ticking=false})}}
addEventListener("scroll",schedule,{passive:true});
addEventListener("resize",update);update();
