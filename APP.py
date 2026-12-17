import json
import re

import pandas as pd
import streamlit as st

from ui import AQI_COLORS, ROOT, apply_theme

st.set_page_config(
    page_title="AirPulse",
    page_icon="🌬️",
    layout="wide"
)

apply_theme(__file__)


def find_column(columns, pattern):
    for c in columns:
        if re.search(rf"(^|_)({pattern})($|_)", str(c).strip().lower()):
            return c
    return None


def read_places():
    """Read-only: {location_id: (name, lat, lon)} from data/neighborhoods.csv."""
    try:
        places = pd.read_csv(ROOT / "data" / "neighborhoods.csv", encoding="utf-8-sig")
    except (OSError, ValueError):
        return {}
    cols = places.columns
    id_col = find_column(cols, "location_id|zone_id|id")
    name_col = find_column(cols, "name")
    lat_col = find_column(cols, "lat|latitude")
    lon_col = find_column(cols, "lon|lng|long|longitude")
    if not (id_col and lat_col and lon_col):
        return {}
    out = {}
    for _, r in places.iterrows():
        lat = pd.to_numeric(r[lat_col], errors="coerce")
        lon = pd.to_numeric(r[lon_col], errors="coerce")
        if pd.isna(lat) or pd.isna(lon):
            continue
        out[str(r[id_col]).strip()] = (str(r[name_col]) if name_col else str(r[id_col]), float(lat), float(lon))
    return out


def read_zones():
    """Read-only: first forecast hour per neighbourhood from prediction.py output."""
    try:
        data = pd.read_csv(ROOT / "data" / "forecast_aqi.csv", encoding="utf-8-sig")
        data["forecast_time"] = pd.to_datetime(data["forecast_time"], utc=True, errors="coerce")
        data = data.sort_values("forecast_time").drop_duplicates("location_id")
    except (OSError, ValueError, KeyError):
        return []
    try:
        est = pd.read_csv(ROOT / "data" / "neighborhood_estimates.csv", encoding="utf-8-sig")
        names = dict(zip(est["zone_id"].astype(str), est["zone_name"].astype(str)))
    except (OSError, ValueError, KeyError):
        names = {}
    places = read_places()

    def text(value):
        return "Not available" if pd.isna(value) else str(value)

    zones = []
    for _, row in data.iterrows():
        key = str(row["location_id"]).strip()
        aqi = pd.to_numeric(row.get("predicted_aqi"), errors="coerce")
        place = places.get(key)
        zones.append({
            "name": names.get(key) or (place[0] if place else key),
            "aqi": None if pd.isna(aqi) else round(float(aqi)),
            "category": text(row.get("category")),
            "color": AQI_COLORS.get(str(row.get("category")), "#35586B"),
            "pollutant": text(row.get("prominent_pollutant")),
            "freshness": text(row.get("data_status")),
            "age": text(row.get("input_data_age_minutes")),
            "count": text(row.get("input_pollutant_count")),
            "lat": place[1] if place else None,
            "lon": place[2] if place else None,
            "time": "Not available" if pd.isna(row["forecast_time"]) else
                    row["forecast_time"].tz_convert("Asia/Kolkata").strftime("%d %b, %H:%M IST"),
        })
    return sorted(zones, key=lambda z: -1 if z["aqi"] is None else z["aqi"], reverse=True)


