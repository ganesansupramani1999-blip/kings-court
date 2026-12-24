import streamlit as st
import sqlite3, secrets, string, hashlib, json, os, time
from pathlib import Path
from contextlib import contextmanager

st.set_page_config(page_title="KING'S COURT", page_icon="♛", layout="centered")
DB_PATH = Path(os.getenv("DB_PATH", "kings_court.db"))
CHARS = [
    ("King", 2000), ("Queen", 1000), ("Minister", 800), ("Soldier", 700),
    ("Postman", 600), ("Milkman", 500), ("Workman", 400), ("Servant", 300),
    ("Police", 100), ("Thief", 0)
]
POINTS = dict(CHARS)

st.markdown("""
<style>
.stApp {background: radial-gradient(ellipse at top, #382b18 0%, #11100e 48%); color:#f8f1df;}
.block-container {max-width:760px;padding-top:2rem}
h1,h2,h3 {font-family:Georgia,serif!important}
.hero {text-align:center;padding:1rem 0 1.5rem}
.crown {font-size:54px;color:#efd38b}
.brand {font-family:Georgia,serif;font-size:clamp(2rem,7vw,3.3rem);letter-spacing:5px;color:#efd38b}
.sub {letter-spacing:3px;color:#b9ad94;font-size:11px}
.panel {background:linear-gradient(145deg,#211e18,#171511);border:1px solid #715a31;border-radius:18px;padding:18px;margin:12px 0}
.secret {background:radial-gradient(circle at 50% 15%,#5b451f,#19150f 72%);border:1px solid #d8b45c;border-radius:16px;padding:22px;text-align:center}
.secret .role {font:32px Georgia,serif;color:#f0d58d;letter-spacing:2px}
.secret .pts {font-size:20px;color:white}
div.stButton>button {border-radius:10px;border:1px solid #b99248;background:linear-gradient(120deg,#b88c36,#f0d58d);color:#21180b;font-weight:800;min-height:2.7rem}
div[data-testid="stMetric"] {background:#171511;border:1px solid #514329;padding:10px;border-radius:10px}
hr {border-color:#514329}
.smallmuted {color:#b9ad94;font-size:12px}
</style>
<div class="hero">
<div class="crown">♛</div>
<div class="brand">KING'S COURT</div>
<div class="sub">SECRET IDENTITY · MULTIPLAYER GAME</div>
</div>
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
        CREATE INDEX IF NOT EXISTS idx_players_room ON players(room_code);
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
    st.session_state.room=code; st.session_state.token=token

def start_game(code, player):
    with db() as c:
        r=room_row(c,code)
        if player["id"]!=r["host_id"]: raise ValueError("Only the room creator can start.")
        players=c.execute("SELECT id FROM players WHERE room_code=? ORDER BY joined_at",(code,)).fetchall()
        if len(players)!=r["expected"]: raise ValueError(f"Waiting for players: {len(players)}/{r['expected']}.")
        if len(players)<2: raise ValueError("At least 2 players are needed for normal gameplay.")
        roles=json.loads(r["selected"])
        secrets.SystemRandom().shuffle(roles)
        for p,role in zip(players,roles):
            c.execute("UPDATE players SET role=? WHERE id=?",(role,p["id"]))
        highest=sorted(roles,key=lambda n:POINTS[n],reverse=True)[0]
        king=c.execute("SELECT id FROM players WHERE room_code=? AND role=?",(code,highest)).fetchone()
        c.execute("UPDATE rooms SET status='active',active_id=?,turn_no=1 WHERE code=?",(king["id"],code))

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
        return r,me,ps,order,active,target_role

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
            else:
                c.execute("UPDATE rooms SET active_id=?,turn_no=turn_no+1 WHERE code=?",(target["id"],code))
            return True, f"Correct! You earned {award:,} points."
        c.execute("UPDATE players SET role=CASE WHEN id=? THEN ? WHEN id=? THEN ? ELSE role END WHERE id IN (?,?)",
                  (active["id"],target["role"],target["id"],active["role"],active["id"],target["id"]))
        c.execute("UPDATE rooms SET active_id=?,turn_no=turn_no+1 WHERE code=?",(target["id"],code))
        return False, f"Incorrect. You and {target['name']} exchanged characters."

def reset_session():
    for k in ("room","token","notice"): st.session_state.pop(k,None)

show_notice()
if "room" not in st.session_state:
    create_tab, join_tab = st.tabs(["♛ Create room","Join room"])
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
        if st.button("Create royal room",use_container_width=True):
            if not clean_name(name): st.error("Enter your name.")
            elif len(selected)!=count: st.error(f"Select exactly {count} characters. You selected {len(selected)}.")
            else:
                create_room(clean_name(name),count,selected)
                st.rerun()
    with join_tab:
        jname=st.text_input("Your name",key="join_name",max_chars=24)
        code=st.text_input("Room code",max_chars=6).strip().upper()
        if st.button("Join game",use_container_width=True):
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
room,me,players,order,active,target_role=data
st.markdown('<div class="panel">',unsafe_allow_html=True)
st.caption("ROOM CODE")
st.markdown(f"## `{code}`")
st.caption(f"Share this code with your friends · {len(players)}/{room['expected']} joined")
st.markdown('</div>',unsafe_allow_html=True)

if room["status"]=="lobby":
    st.subheader("Players in the court")
    for p in players:
        st.write(("♛ " if p["id"]==room["host_id"] else "• ")+p["name"]+(" (You)" if p["id"]==me["id"] else ""))
    st.caption("Selected character order: "+" → ".join(order))
    if me["id"]==room["host_id"]:
        if st.button("Start game",use_container_width=True):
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
st.subheader("Live leaderboard")
for rank,p in enumerate(sorted(players,key=lambda x:(-x["points"],x["joined_at"])),1):
    cols=st.columns([0.7,3,1.5])
    cols[0].write(f"**{rank}.**")
    cols[1].write(p["name"]+(" *(You)*" if p["id"]==me["id"] else ""))
    cols[2].write(f"**{p['points']:,}**")
st.caption("Only your own secret character is shown to your account. Other players' roles remain private.")
if st.button("↻ Refresh game",use_container_width=True):
    st.rerun()
st.caption("For the latest shared status, refresh this page. Streamlit reruns also update after player actions.")
with st.expander("Leave this game"):
    st.warning("Leaving this screen clears your local session. Your player remains in the room until the game ends.")
    if st.button("Return to home"):
        reset_session(); st.rerun()
