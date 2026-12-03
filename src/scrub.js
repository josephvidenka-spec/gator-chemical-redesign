/* Scroll-scrubbed frame sequences, shared by the home page and the Dishmachines page.
   Each .prod section: data-id (folder in frames/), optional data-vp (share of the scroll that plays the video, default .62)
   and data-reveal (scroll point where the info rows start appearing, default .42). FRAMES (+ optional FRAMEDATA) come from build.py. */
const clamp=(v,a=0,b=1)=>Math.min(b,Math.max(a,v));
/* phones get the light frames in frames-m/ (smaller, colour + edge fade built in) */
const PHONE=matchMedia("(max-width:640px)").matches&&!window.FRAMEDATA&&typeof FRAMES_M!=="undefined";
if(PHONE) document.documentElement.classList.add("lite");
const secs=[...document.querySelectorAll(".prod")].map(el=>{
  const id=el.dataset.id, n=(PHONE?FRAMES_M[id]:FRAMES[id])||0;
  return {el,id,n,cv:el.querySelector("canvas"),ctx:el.querySelector("canvas").getContext("2d"),
    poster:el.querySelector(".poster"),vpEnd:+(el.dataset.vp||.62),revStart:+(el.dataset.reveal||.42),imgs:new Array(n),loaded:false,last:-1,cur:0,target:0,rows:[...el.querySelectorAll(".row")],hint:el.querySelector(".hint")};
});
function load(s){
  if(s.loaded||!s.n) return; s.loaded=true;
  // load a rough set first (every 8th, then 4th, 2nd frame), then the rest, so scrubbing works right away
  const order=[],seen=new Set();[8,4,2,1].forEach(st=>{for(let i=0;i<s.n;i+=st)if(!seen.has(i)){seen.add(i);order.push(i)}});
  if(!seen.has(s.n-1))order.push(s.n-1);
  const dir=PHONE?"frames-m":"frames";
  order.forEach(i=>{const im=new Image();im.decoding="async";im.src=window.FRAMEDATA?FRAMEDATA[s.id][i]:`${dir}/${s.id}/${String(i+1).padStart(3,"0")}.jpg`;
    im.onload=()=>{s.imgs[i]=im; s.last=-1; schedule()};});
}
function draw(s,f,force){
  if(f===s.last&&!force) return;
  let k=f,j=f; while(k>0&&!s.imgs[k]) k--; while(j<s.n-1&&!s.imgs[j]) j++;   // nearest loaded frame
  if(!s.imgs[k]||(s.imgs[j]&&j-f<f-k)) k=j;
  const im=s.imgs[k]; if(!im) return;
  s.ctx.drawImage(im,0,0,s.cv.width,s.cv.height); s.last=f; s.poster.style.opacity=0;
}
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting) load(secs.find(s=>s.el===e.target))}),{rootMargin:"150% 0px"});
secs.forEach(s=>io.observe(s.el));
function update(){
  const vh=innerHeight; let again=false;
  for(const s of secs){
    const r=s.el.getBoundingClientRect();
    if(r.bottom<0||r.top>vh) continue;
    const p=clamp(-r.top/(r.height-vh));
    const vp=clamp(p/s.vpEnd);                   // video plays over the first part of the scroll
    if(s.n){
      s.target=vp*(s.n-1);
      if(PHONE){                                   // glide toward the scroll position instead of jumping
        s.cur+= (s.target-s.cur)*0.32;
        if(Math.abs(s.target-s.cur)<0.3) s.cur=s.target; else again=true;
        draw(s,Math.round(s.cur));
      } else draw(s,Math.round(s.target));
    }
    const reveal=clamp((p-s.revStart)/(.92-s.revStart));
    s.el.style.setProperty("--p",p);
    s.el.style.setProperty("--burst",clamp((vp-.2)*2.5).toFixed(2));
    if(s.hint) s.hint.style.opacity=1-clamp(p*6);
    s.rows.forEach((row,i,all)=>row.classList.toggle("on",reveal>(i/all.length)*.85+.02));
  }
  if(again) schedule();
}
let ticking=false;
function schedule(){if(!ticking){ticking=true;requestAnimationFrame(()=>{update();ticking=false})}}
addEventListener("scroll",schedule,{passive:true});
addEventListener("resize",update);update();
