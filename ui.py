"""AirPulse design system: dark glass theme, floating tab dock, wind banner and loading states.

Public API is unchanged from the old ui.py (ROOT, AQI_COLORS, apply_theme, loading),
plus two helpers: wind_banner() and style_fig().
"""
from contextlib import contextmanager
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

ROOT = Path(__file__).resolve().parent

# Luminous tones for the six categories returned by alert_system.get_category
AQI_COLORS = {
    "Good": "#34D399", "Satisfactory": "#A3E635", "Moderate": "#FBBF24",
    "Poor": "#FB923C", "Very Poor": "#F43F5E", "Severe": "#C026D3",
}

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@300;400;600;700&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500;700&display=swap');
:root{--bg:#070D1A;--panel:rgba(255,255,255,.045);--panel-hi:rgba(255,255,255,.08);--ink:#E6F1F5;--muted:#8CA3B0;
 --line:rgba(160,220,235,.16);--teal:#14B8A6;--cyan:#22D3EE;--glow:0 0 28px -6px rgba(34,211,238,.55)}
.stApp{background:radial-gradient(1100px 650px at 12% -8%,#0F2E40 0,transparent 60%),
 radial-gradient(900px 600px at 100% 18%,#0A2F36 0,transparent 55%),
 linear-gradient(180deg,#070D1A,#0B1220 60%,#0D1117);background-attachment:fixed;color:var(--ink);font-family:'Inter',sans-serif}
[data-testid="stHeader"],[data-testid="stToolbar"]{background:transparent}
.stApp p,.stApp label,.stApp li,.stApp button,.stApp input{font-family:'Inter',sans-serif}
[data-testid="stIconMaterial"],.material-symbols-rounded,.material-icons{font-family:'Material Symbols Rounded','Material Icons'!important}
.stApp h1,.stApp h2,.stApp h3{font-family:'Sora',sans-serif;font-weight:600;letter-spacing:-.02em;color:var(--ink)}
.stApp h1{font-size:clamp(2.2rem,5.5vw,3.8rem);line-height:1.08;font-weight:700}
.stApp [data-testid="stCaptionContainer"],.stApp small{color:var(--muted)}
.block-container{max-width:1180px;padding-top:4.5rem;padding-bottom:4rem}

/* floating glass panels */
[data-testid="stMetric"],[data-testid="stPlotlyChart"],[data-testid="stVegaLiteChart"],[data-testid="stArrowVegaLiteChart"],
[data-testid="stDataFrame"],[data-testid="stDeckGlJsonChart"],[data-testid="stExpander"],.glass{
 background:var(--panel);border:1px solid var(--line);border-radius:20px;padding:1.1rem;
 backdrop-filter:blur(18px) saturate(140%);-webkit-backdrop-filter:blur(18px) saturate(140%);
 box-shadow:0 24px 48px -28px rgba(0,0,0,.8),inset 0 1px 0 rgba(255,255,255,.06)}
[data-testid="stDeckGlJsonChart"]{padding:6px;overflow:hidden;box-shadow:var(--glow),0 24px 48px -28px #000}
[data-testid="stMetric"]{transition:border-color .25s,box-shadow .25s}
[data-testid="stMetric"]:hover{border-color:var(--cyan);box-shadow:var(--glow)}
[data-testid="stMetricLabel"],[data-testid="stMetricLabel"] *{color:var(--muted)!important}
[data-testid="stMetricValue"],[data-testid="stMetricValue"] *{font-family:'JetBrains Mono',monospace;font-weight:700;
 font-variant-numeric:tabular-nums;font-size:2.3rem;color:var(--ink);text-shadow:0 0 22px rgba(34,211,238,.45)}
[data-testid="stAlert"]{background:var(--panel);border:1px solid var(--line);border-left:4px solid var(--cyan);border-radius:14px;color:var(--ink)}
[data-testid="stExpander"] summary{color:var(--ink)}

/* inputs */
[data-baseweb="select"]>div,[data-baseweb="input"],.stTextInput input,.stNumberInput input,.stMultiSelect [data-baseweb="select"]>div{
 background:rgba(255,255,255,.05)!important;border-color:var(--line)!important;color:var(--ink)!important;border-radius:12px!important}
[data-baseweb="popover"] *{background-color:#0F1A2B;color:var(--ink)}
.stSlider [data-baseweb="slider"] div[role="slider"]{box-shadow:0 0 14px 2px rgba(34,211,238,.7)}
.stSlider [data-testid="stTickBarMin"],.stSlider [data-testid="stTickBarMax"]{color:var(--muted)}
.stButton>button,.stDownloadButton>button{background:var(--panel);border:1px solid var(--line);color:var(--ink);border-radius:999px;
 transition:box-shadow .2s,border-color .2s}
.stButton>button:hover{border-color:var(--cyan);box-shadow:var(--glow);color:var(--ink)}
.stApp a:focus-visible,.stApp button:focus-visible{outline:2px solid var(--cyan);outline-offset:2px}

/* floating tab dock */
.st-key-dock{position:sticky;top:3.75rem;z-index:99;background:rgba(10,18,32,.72);
 backdrop-filter:blur(16px);border:1px solid var(--line);border-radius:999px;padding:5px;
 box-shadow:0 18px 36px -20px #000,0 0 0 1px rgba(34,211,238,.06)}
.st-key-dock [data-testid="stHorizontalBlock"]{position:relative;gap:0;flex-wrap:nowrap}
.st-key-dock [data-testid="stColumn"]{min-width:0;flex:1 1 0;z-index:1}
.st-key-dock a{justify-content:center;border-radius:999px;background:transparent!important}
.st-key-dock a:hover{box-shadow:inset 0 0 0 1px var(--line)}
.st-key-dock a p{font-size:.88rem;font-weight:600;white-space:normal;line-height:1.2;text-align:center;color:var(--ink)}

/* loading */
.sk{display:grid;grid-template-columns:repeat(6,1fr);gap:14px;margin:1rem 0}
.sk i{display:block;border-radius:20px;border:1px solid var(--line);
 background:linear-gradient(100deg,rgba(255,255,255,.03) 30%,rgba(34,211,238,.14) 50%,rgba(255,255,255,.03) 70%) 0 0/300% 100%;animation:shimmer 1.5s infinite}
.morph{width:30px;height:30px;background:var(--cyan);box-shadow:var(--glow);animation:morph 1.8s ease-in-out infinite}
@keyframes shimmer{from{background-position:100% 0}to{background-position:0 0}}
@keyframes morph{0%,100%{border-radius:50%}33%{border-radius:30% 70% 60% 40%;transform:rotate(120deg)}66%{border-radius:65% 35% 30% 70%;transform:rotate(240deg)}}
@keyframes reveal{from{opacity:0;clip-path:inset(0 0 12% 0)}to{opacity:1;clip-path:inset(0)}}
[data-testid="stMain"] .block-container{animation:reveal .45s ease-out}

/* ranked bars (used by hotspot lists) */
.rank{display:grid;grid-template-columns:1fr auto;gap:2px 12px;margin:0 0 .85rem}
.rank b{font-weight:500}.rank code{background:none;color:var(--ink);font:700 1.05rem 'JetBrains Mono',monospace}
.rank .bar{grid-column:1/3;height:6px;border-radius:99px;background:rgba(255,255,255,.07);overflow:hidden}
.rank .bar i{display:block;height:100%;border-radius:99px;box-shadow:0 0 12px var(--c);background:var(--c);
 transform-origin:left;animation:grow .9s cubic-bezier(.2,.8,.2,1)}
@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}
.legend span{display:inline-block;margin:0 16px 6px 0;color:var(--muted)}
.legend i{display:inline-block;width:11px;height:11px;border-radius:50%;margin-right:7px;box-shadow:0 0 10px currentColor}
@media(max-width:640px){.st-key-dock a p{font-size:.7rem}.sk{gap:8px}}
@media(prefers-reduced-motion:reduce){.stApp *{animation:none!important;transition:none!important}}
"""

# (column span out of 6, height in px) for each skeleton block
SKELETONS = {
    "alerts": [(6, 96)] * 4,
    "forecast": [(2, 110)] * 3 + [(6, 340)],
    "history": [(3, 260)] * 2 + [(6, 240)],
    "neighbourhood": [(4, 380), (2, 380)] + [(2, 110)] * 3,
}


def apply_theme(current_file):
    """Call once on every page, right after set_page_config: apply_theme(__file__)."""
    pages = [ROOT / "APP.py"] + sorted((ROOT / "pages").glob("*.py"))
    names = [p.name for p in pages]
    now = names.index(Path(current_file).name) if Path(current_file).name in names else 0
    before = st.session_state.get("_tab", now)
    st.session_state["_tab"] = now
    n = len(pages)
    slider = f"""
.st-key-dock [data-testid="stHorizontalBlock"]::before{{content:"";position:absolute;top:0;bottom:0;
 width:{100/n}%;left:{now*100/n}%;background:linear-gradient(90deg,rgba(20,184,166,.28),rgba(34,211,238,.22));
 box-shadow:0 0 22px -4px rgba(34,211,238,.6),inset 0 0 0 1px rgba(34,211,238,.35);border-radius:999px;
 animation:slide{before}{now} .45s cubic-bezier(.3,1.2,.4,1)}}
@keyframes slide{before}{now}{{from{{left:{before*100/n}%}}to{{left:{now*100/n}%}}}}"""
    st.markdown(f"<style>{CSS}{slider}</style>", unsafe_allow_html=True)

    with st.container(key="dock"):
        for i, (column, page) in enumerate(zip(st.columns(n), pages)):
            label = page.stem.lstrip("0123456789_- ").replace("_", " ")
            label = "AirPulse" if i == 0 else label.capitalize()
            column.page_link(page.relative_to(ROOT).as_posix(), label=label,
                             use_container_width=True)


WIND_BANNER = """<!doctype html><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Sora:wght@400;700&display=swap" rel="stylesheet">
<style>html,body{margin:0;height:100%;background:transparent;font-family:Sora,sans-serif;color:#E6F1F5;overflow:hidden}
.box{position:relative;height:100%;border-radius:22px;overflow:hidden;border:1px solid rgba(160,220,235,.18);
background:linear-gradient(120deg,rgba(15,46,64,.75),rgba(8,20,36,.8));box-shadow:0 0 40px -12px rgba(34,211,238,.45)}
canvas{position:absolute;inset:0;width:100%;height:100%}
.t{position:absolute;left:28px;bottom:22px;right:28px}
h2{margin:0;font-size:clamp(1.5rem,4vw,2.4rem);font-weight:700;letter-spacing:-.02em;text-shadow:0 0 24px rgba(34,211,238,.5)}
p{margin:.3rem 0 0;color:#8CA3B0;font:400 .95rem Inter,sans-serif}</style>
<div class="box"><canvas id="c"></canvas><div class="t"><h2>__TITLE__</h2><p>__SUB__</p></div></div>
<script>
const c=document.getElementById('c'),x=c.getContext('2d'),reduce=matchMedia('(prefers-reduced-motion:reduce)').matches;
let W,H,P=[];function fit(){const r=c.getBoundingClientRect(),d=devicePixelRatio||1;W=c.width=r.width*d;H=c.height=r.height*d;
P=Array.from({length:Math.round(W*H/9000)},()=>({x:Math.random()*W,y:Math.random()*H,l:Math.random()*90}))}
fit();addEventListener('resize',fit);
const ang=(a,b,t)=>Math.sin(a*.004+t*.0004)*1.1+Math.cos(b*.006-t*.0003)*.8;
function frame(t){x.globalCompositeOperation='destination-out';x.fillStyle='rgba(0,0,0,.07)';x.fillRect(0,0,W,H);
x.globalCompositeOperation='lighter';x.lineWidth=1.3;x.strokeStyle='rgba(34,211,238,.55)';x.beginPath();
for(const p of P){const a=ang(p.x,p.y,t),nx=p.x+Math.cos(a)*2.2+1.2,ny=p.y+Math.sin(a)*2.2;
x.moveTo(p.x,p.y);x.lineTo(nx,ny);p.x=nx;p.y=ny;if(--p.l<0||p.x>W||p.y<0||p.y>H){p.x=Math.random()*W;p.y=Math.random()*H;p.l=60+Math.random()*90}}
x.stroke();if(!reduce)requestAnimationFrame(frame)}
requestAnimationFrame(frame);
</script>"""


def wind_banner(title, subtitle="", height=170):
    """Glass banner with animated wind-flow particles. Use at the top of any page."""
    components.html(WIND_BANNER.replace("__TITLE__", title).replace("__SUB__", subtitle), height=height)


def style_fig(fig):
    """Make a Plotly figure match the theme (transparent, cyan palette, smooth transitions)."""
    fig.update_layout(
        template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", color="#8CA3B0"),
        colorway=["#22D3EE", "#14B8A6", "#FBBF24", "#FB923C", "#F43F5E", "#C026D3"],
        margin=dict(l=10, r=10, t=40, b=10), transition=dict(duration=600, easing="cubic-in-out"),
    )
    fig.update_xaxes(gridcolor="rgba(255,255,255,.06)", zeroline=False)
    fig.update_yaxes(gridcolor="rgba(255,255,255,.06)", zeroline=False)
    return fig


@contextmanager
def loading(kind):
    """Skeleton shaped like the page: with loading("forecast"): load data."""
    holder = st.empty()
    blocks = "".join(
        f'<i style="grid-column:span {span};height:{height}px;animation-delay:{i*.12}s"></i>'
        for i, (span, height) in enumerate(SKELETONS[kind])
    )
    holder.markdown(
        f'<div role="status" aria-label="Loading"><div class="morph"></div>'
        f'<div class="sk">{blocks}</div></div>',
        unsafe_allow_html=True,
    )
    try:
        yield
    finally:
        holder.empty()
