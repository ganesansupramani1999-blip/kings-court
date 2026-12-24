import streamlit as st
import html
from streamlit_autorefresh import st_autorefresh
import sqlite3, secrets, string, hashlib, json, os, time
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
@import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@500;600;700;800&family=Inter:wght@400;500;600;700&display=swap');
.stApp {background:radial-gradient(ellipse at 50% -12%,#4b3718 0%,#17130e 43%,#090909 100%);color:#f7efdc}
.block-container {max-width:980px;padding-top:1.3rem;padding-bottom:3rem}
h1,h2,h3 {font-family:'Cinzel',Georgia,serif!important;color:#f1d38b!important}
.hero {text-align:center;padding:1.1rem 0 1.6rem}
.crown {font-size:56px;color:#f2d58e;text-shadow:0 0 28px #c99a3b}
.brand {font-family:'Cinzel',Georgia,serif;font-size:clamp(2.1rem,7vw,3.7rem);font-weight:800;letter-spacing:5px;color:#f3d995;text-shadow:0 4px 24px #9a6d25}
.sub {letter-spacing:3px;color:#c5b58f;font-size:11px}
.panel {background:linear-gradient(145deg,rgba(49,40,25,.96),rgba(20,18,14,.98));border:1px solid #8c6b32;border-radius:20px;padding:20px;margin:14px 0;box-shadow:0 12px 34px rgba(0,0,0,.28)}
.secret {background:radial-gradient(circle at 50% 10%,#6a4d1c,#21190e 75%);border:1px solid #e1bd68;border-radius:20px;padding:28px;text-align:center;box-shadow:0 0 34px rgba(207,164,76,.13)}
.secret .role {font:clamp(2rem,6vw,2.8rem) 'Cinzel',Georgia,serif;color:#f5dc9d;letter-spacing:3px}
.secret .pts {font-size:21px;color:#fff4d6;font-weight:700}
div.stButton>button {border-radius:12px;border:1px solid #d5ad5b;background:linear-gradient(120deg,#9c7026,#f2d68f);color:#211708;font-weight:800;min-height:2.8rem}
div.stButton>button:hover {border-color:#fff0bd;box-shadow:0 0 18px rgba(230,190,103,.3);color:#130e06}
div[data-testid="stMetric"] {background:#211b12;border:1px solid #69512a;padding:12px;border-radius:14px}
div[data-testid="stTabs"] button {color:#f1d38b}
.activity {background:#19160f;border-left:3px solid #c79b4d;border-radius:8px;padding:10px 14px;margin:7px 0;color:#f0e5c9}
hr {border-color:#5a4727}
footer {visibility:hidden}
</style>
<div class="hero"><div class="crown">♛</div><div class="brand">SRINI'S COURT</div><div class="sub">THE ROYAL SECRET IDENTITY GAME</div></div>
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
        """)
init_db()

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
def show_notice():
    if st.session_state.get("notice"):
        msg,kind=st.session_state.notice
        getattr(st,kind if kind in ("success","error","warning","info") else "info")(msg)

def create_room(name, expected, selected):
    code=''.join(secrets.choice(string.ascii_uppercase+string.digits) for _ in range(6))
    pid=secrets.token_urlsafe(12); token=secrets.token_urlsafe(32)
    with db() as c:
        while c.execute("SELECT 1 FROM rooms WHERE code=?",(code,)).fetchone():
            code=''.join(secrets.choice(string.ascii_uppercase+string.digits) for _ in range(6))
        c.execute("INSERT INTO rooms VALUES(?,?,?,?,?,?,?,?)",
                  (code,expected,json.dumps(selected),"lobby",pid,None,1,time.time()))
        c.execute("INSERT INTO players VALUES(?,?,?,?,?,?,?)",
                  (pid,code,name,token_hash(token),None,0,time.time()))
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
        c.execute("INSERT INTO players VALUES(?,?,?,?,?,?,?)",
                  (pid,code,name,token_hash(token),None,0,time.time()))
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
        # Every new game starts with a completely fresh chat.
        c.execute("DELETE FROM chat_messages WHERE room_code=?",(code,))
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
            "SELECT player_name,message,created_at FROM chat_messages WHERE room_code=? ORDER BY id DESC LIMIT 100",
            (code,)
        ).fetchall()][::-1]

def reset_session():
    for k in ("room","token","notice"): st.session_state.pop(k,None)

show_notice()
if "room" not in st.session_state:
    create_tab, join_tab = st.tabs(["♛ Create a court","⚔ Join a court"])
    with create_tab:
        name=st.text_input("Your name",key="host_name",max_chars=24)
        count=st.selectbox("Number of players",range(1,11),index=4)
        st.caption("Select exactly the same number of unique characters. They will be sorted by points automatically.")
        selected=[]
        cols=st.columns(2)
        for i,(role,pts) in enumerate(CHARS):
            with cols[i%2]:
                if st.checkbox(f"{role} — {pts:,} pts",key=f"char_{role}"):
                    selected.append(role)
        if st.button("♛ Create SRINI'S COURT",use_container_width=True):
            if not clean_name(name): st.error("Enter your name.")
            elif len(selected)!=count: st.error(f"Select exactly {count} characters. You selected {len(selected)}.")
            else:
                create_room(clean_name(name),count,selected)
                st.rerun()
    with join_tab:
        jname=st.text_input("Your name",key="join_name",max_chars=24)
        code=st.text_input("Room code",max_chars=6).strip().upper()
        if st.button("⚔ Enter the court",use_container_width=True):
            try:
                if not clean_name(jname): raise ValueError("Enter your name.")
                join_room(code,clean_name(jname)); st.rerun()
            except Exception as e: st.error(str(e))
    st.stop()

code=st.session_state.room; token=st.session_state.token
data=fetch_state(code,token)
if not data:
    st.error("Your player session is invalid or this room no longer exists.")
    if st.button("Return to home"): reset_session(); st.rerun()
    st.stop()
room,me,players,order,active,target_role,events=data
st.markdown('<div class="panel">',unsafe_allow_html=True)
st.caption("ROOM CODE")
st.markdown(f"## `{code}`")
st.caption(f"Share this code with your friends · {len(players)}/{room['expected']} joined")
st.markdown('</div>',unsafe_allow_html=True)

if room["status"]=="lobby":
    st.subheader("♛ The Royal Court")
    for p in players:
        st.write(("♛ " if p["id"]==room["host_id"] else "• ")+p["name"]+(" (You)" if p["id"]==me["id"] else ""))
    st.caption("Selected character order: "+" → ".join(order))
    if me["id"]==room["host_id"]:
        if st.button("👑 Begin the royal game",use_container_width=True):
            try: start_game(code,me); st.rerun()
            except Exception as e: st.error(str(e))
    else: st.info("Waiting for the room creator to start.")
else:
    st.markdown('<div class="panel secret">',unsafe_allow_html=True)
    st.caption("YOUR SECRET CHARACTER")
    st.markdown(f'<div class="role">{me["role"]}</div><div class="pts">{POINTS[me["role"]]:,} points</div>',unsafe_allow_html=True)
    st.markdown('</div>',unsafe_allow_html=True)
    if room["status"]=="finished":
        st.success("🏆 Game complete! The final selected character was correctly identified.")
    elif active and active["id"]==me["id"]:
        st.success(f"Your turn! Find **{target_role}**.")
        st.caption("Your target is the next selected character in highest-to-lowest point order.")
        if st.button("✋ I am ready — show players",use_container_width=True):
            st.session_state.show_guesses=True
        if st.session_state.get("show_guesses"):
            st.subheader("Who do you think holds "+target_role+"?")
            for p in players:
                if p["id"]!=me["id"]:
                    if st.button("Guess: "+p["name"],key="guess_"+p["id"],use_container_width=True):
                        try:
                            ok,msg=guess(code,me,p["id"]); st.session_state.show_guesses=False
                            set_notice(msg,"success" if ok else "warning"); st.rerun()
                        except Exception as e: st.error(str(e))
    else:
        st.info(f"Waiting for {active['name'] if active else 'the next player'} to guess.")
        st.caption("Keep your character secret. Do not show your screen to other players.")

st.divider()
st.subheader("💬 Live Court Chat")
if room["status"] == "finished":
    st.info("This game's chat history has been deleted. A new game will start with an empty chat.")
else:
    with st.form("court_chat_form", clear_on_submit=True):
        chat_text = st.text_input("Message to all players", max_chars=500, placeholder="Write a message to the court…")
        send_clicked = st.form_submit_button("Send message", use_container_width=True)
    if send_clicked:
        try:
            send_chat(code, me, chat_text)
            st.rerun()
        except Exception as e:
            st.error(str(e))
    chat_items = get_chat(code)
    if chat_items:
        for item in chat_items:
            stamp = time.strftime("%H:%M", time.localtime(item["created_at"]))
            st.markdown(
                f'<div class="activity"><b>{html.escape(item["player_name"])}</b> '
                f'<span style="color:#b9a77f;font-size:11px">{stamp}</span><br>'
                f'{html.escape(item["message"])}</div>',
                unsafe_allow_html=True
            )
    else:
        st.caption("No messages yet. Start the conversation!")

st.divider()
st.subheader("📜 Court Chronicle")
st.caption("Recent public game events. Secret character identities are never shown here.")
if events:
    for ev in events:
        st.markdown(f'<div class="activity">{html.escape(ev["message"])}</div>', unsafe_allow_html=True)
else:
    st.caption("The court is waiting for its first event.")

st.divider()
st.subheader("🏆 Royal leaderboard")
for rank,p in enumerate(sorted(players,key=lambda x:(-x["points"],x["joined_at"])),1):
    cols=st.columns([0.7,3,1.5])
    cols[0].write(f"**{rank}.**")
    cols[1].write(p["name"]+(" *(You)*" if p["id"]==me["id"] else ""))
    cols[2].write(f"**{p['points']:,}**")
st.caption("Only your own secret character is shown to your account. Other players' roles remain private.")
with st.expander("Leave this game"):
    st.warning("Leaving this screen clears your local session. Your player remains in the room until the game ends.")
    if st.button("Return to home"):
        reset_session(); st.rerun()
