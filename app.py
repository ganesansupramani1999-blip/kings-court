import streamlit as st
import html
from streamlit_autorefresh import st_autorefresh
import sqlite3, secrets, string, hashlib, json, os, time, io, wave, math, struct
from pathlib import Path
from contextlib import contextmanager

st.set_page_config(page_title="SRINI'S COURT", page_icon="♛", layout="wide")
st_autorefresh(interval=2000, limit=None, key="srini_court_live_refresh")
DB_PATH = Path(os.getenv("DB_PATH", "kings_court.db"))
CHARS = [
    ("King", 2000), ("Queen", 1000), ("Minister", 800), ("Soldier", 700),
    ("Postman", 600), ("Milkman", 500), ("Workman", 400), ("Servant", 300),
    ("Police", 100), ("Thief", 0)
]
POINTS = dict(CHARS)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@500;600;700;800&family=Inter:wght@400;500;600;700;800&display=swap');
:root{--gold:#f4d58d;--gold2:#bd8733;--ink:#100d0a;--panel:#211a12;--muted:#c8b994}
.stApp{background:radial-gradient(ellipse at 50% -12%,#62451b 0%,#21180f 36%,#090909 100%);color:#f8f0df}
.block-container{max-width:1120px;padding-top:1rem;padding-bottom:2.5rem}
h1,h2,h3{font-family:'Cinzel',Georgia,serif!important;color:var(--gold)!important}
.hero{text-align:center;padding:.35rem 0 1rem}.crown{font-size:42px;color:var(--gold);filter:drop-shadow(0 0 13px #c9953e)}
.brand{font-family:'Cinzel',Georgia,serif;font-size:clamp(2rem,6vw,3.35rem);font-weight:800;letter-spacing:4px;color:#f7dfa5;text-shadow:0 4px 24px #9a6d25}
.sub{letter-spacing:2px;color:#d4c29a;font-size:10px}
.panel{background:linear-gradient(145deg,rgba(53,41,24,.97),rgba(19,16,12,.98));border:1px solid #88672f;border-radius:20px;padding:16px;margin:10px 0;box-shadow:0 12px 34px rgba(0,0,0,.25)}
.secret{background:radial-gradient(circle at 50% 10%,#76531d,#21190e 75%);border:1px solid #e4c16f;border-radius:22px;padding:22px;text-align:center;box-shadow:0 0 30px rgba(207,164,76,.16)}
.secret .role{font:clamp(2rem,6vw,2.7rem) 'Cinzel',Georgia,serif;color:#ffe5a8;letter-spacing:2px}.secret .pts{font-size:20px;color:#fff4d6;font-weight:800}
div.stButton>button{border-radius:14px;border:1px solid #d5ad5b;background:linear-gradient(120deg,#9c7026,#f5d994);color:#211708;font-weight:800;min-height:2.7rem}
div.stButton>button:hover{border-color:#fff0bd;box-shadow:0 0 18px rgba(230,190,103,.3);color:#130e06}
div[data-testid="stMetric"]{background:#211b12;border:1px solid #69512a;padding:12px;border-radius:14px}
div[data-testid="stTabs"] button{color:#f1d38b}
.live-alert{position:sticky;top:0.35rem;z-index:999;background:linear-gradient(110deg,#40280d,#21170d 70%);border:1px solid #e0ad4d;border-left:6px solid #f0bd56;border-radius:18px;padding:15px 17px;margin:10px 0 16px;box-shadow:0 8px 26px #0008}
.live-kicker{font-size:10px;font-weight:900;letter-spacing:2px;color:#e9bd67}.live-title{font-family:'Cinzel',Georgia,serif;font-size:clamp(1.25rem,3vw,1.8rem);font-weight:800;color:#ffe2a0;margin:4px 0}.live-body{color:#f5e8ca;font-size:14px}.live-next{color:#f4d58d;font-weight:800;margin-top:8px}
.player-card{background:linear-gradient(145deg,#2d2418,#17130e);border:1px solid #75582d;border-radius:17px;padding:12px 10px;text-align:center;min-height:132px;box-shadow:0 7px 18px #0005;margin-bottom:8px}
.avatar{width:48px;height:48px;border-radius:50%;margin:0 auto 7px;display:flex;align-items:center;justify-content:center;font-size:24px;background:linear-gradient(145deg,#f3d58e,#8b5d1e);border:2px solid #ffe4a5;color:#211708;font-weight:900}
.player-name{font-weight:800;color:#fff0ce;font-size:14px;overflow-wrap:anywhere}.player-meta{font-size:11px;color:#c8b994;margin-top:4px}.player-tag{display:inline-block;border-radius:20px;padding:3px 8px;margin-top:6px;background:#574019;color:#ffe1a0;font-size:10px;font-weight:800}.player-card.active{border:2px solid #f4ca68;box-shadow:0 0 18px #c18a3655}.player-card.you{background:linear-gradient(145deg,#3a2b13,#21170d)}
.role-tile{background:linear-gradient(145deg,#302314,#17120c);border:1px solid #8b682f;border-radius:15px;padding:12px;text-align:center;min-height:88px}.role-icon{font-size:25px}.role-name{font-weight:800;color:#f7dda4}.role-points{font-size:12px;color:#c8b994}
.chat-bubble{background:#211a12;border:1px solid #594324;border-radius:13px;padding:9px 12px;margin:6px 0}.chat-name{color:#f3d58d;font-weight:800;font-size:12px}.chat-time{color:#a99570;font-size:10px;float:right}.chat-text{color:#f7efdf;font-size:14px;margin-top:3px;overflow-wrap:anywhere}
.small-muted{color:#bfae8a;font-size:12px}hr{border-color:#594526}footer{visibility:hidden}
.social-panel{background:linear-gradient(135deg,rgba(42,29,72,.96),rgba(20,18,35,.98));border:1px solid #8b72c8;border-radius:18px;padding:14px;margin:10px 0}
.social-chip{display:inline-block;background:linear-gradient(120deg,#49336e,#263d69);border:1px solid #8874bd;border-radius:999px;padding:5px 10px;margin:3px;color:#f6edff;font-weight:700;font-size:12px}
.activity-item{background:linear-gradient(110deg,#202a45,#302044);border:1px solid #5e5b91;border-radius:12px;padding:9px 12px;margin:5px 0;color:#f4efff;font-size:13px}
 .float-arena{position:relative;overflow:hidden;min-height:74px;background:linear-gradient(120deg,#1c1831,#26324a);border:1px solid #7664a8;border-radius:16px;padding:10px;margin:8px 0}
.float-emoji{display:inline-block;font-size:30px;margin:0 9px;animation:floatPop 2.8s ease-in-out infinite;filter:drop-shadow(0 4px 8px #0008)}
@keyframes floatPop{0%{transform:translateY(18px) scale(.65);opacity:.2}25%{transform:translateY(-8px) scale(1.12);opacity:1}70%{transform:translateY(-18px) rotate(8deg);opacity:.9}100%{transform:translateY(-35px) scale(.8);opacity:.15}}
.msg-react{display:inline-block;background:#44345f;border:1px solid #8c78ba;border-radius:20px;padding:3px 8px;margin:3px;color:#fff;font-size:12px}
.sound-card{background:linear-gradient(135deg,#27203d,#1a2b42);border:1px solid #7d6bb0;border-radius:14px;padding:10px;text-align:center}
.sticker{display:inline-flex;align-items:center;justify-content:center;background:linear-gradient(145deg,#4b3970,#293b61);border:1px solid #9b83ce;border-radius:14px;padding:10px;margin:4px;font-size:25px;min-width:52px;min-height:52px}
.player-card{background:linear-gradient(145deg,#28223e,#172b3c);border-color:#7664a8}
.player-card.active{border-color:#f4ca68;box-shadow:0 0 20px #c18a3688,0 0 0 2px #4f3c7c}
.role-tile{background:linear-gradient(145deg,#302747,#172b3c);border-color:#7664a8}
.chat-bubble{background:linear-gradient(120deg,#202a45,#302044);border-color:#5e5b91}
.live-alert{background:linear-gradient(110deg,#40280d,#302044 70%);border-color:#e0ad4d}
div[data-testid="stTabs"] button{color:#e7d8ff}
@media(max-width:640px){.block-container{padding-left:.8rem;padding-right:.8rem}.player-card{min-height:122px;padding:9px 5px}.avatar{width:42px;height:42px}}
</style>
<div class="hero"><div class="crown">♛</div><div class="brand">SRINI'S COURT</div><div class="sub">👑 THE ROYAL SECRET IDENTITY GAME 👑</div></div>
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
          active_id TEXT, turn_no INTEGER NOT NULL DEFAULT 1, created_at REAL NOT NULL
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
          accent TEXT NOT NULL DEFAULT '#8b72c8', status TEXT NOT NULL DEFAULT 'Ready'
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
def set_notice(msg, kind="info"):
    st.session_state.notice=(msg,kind)
ROLE_ICONS = {"King":"👑","Queen":"👸","Minister":"🎖️","Soldier":"⚔️","Postman":"📯","Milkman":"🥛","Workman":"🛠️","Servant":"🗝️","Police":"🚔","Thief":"🥷"}
AVATARS = ["🦁","🦊","🐯","🐼","🐺","🦅","🐻","🐸","🐵","🐲"]
def initials(name):
    bits=[x for x in name.split() if x]
    return "".join(x[0].upper() for x in bits[:2]) or "?"
def event_style(message):
    low=message.lower()
    if "wrong guess" in low or "exchange" in low: return "⚡", "CHARACTER EXCHANGE", "#f2bd62"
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
    st.markdown(f'''<div class="live-alert"><div class="live-kicker">{icon} LIVE COURT NOTIFICATION · {title}</div><div class="live-title">{message}</div><div class="live-next">{next_line}</div></div>''', unsafe_allow_html=True)
    # A brief toast is shown once per browser session for each new event; the alert above stays visible.
    seen=st.session_state.get("last_alert_event_id")
    if seen != ev["id"]:
        st.toast(ev["message"], icon=icon)
        st.session_state.last_alert_event_id=ev["id"]
def render_player_cards(players, me, active, host_id, profiles=None):
    st.markdown("### 🧑‍🤝‍🧑 Court Members")
    cols=st.columns(2 if len(players)>4 else min(4,max(1,len(players))))
    for i,p in enumerate(players):
        is_me=p["id"]==me["id"]; is_active=bool(active and p["id"]==active["id"])
        tag="YOUR PROFILE" if is_me else ("👑 HOST" if p["id"]==host_id else ("⚡ PLAYING" if is_active else "IN COURT"))
        if is_me and is_active: tag="⚡ YOUR TURN"
        prof=(profiles or {}).get(p['id'],{})
        avatar=html.escape(prof.get('avatar') or AVATARS[i%len(AVATARS)])
        display_name=html.escape(prof.get('nickname') or p['name'])
        last_seen=prof.get('last_seen') or 0
        online=(time.time()-last_seen)<18
        status_text=html.escape(prof.get('status') or 'Ready')
        role_icon="👑" if p["id"]==host_id else avatar
        accent=html.escape(prof.get('accent') or '#8b72c8')
        card_class="player-card"+(" active" if is_active else "")+(" you" if is_me else "")
        with cols[i%len(cols)]:
            st.markdown(f'''<div class="{card_class}"><div class="avatar" style="border-color:{accent}">{role_icon}</div><div class="player-name">{display_name}{' · YOU' if is_me else ''}</div><div class="player-meta">⭐ {p['points']:,} pts · {'🟢' if online else '⚪'} {status_text}</div><div class="player-tag">{tag}</div></div>''',unsafe_allow_html=True)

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
        c.execute("INSERT INTO rooms VALUES(?,?,?,?,?,?,?,?)",
                  (code,expected,json.dumps(selected),"lobby",pid,None,1,time.time()))
        c.execute("INSERT INTO players(id,room_code,name,token_hash,role,points,joined_at) VALUES(?,?,?,?,?,?,?)",
                  (pid,code,name,token_hash(token),None,0,time.time()))
        c.execute("INSERT INTO profiles(player_id,nickname,avatar) VALUES(?,?,?)",(pid,name,AVATARS[0]))
        c.execute("INSERT INTO events(room_code,turn_no,message,created_at) VALUES(?,?,?,?)",
                  (code,0,f"{name} created the court.",time.time()))
    st.session_state.room=code; st.session_state.token=token

def join_room(code,name):
    token=secrets.token_urlsafe(32); pid=secrets.token_urlsafe(12)
    with db() as c:
        r=room_row(c,code)
        if not r: raise ValueError("Room code not found.")
        if r["status"]!="lobby": raise ValueError("This game has already started.")
        count=c.execute("SELECT COUNT(*) n FROM players WHERE room_code=?",(code,)).fetchone()["n"]
        if count>=r["expected"]: raise ValueError("This room is full.")
        c.execute("INSERT INTO players(id,room_code,name,token_hash,role,points,joined_at) VALUES(?,?,?,?,?,?,?)",
                  (pid,code,name,token_hash(token),None,0,time.time()))
        c.execute("INSERT INTO profiles(player_id,nickname,avatar) VALUES(?,?,?)",(pid,name,AVATARS[len(c.execute("SELECT id FROM players WHERE room_code=?",(code,)).fetchall())-1]))
        c.execute("INSERT INTO events(room_code,turn_no,message,created_at) VALUES(?,?,?,?)",
                  (code,0,f"{name} joined the court.",time.time()))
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
            c.execute("UPDATE players SET role=? WHERE id=?",(role,p["id"]))
        highest=sorted(roles,key=lambda n:POINTS[n],reverse=True)[0]
        king=c.execute("SELECT id FROM players WHERE room_code=? AND role=?",(code,highest)).fetchone()
        c.execute("UPDATE rooms SET status='active',active_id=?,turn_no=1 WHERE code=?",(king["id"],code))
        king_name=c.execute("SELECT name FROM players WHERE id=?",(king["id"],)).fetchone()["name"]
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
        if target["role"]==wanted:
            award=POINTS[active["role"]]
            c.execute("UPDATE players SET points=points+? WHERE id=?",(award,active["id"]))
            if wanted==order[-1]:
                c.execute("UPDATE rooms SET status='finished',active_id=NULL,turn_no=turn_no+1 WHERE code=?",(code,))
                # Chat belongs only to the current game and is erased at completion.
                c.execute("DELETE FROM chat_messages WHERE room_code=?",(code,))
                c.execute("DELETE FROM reactions WHERE room_code=?",(code,))
                c.execute("DELETE FROM room_stickers WHERE room_code=?",(code,))
                c.execute("DELETE FROM chat_reactions WHERE room_code=?",(code,))
                c.execute("DELETE FROM typing_presence WHERE room_code=?",(code,))
                c.execute("DELETE FROM sound_events WHERE room_code=?",(code,))
                event=f"Correct guess! {active['name']} identified {target['name']} and earned {award:,} points. The court is complete."
            else:
                c.execute("UPDATE rooms SET active_id=?,turn_no=turn_no+1 WHERE code=?",(target["id"],code))
                event=f"Correct guess! {active['name']} identified {target['name']} and earned {award:,} points. {target['name']} is next."
            c.execute("INSERT INTO events(room_code,turn_no,message,created_at) VALUES(?,?,?,?)",
                      (code,r["turn_no"]+1,event,time.time()))
            return True, f"Correct! You earned {award:,} points."
        c.execute("UPDATE players SET role=CASE WHEN id=? THEN ? WHEN id=? THEN ? ELSE role END WHERE id IN (?,?)",
                  (active["id"],target["role"],target["id"],active["role"],active["id"],target["id"]))
        c.execute("UPDATE rooms SET active_id=?,turn_no=turn_no+1 WHERE code=?",(target["id"],code))
        event=f"Wrong guess by {active['name']}. Character exchange: {active['name']} ↔ {target['name']}. {target['name']} takes the turn."
        c.execute("INSERT INTO events(room_code,turn_no,message,created_at) VALUES(?,?,?,?)",
                  (code,r["turn_no"]+1,event,time.time()))
        return False, f"Incorrect. You and {target['name']} exchanged characters."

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

def update_profile(player, nickname, avatar, accent, status):
    nickname=" ".join(nickname.strip().split())[:20] or player['name']
    with db() as c:
        c.execute("INSERT OR REPLACE INTO profiles(player_id,nickname,avatar,accent,status) VALUES(?,?,?,?,?)",(player['id'],nickname,avatar,accent,status))

def add_reaction(code, player, emoji, target_player_id=None):
    with db() as c:
        c.execute("INSERT INTO reactions(room_code,player_id,player_name,emoji,created_at,target_player_id) VALUES(?,?,?,?,?,?)",(code,player['id'],player['name'],emoji,time.time(),target_player_id))

def react_to_message(code, player, message_id, emoji):
    with db() as c:
        exists=c.execute("SELECT 1 FROM chat_messages WHERE id=? AND room_code=?",(message_id,code)).fetchone()
        if exists:
            c.execute("INSERT OR IGNORE INTO chat_reactions(message_id,room_code,player_id,player_name,emoji,created_at) VALUES(?,?,?,?,?,?)",(message_id,code,player['id'],player['name'],emoji,time.time()))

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

def add_prediction(code, player, predicted):
    if predicted==player['id']:
        raise ValueError("Choose another player for your prediction.")
    with db() as c:
        c.execute("INSERT OR REPLACE INTO predictions(room_code,player_id,predicted_player_id,created_at) VALUES(?,?,?,?)",(code,player['id'],predicted,time.time()))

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
    if room["status"]=="finished":
        st.markdown('<div class="live-alert"><div class="live-title">🏆 COURT COMPLETE!</div><div class="live-body">The final character was correctly identified.</div></div>',unsafe_allow_html=True)
    elif active and active["id"]==me["id"]:
        st.markdown(f"### 🎯 YOUR TURN · Find {ROLE_ICONS.get(target_role,'🎭')} **{target_role}**")
        st.caption("Choose the player you think holds this character.")
        if st.button("👀 SHOW PLAYERS TO GUESS",use_container_width=True): st.session_state.show_guesses=True
        if st.session_state.get("show_guesses"):
            guess_cols=st.columns(2 if len(players)>4 else min(3,max(1,len(players)-1)))
            ix=0
            for p in players:
                if p["id"]!=me["id"]:
                    with guess_cols[ix%len(guess_cols)]:
                        if st.button(f"🎭 {p['name']}",key="guess_"+p["id"],use_container_width=True):
                            try:
                                ok,msg=guess(code,me,p["id"]); st.session_state.show_guesses=False
                                st.rerun()
                            except Exception as e: st.error(str(e))
                    ix+=1
    else:
        st.markdown(f"<div class='panel' style='text-align:center'><div style='font-size:28px'>⏳</div><b style='color:#f4d58d'>WAITING FOR {html.escape(active['name'] if active else 'NEXT PLAYER').upper()}</b><div class='small-muted'>Your turn will appear here automatically.</div></div>",unsafe_allow_html=True)

# Social layer: these interactions never affect character assignments or points.
reactions,stickers,votes=social_state(code)
st.divider()
with st.expander("🎨 PROFILE STUDIO",expanded=False):
    current=profiles.get(me['id'],{})
    with st.form("profile_form"):
        nick=st.text_input("Public nickname",value=current.get('nickname') or me['name'],max_chars=20)
        avatar=st.selectbox("Choose your avatar",AVATARS,index=AVATARS.index(current.get('avatar')) if current.get('avatar') in AVATARS else 0)
        palette={"Royal gold":"#d9ad53","Electric violet":"#9b7bea","Ocean blue":"#55a9d6","Rose pink":"#e47da8","Emerald":"#58bd91","Sunset orange":"#ed9956"}
        accent_name=st.selectbox("Profile colour",list(palette),index=next((i for i,k in enumerate(palette) if palette[k]==current.get('accent')),0))
        status=st.selectbox("Your status",["Ready","😂 Laughing","👀 Watching","🤔 Confused","⚡ Excited","😴 AFK"],index=["Ready","😂 Laughing","👀 Watching","🤔 Confused","⚡ Excited","😴 AFK"].index(current.get('status','Ready')) if current.get('status','Ready') in ["Ready","😂 Laughing","👀 Watching","🤔 Confused","⚡ Excited","😴 AFK"] else 0)
        save_profile=st.form_submit_button("✨ SAVE PROFILE",use_container_width=True)
    if save_profile:
        update_profile(me,nick,avatar,palette[accent_name],status); st.toast("Profile updated!",icon="🎨"); st.rerun()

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

with st.expander("🎺 ROYAL SOUNDSTAGE · SHARED SOUNDBOARD",expanded=False):
    st.caption("Play a cue to announce it to the whole court. Each player sees the shared cue and can play its sound locally.")
    sounds={"fanfare":"👑 Royal fanfare","drum":"🥁 Suspense drums","correct":"🎯 Correct guess","wrong":"⚡ Character exchange","cheer":"🎉 Victory cheer","bell":"🔔 Court bell"}
    sound_cols=st.columns(3)
    for i,(sound_key,label) in enumerate(sounds.items()):
        with sound_cols[i%3]:
            st.markdown(f"<div class='sound-card'>{label}</div>",unsafe_allow_html=True)
            if st.button("▶ PLAY TO COURT",key=f"sound_{sound_key}",use_container_width=True,disabled=room['status']=='finished'):
                publish_sound(code,me,sound_key); st.toast(f"{label} sent to the court",icon="🎺"); st.rerun()
    sound_events=get_sound_events(code)
    if sound_events:
        st.markdown("**🔊 Latest shared cues**")
        for cue in sound_events[:5]:
            st.write(f"{sounds.get(cue['sound_key'],cue['sound_key'])} · {html.escape(cue['player_name'])} · {time.strftime('%H:%M:%S',time.localtime(cue['created_at']))}")
        cue=sound_events[0]
        if st.button("🔊 PLAY LATEST CUE HERE",key=f"play_latest_{cue['id']}"):
            st.session_state.play_sound_event=cue['id']
        if st.session_state.get('play_sound_event')==cue['id']:
            cue_map={"fanfare":(880,.32),"drum":(180,.42),"correct":(990,.18),"wrong":(260,.28),"cheer":(740,.5),"bell":(1200,.16)}
            freq,duration=cue_map.get(cue['sound_key'],(660,.2))
            st.audio(make_tone(freq,duration),format="audio/wav")
    else:
        st.caption("The soundstage is waiting for its first cue.")

with st.expander("🧩 STICKER WALL · COURT DOODLES",expanded=False):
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

with st.expander("🔮 FRIENDLY WINNER PREDICTION",expanded=False):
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

with st.expander("📰 LIVE COURT PULSE",expanded=False):
    for item in reactions[:8]:
        age=max(0,int(time.time()-item['created_at']))
        st.markdown(f"<div class='activity-item'>{item['emoji']} <b>{html.escape(item['player_name'])}</b> reacted · {age}s ago</div>",unsafe_allow_html=True)
    if not reactions: st.caption("The court is quiet. Send the first reaction!")

# Chat is visually compact and starts empty in every new game; removed at game completion.
st.divider()
with st.expander("💬 LIVE COURT CHAT",expanded=True):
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
with st.expander("📜 Match history",expanded=False):
    for ev in events:
        icon,_,_=event_style(ev["message"])
        st.markdown(f"{icon} {html.escape(ev['message'])}")

st.divider()
st.markdown("### 🏆 SCOREBOARD")
ranked=sorted(players,key=lambda x:(-x["points"],x["joined_at"]))
score_cols=st.columns(2 if len(ranked)>4 else min(4,len(ranked)))
for rank,p in enumerate(ranked,1):
    with score_cols[(rank-1)%len(score_cols)]:
        st.markdown(f'''<div class="role-tile"><div style="font-size:12px;color:#c8b994">#{rank} {'· YOU' if p['id']==me['id'] else ''}</div><div style="font-size:16px;font-weight:900;color:#ffe2a0">{html.escape(profiles.get(p['id'],{}).get('nickname') or p['name'])}</div><div style="font-size:20px;font-weight:900;color:#fff">⭐ {p['points']:,}</div></div>''',unsafe_allow_html=True)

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
