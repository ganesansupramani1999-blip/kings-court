import streamlit as st
import html
from streamlit_autorefresh import st_autorefresh
import sqlite3, secrets, string, hashlib, json, os, time, io, wave, math, struct, base64
from pathlib import Path
from contextlib import contextmanager

st.set_page_config(page_title="SRINI'S COURT", page_icon="♛", layout="wide")
st_autorefresh(interval=1000, limit=None, key="srini_court_live_refresh")
DB_PATH = Path(os.getenv("DB_PATH", "kings_court.db"))
CHARS = [
    ("King", 2000), ("Queen", 1000), ("Minister", 800), ("Soldier", 700),
    ("Postman", 600), ("Milkman", 500), ("Workman", 400), ("Servant", 300),
    ("Police", 100), ("Thief", 0)
]
POINTS = dict(CHARS)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700;800&family=Nunito:wght@400;600;700;800;900&display=swap');
:root{--gold:#d8a62e;--gold2:#f4cf70;--ink:#fffaf0;--muted:#77684e;--panel:#fffdf7}
.stApp{background:radial-gradient(ellipse at 50% 0%,#fff1c8 0%,#fffaf0 48%,#f5f0e5 100%);color:#493b28;font-family:'Nunito',sans-serif}
.block-container{max-width:1180px;padding-top:.7rem;padding-bottom:2rem}
h1,h2,h3{font-family:'Cinzel',Georgia,serif!important;color:#8c6418!important}
.hero{text-align:center;padding:.2rem 0 .6rem}.crown{font-size:38px;color:#c18a1b;filter:drop-shadow(0 0 9px #f5d77b)}
.brand{font-family:'Cinzel',Georgia,serif;font-size:clamp(1.8rem,5vw,3rem);font-weight:800;letter-spacing:3px;color:#8c6418;text-shadow:0 2px 0 #fff}
.sub{letter-spacing:2px;color:#9a7a3b;font-size:10px}
.panel,.secret{background:linear-gradient(145deg,#fffefa,#fff1cd);border:1px solid #e6c779;border-radius:22px;padding:16px;margin:9px 0;box-shadow:0 8px 24px #9d77251a}
.secret{text-align:center;padding:20px;box-shadow:0 0 28px #d6a63d2b}.secret .role{font:clamp(2rem,6vw,2.7rem) 'Cinzel',Georgia,serif;color:#8b6112}.secret .pts{font-size:19px;color:#79571d;font-weight:900}
div.stButton>button{border-radius:16px;border:1px solid #d5ad55;background:linear-gradient(120deg,#f8df9c,#fff1c9);color:#60430d;font-weight:900;min-height:2.65rem;transition:transform .18s,box-shadow .18s}
div.stButton>button:hover{border-color:#bd891e;box-shadow:0 7px 18px #c99a3c44;transform:translateY(-2px);color:#533805}
div[data-testid="stMetric"]{background:#fffdf6;border:1px solid #ead7a8;padding:10px;border-radius:15px}
div[data-testid="stTabs"] button{color:#805b16}
.live-alert{position:sticky;top:.2rem;z-index:999;background:linear-gradient(110deg,#fff0bd,#fffaf0 75%);border:1px solid #d7a63c;border-left:6px solid #d5a02b;border-radius:18px;padding:12px 16px;margin:8px 0 14px;box-shadow:0 8px 24px #89631b22;animation:alertIn .45s ease-out}
.live-kicker{font-size:10px;font-weight:900;letter-spacing:2px;color:#9a6c12}.live-title{font-family:'Cinzel',Georgia,serif;font-size:clamp(1.05rem,3vw,1.5rem);font-weight:800;color:#75500d;margin:3px 0}.live-body{color:#665235;font-size:13px}.live-next{color:#91650f;font-weight:900;margin-top:5px}
.player-card{background:linear-gradient(145deg,#fffefa,#f9edcf);border:1px solid #e7d4a4;border-radius:19px;padding:12px 8px;text-align:center;min-height:134px;box-shadow:0 6px 18px #92712b18;margin-bottom:8px;transition:transform .25s,box-shadow .25s;animation:cardIn .5s ease both}
.avatar{width:54px;height:54px;border-radius:50%;margin:0 auto 7px;display:flex;align-items:center;justify-content:center;font-size:28px;background:linear-gradient(145deg,#fff0b5,#e7bd55);border:3px solid #e6bd58;color:#5a3e0a;font-weight:900;overflow:hidden}.avatar img{width:100%;height:100%;object-fit:cover;border-radius:50%}
.player-name{font-weight:900;color:#60481f;font-size:14px;overflow-wrap:anywhere}.player-meta{font-size:11px;color:#8d7955;margin-top:4px}.player-tag{display:inline-block;border-radius:20px;padding:3px 8px;margin-top:6px;background:#f5dfaa;color:#76520e;font-size:10px;font-weight:900}.player-card.active{border:2px solid #d49b21;box-shadow:0 0 0 4px #f3d98b66,0 10px 28px #b8892c33;transform:translateY(-5px);animation:activePulse 1.8s infinite}.player-card.you{background:linear-gradient(145deg,#fff5d9,#fffefa)}
.role-tile{background:linear-gradient(145deg,#fffefa,#f9edcf);border:1px solid #e6d4a8;border-radius:16px;padding:12px;text-align:center;min-height:85px}.role-icon{font-size:25px}.role-name{font-weight:900;color:#805a14}.role-points{font-size:12px;color:#8f7a55}
.chat-bubble{background:#fffefa;border:1px solid #e8d9b6;border-radius:13px;padding:9px 12px;margin:6px 0}.chat-name{color:#946815;font-weight:900;font-size:12px}.chat-time{color:#aa9a7b;font-size:10px;float:right}.chat-text{color:#51432d;font-size:14px;margin-top:3px;overflow-wrap:anywhere}
.small-muted{color:#9b8968;font-size:12px}hr{border-color:#eadbb9}footer{visibility:hidden}
.social-panel{background:linear-gradient(135deg,#fff1ca,#fffaf0);border:1px solid #e6cb88;border-radius:18px;padding:13px;margin:8px 0}
.social-chip{display:inline-block;background:#f7e5b9;border:1px solid #e5c979;border-radius:999px;padding:5px 10px;margin:3px;color:#785511;font-weight:800;font-size:12px}
.activity-item{background:linear-gradient(110deg,#fff5d9,#fffefa);border:1px solid #e8d8ae;border-radius:12px;padding:9px 12px;margin:5px 0;color:#6f572d;font-size:13px}
.float-arena{position:relative;overflow:hidden;min-height:70px;background:linear-gradient(120deg,#fff0c4,#fffaf0);border:1px solid #e5c979;border-radius:16px;padding:10px;margin:8px 0}
.float-emoji{display:inline-block;font-size:30px;margin:0 9px;animation:floatPop 2.8s ease-in-out infinite;filter:drop-shadow(0 4px 8px #9a762633)}
.msg-react{display:inline-block;background:#f7e7c0;border:1px solid #e5cd91;border-radius:20px;padding:3px 8px;margin:3px;color:#76520e;font-size:12px}
.sticker{display:inline-flex;align-items:center;justify-content:center;background:linear-gradient(145deg,#fff0c4,#f6e2ad);border:1px solid #e3c779;border-radius:14px;padding:10px;margin:4px;font-size:25px;min-width:52px;min-height:52px}
.court-stage{perspective:900px;background:radial-gradient(ellipse at center,#fff8e7,#f1dfb4);border:1px solid #dfc27b;border-radius:26px;padding:15px;box-shadow:inset 0 0 30px #d4aa4c33,0 8px 24px #98752b1a;overflow:hidden}
.court-ring{transform:rotateX(9deg);border:2px dashed #d5ad54;border-radius:50%;padding:12px;background:#fff9e8aa;box-shadow:0 10px 18px #9c772422}
.timer-wrap{background:linear-gradient(120deg,#fff0bd,#fffdf6);border:1px solid #dfbb64;border-radius:18px;padding:10px 15px;text-align:center;margin:10px 0}.timer-number{font:900 32px 'Cinzel',serif;color:#805a13}.timer-track{height:8px;background:#eadbb7;border-radius:99px;overflow:hidden}.timer-fill{height:100%;background:linear-gradient(90deg,#5ebc8a,#e4b13c);border-radius:99px;transition:width .4s}
@keyframes floatPop{0%{transform:translateY(18px) scale(.65);opacity:.2}25%{transform:translateY(-8px) scale(1.12);opacity:1}70%{transform:translateY(-18px) rotate(8deg);opacity:.9}100%{transform:translateY(-35px) scale(.8);opacity:.15}}
@keyframes cardIn{from{opacity:0;transform:translateY(15px) scale(.96)}to{opacity:1;transform:none}}@keyframes activePulse{50%{box-shadow:0 0 0 7px #f3d98b44,0 10px 28px #b8892c33}}@keyframes alertIn{from{opacity:0;transform:translateY(-12px)}to{opacity:1;transform:none}}
@media(max-width:640px){.block-container{padding-left:.65rem;padding-right:.65rem}.player-card{min-height:118px;padding:8px 4px}.avatar{width:45px;height:45px}}
/* Royal Arena visual upgrade */
.block-container{max-width:1320px}.player-card{position:relative;overflow:hidden}.player-card:before{content:"";position:absolute;top:-60%;left:-90%;width:70%;height:150%;background:linear-gradient(90deg,transparent,#ffffff12,transparent);transform:rotate(25deg);animation:cardShine 6s linear infinite}
@keyframes cardShine{0%,55%{left:-90%}100%{left:130%}}
.guess-arena{background:radial-gradient(circle at 50% 0%,#65451f55,transparent 55%),linear-gradient(145deg,#241a32,#15111f);border:1px solid #a77c36;border-radius:24px;padding:18px;margin:12px 0;box-shadow:0 15px 40px #0008,inset 0 0 35px #e6b84b0c}
.guess-heading{font-family:Cinzel,Georgia,serif;color:#ffe29a;text-align:center;font-size:clamp(20px,4vw,30px);letter-spacing:1px}.guess-sub{color:#d3c3a0;text-align:center;font-size:12px;letter-spacing:1.5px}
.mini-card{background:linear-gradient(145deg,#3b2a49,#21192d);border:1px solid #8b6837;border-radius:16px;padding:12px;text-align:center;color:#ffe8b4;box-shadow:0 7px 18px #0005}
@media(max-width:640px){.guess-arena{padding:12px;border-radius:18px}.guess-heading{font-size:21px}}
</style>
<style>
:root{--gold:#f2c45c;--gold2:#ffe29a;--ink:#f8edcf;--muted:#b9a77f;--panel:#211a2a}
.stApp{background:radial-gradient(ellipse at 50% -10%,#49301d 0%,#171321 48%,#100e18 100%);color:#f8edcf}
h1,h2,h3{color:#ffe09a!important}.brand{color:#ffe09a;text-shadow:0 0 18px #d99a35}
.sub,.small-muted{color:#c2b38f}.panel,.secret,.role-tile,.chat-bubble,.social-panel,.activity-item,.float-arena,.court-stage,.timer-wrap{background:linear-gradient(145deg,#30243a,#1d1929);border-color:#72552d;color:#f8edcf;box-shadow:0 8px 26px #0007}
.secret .role,.secret .pts,.role-name,.player-name,.chat-text{color:#ffe4a2}.player-card{background:linear-gradient(145deg,#33263c,#211a2b);border-color:#76582e;color:#fff0ca}.player-card.active{box-shadow:0 0 0 4px #e5b74a55,0 0 28px #f0bd4c66}.player-card.you{background:linear-gradient(145deg,#49351e,#282033)}
.avatar{background:linear-gradient(145deg,#f5d47a,#9a641f)}.player-meta,.player-tag,.chat-name{color:#e4c987}.player-tag,.social-chip,.msg-react{background:#47351f;border-color:#97702e;color:#ffe4a2}
.live-alert{background:linear-gradient(110deg,#4b351e,#241b2e 75%);border-color:#d9a83f;color:#fff0c9;box-shadow:0 8px 28px #0009}.live-title,.live-next{color:#ffe19a}.live-body{color:#e8d9b8}
.court-stage{background:radial-gradient(ellipse at center,#49371f,#201a2c);border-color:#b18435}.court-ring{background:#2a2034aa;border-color:#b18435}
.timer-wrap{background:linear-gradient(120deg,#48331d,#241c30);border-color:#b18435}.timer-number{color:#ffe19a}.timer-track{background:#493c4d}.timer-fill{background:linear-gradient(90deg,#39d98a,#f4c14f)}
div.stButton>button{background:linear-gradient(120deg,#68451e,#34243b);border:1px solid #c99b42;color:#fff0c9}div.stButton>button:hover{background:linear-gradient(120deg,#8a5d25,#493052);color:#fff}
div[data-testid="stMetric"]{background:#292034;border-color:#76582e}div[data-testid="stTabs"] button{color:#f6d88d}
input,textarea,[data-baseweb="select"]>div{background:#241d30!important;color:#fff0d0!important;border-color:#87672f!important}
[data-testid="stExpander"] details{background:#211a2a;border:1px solid #72552d;border-radius:16px} [data-testid="stExpander"] summary{color:#ffe4a2}
@keyframes petalFall{0%{transform:translateY(-15vh) rotate(0deg);opacity:0}15%{opacity:1}100%{transform:translateY(90vh) rotate(540deg);opacity:0}}
@keyframes redFlash{0%,100%{box-shadow:0 0 0 #ff343400}50%{box-shadow:0 0 34px #ff343477}}
@keyframes goldBurst{0%{transform:scale(.4);opacity:0}45%{transform:scale(1.12);opacity:1}100%{transform:scale(1);opacity:1}}
.petal{position:fixed;top:-8vh;z-index:9999;pointer-events:none;font-size:25px;animation:petalFall 3.8s linear forwards}
.correct-burst{font-size:clamp(22px,5vw,44px);text-align:center;animation:goldBurst .8s ease-out;text-shadow:0 0 22px #f8c64e}
.wrong-alert{animation:redFlash .8s ease-in-out 2;border-left-color:#ff4c58!important}
.timer-danger .timer-number{color:#ff5366!important;text-shadow:0 0 14px #ff3344}.timer-overtime{color:#ff6574;font-weight:900;animation:redFlash .8s infinite}.timer-warning{color:#ffd36b;font-weight:1000;text-align:center;padding:7px;border:1px solid #c68d32;border-radius:12px;background:#4a2b24;animation:redFlash .8s infinite}
@media(max-width:640px){.block-container{padding-left:.55rem;padding-right:.55rem}}
</style>
<style>
/* Colourful, readable arcade-style visual layer. No gameplay code is changed. */
:root{--sc-violet:#8b5cf6;--sc-pink:#ec4899;--sc-cyan:#22d3ee;--sc-gold:#fbbf24;--sc-green:#34d399}
.stApp{background:radial-gradient(ellipse at 12% 0%,#47276d 0%,transparent 36%),radial-gradient(ellipse at 88% 12%,#153f59 0%,transparent 34%),linear-gradient(145deg,#100d1d,#171126 52%,#101a2b);color:#fffafc}
.block-container{max-width:1360px;padding-top:.55rem;padding-bottom:2.2rem}
.hero{padding:.5rem 0 1rem}.crown{font-size:42px;color:#ffd166;filter:drop-shadow(0 0 13px #f59e0b99);animation:crownBob 3s ease-in-out infinite}
.brand{font-size:clamp(2rem,5vw,3.2rem);letter-spacing:clamp(1px,.45vw,4px);background:linear-gradient(90deg,#ffe08a,#ff9bd2,#8be9ff,#ffe08a);background-size:240% auto;-webkit-background-clip:text;background-clip:text;color:transparent!important;text-shadow:none;animation:brandGlow 8s linear infinite}
.sub{color:#d7c9f5;font-weight:900;letter-spacing:2.5px;font-size:11px}
h1,h2,h3,h4{color:#ffe5a6!important;text-shadow:0 2px 12px #f59e0b18}p,li,label,[data-testid="stMarkdownContainer"]{color:#f6f0ff}
[data-testid="stCaptionContainer"]{color:#c9c1da!important}
.panel,.secret,.social-panel,.activity-item,.float-arena,.court-stage,.timer-wrap,.role-tile,.chat-bubble,.mini-card,.guess-arena{border:1px solid #ffffff22!important;border-radius:20px!important;box-shadow:0 12px 30px #05030d77,inset 0 1px 0 #ffffff0d!important}
.panel,.social-panel{background:linear-gradient(135deg,#30234b,#1b2941)!important}.secret{background:linear-gradient(135deg,#49306c,#263e5d)!important;border-color:#f6c85f77!important}
.secret .role{color:#ffe7a4!important;text-shadow:0 0 18px #fbbf2466}.secret .pts{color:#9be9ff!important}
.player-card{background:linear-gradient(145deg,#30254a,#1b2b43)!important;border:1px solid #8b78b855!important;border-radius:20px!important;box-shadow:0 9px 22px #05030d88!important;min-height:142px;transition:transform .22s,border-color .22s,box-shadow .22s}
.player-card:hover{transform:translateY(-5px) scale(1.015);border-color:#55d9ef!important;box-shadow:0 12px 28px #22d3ee2a!important}.player-card.active{border:2px solid #fbbf24!important;box-shadow:0 0 0 4px #fbbf2433,0 0 28px #f59e0b55!important;animation:activePulse 1.7s infinite}.player-card.you{background:linear-gradient(145deg,#3a2854,#253c4e)!important}
.avatar{background:linear-gradient(145deg,#ffe28b,#f472b6)!important;border:3px solid #8be9ff!important;box-shadow:0 0 0 4px #8be9ff22,0 0 18px #ec489955!important}
.player-name,.role-name{color:#fff1bd!important;font-size:15px!important}.player-meta{color:#d3c9e8!important}.player-tag{background:linear-gradient(90deg,#583c79,#284c62)!important;color:#fff!important;border:1px solid #a78bfa66!important}
.role-tile{background:linear-gradient(145deg,#34264e,#1e3046)!important;color:#fff!important}.role-points{color:#c9d9f1!important}
.guess-arena{background:radial-gradient(circle at 50% 0%,#7844a855,transparent 55%),linear-gradient(135deg,#25183d,#17283d)!important;border:1px solid #fbbf2466!important;position:relative;overflow:hidden}.guess-arena:after{content:"✦  ✧  ✦";position:absolute;right:15px;top:9px;color:#f9d47777;letter-spacing:9px;animation:twinkle 2.5s ease-in-out infinite}
.guess-heading{color:#ffe6a2!important;text-shadow:0 0 20px #fbbf2455}.guess-sub{color:#c9e8ff!important}.mini-card{background:linear-gradient(135deg,#48305f,#21475a)!important;color:#fff!important;border-color:#8be9ff55!important}
.live-alert{background:linear-gradient(105deg,#4b2d66,#173e50)!important;border:1px solid #fbbf2477!important;border-left:5px solid #fbbf24!important;border-radius:18px!important;color:#fff!important}.live-kicker,.live-title,.live-next{color:#ffe39a!important}.live-body{color:#e5e5f5!important}
.timer-wrap{background:linear-gradient(110deg,#263f55,#37234f)!important;border-color:#fbbf2477!important}.timer-number{color:#ffe18b!important;text-shadow:0 0 18px #fbbf2466}.timer-track{background:#ffffff24!important}.timer-fill{background:linear-gradient(90deg,#34d399,#22d3ee,#fbbf24)!important}
.social-chip,.msg-react{background:linear-gradient(100deg,#493264,#24465b)!important;border:1px solid #a78bfa66!important;color:#fff!important}.activity-item{background:linear-gradient(100deg,#33264e,#1e3549)!important;color:#f6efff!important;border-color:#8b78b855!important}.float-arena{background:radial-gradient(circle at 20% 20%,#4c2f70,#172b43)!important;border-color:#22d3ee66!important}
.chat-bubble{background:linear-gradient(135deg,#302544,#1d3043)!important;border-color:#8b78b855!important}.chat-name{color:#ffcf83!important}.chat-text{color:#fff!important}.chat-time{color:#b9c6dd!important}.sticker{background:linear-gradient(145deg,#53356f,#244c60)!important;border-color:#e879f966!important;transition:transform .2s;cursor:pointer}.sticker:hover{transform:translateY(-4px) rotate(-4deg) scale(1.06)}
div.stButton>button,[data-testid="stFormSubmitButton"] button{background:linear-gradient(100deg,#7650c9,#b74791 55%,#167c9b)!important;color:#fff!important;border:1px solid #ffffff55!important;border-radius:14px!important;font-weight:900!important;min-height:2.8rem!important;box-shadow:0 6px 16px #07041177!important;transition:transform .18s,filter .18s,box-shadow .18s!important}
div.stButton>button:hover,[data-testid="stFormSubmitButton"] button:hover{filter:brightness(1.18)!important;transform:translateY(-2px)!important;box-shadow:0 10px 22px #22d3ee33!important}div.stButton>button:focus-visible,button:focus-visible{outline:3px solid #fbbf24!important;outline-offset:3px!important}
input,textarea,[data-baseweb="select"]>div,[data-testid="stFileUploaderDropzone"]{background:#211a35!important;color:#fff!important;border-color:#8b78b877!important;border-radius:12px!important}[data-baseweb="popover"] [role="listbox"],[role="option"]{background:#211a35!important;color:#fff!important}
[data-testid="stTabs"] button{color:#dcd2f2!important;font-weight:900!important}[data-testid="stTabs"] button[aria-selected="true"]{color:#ffe18b!important;border-bottom-color:#ec4899!important}
[data-testid="stExpander"] details{background:linear-gradient(135deg,#2c2142,#1b3043)!important;border:1px solid #8b78b866!important;border-radius:16px!important}[data-testid="stExpander"] summary{color:#ffe5a6!important;font-weight:900!important}
div[data-testid="stMetric"]{background:linear-gradient(135deg,#33254d,#1e3548)!important;border:1px solid #8b78b855!important;border-radius:16px!important}div[data-testid="stMetricLabel"]{color:#c9c1da!important}div[data-testid="stMetricValue"]{color:#ffe5a6!important}hr{border-color:#ffffff24!important}footer{visibility:hidden}
@keyframes crownBob{0%,100%{transform:translateY(0) rotate(-3deg)}50%{transform:translateY(-6px) rotate(3deg)}}@keyframes brandGlow{to{background-position:240% center}}@keyframes twinkle{0%,100%{opacity:.35;transform:translateY(0)}50%{opacity:1;transform:translateY(-3px)}}
@media(max-width:640px){.block-container{padding-left:.55rem;padding-right:.55rem}.player-card{min-height:124px;padding:9px 5px}.avatar{width:48px;height:48px}.brand{letter-spacing:1px}.guess-heading{font-size:21px}.sub{letter-spacing:1.4px}}
@media(prefers-reduced-motion:reduce){*,*::before,*::after{animation-duration:.01ms!important;animation-iteration-count:1!important;scroll-behavior:auto!important;transition-duration:.01ms!important}}
</style>
<div class="hero"><div class="crown">♛</div><div class="brand">SRINI'S COURT</div><div class="sub">✨ PLAY · GUESS · CELEBRATE ✨</div></div>
""", unsafe_allow_html=True)

@contextmanager
def db():
    con = sqlite3.connect(DB_PATH, timeout=20, check_same_thread=False)
    con.row_factory = sqlite3.Row
    try:
        con.execute("PRAGMA foreign_keys=ON")
        con.execute("PRAGMA journal_mode=WAL")
        yield con
        con.commit()
    finally:
        con.close()

def init_db():
    with db() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS rooms(
          code TEXT PRIMARY KEY, expected INTEGER NOT NULL, selected TEXT NOT NULL,
          status TEXT NOT NULL DEFAULT 'lobby', host_id TEXT NOT NULL,
          active_id TEXT, turn_no INTEGER NOT NULL DEFAULT 1, created_at REAL NOT NULL, turn_started_at REAL NOT NULL DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS players(
          id TEXT PRIMARY KEY, room_code TEXT NOT NULL REFERENCES rooms(code) ON DELETE CASCADE,
          name TEXT NOT NULL, token_hash TEXT NOT NULL, role TEXT, points INTEGER NOT NULL DEFAULT 0,
          joined_at REAL NOT NULL
        );
        CREATE TABLE IF NOT EXISTS events(
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          room_code TEXT NOT NULL REFERENCES rooms(code) ON DELETE CASCADE,
          turn_no INTEGER NOT NULL, message TEXT NOT NULL, created_at REAL NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_players_room ON players(room_code);
        CREATE INDEX IF NOT EXISTS idx_events_room ON events(room_code,id);
        CREATE TABLE IF NOT EXISTS chat_messages(
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          room_code TEXT NOT NULL REFERENCES rooms(code) ON DELETE CASCADE,
          player_id TEXT NOT NULL REFERENCES players(id) ON DELETE CASCADE,
          player_name TEXT NOT NULL,
          message TEXT NOT NULL,
          created_at REAL NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_chat_room ON chat_messages(room_code,id);
        CREATE TABLE IF NOT EXISTS profiles(
          player_id TEXT PRIMARY KEY REFERENCES players(id) ON DELETE CASCADE,
          nickname TEXT NOT NULL DEFAULT '', avatar TEXT NOT NULL DEFAULT '🦁',
          accent TEXT NOT NULL DEFAULT '#8b72c8', status TEXT NOT NULL DEFAULT 'Ready', photo_data TEXT NOT NULL DEFAULT ''
        );
        CREATE TABLE IF NOT EXISTS reactions(
          id INTEGER PRIMARY KEY AUTOINCREMENT, room_code TEXT NOT NULL REFERENCES rooms(code) ON DELETE CASCADE,
          player_id TEXT NOT NULL REFERENCES players(id) ON DELETE CASCADE,
          player_name TEXT NOT NULL, emoji TEXT NOT NULL, created_at REAL NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_reactions_room ON reactions(room_code,id);
        CREATE TABLE IF NOT EXISTS room_stickers(
          id INTEGER PRIMARY KEY AUTOINCREMENT, room_code TEXT NOT NULL REFERENCES rooms(code) ON DELETE CASCADE,
          player_id TEXT NOT NULL REFERENCES players(id) ON DELETE CASCADE,
          player_name TEXT NOT NULL, sticker TEXT NOT NULL, created_at REAL NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_stickers_room ON room_stickers(room_code,id);
        CREATE TABLE IF NOT EXISTS predictions(
          room_code TEXT NOT NULL REFERENCES rooms(code) ON DELETE CASCADE,
          player_id TEXT NOT NULL REFERENCES players(id) ON DELETE CASCADE,
          predicted_player_id TEXT NOT NULL REFERENCES players(id) ON DELETE CASCADE,
          created_at REAL NOT NULL, PRIMARY KEY(room_code,player_id)
        );
        CREATE TABLE IF NOT EXISTS turn_predictions(
          room_code TEXT NOT NULL REFERENCES rooms(code) ON DELETE CASCADE,
          turn_no INTEGER NOT NULL, player_id TEXT NOT NULL REFERENCES players(id) ON DELETE CASCADE,
          predicted_player_id TEXT NOT NULL REFERENCES players(id) ON DELETE CASCADE,
          actual_player_id TEXT, resolved INTEGER NOT NULL DEFAULT 0, created_at REAL NOT NULL,
          PRIMARY KEY(room_code,turn_no,player_id)
        );
        CREATE TABLE IF NOT EXISTS chat_reactions(
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          message_id INTEGER NOT NULL REFERENCES chat_messages(id) ON DELETE CASCADE,
          room_code TEXT NOT NULL REFERENCES rooms(code) ON DELETE CASCADE,
          player_id TEXT NOT NULL REFERENCES players(id) ON DELETE CASCADE,
          player_name TEXT NOT NULL, emoji TEXT NOT NULL, created_at REAL NOT NULL,
          UNIQUE(message_id,player_id,emoji)
        );
        CREATE INDEX IF NOT EXISTS idx_chat_reactions_room ON chat_reactions(room_code,message_id);
        CREATE TABLE IF NOT EXISTS typing_presence(
          room_code TEXT NOT NULL REFERENCES rooms(code) ON DELETE CASCADE,
          player_id TEXT NOT NULL REFERENCES players(id) ON DELETE CASCADE,
          player_name TEXT NOT NULL, updated_at REAL NOT NULL,
          PRIMARY KEY(room_code,player_id)
        );
        CREATE TABLE IF NOT EXISTS sound_events(
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          room_code TEXT NOT NULL REFERENCES rooms(code) ON DELETE CASCADE,
          player_id TEXT NOT NULL REFERENCES players(id) ON DELETE CASCADE,
          player_name TEXT NOT NULL, sound_key TEXT NOT NULL, created_at REAL NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_sound_events_room ON sound_events(room_code,id);
        """)
        # Safe schema migration for presence on older project databases.
        cols=[x['name'] for x in c.execute("PRAGMA table_info(players)").fetchall()]
        if 'last_seen' not in cols:
            c.execute("ALTER TABLE players ADD COLUMN last_seen REAL NOT NULL DEFAULT 0")
        room_cols=[x['name'] for x in c.execute("PRAGMA table_info(rooms)").fetchall()]
        if 'turn_started_at' not in room_cols: c.execute("ALTER TABLE rooms ADD COLUMN turn_started_at REAL NOT NULL DEFAULT 0")
        if 'timeout_penalized_turn' not in room_cols: c.execute("ALTER TABLE rooms ADD COLUMN timeout_penalized_turn INTEGER NOT NULL DEFAULT 0")
        profile_cols=[x['name'] for x in c.execute("PRAGMA table_info(profiles)").fetchall()]
        if 'photo_data' not in profile_cols: c.execute("ALTER TABLE profiles ADD COLUMN photo_data TEXT NOT NULL DEFAULT ''")
        reaction_cols=[x['name'] for x in c.execute("PRAGMA table_info(reactions)").fetchall()]
        if 'target_player_id' not in reaction_cols:
            c.execute("ALTER TABLE reactions ADD COLUMN target_player_id TEXT")
init_db()

def ensure_profile(player):
    with db() as c:
        c.execute("INSERT OR IGNORE INTO profiles(player_id,nickname,avatar) VALUES(?,?,?)",(player['id'],player['name'],AVATARS[0]))
        c.execute("UPDATE players SET last_seen=? WHERE id=?",(time.time(),player['id']))

def token_hash(t): return hashlib.sha256(t.encode()).hexdigest()
def clean_name(n): return " ".join(n.strip().split())[:24]
def room_row(c, code):
    r=c.execute("SELECT * FROM rooms WHERE code=?",(code,)).fetchone()
    return dict(r) if r else None
def my_player(c, code, token):
    if not token: return None
    p=c.execute("SELECT * FROM players WHERE room_code=? AND token_hash=?",(code,token_hash(token))).fetchone()
    return dict(p) if p else None
def ordered(room):
    chosen=json.loads(room["selected"])
    return sorted(chosen,key=lambda n:POINTS[n],reverse=True)

def final_score(player):
    """Final score = value of the character held at game end, minus timeout penalties."""
    character_points = POINTS.get(player.get("role"), 0)
    timeout_deductions = max(0, -int(player.get("points", 0)))
    return character_points - timeout_deductions
def set_notice(msg, kind="info"):
    st.session_state.notice=(msg,kind)
ROLE_ICONS = {"King":"👑","Queen":"👸","Minister":"🎖️","Soldier":"⚔️","Postman":"📯","Milkman":"🥛","Workman":"🛠️","Servant":"🗝️","Police":"🚔","Thief":"🥷"}
AVATARS = ["🦁","🦊","🐯","🐼","🐺","🦅","🐻","🐸","🐵","🐲"]
def initials(name):
    bits=[x for x in name.split() if x]
    return "".join(x[0].upper() for x in bits[:2]) or "?"
def event_style(message):
    low=message.lower()
    if "wrong guess" in low or "exchange" in low: return "🚨", "INCORRECT · CHARACTER EXCHANGE", "#ff5366"
    if "time penalty" in low or "time is up" in low: return "⏰", "TIME PENALTY", "#ff5366"
    if "message" in low: return "💬", "NEW MESSAGE", "#8ecbff"
    if "correct guess" in low: return "🎯", "CORRECT IDENTIFICATION", "#83d6a2"
    if "game has begun" in low: return "👑", "THE GAME HAS BEGUN", "#f2d58d"
    if "joined" in low: return "✨", "NEW PLAYER JOINED", "#8ecbff"
    if "created" in low: return "🏰", "COURT CREATED", "#f2d58d"
    return "🔔", "COURT UPDATE", "#f2d58d"
def show_live_alert(events, active):
    if not events: return
    ev=events[0]
    icon,title,_=event_style(ev["message"])
    message=html.escape(ev["message"])
    next_line=f"▶ NEXT TURN: {html.escape(active['name'])}" if active else ("🏆 ROUND COMPLETE" if "complete" in ev["message"].lower() else "")
    alert_class='wrong-alert' if icon in ('🚨','⏰') else ''
    st.markdown(f'''<div class="live-alert {alert_class}"><div class="live-kicker">{icon} LIVE COURT · {title}</div><div class="live-title">{message}</div><div class="live-next">{next_line}</div></div>''', unsafe_allow_html=True)
    if icon=='🎯':
        st.markdown('<div class="correct-burst">🌸 🌺 ✨ CORRECT! ✨ 🌺 🌸</div><div>'+''.join(f'<span class="petal" style="left:{i*7}%">{["🌸","🌺","✨","🌼","💮"][i%5]}</span>' for i in range(14))+'</div>',unsafe_allow_html=True)
    elif icon=='🚨':
        st.markdown('<div class="correct-burst">🚨 ❌ WRONG GUESS · ROLE EXCHANGE ❌ 🚨</div>',unsafe_allow_html=True)
    # A brief toast is shown once per browser session for each new event; the alert above stays visible.
    seen=st.session_state.get("last_alert_event_id")
    if seen != ev["id"]:
        st.toast(ev["message"], icon=icon)
        st.session_state.last_alert_event_id=ev["id"]
def render_player_cards(players, me, active, host_id, profiles=None):
    st.markdown("### 🏰 COURT")
    st.markdown("<div class='court-stage'><div class='court-ring'>",unsafe_allow_html=True)
    cols=st.columns(2 if len(players)>4 else min(4,max(1,len(players))))
    for i,p in enumerate(players):
        is_me=p["id"]==me["id"]; is_active=bool(active and p["id"]==active["id"])
        tag="YOUR PROFILE" if is_me else ("👑 HOST" if p["id"]==host_id else ("⚡ PLAYING" if is_active else "IN COURT"))
        if is_me and is_active: tag="⚡ YOUR TURN"
        prof=(profiles or {}).get(p['id'],{})
        avatar=html.escape(prof.get('avatar') or AVATARS[i%len(AVATARS)])
        photo=prof.get('photo_data') or ''
        avatar_html=f'<img src="{photo}" alt="avatar" />' if photo.startswith('data:image/') else avatar
        display_name=html.escape(prof.get('nickname') or p['name'])
        last_seen=prof.get('last_seen') or 0
        online=(time.time()-last_seen)<18
        status_text=html.escape(prof.get('status') or 'Ready')
        accent=html.escape(prof.get('accent') or '#8b72c8')
        card_class="player-card"+(" active" if is_active else "")+(" you" if is_me else "")
        with cols[i%len(cols)]:
            st.markdown(f'''<div class="{card_class}"><div class="avatar" style="border-color:{accent}">{avatar_html}</div><div class="player-name">{display_name}{' · YOU' if is_me else ''}</div><div class="player-meta">⏱ −{max(0,-int(p.get('points',0)))} penalty · {'🟢' if online else '⚪'} {status_text}</div><div class="player-tag">{tag}</div></div>''',unsafe_allow_html=True)

    st.markdown('</div></div>',unsafe_allow_html=True)

def render_role_tiles(order):
    st.markdown("### 🎭 Characters in this game")
    cols=st.columns(2 if len(order)>5 else min(5,len(order)))
    for i,role in enumerate(order):
        with cols[i%len(cols)]:
            st.markdown(f'''<div class="role-tile"><div class="role-icon">{ROLE_ICONS.get(role,'🎭')}</div><div class="role-name">{role}</div><div class="role-points">{POINTS[role]:,} pts</div></div>''',unsafe_allow_html=True)

def show_notice():
    notice=st.session_state.pop("notice",None)
    if notice:
        msg,kind=notice
        getattr(st,kind if kind in ("success","error","warning","info") else "info")(msg)

def create_room(name, expected, selected):
    code=''.join(secrets.choice(string.ascii_uppercase+string.digits) for _ in range(6))
    pid=secrets.token_urlsafe(12); token=secrets.token_urlsafe(32)
    with db() as c:
        while c.execute("SELECT 1 FROM rooms WHERE code=?",(code,)).fetchone():
            code=''.join(secrets.choice(string.ascii_uppercase+string.digits) for _ in range(6))
        c.execute("INSERT INTO rooms(code,expected,selected,status,host_id,active_id,turn_no,created_at,turn_started_at) VALUES(?,?,?,?,?,?,?,?,?)",
                  (code,expected,json.dumps(selected),"lobby",pid,None,1,time.time(),0))
        c.execute("INSERT INTO players(id,room_code,name,token_hash,role,points,joined_at) VALUES(?,?,?,?,?,?,?)",
                  (pid,code,name,token_hash(token),None,0,time.time()))
        c.execute("INSERT INTO profiles(player_id,nickname,avatar) VALUES(?,?,?)",(pid,name,AVATARS[0]))
        c.execute("INSERT INTO events(room_code,turn_no,message,created_at) VALUES(?,?,?,?)",
                  (code,0,f"{name} created the court.",time.time()))
        c.execute("INSERT INTO sound_events(room_code,player_id,player_name,sound_key,created_at) VALUES(?,?,?,?,?)",(code,pid,name,'bell',time.time()))
    st.session_state.room=code; st.session_state.token=token

def join_room(code,name):
    token=secrets.token_urlsafe(32); pid=secrets.token_urlsafe(12)
    with db() as c:
        r=room_row(c,code)
        if not r: raise ValueError("Room code not found.")
        existing=c.execute("SELECT * FROM players WHERE room_code=? AND lower(name)=lower(?) ORDER BY joined_at LIMIT 1",(code,name)).fetchone()
        if r["status"]!="lobby" and not existing: raise ValueError("This game has already started. Only returning players can rejoin.")
        if existing:
            pid=existing['id']
            c.execute("UPDATE players SET token_hash=?,last_seen=? WHERE id=?",(token_hash(token),time.time(),pid))
        else:
            count=c.execute("SELECT COUNT(*) n FROM players WHERE room_code=?",(code,)).fetchone()["n"]
            if count>=r["expected"]: raise ValueError("This room is full.")
            c.execute("INSERT INTO players(id,room_code,name,token_hash,role,points,joined_at) VALUES(?,?,?,?,?,?,?)",
                      (pid,code,name,token_hash(token),None,0,time.time()))
            c.execute("INSERT INTO profiles(player_id,nickname,avatar) VALUES(?,?,?)",(pid,name,AVATARS[count%len(AVATARS)]))
        c.execute("INSERT INTO events(room_code,turn_no,message,created_at) VALUES(?,?,?,?)",
                  (code,0,f"{name} joined the court.",time.time()))
        c.execute("INSERT INTO sound_events(room_code,player_id,player_name,sound_key,created_at) VALUES(?,?,?,?,?)",(code,pid,name,'bell',time.time()))
    st.session_state.room=code; st.session_state.token=token

def start_game(code, player):
    with db() as c:
        r=room_row(c,code)
        if player["id"]!=r["host_id"]: raise ValueError("Only the room creator can start.")
        players=c.execute("SELECT id FROM players WHERE room_code=? ORDER BY joined_at",(code,)).fetchall()
        if len(players)!=r["expected"]: raise ValueError(f"Waiting for players: {len(players)}/{r['expected']}.")
        if len(players)<2: raise ValueError("At least 2 players are needed for normal gameplay.")
        # Every new game starts with a fresh temporary social layer.
        c.execute("DELETE FROM chat_messages WHERE room_code=?",(code,))
        c.execute("DELETE FROM reactions WHERE room_code=?",(code,))
        c.execute("DELETE FROM room_stickers WHERE room_code=?",(code,))
        c.execute("DELETE FROM predictions WHERE room_code=?",(code,))
        c.execute("DELETE FROM chat_reactions WHERE room_code=?",(code,))
        c.execute("DELETE FROM typing_presence WHERE room_code=?",(code,))
        c.execute("DELETE FROM sound_events WHERE room_code=?",(code,))
        roles=json.loads(r["selected"])
        secrets.SystemRandom().shuffle(roles)
        for p,role in zip(players,roles):
            c.execute("UPDATE players SET role=?,points=0 WHERE id=?",(role,p["id"]))
        highest=sorted(roles,key=lambda n:POINTS[n],reverse=True)[0]
        king=c.execute("SELECT id FROM players WHERE room_code=? AND role=?",(code,highest)).fetchone()
        c.execute("UPDATE rooms SET status='active',active_id=?,turn_no=1,turn_started_at=?,timeout_penalized_turn=0 WHERE code=?",(king["id"],time.time(),code))
        king_name=c.execute("SELECT name FROM players WHERE id=?",(king["id"],)).fetchone()["name"]
        c.execute("INSERT INTO sound_events(room_code,player_id,player_name,sound_key,created_at) VALUES(?,?,?,?,?)",(code,player['id'],player['name'],'fanfare',time.time()))
        c.execute("INSERT INTO events(room_code,turn_no,message,created_at) VALUES(?,?,?,?)",
                  (code,1,f"The game has begun. {king_name} takes the first turn.",time.time()))

def fetch_state(code, token):
    with db() as c:
        r=room_row(c,code)
        if not r: return None
        me=my_player(c,code,token)
        if not me: return None
        ps=[dict(x) for x in c.execute("SELECT * FROM players WHERE room_code=? ORDER BY joined_at",(code,)).fetchall()]
        order=ordered(r)
        active=next((p for p in ps if p["id"]==r["active_id"]),None)
        target_role=None
        if r["status"]=="active" and active and active["role"] in order:
            ix=order.index(active["role"])
            if ix+1<len(order): target_role=order[ix+1]
        events=[dict(x) for x in c.execute(
            "SELECT * FROM events WHERE room_code=? ORDER BY id DESC LIMIT 30",(code,)
        ).fetchall()]
        return r,me,ps,order,active,target_role,events

def guess(code, me, target_id):
    with db() as c:
        c.execute("BEGIN IMMEDIATE")  # serialize simultaneous taps across devices
        r=room_row(c,code)
        ps=[dict(x) for x in c.execute("SELECT * FROM players WHERE room_code=?",(code,)).fetchall()]
        active=next((p for p in ps if p["id"]==r["active_id"]),None)
        target=next((p for p in ps if p["id"]==target_id),None)
        if r["status"]!="active" or not active or active["id"]!=me["id"]:
            raise ValueError("It is not your turn.")
        if not target or target["id"]==me["id"]: raise ValueError("Choose another player.")
        order=ordered(r); ix=order.index(active["role"])
        if ix+1>=len(order): raise ValueError("No next character.")
        wanted=order[ix+1]
        # Spectator predictions are resolved separately and never affect official game logic.
        c.execute("UPDATE turn_predictions SET actual_player_id=?,resolved=1 WHERE room_code=? AND turn_no=?",(target_id,code,r["turn_no"]))
        if target["role"]==wanted:
            # Correct identification advances the game only. Final points come from the final held character.
            if wanted==order[-1]:
                c.execute("UPDATE rooms SET status='finished',active_id=NULL,turn_no=turn_no+1 WHERE code=?",(code,))
                # Chat belongs only to the current game and is erased at completion.
                c.execute("DELETE FROM chat_messages WHERE room_code=?",(code,))
                c.execute("DELETE FROM reactions WHERE room_code=?",(code,))
                c.execute("DELETE FROM room_stickers WHERE room_code=?",(code,))
                c.execute("DELETE FROM chat_reactions WHERE room_code=?",(code,))
                c.execute("DELETE FROM typing_presence WHERE room_code=?",(code,))
                c.execute("DELETE FROM sound_events WHERE room_code=?",(code,))
                event=f"Correct guess! {active['name']} identified {target['name']}. The court is complete."
            else:
                c.execute("UPDATE rooms SET active_id=?,turn_no=turn_no+1,turn_started_at=? WHERE code=?",(target["id"],time.time(),code))
                event=f"Correct guess! {active['name']} identified {target['name']}. {target['name']} is next."
            c.execute("INSERT INTO events(room_code,turn_no,message,created_at) VALUES(?,?,?,?)",
                      (code,r["turn_no"]+1,event,time.time()))
            c.execute("INSERT INTO sound_events(room_code,player_id,player_name,sound_key,created_at) VALUES(?,?,?,?,?)",(code,me['id'],me['name'],'correct' if wanted!=order[-1] else 'cheer',time.time()))
            return True, "Correct identification! Your final score depends on the character you hold when the court ends."
        c.execute("UPDATE players SET role=CASE WHEN id=? THEN ? WHEN id=? THEN ? ELSE role END WHERE id IN (?,?)",
                  (active["id"],target["role"],target["id"],active["role"],active["id"],target["id"]))
        c.execute("UPDATE rooms SET active_id=?,turn_no=turn_no+1,turn_started_at=? WHERE code=?",(target["id"],time.time(),code))
        event=f"Wrong guess by {active['name']}. Character exchange: {active['name']} ↔ {target['name']}. {target['name']} takes the turn."
        c.execute("INSERT INTO events(room_code,turn_no,message,created_at) VALUES(?,?,?,?)",
                  (code,r["turn_no"]+1,event,time.time()))
        c.execute("INSERT INTO sound_events(room_code,player_id,player_name,sound_key,created_at) VALUES(?,?,?,?,?)",(code,me['id'],me['name'],'wrong',time.time()))
        return False, f"Incorrect. You and {target['name']} exchanged characters."

def apply_timeout_penalty(code, active, turn_no):
    """Apply one 5-point timeout deduction per turn; guessing remains available."""
    with db() as c:
        c.execute("BEGIN IMMEDIATE")  # only one device can apply this turn penalty
        r=room_row(c,code)
        if not r or r['status']!='active' or r['active_id']!=active['id'] or r['timeout_penalized_turn']==turn_no:
            return False
        c.execute("UPDATE players SET points=points-5 WHERE id=?",(active['id'],))
        c.execute("UPDATE rooms SET timeout_penalized_turn=? WHERE code=?",(turn_no,code))
        msg=f"Time penalty: {active['name']} lost 5 points. Guessing remains open."
        c.execute("INSERT INTO events(room_code,turn_no,message,created_at) VALUES(?,?,?,?)",(code,turn_no,msg,time.time()))
        c.execute("INSERT INTO sound_events(room_code,player_id,player_name,sound_key,created_at) VALUES(?,?,?,?,?)",(code,active['id'],active['name'],'timeout',time.time()))
        return True

def send_chat(code, player, message):
    message = " ".join(message.strip().split())[:500]
    if not message:
        raise ValueError("Type a message before sending.")
    with db() as c:
        r = room_row(c, code)
        if not r or r["status"] == "finished":
            raise ValueError("This game's chat is closed.")
        # Confirm the sender still belongs to this room.
        exists = c.execute("SELECT 1 FROM players WHERE id=? AND room_code=?", (player["id"], code)).fetchone()
        if not exists:
            raise ValueError("You are no longer a member of this court.")
        c.execute(
            "INSERT INTO chat_messages(room_code,player_id,player_name,message,created_at) VALUES(?,?,?,?,?)",
            (code, player["id"], player["name"], message, time.time())
        )
        c.execute("INSERT INTO sound_events(room_code,player_id,player_name,sound_key,created_at) VALUES(?,?,?,?,?)",(code,player['id'],player['name'],'message',time.time()))

def get_chat(code):
    with db() as c:
        return [dict(x) for x in c.execute(
            "SELECT id,player_id,player_name,message,created_at FROM chat_messages WHERE room_code=? ORDER BY id DESC LIMIT 100",
            (code,)
        ).fetchall()][::-1]

def get_profiles(room_code):
    with db() as c:
        rows=c.execute("SELECT p.*,pl.last_seen FROM profiles p JOIN players pl ON pl.id=p.player_id WHERE pl.room_code=?",(room_code,)).fetchall()
        return {x['player_id']:dict(x) for x in rows}

def update_profile(player, nickname, avatar, accent, status, photo_data=''):
    nickname=" ".join(nickname.strip().split())[:20] or player['name']
    with db() as c:
        c.execute("INSERT OR REPLACE INTO profiles(player_id,nickname,avatar,accent,status,photo_data) VALUES(?,?,?,?,?,?)",(player['id'],nickname,avatar,accent,status,photo_data))

def add_reaction(code, player, emoji, target_player_id=None):
    with db() as c:
        c.execute("INSERT INTO reactions(room_code,player_id,player_name,emoji,created_at,target_player_id) VALUES(?,?,?,?,?,?)",(code,player['id'],player['name'],emoji,time.time(),target_player_id))
        c.execute("INSERT INTO sound_events(room_code,player_id,player_name,sound_key,created_at) VALUES(?,?,?,?,?)",(code,player['id'],player['name'],'reaction',time.time()))

def react_to_message(code, player, message_id, emoji):
    with db() as c:
        exists=c.execute("SELECT 1 FROM chat_messages WHERE id=? AND room_code=?",(message_id,code)).fetchone()
        if exists:
            c.execute("INSERT OR IGNORE INTO chat_reactions(message_id,room_code,player_id,player_name,emoji,created_at) VALUES(?,?,?,?,?,?)",(message_id,code,player['id'],player['name'],emoji,time.time()))
            c.execute("INSERT INTO sound_events(room_code,player_id,player_name,sound_key,created_at) VALUES(?,?,?,?,?)",(code,player['id'],player['name'],'reaction',time.time()))

def message_reaction_summary(code, message_id):
    with db() as c:
        return [dict(x) for x in c.execute("SELECT emoji,COUNT(*) AS n,GROUP_CONCAT(player_id) AS voters FROM chat_reactions WHERE room_code=? AND message_id=? GROUP BY emoji ORDER BY MIN(id)",(code,message_id)).fetchall()]

def set_typing(code, player, is_typing):
    with db() as c:
        if is_typing:
            c.execute("INSERT INTO typing_presence(room_code,player_id,player_name,updated_at) VALUES(?,?,?,?) ON CONFLICT(room_code,player_id) DO UPDATE SET player_name=excluded.player_name,updated_at=excluded.updated_at",(code,player['id'],player['name'],time.time()))
        else:
            c.execute("DELETE FROM typing_presence WHERE room_code=? AND player_id=?",(code,player['id']))

def get_typing(code, exclude_player_id):
    with db() as c:
        c.execute("DELETE FROM typing_presence WHERE room_code=? AND updated_at<?",(code,time.time()-7))
        return [x['player_name'] for x in c.execute("SELECT player_name FROM typing_presence WHERE room_code=? AND player_id<>? AND updated_at>? ORDER BY updated_at DESC",(code,exclude_player_id,time.time()-5)).fetchall()]

def publish_sound(code, player, sound_key):
    with db() as c:
        c.execute("INSERT INTO sound_events(room_code,player_id,player_name,sound_key,created_at) VALUES(?,?,?,?,?)",(code,player['id'],player['name'],sound_key,time.time()))

def get_sound_events(code):
    with db() as c:
        return [dict(x) for x in c.execute("SELECT * FROM sound_events WHERE room_code=? ORDER BY id DESC LIMIT 8",(code,)).fetchall()]

def add_sticker(code, player, sticker):
    with db() as c:
        c.execute("INSERT INTO room_stickers(room_code,player_id,player_name,sticker,created_at) VALUES(?,?,?,?,?)",(code,player['id'],player['name'],sticker,time.time()))
        c.execute("INSERT INTO sound_events(room_code,player_id,player_name,sound_key,created_at) VALUES(?,?,?,?,?)",(code,player['id'],player['name'],'reaction',time.time()))

def add_prediction(code, player, predicted):
    if predicted==player['id']:
        raise ValueError("Choose another player for your prediction.")
    with db() as c:
        c.execute("INSERT OR REPLACE INTO predictions(room_code,player_id,predicted_player_id,created_at) VALUES(?,?,?,?)",(code,player['id'],predicted,time.time()))

def save_turn_prediction(code, turn_no, player, predicted):
    with db() as c:
        room=room_row(c,code)
        if not room or room['status']!='active' or room['turn_no']!=turn_no:
            raise ValueError("This guessing turn has already changed.")
        if predicted==player['id']:
            raise ValueError("Choose another player.")
        c.execute("INSERT INTO turn_predictions(room_code,turn_no,player_id,predicted_player_id,created_at) VALUES(?,?,?,?,?) ON CONFLICT(room_code,turn_no,player_id) DO UPDATE SET predicted_player_id=excluded.predicted_player_id,created_at=excluded.created_at",(code,turn_no,player['id'],predicted,time.time()))

def get_turn_predictions(code, turn_no):
    with db() as c:
        return [dict(x) for x in c.execute("SELECT tp.*,p.name AS predictor_name FROM turn_predictions tp JOIN players p ON p.id=tp.player_id WHERE tp.room_code=? AND tp.turn_no=? ORDER BY tp.created_at",(code,turn_no)).fetchall()]

def social_state(code):
    with db() as c:
        reactions=[dict(x) for x in c.execute("SELECT * FROM reactions WHERE room_code=? ORDER BY id DESC LIMIT 18",(code,)).fetchall()]
        stickers=[dict(x) for x in c.execute("SELECT * FROM room_stickers WHERE room_code=? ORDER BY id DESC LIMIT 30",(code,)).fetchall()]
        votes=[dict(x) for x in c.execute("SELECT predicted_player_id,COUNT(*) n FROM predictions WHERE room_code=? GROUP BY predicted_player_id",(code,)).fetchall()]
        return reactions,stickers,votes

def make_tone(freq=660, duration=.16):
    rate=22050; frames=int(rate*duration); buf=io.BytesIO()
    with wave.open(buf,'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate)
        data=bytearray()
        for i in range(frames):
            fade=min(1,i/(rate*.015),(frames-i)/(rate*.04))
            val=int(5000*max(0,fade)*math.sin(2*math.pi*freq*i/rate))
            data.extend(struct.pack('<h',val))
        w.writeframes(data)
    return buf.getvalue()

def reset_session():
    for k in ("room","token","notice"): st.session_state.pop(k,None)

show_notice()
if "room" not in st.session_state:
    st.markdown('<div class="panel">✨ Create a private court or join your friends with a room code.</div>',unsafe_allow_html=True)
    create_tab, join_tab = st.tabs(["👑 CREATE", "⚔️ JOIN"])
    with create_tab:
        name=st.text_input("🧑 Your name",key="host_name",max_chars=24,placeholder="Enter your player name")
        count=st.selectbox("👥 Players",range(1,11),index=4)
        st.markdown("### 🎭 Choose the characters")
        st.caption(f"Select {count} unique characters. Their order is based on points.")
        selected=[]
        cols=st.columns(2)
        for i,(role,pts) in enumerate(CHARS):
            with cols[i%2]:
                if st.checkbox(f"{ROLE_ICONS.get(role,'🎭')}  {role}  ·  {pts:,}",key=f"char_{role}"):
                    selected.append(role)
        st.progress(min(len(selected)/count,1.0),text=f"{len(selected)} / {count} characters selected")
        if st.button("👑 CREATE COURT",use_container_width=True):
            if not clean_name(name): st.error("Enter your name to continue.")
            elif len(selected)!=count: st.error(f"Choose exactly {count} characters.")
            else:
                create_room(clean_name(name),count,selected); st.rerun()
    with join_tab:
        jname=st.text_input("🧑 Your name",key="join_name",max_chars=24,placeholder="Enter your player name")
        code=st.text_input("🔑 Room code",max_chars=6,placeholder="6-digit code").strip().upper()
        if st.button("⚔️ JOIN COURT",use_container_width=True):
            try:
                if not clean_name(jname): raise ValueError("Enter your name to continue.")
                join_room(code,clean_name(jname)); st.rerun()
            except Exception as e: st.error(str(e))
    st.stop()

code=st.session_state.room; token=st.session_state.token
data=fetch_state(code,token)
if not data:
    st.error("Player session unavailable.")
    if st.button("🏠 HOME"): reset_session(); st.rerun()
    st.stop()
room,me,players,order,active,target_role,events=data
st.session_state.player_id=me['id']
ensure_profile(me)
profiles=get_profiles(code)
# Compact room header
head1,head2=st.columns([2,1])
with head1:
    st.markdown(f"### 🏰 ROOM  `{code}`")
    st.caption(f"👥 {len(players)} / {room['expected']} players")
with head2:
    st.markdown(f"<div style='text-align:right;color:#f4d58d;font-weight:900;padding-top:10px'> {'🟢 LIVE' if room['status']=='active' else ('🏆 FINISHED' if room['status']=='finished' else '🕯️ LOBBY')}</div>",unsafe_allow_html=True)
if events:
    show_live_alert(events,active)

render_player_cards(players,me,active,room["host_id"],profiles)

if room["status"]=="lobby":
    render_role_tiles(order)
    if me["id"]==room["host_id"]:
        if len(players)==room["expected"] and len(players)>=2:
            if st.button("👑 START THE GAME",use_container_width=True):
                try: start_game(code,me); st.rerun()
                except Exception as e: st.error(str(e))
        else:
            st.info(f"⏳ Waiting for players · {len(players)}/{room['expected']}")
    else:
        st.info("🕯️ Waiting for the host to begin.")
else:
    st.markdown(f'''<div class="secret"><div style="font-size:12px;letter-spacing:2px;color:#e6c982">🔐 YOUR SECRET CHARACTER</div><div class="role">{ROLE_ICONS.get(me['role'],'🎭')} {html.escape(me['role'])}</div><div class="pts">⭐ {POINTS[me['role']]:,} POINTS</div></div>''',unsafe_allow_html=True)
    # Every connected device renders the same server-clock countdown. Any connected
    # device can apply the one-time penalty if the active player is temporarily offline.
    if room["status"]=="active" and active:
        active_limit=90
        active_elapsed=max(0,time.time()-(room.get('turn_started_at') or time.time()))
        active_remaining=max(0,int(active_limit-active_elapsed))
        if active_elapsed>=active_limit and room.get('timeout_penalized_turn',0)!=room['turn_no']:
            apply_timeout_penalty(code,active,room['turn_no'])
            st.rerun()
        timer_class='timer-danger' if active_remaining<=5 else ''
        timer_label=f"{active_remaining//60:02d}:{active_remaining%60:02d}" if active_remaining else "00:00 · OVERTIME"
        timer_pct=max(0,min(100,active_remaining/active_limit*100))
        st.markdown(f'<div class="timer-wrap {timer_class}"><div class="small-muted">⏱️ LIVE TURN · {html.escape(active["name"]).upper()}</div><div class="timer-number">{timer_label}</div><div class="timer-track"><div class="timer-fill" style="width:{timer_pct}%"></div></div><div class="small-muted">{active_limit}s · −5 pts once at zero</div></div>',unsafe_allow_html=True)
        if active_remaining<=10 and active_remaining>0:
            st.markdown('<div class="timer-warning">⚠️ FINAL SECONDS · MAKE YOUR GUESS!</div>',unsafe_allow_html=True)
        if active_remaining==0:
            st.markdown('<div class="timer-overtime">⏰ −5 POINTS · OVERTIME GUESS STILL OPEN</div>',unsafe_allow_html=True)
    if room["status"]=="finished":
        st.markdown('<div class="live-alert"><div class="live-title">🏆 COURT COMPLETE!</div><div class="live-body">Final scores are calculated from each player’s final character, less any 5-point timeout deductions.</div></div>',unsafe_allow_html=True)
    else:
        st.markdown(f"<div class='guess-arena'><div class='guess-heading'>👑 THE ROYAL GUESS ARENA</div><div class='guess-sub'>⚡ LIVE · {html.escape(active['name'] if active else 'COURT')} IS MAKING THE OFFICIAL GUESS</div></div>",unsafe_allow_html=True)
        if active and active["id"]==me["id"]:
            st.markdown(f"### 🎯 {ROLE_ICONS.get(target_role,'🎭')} Find {target_role}")
            st.caption("Choose one player. This remains the only official guess and follows your original rules.")
            guess_cols=st.columns(2 if len(players)>4 else min(3,max(1,len(players)-1)))
            ix=0
            for p in players:
                if p["id"]!=me["id"]:
                    prof=profiles.get(p['id'],{})
                    label=(prof.get('avatar') or '🎭')+'  '+(prof.get('nickname') or p['name'])
                    with guess_cols[ix%len(guess_cols)]:
                        if st.button(label,key="guess_"+p["id"],use_container_width=True):
                            try: guess(code,me,p["id"]); st.rerun()
                            except Exception as e: st.error(str(e))
                    ix+=1
        elif active:
            st.markdown(f"<div class='panel' style='text-align:center'><div style='font-size:28px'>⏳</div><b style='color:#f4d58d'>WAITING FOR {html.escape(active['name']).upper()}</b><div class='small-muted'>Investigate, predict and play while the active player decides.</div></div>",unsafe_allow_html=True)
        # Every other player predicts the active player's official selection.
        if active and me['id']!=active['id']:
            candidates=[p for p in players if p['id']!=active['id']]
            if candidates:
                st.markdown("#### 🎯 Predict the King's selection")
                st.caption("Lock your prediction for this turn. Results appear after the official guess; predictions never affect roles or points.")
                pred_options={profiles.get(p['id'],{}).get('nickname') or p['name']:p['id'] for p in candidates}
                existing=get_turn_predictions(code,room['turn_no'])
                mine=next((x for x in existing if x['player_id']==me['id']),None)
                labels=list(pred_options)
                default=next((n for n,pid in pred_options.items() if mine and pid==mine['predicted_player_id']),labels[0])
                c1,c2=st.columns([3,1])
                with c1: chosen=st.selectbox("Your prediction",labels,index=labels.index(default),key=f"turn_prediction_{room['turn_no']}")
                with c2:
                    st.write("")
                    if st.button("🔒 LOCK",key=f"lock_turn_prediction_{room['turn_no']}",use_container_width=True):
                        try: save_turn_prediction(code,room['turn_no'],me,pred_options[chosen]); st.toast("Prediction locked!",icon="🎯"); st.rerun()
                        except Exception as e: st.warning(str(e))
                st.markdown(f"<div class='mini-card'>🎮 {len(existing)} / {max(0,len(players)-1)} players predicted this turn</div>",unsafe_allow_html=True)
        # Personal tracker is session-private and cannot reveal hidden roles.
        with st.expander("🕵️ MY PRIVATE QUEEN TRACKER",expanded=False):
            st.caption("Private notes visible only in your own browser session. These do not affect the game.")
            notes=st.session_state.setdefault(f"queen_notes_{code}_{me['id']}",{})
            for sp in players:
                if sp['id']==me['id']: continue
                prof=profiles.get(sp['id'],{}); nm=prof.get('nickname') or sp['name']
                a,b=st.columns([2,2])
                with a: st.write(f"{prof.get('avatar','🎭')} **{nm}**")
                with b:
                    choices=["🤔 Unsure","🟢 Low","🟡 Medium","🔴 High"]
                    val=st.selectbox("Suspicion",choices,index=choices.index(notes.get(sp['id'],choices[0])),key=f"suspect_{code}_{me['id']}_{sp['id']}",label_visibility="collapsed")
                    notes[sp['id']]=val
        with st.expander("⚡ COURT REFLEX CHALLENGE",expanded=False):
            st.caption("A just-for-fun personal challenge. Badges never enter official scores.")
            badge_key=f"reflex_badges_{code}_{me['id']}"
            if st.button("⚡ TAP TO PLAY · EARN A FUN BADGE",key=f"reflex_{code}_{me['id']}",use_container_width=True):
                st.session_state[badge_key]=st.session_state.get(badge_key,0)+1
                st.toast("Quick hands! Fun badge earned.",icon="⚡")
            st.metric("Your fun badges",st.session_state.get(badge_key,0))
        if room['turn_no']>1:
            resolved=get_turn_predictions(code,room['turn_no']-1)
            if resolved and resolved[0].get('resolved'):
                st.markdown("#### 🏁 Previous turn predictions")
                for item in resolved:
                    picked=next((p['name'] for p in players if p['id']==item['predicted_player_id']),"Player")
                    actual=next((p['name'] for p in players if p['id']==item['actual_player_id']),"Player")
                    mark="✅" if item['predicted_player_id']==item['actual_player_id'] else "❌"
                    st.markdown(f"<div class='activity-item'>{mark} <b>{html.escape(item['predictor_name'])}</b> predicted {html.escape(picked)} · Official selection: {html.escape(actual)}</div>",unsafe_allow_html=True)

# Social layer: these interactions never affect character assignments or points.
reactions,stickers,votes=social_state(code)
st.divider()
with st.expander("🎨 PROFILE",expanded=False):
    current=profiles.get(me['id'],{})
    with st.form("profile_form"):
        nick=st.text_input("Public nickname",value=current.get('nickname') or me['name'],max_chars=20)
        avatar=st.selectbox("Choose your avatar",AVATARS,index=AVATARS.index(current.get('avatar')) if current.get('avatar') in AVATARS else 0)
        palette={"Royal gold":"#d9ad53","Electric violet":"#9b7bea","Ocean blue":"#55a9d6","Rose pink":"#e47da8","Emerald":"#58bd91","Sunset orange":"#ed9956"}
        accent_name=st.selectbox("Profile colour",list(palette),index=next((i for i,k in enumerate(palette) if palette[k]==current.get('accent')),0))
        status=st.selectbox("Your status",["Ready","😂 Laughing","👀 Watching","🤔 Confused","⚡ Excited","😴 AFK"],index=["Ready","😂 Laughing","👀 Watching","🤔 Confused","⚡ Excited","😴 AFK"].index(current.get('status','Ready')) if current.get('status','Ready') in ["Ready","😂 Laughing","👀 Watching","🤔 Confused","⚡ Excited","😴 AFK"] else 0)
        photo_file=st.file_uploader("Profile photo (optional)",type=['png','jpg','jpeg','webp'],key='profile_photo_upload')
        save_profile=st.form_submit_button("✨ SAVE PROFILE",use_container_width=True)
    if save_profile:
        photo_data=current.get('photo_data','')
        if photo_file:
            raw=photo_file.getvalue()
            if len(raw)>500000: st.error('Choose a photo smaller than 500 KB.')
            else:
                mime=photo_file.type if photo_file.type in ('image/png','image/jpeg','image/webp') else 'image/png'
                photo_data='data:'+mime+';base64,'+base64.b64encode(raw).decode('ascii')
        update_profile(me,nick,avatar,palette[accent_name],status,photo_data); st.toast("Profile saved for your return!",icon="🎨"); st.rerun()

with st.container():
    st.markdown("<div class='social-panel'><b>⚡ REACTION ARENA · FLOATING EMOJIS</b><br><span style='color:#cfc1e7;font-size:12px'>Your reactions pop up for everyone. Tag a court member with a personal wave.</span></div>",unsafe_allow_html=True)
    rxcols=st.columns(6)
    for i,emoji in enumerate(["😂","😱","🔥","🤡","👏","💀"]):
        with rxcols[i]:
            if st.button(emoji,key=f"react_{i}",use_container_width=True,disabled=room["status"]=="finished"):
                add_reaction(code,me,emoji); st.toast(f"{emoji} sent to the court",icon=emoji); st.rerun()
    wave_targets=[p for p in players if p['id']!=me['id']]
    if wave_targets and room['status']!='finished':
        target_map={profiles.get(p['id'],{}).get('nickname') or p['name']:p['id'] for p in wave_targets}
        w1,w2=st.columns([3,1])
        with w1: chosen_wave=st.selectbox("👋 Send a wave directly to",list(target_map),key="target_wave_select")
        with w2:
            st.write("")
            if st.button("👋 WAVE",key="target_wave_btn",use_container_width=True):
                add_reaction(code,me,"👋",target_map[chosen_wave]); st.toast(f"Wave sent to {chosen_wave}!",icon="👋"); st.rerun()
    if reactions:
        floating=''.join(f"<span class='float-emoji' title='{html.escape(x['player_name'])}'>{x['emoji']}</span>" for x in reactions[:12])
        st.markdown(f"<div class='float-arena'>{floating}</div>",unsafe_allow_html=True)
        recent="  ·  ".join((f"{html.escape(x['player_name'])} ➜ {html.escape(next((p['name'] for p in players if p['id']==x.get('target_player_id')),''))} {x['emoji']}" if x.get('target_player_id') else f"{html.escape(x['player_name'])} {x['emoji']}") for x in reactions[:8])
        st.markdown(f"<div class='activity-item'>💥 {recent}</div>",unsafe_allow_html=True)

# Automatic shared event audio. Browsers may block autoplay until the player has interacted once.
# Each device detects each new event independently and synthesizes the cue locally.
sound_events=get_sound_events(code)
if sound_events:
    cue=sound_events[0]
    last_played=st.session_state.get('last_auto_sound_event',0)
    if cue['id']>last_played:
        sound_patterns={
            "fanfare":[(523,.12),(659,.12),(784,.16),(1047,.34)],"drum":[(110,.12),(95,.12),(80,.22)],
            "correct":[(659,.1),(784,.1),(988,.16),(1318,.3)],"wrong":[(220,.16),(185,.2),(146,.28)],
            "cheer":[(784,.1),(988,.1),(1175,.15),(1568,.34)],"bell":[(1175,.22),(1568,.25)],
            "message":[(880,.08),(1175,.12)],"reaction":[(740,.08),(988,.1)],"timeout":[(440,.12),(330,.14),(220,.25)]}
        pattern=sound_patterns.get(cue['sound_key'],[(660,.16)])
        js_pattern=json.dumps(pattern)
        st.components.v1.html(f"""<script>(function(){{try{{const C=window.AudioContext||window.webkitAudioContext;const c=new C();c.resume();const seq={js_pattern};let t=c.currentTime;seq.forEach(([f,d])=>{{const o=c.createOscillator(),g=c.createGain();o.type='triangle';o.frequency.value=f;g.gain.setValueAtTime(.0001,t);g.gain.exponentialRampToValueAtTime(.16,t+.018);g.gain.exponentialRampToValueAtTime(.0001,t+d);o.connect(g);g.connect(c.destination);o.start(t);o.stop(t+d+.02);t+=d*.82;}});}}catch(e){{}}}})();</script>""",height=0)
        st.session_state.last_auto_sound_event=cue['id']

with st.expander("🧩 STICKERS",expanded=False):
    st.caption("Drop a sticker into the shared court wall. The wall clears when the game finishes.")
    sticker_cols=st.columns(8)
    for i,sticker in enumerate(["👑","🐸","💀","🔥","🍿","🫡","🤝","💎"]):
        with sticker_cols[i]:
            if st.button(sticker,key=f"sticker_{i}",use_container_width=True,disabled=room["status"]=="finished"):
                add_sticker(code,me,sticker); st.rerun()
    if stickers:
        wall="".join(f"<span class='sticker' title='{html.escape(x['player_name'])}'>{x['sticker']}</span>" for x in stickers)
        st.markdown(f"<div class='social-panel'>{wall}</div>",unsafe_allow_html=True)
    else:
        st.caption("The wall is empty. Add the first sticker!")

with st.expander("🔮 PREDICT",expanded=False):
    st.caption("A just-for-fun prediction. It never changes scores, roles or the winner.")
    candidates=[p for p in players if p['id']!=me['id']]
    if candidates and room['status']!="finished":
        options={p['name']:p['id'] for p in candidates}
        selected_prediction=st.selectbox("Who do you think will finish with the highest score?",list(options),key="prediction_select")
        if st.button("🔮 LOCK MY PREDICTION",use_container_width=True):
            try: add_prediction(code,me,options[selected_prediction]); st.toast("Prediction saved privately!",icon="🔮"); st.rerun()
            except Exception as e: st.error(str(e))
    if room['status']=="finished":
        counts={x['predicted_player_id']:x['n'] for x in votes}
        st.markdown("**Prediction reveal**")
        for p in players:
            st.write(f"{profiles.get(p['id'],{}).get('nickname',p['name'])}: {counts.get(p['id'],0)} prediction(s)")
    else:
        st.caption("Predictions stay hidden until the game is complete.")

with st.expander("⚡ COURT PULSE",expanded=False):
    for item in reactions[:8]:
        age=max(0,int(time.time()-item['created_at']))
        st.markdown(f"<div class='activity-item'>{item['emoji']} <b>{html.escape(item['player_name'])}</b> reacted · {age}s ago</div>",unsafe_allow_html=True)
    if not reactions: st.caption("The court is quiet. Send the first reaction!")

# Chat is visually compact and starts empty in every new game; removed at game completion.
st.divider()
with st.expander("💬 CHAT",expanded=True):
    if room["status"]=="finished":
        st.caption("🧹 Round complete · Chat cleared")
    else:
        st.caption("⚡ Quick messages")
        quick_cols=st.columns(4)
        for qi,qmsg in enumerate(["LOL 😂","No way! 😱","Well played 👏","Suspicious 👀"]):
            with quick_cols[qi]:
                if st.button(qmsg,key=f"quickmsg_{qi}",use_container_width=True):
                    send_chat(code,me,qmsg); st.rerun()
        # Live input writes a short-lived typing heartbeat; stale indicators expire automatically.
        chat_key=f"live_chat_input_{st.session_state.get('chat_input_nonce',0)}"
        chat_text=st.text_input("",max_chars=500,placeholder="💬 Message everyone…",label_visibility="collapsed",key=chat_key)
        set_typing(code,me,bool(chat_text.strip()))
        send_clicked=st.button("➤ SEND",key="live_chat_send",use_container_width=True)
        if send_clicked:
            try:
                send_chat(code,me,chat_text); st.session_state.chat_input_nonce=st.session_state.get('chat_input_nonce',0)+1; set_typing(code,me,False); st.rerun()
            except Exception as e: st.error(str(e))
        typing_names=get_typing(code,me['id'])
        if typing_names:
            st.markdown("<div class='activity-item'>✍️ "+html.escape(', '.join(typing_names))+" typing…</div>",unsafe_allow_html=True)
        chat_items=get_chat(code)
        if chat_items:
            for item in chat_items:
                stamp=time.strftime("%H:%M",time.localtime(item["created_at"]))
                st.markdown(f"""<div class="chat-bubble"><span class="chat-name">{html.escape(item['player_name'])}</span><span class="chat-time">{stamp}</span><div class="chat-text">{html.escape(item['message'])}</div></div>""",unsafe_allow_html=True)
                summaries=message_reaction_summary(code,item['id'])
                if summaries:
                    chips=''.join(f"<span class='msg-react'>{x['emoji']} {x['n']}</span>" for x in summaries)
                    st.markdown(chips,unsafe_allow_html=True)
                rcols=st.columns(6)
                for ri,emoji in enumerate(["😂","❤️","👏","😱","🔥","💀"]):
                    with rcols[ri]:
                        if st.button(emoji,key=f"msgreact_{item['id']}_{ri}",help="React to this message",use_container_width=True):
                            react_to_message(code,me,item['id'],emoji); st.rerun()
        else: st.caption("👋 Be the first to say hello!")

# Detailed log is hidden by default: latest update is always visible above.
with st.expander("📜 HISTORY",expanded=False):
    for ev in events:
        icon,_,_=event_style(ev["message"])
        st.markdown(f"{icon} {html.escape(ev['message'])}")

st.divider()
if room["status"] != "finished":
    st.markdown("### 🏆 FINAL SCORES")
    st.caption("🔒 Hidden until the last character is identified. Character values stay secret during play.")
else:
    st.markdown("### 🏆 FINAL SCORES")
    ranked=sorted(players,key=lambda x:(-final_score(x),x["joined_at"]))
    score_cols=st.columns(2 if len(ranked)>4 else min(4,len(ranked)))
    for rank,p in enumerate(ranked,1):
        with score_cols[(rank-1)%len(score_cols)]:
            penalty=max(0,-int(p.get('points',0)))
            st.markdown(f'''<div class="role-tile"><div style="font-size:12px;color:#c8b994">#{rank} {'· YOU' if p['id']==me['id'] else ''}</div><div style="font-size:16px;font-weight:900;color:#ffe2a0">{html.escape(profiles.get(p['id'],{}).get('nickname') or p['name'])}</div><div style="font-size:20px;font-weight:900;color:#fff">⭐ {final_score(p):,}</div><div class="role-points">−{penalty} timeout points</div></div>''',unsafe_allow_html=True)

if room["status"]=="finished":
    st.markdown("<div class='social-panel'><div style='font-size:22px;font-weight:900;color:#f5d58a'>🏆 COURT CHAMPIONS</div><div style='color:#e7d8ff;font-size:13px'>Final rankings are ready. Take a screenshot and share the victory!</div></div>",unsafe_allow_html=True)
    if ranked:
        if st.session_state.get("celebrated_room") != code:
            st.balloons()
            st.session_state.celebrated_room=code
        st.markdown(f"### 👑 {html.escape(profiles.get(ranked[0]['id'],{}).get('nickname') or ranked[0]['name'])} leads the final scoreboard!")

with st.expander("⚙️ OPTIONS"):
    st.caption("🟢 Live updates every 2 seconds")
    st.caption("🔒 Secret characters stay private")
    if st.button("🏠 LEAVE COURT",use_container_width=True): reset_session(); st.rerun()