PAGE = r"""<!doctype html><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Sora:wght@300;400;600;700&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500;700&display=swap" rel="stylesheet">
<style>
:root{--ink:#E6F1F5;--muted:#8CA3B0;--line:rgba(160,220,235,.16);--cyan:#22D3EE;--teal:#14B8A6;--glow:0 0 30px -6px rgba(34,211,238,.55)}
*{box-sizing:border-box}
body{margin:0;font:15px/1.55 Inter,sans-serif;color:var(--ink);min-height:100vh;overflow-x:hidden;
background:radial-gradient(1000px 620px at 10% -10%,#10324A 0,transparent 60%),radial-gradient(820px 560px at 100% 25%,#0A3038 0,transparent 55%),linear-gradient(180deg,#070D1A,#0C1322 70%,#0D1117)}
#wind{position:fixed;inset:0;width:100%;height:100%;pointer-events:none;z-index:0}
h1,h2,h3{font-family:Sora,sans-serif;margin:0 0 .6rem;letter-spacing:-.02em}
h1{font-size:clamp(2.2rem,7vw,3.6rem);font-weight:700;line-height:1.05;text-shadow:0 0 30px rgba(34,211,238,.4)}
h2{font-size:1.35rem;font-weight:600}h3{font-size:1.05rem;font-weight:400;color:var(--muted)}
main{position:relative;z-index:1;max-width:1100px;margin:auto;padding:26px 20px 60px}
section{margin-bottom:26px}
.glass{background:rgba(255,255,255,.05);border:1px solid var(--line);border-radius:22px;backdrop-filter:blur(18px) saturate(140%);-webkit-backdrop-filter:blur(18px) saturate(140%);
box-shadow:0 26px 50px -28px #000,inset 0 1px 0 rgba(255,255,255,.07);padding:22px}
.hero{display:grid;grid-template-columns:1.25fr 1fr;gap:26px;align-items:center}
@media(max-width:760px){.hero{grid-template-columns:1fr}}
.big{font:700 clamp(5rem,16vw,9rem)/.95 'JetBrains Mono',monospace;font-variant-numeric:tabular-nums;color:var(--hc,#22D3EE);text-shadow:0 0 42px var(--hc,#22D3EE)}
.lab{color:var(--muted);font-size:.9rem}
.pill{display:inline-block;border:1px solid var(--hc,#22D3EE);color:var(--hc,#22D3EE);border-radius:99px;padding:3px 14px;margin:.5rem 0;box-shadow:0 0 16px -4px var(--hc,#22D3EE)}
.stats{display:flex;gap:22px;flex-wrap:wrap;margin-top:12px}.stats b{display:block;font:700 1.25rem 'JetBrains Mono',monospace}
button{font:inherit;color:inherit;cursor:pointer;transition:transform .18s,border-color .18s,box-shadow .18s}
button:hover{border-color:var(--cyan)}
button:focus-visible,input:focus-visible,summary:focus-visible{outline:2px solid var(--cyan);outline-offset:2px}
.chip{border:1px solid var(--line);border-radius:99px;padding:7px 15px;background:rgba(255,255,255,.05);margin:0 6px 8px 0}
.chip:hover{box-shadow:var(--glow)}
.chip[aria-pressed=true]{background:linear-gradient(90deg,rgba(20,184,166,.35),rgba(34,211,238,.3));border-color:var(--cyan)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:14px}
.zone{text-align:left;border:1px solid var(--line);border-top:3px solid var(--c);background:rgba(255,255,255,.045);border-radius:20px;padding:16px;
box-shadow:0 20px 40px -28px var(--c);animation:in .5s both}
.zone:hover{transform:translateY(-3px);box-shadow:0 0 30px -8px var(--c)}
@keyframes in{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
.num{display:block;font:700 3rem/1.1 'JetBrains Mono',monospace;font-variant-numeric:tabular-nums;color:var(--c);text-shadow:0 0 24px var(--c)}
.zone small{color:var(--muted)}
input#zf,#q{width:100%;font:inherit;color:var(--ink);padding:11px 14px;border-radius:14px;border:1px solid var(--line);background:rgba(255,255,255,.05)}
#heatbox{position:relative;border-radius:22px;overflow:hidden;border:1px solid var(--line);background:#081322;box-shadow:var(--glow)}
#heat{display:block;width:100%;height:auto;aspect-ratio:16/9;cursor:pointer}
#tip{position:absolute;pointer-events:none;background:#0F1A2B;border:1px solid var(--line);padding:6px 10px;border-radius:10px;font-size:.85rem;opacity:0;transition:opacity .15s;white-space:nowrap}
.tick{overflow:hidden;white-space:nowrap;padding:10px 0;color:var(--muted);mask-image:linear-gradient(90deg,transparent,#000 8%,#000 92%,transparent)}
.tick div{display:inline-block;animation:t 34s linear infinite}.tick:hover div{animation-play-state:paused}.tick span{margin-right:48px}
@keyframes t{to{transform:translateX(-50%)}}
.sk{height:150px;border-radius:20px;background:linear-gradient(100deg,rgba(255,255,255,.03) 30%,rgba(34,211,238,.15) 50%,rgba(255,255,255,.03) 70%) 0 0/300% 100%;animation:s 1.2s infinite}
@keyframes s{from{background-position:100% 0}to{background-position:0 0}}
aside{position:fixed;top:10px;right:10px;bottom:10px;width:min(340px,92vw);overflow:auto;transform:translateX(115%);visibility:hidden;transition:.35s;z-index:5;background:rgba(10,18,32,.88)}
aside.open{transform:none;visibility:visible}
.gauge{height:8px;border-radius:99px;background:linear-gradient(90deg,#34D399,#A3E635,#FBBF24,#FB923C,#F43F5E,#C026D3);position:relative;margin:14px 0 18px}
.gauge i{position:absolute;top:-5px;width:4px;height:18px;border-radius:3px;background:#fff;box-shadow:0 0 10px #fff;transition:left .6s}
#pal{position:fixed;inset:0;display:none;background:#03070Fcc;z-index:9;padding:80px 16px}#pal.open{display:block}
#pal .glass{max-width:460px;margin:auto;max-height:420px;overflow:auto;background:rgba(12,20,34,.95)}
#list button{display:block;width:100%;text-align:left;border:0;background:none;padding:9px;border-radius:8px}#list button:hover{background:rgba(34,211,238,.12)}
#toast{position:fixed;left:50%;bottom:18px;transform:translate(-50%,90px);opacity:0;transition:.35s;background:#0F1A2B;border:1px solid var(--cyan);color:var(--ink);padding:10px 18px;border-radius:99px;z-index:10;box-shadow:var(--glow)}
#toast.show{transform:translate(-50%,0);opacity:1}
.legend span{display:inline-block;margin:0 14px 4px 0;color:var(--muted);font-size:.85rem}.legend i{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:6px;background:var(--c);box-shadow:0 0 8px var(--c)}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
</style>
<canvas id="wind" aria-hidden="true"></canvas>
<main>
<section class="glass hero" id="hero" style="--hc:#22D3EE">
<div><h1>AirPulse</h1><h3>Hyperlocal air quality monitoring, prediction and early warning for Bengaluru.</h3>
<p>Check your neighbourhood's air before you head out.</p>
<button class="chip" id="open">Search actions (Ctrl + K)</button></div>
<div><div class="lab">City average, next forecast hour</div><div class="big" id="avg">--</div><span class="pill" id="avgcat">Waiting for data</span>
<div class="stats"><div><span class="lab">Highest</span><b id="hi">--</b><span class="lab" id="hin"></span></div><div><span class="lab">Lowest</span><b id="lo">--</b><span class="lab" id="lon"></span></div><div><span class="lab">Zones</span><b id="zc">--</b></div></div></div>
</section>
<div class="tick" id="tick"></div>
<section id="mapsec"><h2>Pollution heatmap</h2><div id="heatbox"><canvas id="heat"></canvas><div id="tip"></div></div>
<div class="legend" id="legend" style="margin-top:10px"></div></section>
<section id="zones"><h2>Neighbourhood forecast AQI</h2><input id="zf" placeholder="Search neighbourhoods" aria-label="Search neighbourhoods" style="margin-bottom:14px"><div class="grid" id="cards"><div class="sk"></div><div class="sk"></div><div class="sk"></div></div><div style="margin-top:14px"><button class="chip" id="more" hidden></button></div></section>
<section class="glass">Open Forecast, Alerts or Timelapse from the tab bar above to explore further. Timelapse plays back past hours on a map.</section>
<section class="glass" id="topics"><h2>Explore topics</h2><div id="chips"></div><div id="info" aria-live="polite"></div></section>
<section id="features"><h2>Project features</h2><div class="grid">
<div class="glass">Forecast duration<span class="num" style="--c:#22D3EE"><span data-n="48">0</span> h</span></div>
<div class="glass">Prediction method<span class="num" style="--c:#14B8A6;font-size:1.7rem;padding-top:.7rem">Persistence</span></div>
<div class="glass">Monitoring<span class="num" style="--c:#22D3EE;font-size:1.7rem;padding-top:.7rem">Hyperlocal</span></div></div></section>
</main>
<aside class="glass" id="side" aria-label="Neighbourhood details"></aside>
<div id="pal" role="dialog" aria-label="Command palette"><div class="glass"><input id="q" placeholder="Search actions" aria-label="Search actions"><div id="list"></div></div></div>
<div id="toast" role="status"></div>
<script>
const Z=__DATA__, COL=__COLORS__, $=id=>document.getElementById(id);
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const cat=a=>a<=50?'Good':a<=100?'Satisfactory':a<=200?'Moderate':a<=300?'Poor':a<=400?'Very Poor':'Severe';
const reduce=matchMedia('(prefers-reduced-motion:reduce)').matches;
let timer;
function toast(m){const t=$('toast');t.textContent=m;t.className='show';clearTimeout(timer);timer=setTimeout(()=>t.className='',2500)}
function count(el){const end=+el.dataset.n,start=performance.now();(function step(now){const p=Math.max(0,Math.min((now-start)/1100,1));el.textContent=Math.round(end*(1-(1-p)**3));if(p<1)requestAnimationFrame(step)})(start)}
function countTo(el,end){const start=performance.now();(function step(now){const p=Math.min((now-start)/1300,1);el.textContent=Math.round(end*(1-(1-p)**3));if(p<1)requestAnimationFrame(step)})(start)}

/* wind-flow particles */
(function(){const c=$('wind'),x=c.getContext('2d');let W,H,P=[];
function fit(){const d=devicePixelRatio||1;W=c.width=innerWidth*d;H=c.height=innerHeight*d;P=Array.from({length:Math.round(W*H/11000)},()=>({x:Math.random()*W,y:Math.random()*H,l:Math.random()*120}))}
fit();addEventListener('resize',fit);
const ang=(a,b,t)=>Math.sin(a*.0035+t*.00035)*1.1+Math.cos(b*.005-t*.00028)*.8;
function frame(t){x.globalCompositeOperation='destination-out';x.fillStyle='rgba(0,0,0,.06)';x.fillRect(0,0,W,H);
x.globalCompositeOperation='lighter';x.lineWidth=1.2;x.strokeStyle='rgba(34,211,238,.38)';x.beginPath();
for(const p of P){const a=ang(p.x,p.y,t),nx=p.x+Math.cos(a)*2+1.1,ny=p.y+Math.sin(a)*2;x.moveTo(p.x,p.y);x.lineTo(nx,ny);p.x=nx;p.y=ny;
if(--p.l<0||p.x>W||p.y<0||p.y>H){p.x=Math.random()*W;p.y=Math.random()*H;p.l=80+Math.random()*120}}
x.stroke();if(!reduce)requestAnimationFrame(frame)}requestAnimationFrame(frame)})();

/* hero numbers */
const live=Z.filter(z=>z.aqi!==null);
if(live.length){const avg=Math.round(live.reduce((s,z)=>s+z.aqi,0)/live.length),c=COL[cat(avg)]||'#22D3EE',hi=live[0],lo=live[live.length-1];
$('hero').style.setProperty('--hc',c);countTo($('avg'),avg);$('avgcat').textContent=cat(avg);
$('hi').textContent=hi.aqi;$('hin').textContent=hi.name;$('lo').textContent=lo.aqi;$('lon').textContent=lo.name;$('zc').textContent=live.length}
else{$('avg').textContent='--';$('avgcat').textContent='No readings yet'}

const news=['48-hour outlook for neighbourhoods with recent data','Early warnings flag Poor or worse air','Rises of 50 AQI points within 6 hours are flagged','Readings are grouped into six air quality categories'].map(n=>`<span>● ${n}</span>`).join('');
$('tick').innerHTML=`<div>${news}${news}</div>`;
$('legend').innerHTML=Object.entries(COL).map(([n,c])=>`<span style="--c:${c}"><i></i>${n}</span>`).join('');

/* glowing heatmap */
const pts=Z.filter(z=>z.lat!==null&&z.aqi!==null);let hitboxes=[];
function heat(){const c=$('heat'),box=$('heatbox');if(!pts.length){$('mapsec').hidden=true;return}
const w=box.clientWidth,h=w*9/16,d=devicePixelRatio||1;c.width=w*d;c.height=h*d;const x=c.getContext('2d');x.scale(d,d);
x.fillStyle='#081322';x.fillRect(0,0,w,h);
const la=pts.map(z=>z.lat),lo=pts.map(z=>z.lon),pad=.06,minA=Math.min(...la),maxA=Math.max(...la),minO=Math.min(...lo),maxO=Math.max(...lo);
const k=Math.min(w*(1-2*pad)/((maxO-minO)||1),h*(1-2*pad)/((maxA-minA)||1)),ox=(w-(maxO-minO)*k)/2,oy=(h-(maxA-minA)*k)/2;
x.strokeStyle='rgba(160,220,235,.05)';for(let i=0;i<w;i+=48){x.beginPath();x.moveTo(i,0);x.lineTo(i,h);x.stroke()}for(let j=0;j<h;j+=48){x.beginPath();x.moveTo(0,j);x.lineTo(w,j);x.stroke()}
hitboxes=pts.map(z=>({z,px:ox+(z.lon-minO)*k,py:h-oy-(z.lat-minA)*k}));
x.globalCompositeOperation='lighter';const R=Math.max(40,w*.075);
for(const {z,px,py} of hitboxes){const col=COL[z.category]||'#22D3EE',s=.35+Math.min(z.aqi,400)/400*.65,g=x.createRadialGradient(px,py,0,px,py,R);
g.addColorStop(0,col+Math.round(190*s).toString(16).padStart(2,'0'));g.addColorStop(.45,col+'40');g.addColorStop(1,col+'00');x.fillStyle=g;x.beginPath();x.arc(px,py,R,0,7);x.fill()}
x.globalCompositeOperation='source-over';
for(const {z,px,py} of hitboxes){x.fillStyle=COL[z.category]||'#22D3EE';x.shadowColor=x.fillStyle;x.shadowBlur=10;x.beginPath();x.arc(px,py,3.2,0,7);x.fill()}
x.shadowBlur=0}
function near(e){const r=$('heat').getBoundingClientRect(),mx=e.clientX-r.left,my=e.clientY-r.top;let best=null,bd=18;
for(const b of hitboxes){const dd=Math.hypot(b.px-mx,b.py-my);if(dd<bd){bd=dd;best=b}}return best?{b:best,mx,my}:null}
$('heat').onmousemove=e=>{const n=near(e),t=$('tip');if(!n){t.style.opacity=0;return}t.textContent=`${n.b.z.name} · AQI ${n.b.z.aqi} · ${n.b.z.category}`;t.style.left=Math.min(n.mx+14,$('heatbox').clientWidth-190)+'px';t.style.top=(n.my+14)+'px';t.style.opacity=1};
$('heat').onmouseleave=()=>$('tip').style.opacity=0;
$('heat').onclick=e=>{const n=near(e);if(n)openZone(n.b.z)};
addEventListener('resize',heat);

let last;
function openZone(z){last=document.activeElement;const pos=z.aqi===null?0:Math.min(z.aqi,500)/5;
$('side').innerHTML=`<button class="chip" id="x">Close</button><h2>${esc(z.name)}</h2><span class="num" style="--c:${z.color}">${z.aqi??'No AQI'}</span><p>${esc(z.category)}<br>Forecast time: ${esc(z.time)}</p><div class="gauge"><i style="left:0" data-p="${pos}"></i></div><details open><summary>Advanced details</summary><p>Prominent pollutant: ${esc(z.pollutant)}<br>Pollutants used: ${esc(z.count)}<br>Input freshness when calculated: ${esc(z.freshness)}<br>Oldest input age in minutes: ${esc(z.age)}</p></details>`;
$('side').classList.add('open');$('x').onclick=closeZone;requestAnimationFrame(()=>{const g=$('side').querySelector('.gauge i');if(g)g.style.left=`calc(${g.dataset.p}% - 2px)`});setTimeout(()=>$('x').focus(),360)}
function closeZone(){$('side').classList.remove('open');last&&last.focus()}

let showAll=false,filter='';const PAGE_SIZE=12;
function cards(){const box=$('cards'),more=$('more');box.innerHTML='';more.hidden=true;
if(!Z.length){box.innerHTML='<div class="glass">No readings yet. Run prediction.py to create data/forecast_aqi.csv.</div>';return}
const all=Z.filter(z=>z.name.toLowerCase().includes(filter.trim().toLowerCase()));
if(!all.length){box.innerHTML='<div class="glass">No neighbourhood matches your search.</div>';return}
const shown=showAll||filter?all:all.slice(0,PAGE_SIZE);
shown.forEach((z,i)=>{const b=document.createElement('button');b.className='zone';b.style.setProperty('--c',z.color);b.style.animationDelay=Math.min(i,12)*40+'ms';
b.innerHTML=`<strong>${esc(z.name)}</strong>`+(z.aqi===null?'<span class="num">No AQI</span>':`<span class="num" data-n="${z.aqi}">0</span>`)+`${esc(z.category)}<br><small>View details</small>`;
b.onclick=()=>openZone(z);box.appendChild(b);b.querySelectorAll('[data-n]').forEach(count)});
if(!filter&&all.length>PAGE_SIZE){more.hidden=false;more.textContent=showAll?'Show fewer':`Show all ${all.length} neighbourhoods`}}
$('more').onclick=()=>{showAll=!showAll;cards()};
$('zf').oninput=e=>{filter=e.target.value;cards()};
setTimeout(()=>{cards();heat();toast(Z.length?'Forecast data loaded':'No forecast data found')},600);

const topics={'Forecast':'The 48-hour outlook carries the latest estimates forward. It is a baseline, not a trained prediction.','Alerts':'By default, a warning appears when AQI reaches 201, the category worsens, or AQI rises 50 points in 6 hours.','Neighbourhoods':'Pollution in each zone is estimated from monitoring stations using inverse distance weighting (IDW).','Data freshness':'Inputs up to 3 hours old are fresh, 3 to 6 hours are delayed, and older ones are not used.','AQI scale':'Good 0–50, Satisfactory 51–100, Moderate 101–200, Poor 201–300, Very Poor 301–400, Severe above 400.'};
const picked=new Set(['Forecast']);
function draw(){$('info').innerHTML=[...picked].map(k=>`<p><strong>✓ ${k}</strong><br>${topics[k]}</p>`).join('')||'<p>Select a topic to read about it.</p>';
document.querySelectorAll('[data-t]').forEach(b=>b.setAttribute('aria-pressed',picked.has(b.dataset.t)))}
Object.keys(topics).forEach(k=>{const b=document.createElement('button');b.className='chip';b.dataset.t=k;b.textContent=k;
b.onclick=()=>{const had=picked.delete(k);if(!had)picked.add(k);draw();toast(k+(had?' removed':' selected'))};$('chips').appendChild(b)});
draw();
const seen=new IntersectionObserver(es=>es.forEach(e=>{if(!e.isIntersecting)return;e.target.querySelectorAll('[data-n]').forEach(count);seen.unobserve(e.target)}),{threshold:.2});
seen.observe($('features'));

let host=null;try{host=parent.document}catch(e){}
function actions(){const a=[['Go to heatmap',()=>$('mapsec').scrollIntoView({behavior:'smooth'})],['Go to neighbourhood forecast AQI',()=>$('zones').scrollIntoView({behavior:'smooth'})],['Go to topics',()=>$('topics').scrollIntoView({behavior:'smooth'})],['Go to project features',()=>$('features').scrollIntoView({behavior:'smooth'})]];
if(host)host.querySelectorAll('.st-key-dock a').forEach(l=>a.push(['Open page: '+l.textContent.trim(),()=>l.click()]));
Z.forEach(z=>a.push(['Show details: '+z.name,()=>openZone(z)]));return a}
function list(){const q=$('q').value.toLowerCase();$('list').innerHTML='';
actions().filter(a=>a[0].toLowerCase().includes(q)).slice(0,40).forEach(([n,run])=>{const b=document.createElement('button');b.textContent=n;b.onclick=()=>{palette(false);run()};$('list').appendChild(b)})}
function palette(on){$('pal').classList.toggle('open',on);if(on){$('q').value='';list();$('q').focus()}}
function keys(e){if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k'){e.preventDefault();window.focus();palette(true)}else if(e.key==='Escape'){palette(false);if($('side').classList.contains('open'))closeZone()}}
addEventListener('keydown',keys);
if(host){host.addEventListener('keydown',keys);addEventListener('pagehide',()=>host.removeEventListener('keydown',keys))}
$('q').oninput=list;$('q').onkeydown=e=>{if(e.key==='Enter')$('list').firstChild?.click()};
$('open').onclick=()=>palette(true);$('pal').onclick=e=>{if(e.target===$('pal'))palette(false)};
</script>"""

html = (PAGE.replace("__DATA__", json.dumps(read_zones()).replace("<", "\\u003c"))
            .replace("__COLORS__", json.dumps(AQI_COLORS)))

if hasattr(st, "iframe"):
    st.iframe(html, height=1100)
else:  # Streamlit versions older than st.iframe
    import streamlit.components.v1 as components
    components.html(html, height=1100, scrolling=True)
