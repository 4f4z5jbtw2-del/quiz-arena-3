import streamlit as st
import requests
import random
import string
import json
import time
import uuid
from datetime import datetime, timezone
from streamlit_autorefresh import st_autorefresh

# ============================================================
# NEXORA // SECRET HEADQUARTERS
# Streamlit + Supabase REST API
# Compatible with the existing tables:
# players, games, game_players, questions, game_answers
# ============================================================

st.set_page_config(
    page_title="NEXORA | Secret Headquarters",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ------------------------- CONFIG ----------------------------

try:
    SUPABASE_URL = st.secrets["SUPABASE_URL"].strip().rstrip("/")
    SUPABASE_KEY = st.secrets["SUPABASE_KEY"].strip()
except Exception:
    st.error("Configuration Supabase introuvable. Vérifie SUPABASE_URL et SUPABASE_KEY dans Secrets.")
    st.stop()

if "/rest/v1" in SUPABASE_URL:
    st.error("SUPABASE_URL doit être l'URL du projet, par exemple https://xxxx.supabase.co")
    st.stop()

API = SUPABASE_URL + "/rest/v1"
HEADERS = {
    "apikey": SUPABASE_KEY,
    "Authorization": "Bearer " + SUPABASE_KEY,
    "Content-Type": "application/json",
    "Prefer": "return=representation",
}

TIME_LIMIT = 15
MULTI_QUESTION_COUNT = 10
POLL_INTERVAL_MS = 500

def _request(method, table, params=None, payload=None):
    response = requests.request(
        method,
        f"{API}/{table}",
        headers=HEADERS,
        params=params or {},
        json=payload,
        timeout=20,
    )
    if not response.ok:
        raise RuntimeError(
            f"Supabase {method} {table} ({response.status_code}): {response.text}"
        )
    return response.json() if response.text else []

def db_get(table, params=None):
    return _request("GET", table, params=params)

def db_post(table, payload):
    return _request("POST", table, payload=payload)

def db_patch(table, params, payload):
    return _request("PATCH", table, params=params, payload=payload)

# ------------------------- STYLE -----------------------------

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@400;500;600;700;800;900&family=DM+Mono:wght@400;500&family=Inter:wght@400;500;600;700;800&display=swap');

:root {
  --bg:#080b0e; --panel:#111820; --panel2:#151f28; --line:#293844;
  --text:#e8edf0; --muted:#91a1ac; --amber:#e7a84b; --amber2:#ffc66e;
  --cyan:#63d6df; --green:#77d6a4; --red:#e77b70;
}
html, body, [class*="css"] {font-family:Inter, sans-serif;}
.stApp {
  color:var(--text);
  background:
    radial-gradient(ellipse at 50% -18%, rgba(52,91,105,.24), transparent 44%),
    radial-gradient(ellipse at 95% 78%, rgba(117,73,35,.12), transparent 30%),
    linear-gradient(145deg,#070a0d 0%,#10171d 52%,#090d11 100%);
}
.stApp:before {
  content:""; position:fixed; inset:0; pointer-events:none; z-index:0; opacity:.17;
  background-image:linear-gradient(rgba(145,180,194,.08) 1px,transparent 1px),
                   linear-gradient(90deg,rgba(145,180,194,.08) 1px,transparent 1px);
  background-size:48px 48px;
  mask-image:linear-gradient(to bottom,black,transparent 90%);
}
.block-container {max-width:1450px;padding-top:1.2rem;padding-bottom:3rem;}
header[data-testid="stHeader"] {background:transparent;}
footer {visibility:hidden;}
#MainMenu {visibility:hidden;}
h1,h2,h3 {font-family:'Barlow Condensed',sans-serif!important;letter-spacing:.055em;text-transform:uppercase;}
h1 {font-size:clamp(2.6rem,6vw,5.6rem)!important;font-weight:900!important;}
h2 {font-size:2rem!important;font-weight:800!important;}
h3 {font-size:1.35rem!important;font-weight:700!important;}
p, label, .stMarkdown {color:var(--text);}
small,.stCaption {color:var(--muted)!important;}
hr {border-color:#293844;}
[data-testid="stMetric"] {
  background:linear-gradient(145deg,#17232b,#0e151b);
  border:1px solid #344550;border-radius:12px;padding:15px;
}
[data-testid="stMetricLabel"] {color:#9eafb8!important;}
[data-testid="stMetricValue"] {color:var(--amber2)!important;font-family:'DM Mono',monospace;}
.stTextInput input,.stNumberInput input {
  background:#0b1116!important;color:#edf4f6!important;
  border:1px solid #40515c!important;border-radius:7px!important;
}
.stTextInput input:focus {border-color:var(--cyan)!important;box-shadow:0 0 0 1px #63d6df55!important;}
div.stButton>button {
  min-height:46px;width:100%;border-radius:7px;
  border:1px solid #8e6938;color:#fff4df;font-weight:800;
  letter-spacing:.075em;text-transform:uppercase;
  background:linear-gradient(105deg,#8b5a27,#bd813a 52%,#79532c);
  box-shadow:0 5px 18px #0007,inset 0 1px #ffffff30;
  transition:all .16s ease;
}
div.stButton>button:hover {
  border-color:#ffd28a;color:white;transform:translateY(-1px);
  box-shadow:0 0 0 1px #e7a84b44,0 8px 24px #0009;
}
div.stButton>button:disabled {opacity:.45;}
.stRadio [role="radiogroup"] {gap:9px;}
.stRadio [role="radio"] {
  background:#101920;border:1px solid #344550;border-radius:8px;
  padding:12px 14px;transition:border-color .15s ease;
}
.stRadio [role="radio"]:hover {border-color:var(--cyan);}
.stProgress>div>div>div>div {background:linear-gradient(90deg,#63d6df,#e7a84b);}
[data-testid="stAlert"] {border-radius:8px;}
[data-testid="stSidebar"] {background:#0b1116;}
div[data-testid="stExpander"] {border:1px solid #344550;border-radius:9px;}
.hq-topline {
 display:flex;justify-content:space-between;align-items:center;gap:12px;
 border-top:1px solid #43515a;border-bottom:1px solid #43515a;
 padding:9px 2px;margin:4px 0 18px;color:#91a1ac;
 font-family:'DM Mono',monospace;font-size:10px;letter-spacing:.16em;
}
.hq-brand {font-family:'Barlow Condensed',sans-serif;font-size:19px;font-weight:900;letter-spacing:.22em;color:#f0c17a;}
.hero {
 position:relative;overflow:hidden;border:1px solid #59636a;border-radius:12px;
 min-height:300px;padding:42px 38px;margin:8px 0 24px;
 background:
  linear-gradient(90deg,rgba(5,9,12,.96) 0%,rgba(7,13,17,.83) 53%,rgba(8,13,17,.38) 100%),
  repeating-linear-gradient(90deg,transparent 0 68px,rgba(210,225,230,.045) 69px 70px),
  radial-gradient(ellipse at 78% 40%,#31505a 0%,#182a32 25%,#10171c 62%,#080c10 100%);
 box-shadow:0 22px 65px #0009,inset 0 0 65px #0008;
}
.hero:before {
 content:"";position:absolute;right:5%;top:12%;width:250px;height:250px;border-radius:50%;
 border:1px solid #9eb4bb33;box-shadow:0 0 0 22px #9eb4bb08,0 0 0 50px #9eb4bb06,0 0 65px #63d6df18;
}
.hero:after {
 content:"";position:absolute;right:calc(5% + 124px);top:calc(12% + 124px);
 width:2px;height:2px;border-radius:50%;background:#c9e6e9;box-shadow:0 0 18px 8px #63d6df66;
}
.hero-kicker {font:11px 'DM Mono',monospace;letter-spacing:.28em;color:#a6bac2;}
.hero h1 {margin:12px 0 0!important;color:#f3d6a5!important;text-shadow:0 4px 24px #000;font-size:clamp(54px,8vw,100px)!important;letter-spacing:.17em!important;}
.hero-sub {font:600 12px 'DM Mono',monospace;letter-spacing:.23em;color:#b5c3c8;margin-top:4px;}
.hero-copy {max-width:560px;color:#b5c1c5;font-size:14px;line-height:1.7;margin-top:22px;}
.panel {
 background:linear-gradient(145deg,rgba(24,35,43,.96),rgba(12,19,24,.98));
 border:1px solid #344650;border-radius:10px;padding:21px;margin-bottom:14px;
 box-shadow:0 13px 32px #0005,inset 0 1px #ffffff0a;
}
.panel-label {font:10px 'DM Mono',monospace;letter-spacing:.2em;color:#91a8b1;margin-bottom:9px;}
.panel-title {font:800 25px 'Barlow Condensed',sans-serif;letter-spacing:.07em;color:#f1d4a3;}
.panel-copy {font-size:13px;color:#9eafb8;line-height:1.65;margin-top:8px;}
.status-dot {display:inline-block;width:7px;height:7px;border-radius:50%;background:#77d6a4;box-shadow:0 0 10px #77d6a4;margin-right:8px;}
.codebox {
 background:linear-gradient(110deg,#17242c,#0a1116);border:1px solid #a87b42;
 border-radius:8px;padding:20px;text-align:center;color:#f2cb8c;
 font:900 40px 'DM Mono',monospace;letter-spacing:.32em;text-shadow:0 0 18px #e7a84b44;
}
.hud {
 display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;
 background:#0c141a;border:1px solid #344650;border-radius:8px;padding:12px 15px;
 font:10px 'DM Mono',monospace;letter-spacing:.13em;color:#9eb0b8;
}
.hud strong {color:#eac48b;}
.question-box {
 border:1px solid #43545e;border-left:3px solid #e7a84b;
 background:linear-gradient(110deg,#17232b,#10171d);
 border-radius:8px;padding:22px;margin:15px 0;
}
.question-box .q-label {font:10px 'DM Mono',monospace;color:#91a8b1;letter-spacing:.2em;margin-bottom:12px;}
.question-box .q-text {font:700 clamp(20px,3vw,30px) 'Barlow Condensed',sans-serif;color:#f0e7d8;line-height:1.25;}
.rank-row {
 display:flex;justify-content:space-between;align-items:center;gap:15px;
 border:1px solid #2c3d47;background:#111b22;border-radius:8px;padding:13px 17px;margin:8px 0;
}
.rank-num {font:700 13px 'DM Mono',monospace;color:#e7b66c;min-width:30px;}
.rank-name {font-weight:700;color:#e5ecee;}
.rank-score {font:700 13px 'DM Mono',monospace;color:#75d7df;}
.footerline {text-align:center;color:#60727c;font:10px 'DM Mono',monospace;letter-spacing:.25em;padding:22px 0 4px;}
@media(max-width:700px){.hero{padding:30px 22px;min-height:260px}.hero:before{right:-100px;opacity:.5}.hero h1{letter-spacing:.1em!important}.codebox{font-size:29px;letter-spacing:.2em}}

/* DESKTOP CONTRAST FIX — keep the existing NEXORA visual identity */
.stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"],
[data-testid="stMainBlockContainer"], [data-testid="stVerticalBlock"],
[data-testid="stHorizontalBlock"] { color:#e8edf0 !important; }
[data-testid="stWidgetLabel"], [data-testid="stMarkdownContainer"],
[data-testid="stMarkdownContainer"] p, [data-testid="stMarkdownContainer"] li,
[data-testid="stMarkdownContainer"] span, label, .stCaption,
[data-testid="stCaptionContainer"] { color:#e8edf0 !important; }
[data-baseweb="select"] > div, [data-baseweb="input"] > div,
[data-baseweb="textarea"] > div, [data-testid="stSelectbox"] [role="combobox"],
[data-testid="stMultiSelect"] [role="combobox"] {
 background:#0b1116 !important; color:#edf4f6 !important;
 border-color:#40515c !important;
}
[data-baseweb="select"] *, [data-baseweb="popover"] *,
[role="listbox"] *, [role="option"] { color:#edf4f6 !important; }
[data-baseweb="popover"], [data-baseweb="menu"] { background:#111820 !important; }
[data-testid="stRadio"] label, [data-testid="stCheckbox"] label,
[data-testid="stSlider"] label { color:#e8edf0 !important; }
[data-testid="stDataFrame"], [data-testid="stTable"] { background:#111820 !important; }
[data-testid="stAlert"] p, [data-testid="stAlert"] span { color:#edf4f6 !important; }
@media(min-width:701px){
  .block-container { color:#e8edf0 !important; }
  [data-testid="stSidebar"] { background:#0b1116 !important; }
}

</style>
""",
    unsafe_allow_html=True,
)

# ------------------------- SESSION ---------------------------

DEFAULTS = {
    "player": None,
    "page": "home",
    "game": None,
    "solo_questions": [],
    "solo_index": 0,
    "solo_score": 0,
    "solo_started_at": None,
    "solo_answered": False,
    "solo_feedback": None,
    "solo_points": 0,
    "multi_timer_question": None,
    "multi_started_at": None,
    "multi_feedback": None,
    "solo_event_id": str(uuid.uuid4()),
}
for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value

def go(page):
    st.session_state.page = page
    st.rerun()

def safe_rerun():
    st.rerun()

def hero_header():
    st.markdown(
        """
        <div class="hq-topline">
          <span class="hq-brand">NEXORA / HQ-01</span>
          <span>SECURE NETWORK&nbsp;&nbsp; · &nbsp;&nbsp;ENCRYPTED SESSION</span>
          <span><span class="status-dot"></span> SYSTEM ONLINE</span>
        </div>
        <div class="hero">
          <div class="hero-kicker">CLASSIFIED FACILITY // ACCESS LEVEL 04</div>
          <h1>NEXORA</h1>
          <div class="hero-sub">KNOWLEDGE IS YOUR GREATEST WEAPON</div>
          <div class="hero-copy">
            Centre de commandement opérationnel. Entraîne-toi, rassemble ton équipe
            et prends la tête du classement. Chaque seconde compte.
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

def panel(label, title, copy):
    st.markdown(
        f"""
        <div class="panel">
          <div class="panel-label">{label}</div>
          <div class="panel-title">{title}</div>
          <div class="panel-copy">{copy}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

def points_for(elapsed):
    if elapsed <= 2:
        return 1000
    if elapsed <= 5:
        return 800
    if elapsed <= 8:
        return 600
    if elapsed <= 11:
        return 400
    return 200

def render_timer(started_at, label="TIME REMAINING"):
    elapsed = max(0.0, time.time() - float(started_at))
    remaining = max(0.0, TIME_LIMIT - elapsed)
    color = "#77d6a4" if remaining > 10 else "#e7b66c" if remaining > 5 else "#e77b70"
    st.markdown(
        f"""
        <div style="background:#0b1319;border:1px solid #354953;border-radius:8px;padding:14px 18px;text-align:center">
          <div style="font:10px 'DM Mono',monospace;letter-spacing:.2em;color:#94aab3">{label}</div>
          <div style="font:800 39px 'DM Mono',monospace;color:{color};margin-top:5px">{remaining:04.1f}<span style="font-size:13px"> SEC</span></div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.progress(remaining / TIME_LIMIT)
    return elapsed, remaining

# ------------------------- PLAYER ----------------------------

def login(pseudo):
    pseudo = pseudo.strip()
    if not pseudo:
        st.warning("Entre un pseudo.")
        return
    if len(pseudo) > 24:
        st.warning("Le pseudo doit contenir 24 caractères maximum.")
        return
    try:
        found = db_get("players", {"pseudo": f"eq.{pseudo}", "limit": "1"})
        if found:
            st.session_state.player = found[0]
        else:
            created = db_post("players", {"pseudo": pseudo})
            if not created:
                created = db_get("players", {"pseudo": f"eq.{pseudo}", "limit": "1"})
            if not created:
                st.error("Supabase n'a pas retourné le joueur créé.")
                return
            st.session_state.player = created[0]
        st.session_state.page = "home"
        st.rerun()
    except Exception as exc:
        st.error(f"Connexion impossible : {exc}")

def logout():
    st.session_state.player = None
    st.session_state.game = None
    st.session_state.multi_timer_question = None
    st.session_state.multi_started_at = None
    st.session_state.page = "login"
    st.rerun()

# ------------------------- QUESTIONS -------------------------

def get_questions(category="Toutes"):
    params = {"select": "*", "order": "id.asc", "limit": "1000"}
    if category != "Toutes":
        params["category"] = f"eq.{category}"
    return db_get("questions", params)

def get_categories():
    rows = get_questions()
    return sorted({row.get("category") for row in rows if row.get("category")})

def get_options(question):
    options = question.get("options") or []
    if isinstance(options, str):
        options = json.loads(options)
    if not isinstance(options, list):
        raise ValueError("Le champ options doit être une liste JSON.")
    return [str(option) for option in options]

def ordered_multi_questions(game):
    """Return the exact question order stored centrally in Supabase."""
    ids = game.get("question_ids") or []
    if isinstance(ids, str):
        ids = json.loads(ids)
    if not ids:
        return []
    rows = get_questions()
    by_id = {str(row.get("id")): row for row in rows}
    return [by_id[str(qid)] for qid in ids if str(qid) in by_id]

def rpc(function_name, payload):
    response = requests.post(
        f"{SUPABASE_URL}/rest/v1/rpc/{function_name}",
        headers=HEADERS,
        json=payload,
        timeout=20,
    )
    if not response.ok:
        raise RuntimeError(
            f"Supabase RPC {function_name} ({response.status_code}): {response.text}"
        )
    return response.json() if response.text else None

# ------------------------- ROOMS ------------------------------

def create_game():
    player = st.session_state.player
    code = "".join(random.choices(string.ascii_uppercase + string.digits, k=6))
    try:
        created = db_post(
            "games",
            {"code": code, "host_id": player["id"], "status": "waiting"},
        )
        if not created:
            raise RuntimeError("La salle n'a pas été retournée par Supabase.")
        game = created[0]
        db_post(
            "game_players",
            {"game_id": game["id"], "player_id": player["id"], "score": 0},
        )
        st.session_state.game = game
        st.session_state.multi_timer_question = None
        st.session_state.multi_started_at = None
        go("lobby")
    except Exception as exc:
        st.error(f"Création de salle impossible : {exc}")

def join_game(code):
    code = code.strip().upper()
    if len(code) != 6:
        st.warning("Le code doit contenir 6 caractères.")
        return
    try:
        rows = db_get(
            "games",
            {"code": f"eq.{code}", "status": "eq.waiting", "limit": "1"},
        )
        if not rows:
            st.error("Salle introuvable ou déjà lancée.")
            return
        game = rows[0]
        player = st.session_state.player
        existing = db_get(
            "game_players",
            {
                "game_id": f"eq.{game['id']}",
                "player_id": f"eq.{player['id']}",
                "limit": "1",
            },
        )
        if not existing:
            db_post(
                "game_players",
                {"game_id": game["id"], "player_id": player["id"], "score": 0},
            )
        st.session_state.game = game
        st.session_state.multi_timer_question = None
        st.session_state.multi_started_at = None
        go("lobby")
    except Exception as exc:
        st.error(f"Impossible de rejoindre la salle : {exc}")

def refresh_game():
    current = st.session_state.game
    if not current:
        return None
    rows = db_get(
        "games",
        {"id": f"eq.{current['id']}", "limit": "1"},
    )
    if not rows:
        raise RuntimeError("Cette salle n'existe plus.")
    st.session_state.game = rows[0]
    return rows[0]

def get_room_players(game_id):
    links = db_get(
        "game_players",
        {
            "game_id": f"eq.{game_id}",
            "select": "player_id,score",
            "limit": "500",
        },
    )
    players = db_get("players", {"select": "id,pseudo", "limit": "2000"})
    names = {str(row["id"]): row.get("pseudo", "Joueur") for row in players}
    result = []
    for link in links:
        pid = str(link["player_id"])
        if pid in names:
            result.append(
                {
                    "id": pid,
                    "pseudo": names[pid],
                    "score": int(link.get("score") or 0),
                }
            )
    return result

def start_game():
    game = refresh_game()
    if not game:
        raise RuntimeError("Salle introuvable.")
    if str(game.get("host_id")) != str(st.session_state.player["id"]):
        raise RuntimeError("Seul l'hôte peut lancer la partie.")
    if game.get("status") == "playing":
        st.session_state.game = game
        go("multiplayer")
        return
    if game.get("status") != "waiting":
        raise RuntimeError("Cette salle n'est plus en attente.")
    questions = get_questions()
    if not questions:
        raise RuntimeError("Aucune question disponible dans la base.")
    random.shuffle(questions)
    selected = questions[:min(MULTI_QUESTION_COUNT, len(questions))]
    question_ids = [str(q["id"]) for q in selected]
    if not question_ids:
        raise RuntimeError("Impossible de préparer les questions.")
    result = rpc("nexora_start_game", {
        "p_game_id": game["id"],
        "p_host_id": st.session_state.player["id"],
        "p_question_ids": question_ids,
    })
    confirmed = refresh_game()
    if not confirmed or confirmed.get("status") != "playing" or not confirmed.get("question_ids"):
        raise RuntimeError("Supabase n'a pas confirmé le démarrage de la partie.")
    st.session_state.game = confirmed
    go("multiplayer")

def leave_room():
    st.session_state.game = None
    st.session_state.multi_timer_question = None
    st.session_state.multi_started_at = None
    go("multi")

# ------------------------- ANSWERS ----------------------------

def get_player_answers(game_id, player_id):
    return db_get(
        "game_answers",
        {
            "game_id": f"eq.{game_id}",
            "player_id": f"eq.{player_id}",
            "select": "question_id,question_index,answer_index,points",
            "limit": "1000",
        },
    )

def record_multi_answer(game, player, question_index, answer_index):
    """Server validates the 15-second deadline, deduplicates, scores and advances atomically."""
    return rpc("nexora_submit_answer", {
        "p_game_id": game["id"],
        "p_player_id": player["id"],
        "p_question_index": int(question_index),
        "p_answer_index": int(answer_index),
    })

def tick_multiplayer_game(game_id):
    """Server-side deadline handling; every connected client may safely call it."""
    return rpc("nexora_tick_game", {"p_game_id": game_id})

def save_solo_answer(question, answer_index, elapsed):
    event_id = st.session_state.solo_event_id
    result = rpc("nexora_submit_solo", {
        "p_event_id": event_id,
        "p_player_id": st.session_state.player["id"],
        "p_question_id": str(question["id"]),
        "p_answer_index": int(answer_index),
        "p_elapsed_seconds": float(max(0.0, elapsed)),
    })
    return result

# ------------------------- RANKING -----------------------------

def show_leaderboard():
    st.markdown("## GLOBAL OPERATIONS RANKING")
    st.caption("Classement mondial : total réel des points cumulés en solo et en multijoueur.")
    players = db_get("players", {
        "select": "id,pseudo,total_score",
        "order": "total_score.desc,pseudo.asc",
        "limit": "5000",
    })
    ranking = [
        (int(row.get("total_score") or 0), row.get("pseudo", "Joueur"))
        for row in players
        if int(row.get("total_score") or 0) > 0
    ]
    if not ranking:
        st.info("Aucun score positif enregistré pour le moment.")
        return
    podium = st.columns(3)
    medals = ["01 / COMMANDER", "02 / OPERATIVE", "03 / AGENT"]
    for i, col in enumerate(podium):
        with col:
            if i < len(ranking):
                score, name = ranking[i]
                st.markdown(
                    f"""<div class="panel" style="text-align:center;min-height:150px">
                    <div class="panel-label">{medals[i]}</div>
                    <div class="panel-title">{name}</div>
                    <div style="font:800 27px 'DM Mono',monospace;color:#75d7df;margin-top:14px">{score:,} PTS</div>
                    </div>""", unsafe_allow_html=True)
    st.markdown("### ALL OPERATIVES")
    for position, (score, name) in enumerate(ranking, 1):
        st.markdown(
            f"""<div class="rank-row"><span class="rank-num">{position:02d}</span>
            <span class="rank-name">{name}</span><span class="rank-score">{score:,} PTS</span></div>""",
            unsafe_allow_html=True)

# ========================= APP SHELL ==========================

hero_header()
player = st.session_state.player

if not player:
    st.markdown("## ACCESS TERMINAL")
    panel(
        "IDENTIFICATION REQUIRED",
        "AGENT AUTHENTICATION",
        "Entre ton nom d'agent pour accéder au centre de commandement NEXORA.",
    )
    pseudo = st.text_input("IDENTIFIANT / PSEUDO", max_chars=24, placeholder="Ton pseudo")
    if st.button("AUTHENTICATE AND ENTER"):
        login(pseudo)
    st.markdown('<div class="footerline">NEXORA INTELLIGENCE DIVISION · HQ-01</div>', unsafe_allow_html=True)
    st.stop()

# Top navigation
nav1, nav2, nav3 = st.columns([5, 1, 1])
with nav1:
    st.markdown(
        f'<div style="padding:10px 0;color:#9eafb8;font:11px DM Mono,monospace;letter-spacing:.12em">OPERATOR CONNECTED // <strong style="color:#e7b66c">{player["pseudo"]}</strong></div>',
        unsafe_allow_html=True,
    )
with nav2:
    if st.button("HOME"):
        st.session_state.game = None
        go("home")
with nav3:
    if st.button("LOG OUT"):
        logout()
st.divider()

# ------------------------- HOME -------------------------------

if st.session_state.page == "home":
    st.markdown("## COMMAND DECK")
    st.markdown(
        '<div class="hud"><span>FACILITY STATUS: <strong>OPERATIONAL</strong></span><span>THREAT LEVEL: <strong>LOW</strong></span><span>ACTIVE MODE: <strong>STANDBY</strong></span></div>',
        unsafe_allow_html=True,
    )
    a, b, c = st.columns(3)
    with a:
        panel("01 / TRAINING SIMULATION", "SOLO ARENA", "Entraîne-toi seul, améliore ta vitesse et construis ton score.")
        if st.button("OPEN SOLO TRAINING"):
            go("solo_setup")
    with b:
        panel("02 / TEAM OPERATIONS", "MULTIPLAYER", "Crée une salle sécurisée ou rejoins une opération avec ton équipe.")
        if st.button("OPEN MULTIPLAYER"):
            go("multi")
    with c:
        panel("03 / INTELLIGENCE BOARD", "GLOBAL RANKING", "Consulte les agents les plus performants du réseau.")
        if st.button("VIEW RANKING"):
            go("ranking")

# ------------------------- SOLO SETUP -------------------------

elif st.session_state.page == "solo_setup":
    st.markdown("## SOLO TRAINING // CONFIGURATION")
    try:
        categories = ["Toutes"] + get_categories()
        left, right = st.columns(2)
        with left:
            category = st.selectbox("MISSION CATEGORY", categories)
        with right:
            number = st.selectbox("QUESTION COUNT", [5, 10, 15, 20])
        if st.button("INITIALIZE TRAINING"):
            questions = get_questions(category)
            random.shuffle(questions)
            questions = questions[:number]
            if not questions:
                st.warning("Aucune question disponible pour cette catégorie.")
            else:
                st.session_state.solo_questions = questions
                st.session_state.solo_index = 0
                st.session_state.solo_score = 0
                st.session_state.solo_started_at = time.time()
                st.session_state.solo_answered = False
                st.session_state.solo_feedback = None
                st.session_state.solo_points = 0
                st.session_state.solo_event_id = str(uuid.uuid4())
                go("solo_game")
    except Exception as exc:
        st.error(f"Erreur de configuration : {exc}")

# ------------------------- SOLO GAME --------------------------

elif st.session_state.page == "solo_game":
    questions = st.session_state.solo_questions
    index = st.session_state.solo_index
    if not questions:
        st.warning("Aucune session solo active.")
        if st.button("BACK TO TRAINING"):
            go("solo_setup")
    elif index >= len(questions):
        st.markdown("## TRAINING COMPLETE")
        st.metric("FINAL SCORE", f"{st.session_state.solo_score:,} PTS")
        st.success(f"Simulation terminée : {len(questions)} questions.")
        if st.button("NEW TRAINING"):
            go("solo_setup")
        if st.button("RETURN TO COMMAND DECK"):
            go("home")
    else:
        # A single refresh loop drives the timer. The timer is never restarted
        # merely because Streamlit reruns the script.
        st_autorefresh(interval=250, key=f"solo_tick_{index}")
        if st.session_state.solo_started_at is None:
            st.session_state.solo_started_at = time.time()
        q = questions[index]
        options = get_options(q)
        st.markdown(
            f'<div class="hud"><span>SOLO SIMULATION</span><span>QUESTION <strong>{index + 1}/{len(questions)}</strong></span><span>SCORE <strong>{st.session_state.solo_score:,}</strong></span></div>',
            unsafe_allow_html=True,
        )
        elapsed, remaining = render_timer(st.session_state.solo_started_at)
        st.markdown(
            f'<div class="question-box"><div class="q-label">INCOMING CHALLENGE // {index + 1:02d}</div><div class="q-text">{q.get("question", "Question indisponible")}</div></div>',
            unsafe_allow_html=True,
        )
        if not st.session_state.solo_answered:
            if remaining <= 0:
                try:
                    saved = save_solo_answer(q, -1, TIME_LIMIT)
                    st.session_state.solo_points = int((saved or {}).get("points") or 0)
                    st.session_state.solo_feedback = "timeout"
                    st.session_state.solo_answered = True
                    st.rerun()
                except Exception as exc:
                    st.error(f"Impossible d'enregistrer le temps écoulé : {exc}")
                    st.stop()
            choice = st.radio("SELECT YOUR ANSWER", options, index=None, key=f"solo_choice_{index}")
            if st.button("LOCK ANSWER"):
                if choice is None:
                    st.warning("Choisis une réponse.")
                else:
                    elapsed = time.time() - st.session_state.solo_started_at
                    if elapsed >= TIME_LIMIT:
                        answer_index = -1
                        elapsed = TIME_LIMIT
                    else:
                        answer_index = options.index(choice)
                    try:
                        saved = save_solo_answer(q, answer_index, elapsed)
                        earned = int((saved or {}).get("points") or 0)
                        st.session_state.solo_score += earned
                        st.session_state.solo_points = earned
                        if answer_index < 0:
                            st.session_state.solo_feedback = "timeout"
                        elif bool((saved or {}).get("correct")):
                            st.session_state.solo_feedback = "correct"
                        else:
                            st.session_state.solo_feedback = "incorrect"
                    except Exception as exc:
                        st.error(f"La réponse n'a pas été enregistrée : {exc}")
                        st.stop()
                    st.session_state.solo_answered = True
                    st.rerun()
        else:
            if st.session_state.solo_feedback == "correct":
                st.success(f"Correct answer // +{st.session_state.solo_points} points")
            elif st.session_state.solo_feedback == "incorrect":
                st.error("Incorrect answer // 0 point")
            else:
                st.warning("Time expired // 0 point")
            st.info(f"Bonne réponse : {options[int(q['correct_index'])]}")
            explanation = q.get("explanation")
            if explanation:
                st.write(explanation)
            if st.button("NEXT CHALLENGE"):
                st.session_state.solo_index += 1
                st.session_state.solo_started_at = time.time()
                st.session_state.solo_answered = False
                st.session_state.solo_feedback = None
                st.session_state.solo_points = 0
                st.session_state.solo_event_id = str(uuid.uuid4())
                st.rerun()

# ------------------------- MULTI MENU -------------------------

elif st.session_state.page == "multi":
    st.markdown("## MULTIPLAYER // OPERATIONS")
    left, right = st.columns(2)
    with left:
        panel("HOST AN OPERATION", "CREATE SECURE ROOM", "Génère un code privé et rassemble ton équipe dans le lobby.")
        if st.button("GENERATE ROOM CODE"):
            create_game()
    with right:
        panel("JOIN AN OPERATION", "ENTER ACCESS CODE", "Entre le code à six caractères transmis par l'hôte.")
        room_code = st.text_input("ACCESS CODE", max_chars=6, placeholder="ABC123")
        if st.button("JOIN ROOM"):
            join_game(room_code)
    if st.button("RETURN TO COMMAND DECK"):
        go("home")

# ------------------------- LOBBY ------------------------------

elif st.session_state.page == "lobby":
    if not st.session_state.game:
        go("multi")
    game = refresh_game()
    # Poll the database from each player's own Streamlit session.
    st_autorefresh(interval=1500, key=f"lobby_poll_{game['id']}")
    if game.get("status") == "playing":
        st.session_state.multi_timer_question = None
        st.session_state.multi_started_at = None
        go("multiplayer")
    if game.get("status") == "finished":
        st.info("Cette opération est déjà terminée.")
        if st.button("RETURN TO COMMAND DECK"):
            st.session_state.game = None
            go("home")
        st.stop()

    st.markdown("## SECURE BRIEFING ROOM")
    st.markdown(f'<div class="codebox">{game["code"]}</div>', unsafe_allow_html=True)
    st.caption("TRANSMETS CE CODE AUX AUTRES AGENTS")
    st.markdown("### TEAM ROSTER")
    try:
        people = get_room_players(game["id"])
        cols = st.columns(min(max(len(people), 1), 4))
        for i, person in enumerate(people):
            with cols[i % len(cols)]:
                st.markdown(
                    f'<div class="panel"><div class="panel-label">AGENT {i + 1:02d}</div><div class="panel-title">{person["pseudo"]}</div><div class="panel-copy"><span class="status-dot"></span>CONNECTED</div></div>',
                    unsafe_allow_html=True,
                )
        st.caption(f"{len(people)} operative(s) connected.")
    except Exception as exc:
        st.error(f"Impossible de charger les joueurs : {exc}")

    is_host = str(game["host_id"]) == str(player["id"])
    if is_host:
        st.warning("Tu es l'hôte. Le lancement sera détecté automatiquement par tous les joueurs.")
        if st.button("LAUNCH OPERATION"):
            try:
                start_game()
            except Exception as exc:
                st.error(f"Impossible de lancer : {exc}")
    else:
        st.info("En attente du signal de lancement de l'hôte…")
    col_a, col_b = st.columns(2)
    with col_a:
        if st.button("REFRESH LOBBY"):
            st.rerun()
    with col_b:
        if st.button("LEAVE ROOM"):
            leave_room()

# ------------------------- MULTIPLAYER GAME ------------------

elif st.session_state.page == "multiplayer":
    if not st.session_state.game:
        st.warning("Aucune opération active.")
        if st.button("RETURN TO MULTIPLAYER"):
            go("multi")
        st.stop()

    game = refresh_game()
    if not game:
        st.error("Salle introuvable.")
        st.stop()

    # The server clock is authoritative. All devices poll the same room state.
    st_autorefresh(interval=POLL_INTERVAL_MS, key=f"multi_live_poll_{game['id']}")
    if game.get("status") == "playing":
        try:
            tick_multiplayer_game(game["id"])
            game = refresh_game()
        except Exception as exc:
            st.error(f"Synchronisation serveur impossible : {exc}")
            st.stop()

    if game.get("status") == "finished":
        st.markdown("## OPERATION DEBRIEF")
        people = sorted(get_room_players(game["id"]), key=lambda x: x["score"], reverse=True)
        for position, person in enumerate(people, 1):
            st.markdown(
                f'<div class="rank-row"><span class="rank-num">{position:02d}</span><span class="rank-name">{person["pseudo"]}</span><span class="rank-score">{person["score"]:,} PTS</span></div>',
                unsafe_allow_html=True)
        if st.button("RETURN TO COMMAND DECK"):
            st.session_state.game = None
            go("home")
        st.stop()

    if game.get("status") != "playing":
        st.info("La salle n'a pas encore été lancée.")
        if st.button("BACK TO LOBBY"):
            go("lobby")
        st.stop()

    try:
        questions = ordered_multi_questions(game)
        if not questions:
            st.error("La liste centrale des questions est vide ou les questions sont introuvables.")
            st.stop()

        index = int(game.get("current_question") or 0)
        if index >= len(questions):
            st.info("Synchronisation de la fin de partie…")
            tick_multiplayer_game(game["id"])
            st.rerun()

        question = questions[index]
        question_started_at = game.get("question_started_at")
        if not question_started_at:
            st.error("Le chronomètre serveur n'est pas initialisé. L'hôte doit relancer la salle.")
            st.stop()
        started_dt = datetime.fromisoformat(question_started_at.replace("Z", "+00:00"))
        elapsed_server = max(0.0, (datetime.now(timezone.utc) - started_dt).total_seconds())
        remaining_time = max(0.0, TIME_LIMIT - elapsed_server)

        st.markdown("## LIVE OPERATION // MULTIPLAYER ARENA")
        st.markdown(
            f'<div class="hud"><span>ROOM <strong>{game["code"]}</strong></span><span>QUESTION <strong>{index + 1:02d}/{len(questions):02d}</strong></span><span>TIME LIMIT <strong>15 SEC</strong></span></div>',
            unsafe_allow_html=True)
        render_timer(time.time() - elapsed_server)
        st.markdown(
            f'<div class="question-box"><div class="q-label">ENCRYPTED KNOWLEDGE TEST // {index + 1:02d}</div><div class="q-text">{question.get("question", "Question indisponible")}</div></div>',
            unsafe_allow_html=True)

        answers = get_player_answers(game["id"], player["id"])
        already_answered = any(int(a.get("question_index", -1)) == index for a in answers)
        options = get_options(question)

        if not already_answered and remaining_time <= 0:
            try:
                record_multi_answer(game, player, index, -1)
                tick_multiplayer_game(game["id"])
                st.rerun()
            except Exception as exc:
                st.error(f"Impossible de valider la fin du temps : {exc}")
                st.stop()

        if not already_answered and remaining_time > 0:
            selected = st.radio(
                "SELECT YOUR RESPONSE", options, index=None,
                key=f"multi_choice_{game['id']}_{player['id']}_{index}")
            if st.button("SUBMIT RESPONSE"):
                if selected is None:
                    st.warning("Sélectionne une réponse avant de valider.")
                else:
                    try:
                        answer_index = options.index(selected)
                        result = record_multi_answer(game, player, index, answer_index)
                        st.success("Réponse enregistrée sur le serveur.")
                        st.rerun()
                    except Exception as exc:
                        st.error(f"Erreur pendant l'enregistrement : {exc}")

        elif already_answered:
            st.success("Réponse enregistrée. Attente des autres agents…")

        # Refresh the live room scoreboard from database every poll.
        people = sorted(get_room_players(game["id"]), key=lambda x: x["score"], reverse=True)
        st.markdown("### LIVE TEAM SCOREBOARD")
        for position, person in enumerate(people, 1):
            st.markdown(
                f'<div class="rank-row"><span class="rank-num">{position:02d}</span><span class="rank-name">{person["pseudo"]}</span><span class="rank-score">{person["score"]:,} PTS</span></div>',
                unsafe_allow_html=True)

        # Every device can trigger the timeout transition. The RPC is idempotent.
        if remaining_time <= 0:
            tick_multiplayer_game(game["id"])

    except Exception as exc:
        st.error(f"Erreur pendant la partie : {exc}")
        st.caption("Vérifie la migration SQL NEXORA et les droits API Supabase.")

# ------------------------- RANKING ----------------------------

elif st.session_state.page == "ranking":
    st.markdown("## INTELLIGENCE BOARD")
    try:
        show_leaderboard()
    except Exception as exc:
        st.error(f"Classement indisponible : {exc}")
    if st.button("RETURN TO COMMAND DECK"):
        go("home")

# ------------------------- FOOTER -----------------------------

st.markdown(
    '<div class="footerline">NEXORA INTELLIGENCE DIVISION // THINK FASTER · PLAY SMARTER · STAY SHARP</div>',
    unsafe_allow_html=True,
)
