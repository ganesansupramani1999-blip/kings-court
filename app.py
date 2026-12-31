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
@import url('https://fonts.googleapis.com/css2?family=Nunito:wght@500;600;700;800;900&family=Cinzel:wght@700;800&display=swap');
.stApp{background:linear-gradient(145deg,#f4f7fb,#fff8e9);color:#172033;font-family:Nunito,sans-serif}
.block-container{max-width:1180px;padding-top:.6rem;padding-bottom:2rem}
h1,h2,h3{color:#14233d!important;font-weight:900!important}.hero{text-align:center;padding:8px}.crown{font-size:38px;color:#a66b00}.brand{font:800 clamp(1.8rem,5vw,3rem) Cinzel,serif;letter-spacing:2px;color:#17365d}.sub{color:#334155;font-weight:800;letter-spacing:1.5px;font-size:12px}
.panel,.secret,.social-panel,.activity-item,.float-arena,.timer-wrap,.court-stage,.role-tile,.chat-bubble{background:#fff;border:1px solid #cbd5e1;border-radius:16px;padding:14px;margin:8px 0;color:#172033;box-shadow:0 4px 14px #17203312}
.secret{text-align:center;background:#fff8e6;border:2px solid #d6a43a}.secret .role{font:800 clamp(2rem,6vw,2.8rem) Cinzel,serif;color:#17365d}.secret .pts{font-size:20px;color:#8a4b00;font-weight:900}
div.stButton>button{background:#17365d;color:#fff;border:1px solid #102947;border-radius:12px;font-weight:900;min-height:44px;font-size:15px}div.stButton>button:hover{background:#24558c;color:#fff;border-color:#24558c}
[data-testid="stMetric"]{background:#fff;border:1px solid #cbd5e1;border-radius:12px;padding:10px}input,textarea,[data-baseweb="select"]>div{color:#172033!important;background:#fff!important}label,[data-testid="stWidgetLabel"]{color:#172033!important;font-weight:800!important} [data-testid="stTabs"] button{color:#17365d!important;font-weight:900!important}
.live-alert{background:#fff1cc;border:2px solid #d6a43a;border-left:7px solid #b45309;border-radius:14px;padding:12px;margin:8px 0}.live-kicker{font-size:12px;font-weight:900;color:#7c2d12}.live-title{font-size:20px;font-weight:900;color:#172033}.live-body,.live-next{color:#263449;font-weight:700}.player-card{background:#fff;border:1px solid #b9c6d5;border-radius:16px;padding:12px;text-align:center;min-height:130px;margin-bottom:8px}.player-card.active{border:3px solid #d18a00;background:#fff4d6;box-shadow:0 0 0 3px #f5d58b}.player-card.you{background:#eef6ff}.avatar{width:52px;height:52px;border-radius:50%;margin:0 auto 6px;display:flex;align-items:center;justify-content:center;font-size:27px;background:#e7effa;border:3px solid #d6a43a;overflow:hidden}.avatar img{width:100%;height:100%;object-fit:cover}.player-name{font-weight:900;color:#14233d;font-size:16px}.player-meta{font-size:12px;color:#334155;font-weight:700}.player-tag{display:inline-block;border-radius:20px;padding:4px 9px;margin-top:6px;background:#dceafe;color:#17365d;font-size:11px;font-weight:900}
.role-tile{text-align:center;min-height:85px}.role-icon{font-size:25px}.role-name{font-weight:900;color:#17365d}.role-points{font-size:12px;color:#334155;font-weight:700}.chat-bubble{padding:9px 12px}.chat-name{color:#8a4b00;font-weight:900}.chat-time{color:#475569;font-size:11px;float:right}.chat-text{color:#172033;font-size:15px;font-weight:600;overflow-wrap:anywhere}.small-muted{color:#334155;font-size:13px;font-weight:700}.social-chip,.msg-react{display:inline-block;background:#eaf1fb;border:1px solid #b8c8dd;border-radius:20px;padding:4px 8px;margin:3px;color:#17365d;font-weight:800}.court-stage{background:#edf4fb}.court-ring{border:2px dashed #b4c5d8;border-radius:18px;padding:10px}.guess-arena{background:#eaf2fb;border:2px solid #9bb5d1;border-radius:18px;padding:15px;margin:10px 0}.guess-heading{font-size:24px;font-weight:900;text-align:center;color:#17365d}.guess-sub{text-align:center;color:#334155;font-weight:800}.timer-number{font-size:32px;font-weight:900;color:#17365d;text-align:center}.timer-track{height:9px;background:#dce4ee;border-radius:20px;overflow:hidden}.timer-fill{height:100%;background:#16834a}.timer-danger .timer-number{color:#b91c1c}.mini-card{background:#fff;border:1px solid #b9c6d5;border-radius:14px;padding:12px;color:#172033}
@media(max-width:640px){.block-container{padding-left:.6rem;padding-right:.6rem}.player-card{min-height:116px;padding:8px 4px}.player-name{font-size:14px}.brand{letter-spacing:1px}}
</style>
<div class="hero"><div class="crown">♛</div><div class="brand">SRINI'S COURT</div><div class="sub">PLAY · GUESS · CELEBRATE</div></div>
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
          active_id TEXT, turn_no INTEGER NOT NULL DEFAULT 1, round_no INTEGER NOT NULL DEFAULT 1, created_at REAL NOT NULL, turn_started_at REAL NOT NULL DEFAULT 0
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
        CREATE TABLE IF NOT EXISTS round_results(
          room_code TEXT NOT NULL REFERENCES rooms(code) ON DELETE CASCADE,
          round_no INTEGER NOT NULL, player_id TEXT NOT NULL REFERENCES players(id) ON DELETE CASCADE,
          player_name TEXT NOT NULL, final_role TEXT NOT NULL, character_points INTEGER NOT NULL,
          timeout_deductions INTEGER NOT NULL, final_score INTEGER NOT NULL, completed_at REAL NOT NULL,
          PRIMARY KEY(room_code,round_no,player_id)
        );
        CREATE INDEX IF NOT EXISTS idx_round_results_room ON round_results(room_code,round_no);
        CREATE TABLE IF NOT EXISTS puzzle_usage(room_code TEXT NOT NULL, round_no INTEGER NOT NULL, puzzle_id INTEGER NOT NULL, PRIMARY KEY(room_code,round_no,puzzle_id));
        CREATE TABLE IF NOT EXISTS player_puzzle_usage(room_code TEXT NOT NULL, round_no INTEGER NOT NULL, player_id TEXT NOT NULL, uses INTEGER NOT NULL DEFAULT 0, PRIMARY KEY(room_code,round_no,player_id));
        CREATE TABLE IF NOT EXISTS active_puzzles(room_code TEXT PRIMARY KEY, round_no INTEGER NOT NULL, turn_no INTEGER NOT NULL, player_id TEXT NOT NULL, puzzle_id INTEGER NOT NULL, started_at REAL NOT NULL, deadline REAL NOT NULL, status TEXT NOT NULL, shortlist_json TEXT NOT NULL DEFAULT '[]');
        """)
        # Safe schema migration for presence on older project databases.
        cols=[x['name'] for x in c.execute("PRAGMA table_info(players)").fetchall()]
        if 'last_seen' not in cols:
            c.execute("ALTER TABLE players ADD COLUMN last_seen REAL NOT NULL DEFAULT 0")
        room_cols=[x['name'] for x in c.execute("PRAGMA table_info(rooms)").fetchall()]
        if 'turn_started_at' not in room_cols: c.execute("ALTER TABLE rooms ADD COLUMN turn_started_at REAL NOT NULL DEFAULT 0")
        if 'round_no' not in room_cols: c.execute("ALTER TABLE rooms ADD COLUMN round_no INTEGER NOT NULL DEFAULT 1")
        if 'timeout_penalized_turn' not in room_cols: c.execute("ALTER TABLE rooms ADD COLUMN timeout_penalized_turn INTEGER NOT NULL DEFAULT 0")
        if 'swap_king_id' not in room_cols: c.execute("ALTER TABLE rooms ADD COLUMN swap_king_id TEXT")
        if 'swap_used' not in room_cols: c.execute("ALTER TABLE rooms ADD COLUMN swap_used INTEGER NOT NULL DEFAULT 0")
        if 'target_role_override' not in room_cols: c.execute("ALTER TABLE rooms ADD COLUMN target_role_override TEXT")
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

PUZZLES = [('Number series: 3, 7, 13, 21, ?', '31', 'Medium'), ('Number series: 4, 8, 14, 22, ?', '32', 'Medium'), ('Number series: 5, 9, 15, 23, ?', '33', 'Medium'), ('Number series: 6, 10, 16, 24, ?', '34', 'Medium'), ('Number series: 7, 11, 17, 25, ?', '35', 'Medium'), ('Number series: 8, 12, 18, 26, ?', '36', 'Medium'), ('Number series: 9, 13, 19, 27, ?', '37', 'Medium'), ('Number series: 10, 14, 20, 28, ?', '38', 'Medium'), ('Number series: 11, 15, 21, 29, ?', '39', 'Medium'), ('Number series: 12, 16, 22, 30, ?', '40', 'Medium'), ('Number series: 13, 17, 23, 31, ?', '41', 'Medium'), ('Number series: 14, 18, 24, 32, ?', '42', 'Medium'), ('Number series: 15, 19, 25, 33, ?', '43', 'Medium'), ('Number series: 16, 20, 26, 34, ?', '44', 'Medium'), ('Number series: 17, 21, 27, 35, ?', '45', 'Medium'), ('Number series: 18, 22, 28, 36, ?', '46', 'Medium'), ('Number series: 19, 23, 29, 37, ?', '47', 'Medium'), ('Number series: 20, 24, 30, 38, ?', '48', 'Medium'), ('Number series: 21, 25, 31, 39, ?', '49', 'Medium'), ('Number series: 22, 26, 32, 40, ?', '50', 'Medium'), ('Number series: 23, 27, 33, 41, ?', '51', 'Medium'), ('Number series: 24, 28, 34, 42, ?', '52', 'Medium'), ('Number series: 25, 29, 35, 43, ?', '53', 'Medium'), ('Number series: 26, 30, 36, 44, ?', '54', 'Medium'), ('Number series: 27, 31, 37, 45, ?', '55', 'Medium'), ('Number series: 28, 32, 38, 46, ?', '56', 'Medium'), ('Number series: 29, 33, 39, 47, ?', '57', 'Medium'), ('Number series: 30, 34, 40, 48, ?', '58', 'Medium'), ('Number series: 31, 35, 41, 49, ?', '59', 'Medium'), ('Number series: 32, 36, 42, 50, ?', '60', 'Medium'), ('A basket contains 4 red marbles and 8 blue marbles. How many marbles are there?', '12', 'Medium'), ('A basket contains 5 red marbles and 9 blue marbles. How many marbles are there?', '14', 'Medium'), ('A basket contains 6 red marbles and 10 blue marbles. How many marbles are there?', '16', 'Medium'), ('A basket contains 7 red marbles and 11 blue marbles. How many marbles are there?', '18', 'Medium'), ('A basket contains 8 red marbles and 12 blue marbles. How many marbles are there?', '20', 'Medium'), ('A basket contains 9 red marbles and 13 blue marbles. How many marbles are there?', '22', 'Medium'), ('A basket contains 10 red marbles and 14 blue marbles. How many marbles are there?', '24', 'Medium'), ('A basket contains 11 red marbles and 15 blue marbles. How many marbles are there?', '26', 'Medium'), ('A basket contains 12 red marbles and 16 blue marbles. How many marbles are there?', '28', 'Medium'), ('A basket contains 13 red marbles and 17 blue marbles. How many marbles are there?', '30', 'Medium'), ('A basket contains 14 red marbles and 18 blue marbles. How many marbles are there?', '32', 'Medium'), ('A basket contains 15 red marbles and 19 blue marbles. How many marbles are there?', '34', 'Medium'), ('A basket contains 16 red marbles and 20 blue marbles. How many marbles are there?', '36', 'Medium'), ('A basket contains 17 red marbles and 21 blue marbles. How many marbles are there?', '38', 'Medium'), ('A basket contains 18 red marbles and 22 blue marbles. How many marbles are there?', '40', 'Medium'), ('A basket contains 19 red marbles and 23 blue marbles. How many marbles are there?', '42', 'Medium'), ('A basket contains 20 red marbles and 24 blue marbles. How many marbles are there?', '44', 'Medium'), ('A basket contains 21 red marbles and 25 blue marbles. How many marbles are there?', '46', 'Medium'), ('A basket contains 22 red marbles and 26 blue marbles. How many marbles are there?', '48', 'Medium'), ('A basket contains 23 red marbles and 27 blue marbles. How many marbles are there?', '50', 'Medium'), ('A basket contains 24 red marbles and 28 blue marbles. How many marbles are there?', '52', 'Medium'), ('A basket contains 25 red marbles and 29 blue marbles. How many marbles are there?', '54', 'Medium'), ('A basket contains 26 red marbles and 30 blue marbles. How many marbles are there?', '56', 'Medium'), ('A basket contains 27 red marbles and 31 blue marbles. How many marbles are there?', '58', 'Medium'), ('A basket contains 28 red marbles and 32 blue marbles. How many marbles are there?', '60', 'Medium'), ('What has keys but cannot open locks?', 'piano', 'Medium'), ('What gets wetter as it dries?', 'towel', 'Difficult'), ('What has a face and two hands but no arms or legs?', 'clock', 'Medium'), ('What has many teeth but cannot bite?', 'comb', 'Difficult'), ('What has a neck but no head?', 'bottle', 'Medium'), ('What can travel around the world while staying in one corner?', 'stamp', 'Difficult'), ('What has one eye but cannot see?', 'needle', 'Medium'), ('What goes up but never comes down?', 'age', 'Difficult'), ('What has cities but no houses, rivers but no water?', 'map', 'Medium'), ('What belongs to you but others use it more?', 'name', 'Difficult'), ('What has words but never speaks?', 'book', 'Medium'), ('What has a ring but no finger?', 'telephone', 'Difficult'), ('What can you catch but not throw?', 'cold', 'Medium'), ('What has legs but does not walk?', 'table', 'Difficult'), ('What has a thumb and four fingers but is not alive?', 'glove', 'Medium'), ('What has a spine but no bones?', 'book', 'Difficult'), ('What has a bottom at the top?', 'leg', 'Medium'), ('What has an endless supply of letters but starts empty?', 'mailbox', 'Difficult'), ('What breaks when you say its name?', 'silence', 'Medium'), ('What is always coming but never arrives?', 'tomorrow', 'Difficult'), ('If 3 cats catch 3 mice in 3 minutes, how long for 1 cat to catch 1 mouse?', '3 minutes', 'Difficult'), ('A farmer has 17 sheep. All but 9 run away. How many remain?', '9', 'Difficult'), ('Which is heavier: 1 kg of iron or 1 kg of cotton?', 'same', 'Difficult'), ('There are 5 apples. You take 2. How many do you have?', '2', 'Difficult'), ('What comes once in a minute, twice in a moment, never in a thousand years?', 'm', 'Difficult'), ('A rooster lays an egg on a roof. Which side does it roll?', "roosters don't lay eggs", 'Difficult'), ('How many months have 28 days?', '12', 'Difficult'), ('What number becomes smaller when turned upside down?', '9', 'Difficult'), ('If you pass the person in second place, what place are you in?', 'second', 'Difficult'), ('What is the next letter: J, F, M, A, M, J, J, A, ?', 's', 'Difficult'), ('A plane crashes on a border. Where do they bury survivors?', "they don't bury survivors", 'Difficult'), ('Two fathers and two sons share 3 mangoes, each gets one. How?', 'grandfather father son', 'Difficult'), ('What is the smallest positive number divisible by 2, 3 and 5?', '30', 'Difficult'), ('A clock strikes 6 in 5 seconds. How long to strike 12?', '11 seconds', 'Difficult'), ('If 10 machines make 10 toys in 10 minutes, how long for 1 machine to make 1 toy?', '10 minutes', 'Difficult'), ('You have 12 eggs, break 2, cook 2, eat 2. How many remain?', '10', 'Difficult'), ('What is the next number: 1, 4, 9, 16, ?', '25', 'Difficult'), ('What is the next number: 2, 6, 12, 20, ?', '30', 'Difficult'), ('What is the next number: 3, 6, 12, 24, ?', '48', 'Difficult'), ('What is the next number: 1, 1, 2, 3, 5, 8, ?', '13', 'Difficult'), ('கால்கள் இல்லை, ஆனாலும் ஓடிக்கொண்டே இருப்பேன். நான் யார்? (I run without legs.)', 'நீர்', 'Medium'), ('கண் ஒன்று உண்டு, ஆனால் பார்க்க முடியாது. நான் யார்?', 'ஊசி', 'Difficult'), ('பல் நிறைய உண்டு, கடிக்க முடியாது. நான் யார்?', 'சீப்பு', 'Medium'), ('கை உண்டு, தட்ட முடியாது. நான் யார்?', 'கடிகாரம்', 'Difficult'), ('தலைவும் வாலும் உண்டு, உடல் இல்லை. நான் யார்?', 'நாணயம்', 'Medium'), ('வீடு உண்டு, கதவு இல்லை; உள்ளே முத்துக்கள். நான் யார்?', 'மாதுளை', 'Difficult'), ('வெட்டினால் அழுவேன்; நான் யார்?', 'வெங்காயம்', 'Medium'), ('எப்போதும் மேலே போவேன், கீழே வரமாட்டேன். நான் யார்?', 'வயது', 'Difficult'), ('நனைந்ததை உலர்த்தும்போது நான் நனைவேன். நான் யார்?', 'துண்டு', 'Medium'), ('வாய் இல்லை, ஆனாலும் பதில் சொல்வேன். நான் யார்?', 'எதிரொலி', 'Difficult'), ('பற்கள் உண்டு, சாப்பிடாது; நான் யார்?', 'சீப்பு', 'Medium'), ('காலையில் நான்கு கால், மதியம் இரண்டு கால், மாலையில் மூன்று கால். யார்?', 'மனிதன்', 'Difficult'), ('கையில் பிடிக்கலாம், ஆனால் எறிய முடியாதது என்ன?', 'சளி', 'Medium'), ('நீ எடுத்தால் பின்னால் விட்டுச் செல்வது என்ன?', 'காலடித்தடம்', 'Difficult'), ('எல்லோருக்கும் சொந்தம், ஆனால் பிறர் அதிகம் பயன்படுத்துவது என்ன?', 'பெயர்', 'Medium'), ('திறக்க சாவி வேண்டும்; ஆனால் பூட்டு இல்லை. அது என்ன?', 'பியானோ', 'Difficult'), ('தண்ணீர் குடிக்காது, ஆனாலும் தண்ணீரில் வாழும். அது என்ன?', 'மீன்', 'Medium'), ('எப்போதும் வருகிறது, ஆனால் ஒருபோதும் வராது. அது என்ன?', 'நாளை', 'Difficult'), ('உடம்பு இல்லை, நிழல் உண்டு. அது என்ன?', 'மேகம்', 'Medium'), ('சத்தம் செய்யாமல் உடையும் ஒன்று?', 'வாக்குறுதி', 'Difficult'), ('Remember the sequence RED, BLUE, GREEN. Which colour is second?', 'blue', 'Medium'), ('Remember 4, 1, 7, 3. Which number is third?', '7', 'Medium'), ('Remember SUN, MOON, STAR, CLOUD. Which word is last?', 'cloud', 'Medium'), ('Remember 8, 2, 5, 9. Which number is first?', '8', 'Medium'), ('Remember CAT, DOG, COW. Which word is in the middle?', 'dog', 'Medium'), ('Remember 6, 2, 9, 4, 1. Which number is fourth?', '4', 'Medium'), ('Remember PINK, BLACK, WHITE, GREEN. Which colour is third?', 'white', 'Medium'), ('Remember 3, 8, 1, 6, 5. Which number is second?', '8', 'Medium'), ('Remember APPLE, MANGO, GRAPE, LEMON. Which fruit is first?', 'apple', 'Medium'), ('Remember 9, 7, 2, 4, 8. Which number is last?', '8', 'Medium'), ('Remember CIRCLE, SQUARE, TRIANGLE. Which shape is second?', 'square', 'Medium'), ('Remember 5, 0, 2, 7, 3. Which number is third?', '2', 'Medium'), ('Remember EAST, WEST, NORTH, SOUTH. Which direction is last?', 'south', 'Medium'), ('Remember 1, 3, 5, 7, 9. Which number is fourth?', '7', 'Medium'), ('Remember TEA, COFFEE, MILK, JUICE. Which drink is second?', 'coffee', 'Medium')]
def norm_answer(value):
    value=" ".join(str(value).strip().lower().replace("’","'").split())
    return value.strip(" .!?")

def puzzle_state(code, round_no, player_id):
    with db() as c:
        row=c.execute("SELECT uses FROM player_puzzle_usage WHERE room_code=? AND round_no=? AND player_id=?",(code,round_no,player_id)).fetchone()
        active=c.execute("SELECT * FROM active_puzzles WHERE room_code=?",(code,)).fetchone()
        return (row['uses'] if row else 0), (dict(active) if active else None)

def begin_puzzle(code, me, room, active, target_role):
    with db() as c:
        c.execute("BEGIN IMMEDIATE")
        r=room_row(c,code)
        if r['status']!='active' or r['active_id']!=me['id']: raise ValueError('Only the active player can start a puzzle.')
        used=c.execute("SELECT uses FROM player_puzzle_usage WHERE room_code=? AND round_no=? AND player_id=?",(code,r['round_no'],me['id'])).fetchone()
        uses=used['uses'] if used else 0
        if uses>=5: raise ValueError('You have used all 5 puzzles this round.')
        old=c.execute("SELECT * FROM active_puzzles WHERE room_code=?",(code,)).fetchone()
        if old and old['round_no']==r['round_no'] and old['turn_no']==r['turn_no'] and old['player_id']==me['id']:
            raise ValueError('You have already used a puzzle this turn.')
        already={x['puzzle_id'] for x in c.execute("SELECT puzzle_id FROM puzzle_usage WHERE room_code=? AND round_no=?",(code,r['round_no'])).fetchall()}
        options=[i for i in range(len(PUZZLES)) if i not in already]
        if not options: raise ValueError('No unused puzzles remain this round.')
        pid=secrets.choice(options); question,answer,difficulty=PUZZLES[pid]
        c.execute("INSERT INTO puzzle_usage(room_code,round_no,puzzle_id) VALUES(?,?,?)",(code,r['round_no'],pid))
        c.execute("INSERT INTO player_puzzle_usage(room_code,round_no,player_id,uses) VALUES(?,?,?,1) ON CONFLICT(room_code,round_no,player_id) DO UPDATE SET uses=uses+1",(code,r['round_no'],me['id']))
        duration=30 if difficulty=='Difficult' else 20
        c.execute("INSERT OR REPLACE INTO active_puzzles(room_code,round_no,turn_no,player_id,puzzle_id,started_at,deadline,status,shortlist_json) VALUES(?,?,?,?,?,?,?,?,?)",(code,r['round_no'],r['turn_no'],me['id'],pid,time.time(),time.time()+duration,'open','[]'))
        c.execute("INSERT INTO events(room_code,turn_no,message,created_at) VALUES(?,?,?,?)",(code,r['turn_no'],f"{me['name']} is attempting a private {difficulty.lower()} puzzle.",time.time()))
        return {'question':question,'answer':answer,'difficulty':difficulty,'duration':duration,'uses':uses+1}

def submit_puzzle(code, me, answer, players, target_role):
    with db() as c:
        c.execute("BEGIN IMMEDIATE")
        r=room_row(c,code); a=c.execute("SELECT * FROM active_puzzles WHERE room_code=?",(code,)).fetchone()
        if not a or a['status']!='open' or a['player_id']!=me['id'] or a['turn_no']!=r['turn_no']: raise ValueError('No active puzzle for this turn.')
        q,correct,diff=PUZZLES[a['puzzle_id']]
        if time.time()>a['deadline']:
            c.execute("UPDATE active_puzzles SET status='failed' WHERE room_code=?",(code,)); c.execute("INSERT INTO events(room_code,turn_no,message,created_at) VALUES(?,?,?,?)",(code,r['turn_no'],f"{me['name']} ran out of puzzle time. Full player list remains available.",time.time())); return False,[]
        aliases={'நீர்':['neer','water'],'ஊசி':['oosi','needle'],'சீப்பு':['seeppu','comb'],'கடிகாரம்':['kadikaram','clock'],'நாணயம்':['nanayam','coin'],'மாதுளை':['mathulai','pomegranate'],'வெங்காயம்':['vengayam','onion'],'வயது':['vayathu','age'],'துண்டு':['thundu','towel'],'எதிரொலி':['ethiroli','echo'],'மனிதன்':['manithan','human'],'சளி':['cold'],'காலடித்தடம்':['footsteps'],'பெயர்':['peyar','name'],'பியானோ':['piano'],'மீன்':['meen','fish'],'நாளை':['naalai','tomorrow'],'மேகம்':['megam','cloud'],'வாக்குறுதி':['promise']}
        valid_answers=[correct]+aliases.get(correct,[])
        if norm_answer(answer) not in [norm_answer(x) for x in valid_answers]:
            c.execute("UPDATE active_puzzles SET status='failed' WHERE room_code=?",(code,)); c.execute("INSERT INTO events(room_code,turn_no,message,created_at) VALUES(?,?,?,?)",(code,r['turn_no'],f"{me['name']} did not solve the puzzle. Full player list remains available.",time.time())); return False,[]
        holder=next((p for p in players if p.get('role')==target_role),None)
        if not holder: raise ValueError('Target holder unavailable; try again.')
        others=[p['id'] for p in players if p['id']!=me['id'] and p['id']!=holder['id']]
        secrets.SystemRandom().shuffle(others); count=(len(players)+1)//2
        shortlist=[holder['id']]+others[:max(0,count-1)]; secrets.SystemRandom().shuffle(shortlist)
        c.execute("UPDATE active_puzzles SET status='solved',shortlist_json=? WHERE room_code=?",(json.dumps(shortlist),code))
        c.execute("INSERT INTO events(room_code,turn_no,message,created_at) VALUES(?,?,?,?)",(code,r['turn_no'],f"{me['name']} solved the private puzzle and unlocked a shortlist.",time.time()))
        return True,shortlist

def expire_active_puzzle(code, round_no, turn_no):
    with db() as c:
        c.execute("BEGIN IMMEDIATE")
        row=c.execute("SELECT * FROM active_puzzles WHERE room_code=?",(code,)).fetchone()
        if row and row['round_no']==round_no and row['turn_no']==turn_no and row['status']=='open' and time.time()>=row['deadline']:
            c.execute("UPDATE active_puzzles SET status='failed' WHERE room_code=?",(code,))
            room=room_row(c,code)
            player=c.execute("SELECT name FROM players WHERE id=?",(row['player_id'],)).fetchone()
            if room and player:
                c.execute("INSERT INTO events(room_code,turn_no,message,created_at) VALUES(?,?,?,?)",(code,turn_no,f"{player['name']} ran out of puzzle time. Full eligible player list is available.",time.time()))
            return True
    return False

def get_active_puzzle(code):
    with db() as c:
        row=c.execute("SELECT * FROM active_puzzles WHERE room_code=?",(code,)).fetchone()
        return dict(row) if row else None

def swap_all_cards(code, me):
    with db() as c:
        c.execute("BEGIN IMMEDIATE")
        r=room_row(c,code)
        if r['status']!='active' or r.get('swap_king_id')!=me['id']:
            raise ValueError('Only the King who correctly found the Queen can use this reward.')
        if r.get('swap_used'):
            raise ValueError('Swap All Cards has already been used this round.')
        active=c.execute("SELECT id,role,name FROM players WHERE id=? AND room_code=?",(r['active_id'],code)).fetchone()
        if not active: raise ValueError('Current active player not found.')
        order=ordered(r)
        existing_target=r.get('target_role_override')
        if not existing_target:
            idx=order.index(active['role'])
            if idx+1>=len(order): raise ValueError('There is no remaining character to find.')
            existing_target=order[idx+1]
        ps=c.execute("SELECT id,role FROM players WHERE room_code=? ORDER BY joined_at",(code,)).fetchall()
        # Keep the current active player's own character card untouched; shuffle every other card.
        other=[x for x in ps if x['id']!=r['active_id']]
        roles=[x['role'] for x in other]
        original_roles=list(roles)
        if len(roles)>1:
            for _ in range(30):
                secrets.SystemRandom().shuffle(roles)
                if roles!=original_roles: break
            if roles==original_roles:
                roles=roles[1:]+roles[:1]
        for person,role in zip(other,roles):
            c.execute("UPDATE players SET role=? WHERE id=?",(role,person['id']))
        # Keep active player identity, active character and target sequence unchanged.
        c.execute("UPDATE rooms SET swap_used=1,target_role_override=? WHERE code=?",(existing_target,code))
        actor=c.execute("SELECT name FROM players WHERE id=?",(me['id'],)).fetchone()['name']
        c.execute("INSERT INTO events(room_code,turn_no,message,created_at) VALUES(?,?,?,?)",(code,r['turn_no'],f"{actor} activated SWAP ALL CARDS! Every other player's character card was redistributed; the active player's card and turn stayed unchanged.",time.time()))
        c.execute("INSERT INTO sound_events(room_code,player_id,player_name,sound_key,created_at) VALUES(?,?,?,?,?)",(code,me['id'],actor,'fanfare',time.time()))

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
        if not r: raise ValueError("Court not found.")
        if player["id"]!=r["host_id"]: raise ValueError("Only the room creator can start the round.")
        if r["status"] not in ("lobby","finished"): raise ValueError("The current round is still in progress.")
        players=c.execute("SELECT id FROM players WHERE room_code=? ORDER BY joined_at",(code,)).fetchall()
        if len(players)!=r["expected"]: raise ValueError(f"Waiting for players: {len(players)}/{r['expected']}.")
        if len(players)<2: raise ValueError("At least 2 players are needed for normal gameplay.")
        next_round=int(r.get("round_no",1))+(1 if r["status"]=="finished" else 0)
        if next_round>5: raise ValueError("All 5 rounds are complete. The final leaderboard is ready.")
        c.execute("DELETE FROM active_puzzles WHERE room_code=?",(code,))
        c.execute("DELETE FROM chat_messages WHERE room_code=?",(code,))
        c.execute("DELETE FROM reactions WHERE room_code=?",(code,))
        c.execute("DELETE FROM chat_reactions WHERE room_code=?",(code,))
        c.execute("DELETE FROM typing_presence WHERE room_code=?",(code,))
        c.execute("DELETE FROM sound_events WHERE room_code=?",(code,))
        roles=json.loads(r["selected"]); secrets.SystemRandom().shuffle(roles)
        for p,role in zip(players,roles): c.execute("UPDATE players SET role=?,points=0 WHERE id=?",(role,p["id"]))
        highest=sorted(roles,key=lambda n:POINTS[n],reverse=True)[0]
        king=c.execute("SELECT id FROM players WHERE room_code=? AND role=?",(code,highest)).fetchone()
        c.execute("UPDATE rooms SET status='active',active_id=?,turn_no=1,round_no=?,turn_started_at=?,timeout_penalized_turn=0,swap_king_id=NULL,swap_used=0,target_role_override=NULL WHERE code=?",(king["id"],next_round,time.time(),code))
        king_name=c.execute("SELECT name FROM players WHERE id=?",(king["id"],)).fetchone()["name"]
        c.execute("INSERT INTO sound_events(room_code,player_id,player_name,sound_key,created_at) VALUES(?,?,?,?,?)",(code,player['id'],player['name'],'fanfare',time.time()))
        c.execute("INSERT INTO events(room_code,turn_no,message,created_at) VALUES(?,?,?,?)",(code,1,f"Round {next_round} has begun! {king_name} holds the highest character and starts.",time.time()))

def fetch_state(code, token):
    with db() as c:
        r=room_row(c,code)
        if not r: return None
        me=my_player(c,code,token)
        if not me: return None
        ps=[dict(x) for x in c.execute("SELECT * FROM players WHERE room_code=? ORDER BY joined_at",(code,)).fetchall()]
        order=ordered(r)
        active=next((p for p in ps if p["id"]==r["active_id"]),None)
        target_role=r.get("target_role_override")
        if r["status"]=="active" and active and not target_role and active["role"] in order:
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
        ap=c.execute("SELECT * FROM active_puzzles WHERE room_code=?",(code,)).fetchone()
        if ap and ap['round_no']==r['round_no'] and ap['turn_no']==r['turn_no'] and ap['player_id']==me['id']:
            if ap['status']=='open': raise ValueError("Finish your puzzle before making the official guess.")
            if ap['status']=='solved' and target_id not in json.loads(ap['shortlist_json']):
                raise ValueError("After a solved puzzle, choose only from your revealed shortlist.")
        order=ordered(r); ix=order.index(active["role"])
        wanted=r.get("target_role_override") or (order[ix+1] if ix+1<len(order) else None)
        if not wanted: raise ValueError("No next character.")
        remaining=set([wanted]) if r.get("target_role_override") else set(order[ix+1:])
        if target.get("role") not in remaining:
            raise ValueError("That player holds a character already passed in this round. Choose from the remaining court.")
        if target["role"]==wanted:
            # Correct identification advances the game only. Final points come from the final held character.
            if wanted==order[-1]:
                round_no=int(r.get("round_no",1)); completed_at=time.time()
                for member in ps:
                    character_points=POINTS.get(member.get("role"),0)
                    deductions=max(0,-int(member.get("points",0)))
                    c.execute("INSERT OR REPLACE INTO round_results(room_code,round_no,player_id,player_name,final_role,character_points,timeout_deductions,final_score,completed_at) VALUES(?,?,?,?,?,?,?,?,?)",(code,round_no,member["id"],member["name"],member["role"],character_points,deductions,character_points-deductions,completed_at))
                c.execute("UPDATE rooms SET status='finished',active_id=NULL,turn_no=turn_no+1,target_role_override=NULL WHERE code=?",(code,))
                # Chat belongs only to the current game and is erased at completion.
                c.execute("DELETE FROM active_puzzles WHERE room_code=?",(code,))
                c.execute("DELETE FROM chat_messages WHERE room_code=?",(code,))
                c.execute("DELETE FROM reactions WHERE room_code=?",(code,))
                c.execute("DELETE FROM chat_reactions WHERE room_code=?",(code,))
                c.execute("DELETE FROM typing_presence WHERE room_code=?",(code,))
                c.execute("DELETE FROM sound_events WHERE room_code=?",(code,))
                event=f"Correct guess! {active['name']} identified {target['name']}. The court is complete."
            else:
                if active.get('role')=='King' and wanted=='Queen':
                    c.execute("UPDATE rooms SET swap_king_id=?,target_role_override=NULL,active_id=?,turn_no=turn_no+1,turn_started_at=? WHERE code=?",(active['id'],target["id"],time.time(),code))
                    event=f"Correct guess! {active['name']} identified {target['name']} as Queen and unlocked the one-time Swap All Cards reward. {target['name']} is next."
                else:
                    c.execute("UPDATE rooms SET target_role_override=NULL,active_id=?,turn_no=turn_no+1,turn_started_at=? WHERE code=?",(target["id"],time.time(),code))
                    event=f"Correct guess! {active['name']} identified {target['name']}. {target['name']} is next."
            c.execute("INSERT INTO events(room_code,turn_no,message,created_at) VALUES(?,?,?,?)",
                      (code,r["turn_no"]+1,event,time.time()))
            c.execute("INSERT INTO sound_events(room_code,player_id,player_name,sound_key,created_at) VALUES(?,?,?,?,?)",(code,me['id'],me['name'],'correct' if wanted!=order[-1] else 'cheer',time.time()))
            return True, "Correct identification! Your final score depends on the character you hold when the court ends."
        c.execute("UPDATE players SET role=CASE WHEN id=? THEN ? WHEN id=? THEN ? ELSE role END WHERE id IN (?,?)",
                  (active["id"],target["role"],target["id"],active["role"],active["id"],target["id"]))
        c.execute("UPDATE rooms SET active_id=?,turn_no=turn_no+1,turn_started_at=?,target_role_override=NULL WHERE code=?",(target["id"],time.time(),code))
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

def get_round_history(code):
    with db() as c:
        rounds=c.execute("SELECT round_no,MAX(completed_at) completed_at FROM round_results WHERE room_code=? GROUP BY round_no ORDER BY round_no DESC",(code,)).fetchall()
        return [{"round_no":row["round_no"],"completed_at":row["completed_at"],"results":[dict(x) for x in c.execute("SELECT * FROM round_results WHERE room_code=? AND round_no=? ORDER BY final_score DESC,player_name",(code,row["round_no"])).fetchall()]} for row in rounds]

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

def social_state(code):
    with db() as c:
        return [dict(x) for x in c.execute("SELECT * FROM reactions WHERE room_code=? ORDER BY id DESC LIMIT 18",(code,)).fetchall()]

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
    st.caption(f"👥 {len(players)} / {room['expected']} players  ·  🏁 ROUND {room.get('round_no',1)}")
with head2:
    st.markdown(f"<div style='text-align:right;color:#17365d;font-weight:900;padding-top:10px'> {'🟢 LIVE' if room['status']=='active' else ('🏆 FINISHED' if room['status']=='finished' else '🕯️ LOBBY')}</div>",unsafe_allow_html=True)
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
    st.markdown(f'''<div class="secret"><div style="font-size:12px;letter-spacing:2px;color:#334155">🔐 YOUR SECRET CHARACTER</div><div class="role">{ROLE_ICONS.get(me['role'],'🎭')} {html.escape(me['role'])}</div><div class="pts">⭐ {POINTS[me['role']]:,} POINTS</div></div>''',unsafe_allow_html=True)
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
        st.markdown('<div class="live-alert"><div class="live-title">🏆 ROUND COMPLETE!</div><div class="live-body">Final scores are calculated from each player’s final character, less any 5-point timeout deductions.</div></div>',unsafe_allow_html=True)
    else:
        st.markdown(f"<div class='guess-arena'><div class='guess-heading'>👑 THE ROYAL GUESS ARENA</div><div class='guess-sub'>⚡ LIVE · {html.escape(active['name'] if active else 'COURT')} IS MAKING THE OFFICIAL GUESS</div></div>",unsafe_allow_html=True)
        if target_role:
            st.markdown(f"<div class='panel' style='text-align:center;border:2px solid #d6a43a'><div style='font-size:13px;font-weight:900;color:#334155'>PUBLIC TARGET · EVERY PLAYER CAN SEE</div><div style='font-size:25px;font-weight:900;color:#17365d'>{ROLE_ICONS.get(target_role,'🎭')} FIND {html.escape(target_role.upper())}</div><div style='font-size:13px;color:#334155'>The character holder remains secret.</div></div>",unsafe_allow_html=True)
        expire_active_puzzle(code,room['round_no'],room['turn_no'])
        current_puzzle=get_active_puzzle(code)
        if current_puzzle and current_puzzle['round_no']==room['round_no'] and current_puzzle['turn_no']==room['turn_no'] and current_puzzle['player_id']!=me['id']:
            st.info(f"🧩 {active['name']} is using a private puzzle. The question and answer are hidden from the court.")
        if active and active["id"]==me["id"]:
            st.markdown(f"### 🎯 {ROLE_ICONS.get(target_role,'🎭')} Find {target_role}")
            st.caption("Choose one player. This remains the only official guess and follows your original rules.")
            used_count, puzzle_row=puzzle_state(code,room['round_no'],me['id'])
            st.markdown(f"**Puzzle left this turn:** {'0 / 1' if puzzle_row and puzzle_row['turn_no']==room['turn_no'] and puzzle_row['player_id']==me['id'] else '1 / 1'}  ·  **Round puzzle left:** {max(0,5-used_count)} / 5")
            if not (puzzle_row and puzzle_row['turn_no']==room['turn_no'] and puzzle_row['player_id']==me['id']):
                if st.button('🧩 PLAY PUZZLE',key=f"puzzle_start_{room['round_no']}_{room['turn_no']}",disabled=used_count>=5,use_container_width=True):
                    try:
                        info=begin_puzzle(code,me,room,active,target_role); st.session_state['puzzle_notice']=info; st.rerun()
                    except Exception as e: st.error(str(e))
            ap=get_active_puzzle(code)
            if ap and ap['round_no']==room['round_no'] and ap['turn_no']==room['turn_no'] and ap['player_id']==me['id']:
                q,a,diff=PUZZLES[ap['puzzle_id']]
                if ap['status']=='open':
                    left=max(0,int(ap['deadline']-time.time()))
                    elapsed=time.time()-ap['started_at']
                    if q.startswith('Remember the sequence '):
                        sequence=q[len('Remember the sequence '):].split('. Which',1)[0]
                        prompt='Which item is requested in the question? '+q.split('. ',1)[1]
                        puzzle_text=(f"MEMORISE: {sequence}" if elapsed<4 else f"MEMORY QUESTION: {prompt}")
                    else:
                        puzzle_text=q
                    st.markdown(f"<div class='panel'><b>PRIVATE {diff.upper()} PUZZLE · {left}s</b><div style='font-size:18px;font-weight:900;color:#17365d'>{html.escape(puzzle_text)}</div><div class='small-muted'>Only you can see this question. Other players only see that you are solving a puzzle.</div></div>",unsafe_allow_html=True)
                    ans=st.text_input('Your puzzle answer',key=f"puzzle_answer_{room['round_no']}_{room['turn_no']}")
                    if st.button('SUBMIT PUZZLE ANSWER',key=f"puzzle_submit_{room['turn_no']}"):
                        try:
                            ok,short=submit_puzzle(code,me,ans,players,target_role)
                            st.session_state['puzzle_result']=(ok,short); st.rerun()
                        except Exception as e: st.error(str(e))
                    if left==0:
                        submit_puzzle(code,me,'__timeout__',players,target_role); st.rerun()
                elif ap['status']=='solved':
                    st.success('Puzzle solved! You may guess only from this shortlist.')
                else: st.warning('Puzzle not solved. You may guess from the full eligible player list.')
            guess_cols=st.columns(2 if len(players)>4 else min(3,max(1,len(players)-1)))
            ix=0
            remaining_roles=set([target_role]) if room.get('target_role_override') else set(order[order.index(active["role"])+1:])
            ap=get_active_puzzle(code)
            ap_matches=bool(ap and ap['round_no']==room['round_no'] and ap['turn_no']==room['turn_no'] and ap['player_id']==me['id'])
            shortlist=json.loads(ap['shortlist_json']) if ap_matches and ap['status']=='solved' else None
            puzzle_still_open=ap_matches and ap['status']=='open'
            if puzzle_still_open:
                st.info('🧩 Solve the puzzle or let its timer expire before making your official guess.')
            else:
                for p in players:
                    if p["id"]!=me["id"] and p.get("role") in remaining_roles and (shortlist is None or p['id'] in shortlist):
                        prof=profiles.get(p['id'],{})
                        label=(prof.get('avatar') or '🎭')+'  '+(prof.get('nickname') or p['name'])
                        with guess_cols[ix%len(guess_cols)]:
                            if st.button(label,key="guess_"+p["id"],use_container_width=True):
                                try: guess(code,me,p["id"]); st.rerun()
                                except Exception as e: st.error(str(e))
                        ix+=1
        elif active:
            st.markdown(f"<div class='panel' style='text-align:center'><div style='font-size:28px'>⏳</div><b style='color:#17365d'>WAITING FOR {html.escape(active['name']).upper()}</b><div class='small-muted'>Watch the court and follow live updates while the active player decides.</div></div>",unsafe_allow_html=True)

# The King reward remains available to its owner at any point in the round, not only on their turn.
if room['status']=='active' and room.get('swap_king_id')==me['id']:
    if room.get('swap_used'):
        st.info('👑 Your King reward has already been used this round.')
    else:
        st.warning('👑 KING REWARD UNLOCKED · You may shuffle all character cards once, at any time this round.')
        if st.button('🔀 SWAP ALL CARDS',key=f"swap_all_{room['round_no']}",use_container_width=True):
            try:
                swap_all_cards(code,me)
                st.success('All character cards shuffled. The active player and required target are unchanged.')
                st.rerun()
            except Exception as e: st.error(str(e))

# Social layer: these interactions never affect character assignments or points.
reactions=social_state(code)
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
    st.markdown("<div class='social-panel'><b>⚡ REACTION ARENA · FLOATING EMOJIS</b><br><span style='color:#334155;font-size:12px'>Your reactions pop up for everyone. Tag a court member with a personal wave.</span></div>",unsafe_allow_html=True)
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
with db() as c:
    cumulative_rows=c.execute("SELECT player_id,SUM(final_score) AS total FROM round_results WHERE room_code=? GROUP BY player_id",(code,)).fetchall()
cumulative={x['player_id']:x['total'] for x in cumulative_rows}
if cumulative:
    st.markdown('### 📊 CUMULATIVE SCORE · COMPLETED ROUNDS')
    standing=sorted(players,key=lambda p:(-cumulative.get(p['id'],0),p['joined_at']))
    st.dataframe([{'Rank':i,'Player':profiles.get(p['id'],{}).get('nickname') or p['name'],'Total points':cumulative.get(p['id'],0)} for i,p in enumerate(standing,1)],hide_index=True,use_container_width=True)
if room["status"] != "finished":
    st.markdown("### 🏆 FINAL SCORES")
    st.caption("🔒 Hidden until the last character is identified. Character values stay secret during play.")
else:
    st.markdown("### 🏆 FINAL SCORES")
    with db() as c:
        totals={x['player_id']:x['total'] for x in c.execute("SELECT player_id,SUM(final_score) total FROM round_results WHERE room_code=? GROUP BY player_id",(code,)).fetchall()}
    ranked=sorted(players,key=lambda x:(-totals.get(x['id'],0),x["joined_at"]))
    score_cols=st.columns(2 if len(ranked)>4 else min(4,len(ranked)))
    for rank,p in enumerate(ranked,1):
        with score_cols[(rank-1)%len(score_cols)]:
            penalty=max(0,-int(p.get('points',0)))
            st.markdown(f'''<div class="role-tile"><div style="font-size:12px;color:#334155">#{rank} {'· YOU' if p['id']==me['id'] else ''}</div><div style="font-size:16px;font-weight:900;color:#17365d">{html.escape(profiles.get(p['id'],{}).get('nickname') or p['name'])}</div><div style="font-size:20px;font-weight:900;color:#17365d">⭐ {totals.get(p['id'],0):,} TOTAL</div><div class="role-points">This round: {final_score(p):,} · −{penalty} timeout</div></div>''',unsafe_allow_html=True)

if room["status"]=="finished":
    st.markdown("<div class='social-panel'><div style='font-size:22px;font-weight:900;color:#17365d'>🏆 COURT CHAMPIONS</div><div style='color:#334155;font-size:13px'>Final rankings are ready. Take a screenshot and share the victory!</div></div>",unsafe_allow_html=True)
    if ranked:
        if st.session_state.get("celebrated_room") != code:
            st.balloons()
            st.session_state.celebrated_room=code
        st.markdown(f"### 👑 {html.escape(profiles.get(ranked[0]['id'],{}).get('nickname') or ranked[0]['name'])} leads the final scoreboard!")

    if int(room.get('round_no',1)) < 5:
        if me["id"]==room["host_id"]:
            st.markdown(f"<div class='social-panel'><b>🏰 SAME COURT · ROUND {int(room.get('round_no',1))+1} OF 5</b><div>Round scores reset; cumulative totals are preserved.</div></div>",unsafe_allow_html=True)
            if st.button("🔄 START NEXT ROUND",key=f"next_round_{room.get('round_no',1)}",use_container_width=True):
                try: start_game(code,me); st.rerun()
                except Exception as e: st.error(str(e))
        else: st.info("⏳ Waiting for the host to start the next round. Stay in this court!")
    else:
        st.success('🏆 All 5 rounds are complete. Final cumulative leaderboard shown above.')

history=get_round_history(code)
if history:
    with st.expander("📚 ROUND HISTORY",expanded=False):
        for record in history:
            st.markdown(f"**ROUND {record['round_no']}**")
            for rank,item in enumerate(record["results"],1):
                st.markdown(f"{rank}. **{html.escape(item['player_name'])}** — {item['final_score']:,} pts · {html.escape(item['final_role'])} · −{item['timeout_deductions']} timeout")

with st.expander("⚙️ OPTIONS"):
    st.caption("🟢 Live updates every 2 seconds")
    st.caption("🔒 Secret characters stay private")
    if st.button("🏠 LEAVE COURT",use_container_width=True): reset_session(); st.rerun()
