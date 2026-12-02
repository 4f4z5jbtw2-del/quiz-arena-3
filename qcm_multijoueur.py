
import streamlit as st
import requests
import random
import string
import json
import time
from streamlit_autorefresh import st_autorefresh

# ==================================================
# NEXORA - FUTURISTIC QUIZ ARENA
# STREAMLIT + SUPABASE
# ==================================================

st.set_page_config(
    page_title="NEXORA | Quiz Arena",
    page_icon="⚡",
    layout="wide"
)

# ---------------- CONFIGURATION -------------------

try:
    SUPABASE_URL = st.secrets["SUPABASE_URL"].strip().rstrip("/")
    SUPABASE_KEY = st.secrets["SUPABASE_KEY"].strip()
except Exception:
    st.error("Configuration Supabase introuvable.")
    st.stop()

if "/rest/v1" in SUPABASE_URL:
    st.error("La SUPABASE_URL doit se terminer par .supabase.co")
    st.stop()

API = SUPABASE_URL + "/rest/v1"

HEADERS = {
    "apikey": SUPABASE_KEY,
    "Authorization": "Bearer " + SUPABASE_KEY,
    "Content-Type": "application/json",
    "Prefer": "return=representation"
}

# ---------------- DATABASE FUNCTIONS ---------------

def db_get(table, params=None):
    r = requests.get(
        f"{API}/{table}",
        headers=HEADERS,
        params=params or {},
        timeout=20
    )
    if not r.ok:
        raise Exception(f"GET {table}: {r.status_code} — {r.text}")
    return r.json() if r.text else []


def db_post(table, data):
    r = requests.post(
        f"{API}/{table}",
        headers=HEADERS,
        json=data,
        timeout=20
    )
    if not r.ok:
        raise Exception(f"POST {table}: {r.status_code} — {r.text}")
    return r.json() if r.text else []


def db_patch(table, params, data):
    r = requests.patch(
        f"{API}/{table}",
        headers=HEADERS,
        params=params,
        json=data,
        timeout=20
    )
    if not r.ok:
        raise Exception(f"PATCH {table}: {r.status_code} — {r.text}")
    return r.json() if r.text else []


# ---------------- TIMER SYSTEM ---------------------

TIME_LIMIT = 15


def calculate_points(elapsed):
    if elapsed <= 2:
        return 1000
    elif elapsed <= 5:
        return 800
    elif elapsed <= 8:
        return 600
    elif elapsed <= 11:
        return 400
    else:
        return 200


def show_timer(start_time, key):
    st_autorefresh(
        interval=500,
        key=key
    )

    elapsed = max(0, time.time() - start_time)
    remaining = max(0, TIME_LIMIT - elapsed)

    if remaining > 10:
        color = "#67e8f9"
    elif remaining > 5:
        color = "#fbbf24"
    else:
        color = "#fb7185"

    st.markdown(
        f"""
        <div style="
            background:#151d32;
            border:1px solid #344263;
            border-radius:16px;
            padding:14px;
            text-align:center;">
            <div style="font-size:14px;color:#cbd5e1;">
                TEMPS RESTANT
            </div>
            <div style="
                font-size:40px;
                font-weight:900;
                color:{color};">
                {remaining:04.1f} s
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.progress(remaining / TIME_LIMIT)

    return elapsed, remaining


# ---------------- DESIGN ---------------------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@500;600;700;800;900&family=Rajdhani:wght@400;500;600;700&family=Inter:wght@400;500;600;700;800;900&display=swap');
:root {
  --stone:#171713; --stone2:#24231d; --ember:#ff8a24; --gold:#ffd36b;
  --jade:#65f0b2; --violet:#c38cff; --text:#f4f0e5; --muted:#b7b09e;
  --edge:rgba(255,190,92,.24);
}
.stApp {
  color:var(--text); font-family:Rajdhani,Inter,sans-serif;
  background:
    radial-gradient(ellipse at 50% 110%,rgba(255,91,20,.18),transparent 42%),
    radial-gradient(ellipse at 5% 38%,rgba(81,160,119,.13),transparent 30%),
    radial-gradient(ellipse at 95% 15%,rgba(157,93,255,.12),transparent 32%),
    repeating-linear-gradient(168deg,rgba(255,255,255,.012) 0 2px,transparent 2px 9px),
    linear-gradient(145deg,#090a09 0%,#1b1b16 48%,#10110f 100%);
}
.stApp:before {content:"";position:fixed;inset:0;pointer-events:none;z-index:0;opacity:.5;
 background:radial-gradient(ellipse at 0% 0%,#4b3822 0,transparent 25%),radial-gradient(ellipse at 100% 100%,#34204b 0,transparent 28%);}
.block-container {max-width:1320px;padding-top:1.35rem;padding-bottom:3rem;}
.hero {position:relative;isolation:isolate;overflow:hidden;text-align:center;margin:5px 0 28px;
 padding:48px 24px 42px;border:1px solid rgba(255,179,73,.48);border-radius:26px;
 background:radial-gradient(ellipse at 50% 120%,rgba(255,111,25,.32),transparent 45%),
 linear-gradient(115deg,rgba(24,25,20,.97),rgba(47,37,23,.95) 48%,rgba(25,20,35,.97));
 box-shadow:0 18px 55px #0009,inset 0 0 55px #ff9a2520;}
.hero:before {content:"";position:absolute;inset:0;z-index:-1;opacity:.5;
 background:repeating-linear-gradient(115deg,transparent 0 34px,rgba(255,190,100,.045) 35px 37px,transparent 38px 72px),
 radial-gradient(ellipse at 10% 0%,#76604455,transparent 35%),radial-gradient(ellipse at 90% 100%,#5a3b7255,transparent 36%);}
.hero:after {content:"✦     ◈     ✧     ◈     ✦";position:absolute;bottom:9px;left:0;right:0;color:#ffbd5b88;letter-spacing:1.3em;font-size:12px;}
.hero h1 {font-family:Orbitron,sans-serif;font-size:clamp(42px,7vw,78px);font-weight:900;letter-spacing:.22em;margin:0;
 color:#ffe5a7;text-shadow:0 0 9px #ff9e38,0 0 30px #ff6d2480,0 4px 0 #63391d;}
.hero p {color:#d8c8a9!important;font-size:14px;font-weight:700;letter-spacing:.28em;margin:12px 0 10px;}
.panel {position:relative;overflow:hidden;background:linear-gradient(145deg,rgba(48,46,36,.94),rgba(21,23,20,.97));
 border:1px solid rgba(255,190,92,.22);border-radius:18px;padding:23px;margin-bottom:16px;
 box-shadow:0 14px 32px #0006,inset 0 1px #ffffff12,inset 0 0 24px #ffb84a08;transition:.2s ease;}
.panel:before {content:"";position:absolute;top:0;left:12%;right:12%;height:1px;background:linear-gradient(90deg,transparent,#ffd27b99,transparent);}
.panel:hover {transform:translateY(-3px);border-color:#ffb44d88;box-shadow:0 18px 38px #0008,0 0 22px #ff9b2820;}
h1,h2,h3,h4 {font-family:Orbitron,Inter,sans-serif!important;letter-spacing:.035em;color:#ffe7b5!important;}
p,label,.stMarkdown,.stCaption {color:var(--text);}
[data-testid="stMetric"] {background:linear-gradient(145deg,#353126,#1b1d19);border:1px solid #ffc66b44;border-radius:16px;padding:16px;}
[data-testid="stMetricValue"] {color:var(--gold)!important;font-family:Orbitron,sans-serif;}
div.stButton>button {width:100%;min-height:48px;border:1px solid #ffc16a66;border-radius:11px;color:#fff4db;font-weight:900;letter-spacing:.09em;
 background:linear-gradient(110deg,#8c431d,#bd681f 48%,#60432c);box-shadow:0 6px 20px #0007,inset 0 1px #ffffff30;transition:.18s ease;}
div.stButton>button:hover {border-color:#ffe0a0;color:white;box-shadow:0 0 0 1px #ffc66b55,0 0 26px #ff8c2c55;transform:translateY(-2px);}
.stTextInput input,.stNumberInput input {background:#171a16!important;color:#fff4db!important;border:1px solid #ffc16a55!important;border-radius:10px!important;}
.stRadio [role="radiogroup"] {gap:10px;}
.stRadio [role="radio"] {background:linear-gradient(110deg,#292a22,#1a1d19);border:1px solid #e6b96b33;border-radius:12px;padding:11px 14px;}
.stRadio [role="radio"]:hover {border-color:#ffc66b;}
.stProgress>div>div>div>div {background:linear-gradient(90deg,#65f0b2,#ffd36b,#ff792e);}
hr {border-color:#e6b96b30;}
.code {background:radial-gradient(ellipse at 50% 100%,#ff8b2a25,transparent 60%),linear-gradient(120deg,#29271e,#171a17);
 border:1px solid #ffd36b88;border-radius:16px;padding:20px;font-family:Orbitron,sans-serif;font-size:36px;font-weight:900;
 color:#ffe2a0;text-align:center;letter-spacing:8px;text-shadow:0 0 18px #ff9d3c88;box-shadow:inset 0 0 30px #ffb84a12,0 0 22px #ff9d3c18;}
[data-testid="stAlert"] {border-radius:13px;border:1px solid #ffc66b44;}
[data-testid="stSidebar"] {background:#11130f;}
footer {visibility:hidden;}
</style>
""", unsafe_allow_html=True)


# ---------------- SESSION --------------------------

defaults = {
    "player": None,
    "page": "home",
    "game": None,
    "solo_questions": [],
    "solo_index": 0,
    "solo_score": 0,
    "solo_answered": False,
    "solo_feedback": None,
    "solo_started_at": None,
    "solo_start_time": None,
    "solo_timer_index": None,
    "solo_last_points": 0,
    "solo_points_earned": 0,
    "solo_timeout": False,
    "multi_timer_question": None,
    "multi_started_at": None
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


def navigate(page):
    st.session_state.page = page
    st.rerun()


# ---------------- PLAYER --------------------------

def login(pseudo):
    pseudo = pseudo.strip()

    if not pseudo:
        st.warning("Entre un pseudo.")
        return

    try:
        players = db_get(
            "players",
            {"pseudo": f"eq.{pseudo}", "limit": "1"}
        )

        if players:
            st.session_state.player = players[0]
        else:
            result = db_post(
                "players",
                {"pseudo": pseudo}
            )

            # Some PostgREST configurations do not return inserted rows.
            # Re-read by pseudo so the login does not silently fail.
            if not result:
                result = db_get("players", {
                    "pseudo": f"eq.{pseudo}",
                    "limit": "1"
                })

            if not result:
                st.error("Création du joueur impossible : Supabase n'a retourné aucun joueur.")
                return

            st.session_state.player = result[0]

        st.session_state.page = "home"
        st.rerun()

    except Exception as e:
        st.error(f"Création du joueur impossible : {e}")


# ---------------- QUESTIONS -----------------------




def get_questions(category="Toutes"):
    params = {
        "select": "*",
        "order": "id.asc",
        "limit": "500"
    }

    if category != "Toutes":
        params["category"] = f"eq.{category}"

    return db_get("questions", params)


def get_categories():
    questions = get_questions()

    return sorted(set(
        q["category"] for q in questions
        if q.get("category")
    ))


def get_options(question):
    options = question.get("options", [])

    if isinstance(options, str):
        options = json.loads(options)

    return options



# ---------------- MULTIPLAYER ---------------------

def create_game():
    player = st.session_state.player

    code = "".join(
        random.choices(
            string.ascii_uppercase + string.digits,
            k=6
        )
    )

    try:
        games = db_post("games", {
            "code": code,
            "host_id": player["id"],
            "status": "waiting"
        })

        game = games[0]

        db_post("game_players", {
            "game_id": game["id"],
            "player_id": player["id"],
            "score": 0
        })

        st.session_state.game = game
        navigate("lobby")

    except Exception as e:
        st.error(f"Création de salle impossible : {e}")


def join_game(code):
    try:
        games = db_get("games", {
            "code": f"eq.{code.strip().upper()}",
            "status": "eq.waiting",
            "limit": "1"
        })

        if not games:
            st.error("Salle introuvable.")
            return

        game = games[0]
        player = st.session_state.player

        existing = db_get("game_players", {
            "game_id": f"eq.{game['id']}",
            "player_id": f"eq.{player['id']}",
            "limit": "1"
        })

        if not existing:
            db_post("game_players", {
                "game_id": game["id"],
                "player_id": player["id"],
                "score": 0
            })

        st.session_state.game = game
        navigate("lobby")

    except Exception as e:
        st.error(f"Impossible de rejoindre la salle : {e}")


def get_room_players(game_id):
    links = db_get("game_players", {
        "game_id": f"eq.{game_id}",
        "select": "player_id,score",
        "limit": "500"
    })

    players = db_get("players", {
        "select": "id,pseudo",
        "limit": "500"
    })
    player_names = {str(p["id"]): p["pseudo"] for p in players}

    result = []
    for link in links:
        player_id = str(link["player_id"])
        if player_id in player_names:
            result.append({
                "id": player_id,
                "pseudo": player_names[player_id],
                "score": int(link.get("score") or 0)
            })

    return result

def refresh_game():
    game = st.session_state.game
    if not game:
        return None

    games = db_get("games", {
        "id": f"eq.{game['id']}",
        "limit": "1"
    })

    if not games:
        raise Exception("La salle n'existe plus dans Supabase.")

    st.session_state.game = games[0]
    return games[0]


def start_game():
    game = refresh_game()
    if not game:
        st.error("Salle introuvable.")
        return

    if str(game.get("host_id")) != str(st.session_state.player["id"]):
        st.error("Seul l'hôte peut lancer la partie.")
        return

    questions = get_questions()
    if not questions:
        st.error("Aucune question disponible dans la base.")
        return

    updated = db_patch("games", {
        "id": f"eq.{game['id']}"
    }, {"status": "playing"})

    # Ne jamais démarrer uniquement dans la session locale :
    # on vérifie que le changement est réellement enregistré en base.
    confirmed = db_get("games", {
        "id": f"eq.{game['id']}",
        "select": "id,status,code,host_id",
        "limit": "1"
    })
    if not confirmed or confirmed[0].get("status") != "playing":
        raise Exception(
            "Supabase n'a pas confirmé le démarrage. Vérifie les politiques RLS UPDATE de la table games."
        )

    st.session_state.game = confirmed[0]
    st.session_state.multi_timer_question = None
    st.session_state.multi_started_at = None
    navigate("multiplayer")


# ---------------- ANSWERS --------------------------

def has_answered(game_id, player_id, question_id):
    answers = db_get("game_answers", {
        "game_id": f"eq.{game_id}",
        "player_id": f"eq.{player_id}",
        "question_id": f"eq.{question_id}",
        "limit": "1"
    })
    return bool(answers)


def submit_multiplayer_answer(question, answer_index, points=0):
    game = st.session_state.game
    player = st.session_state.player

    try:
        if has_answered(game["id"], player["id"], question["id"]):
            return None

        correct = (
            answer_index >= 0
            and answer_index == int(question["correct_index"])
        )

        links = db_get("game_players", {
            "game_id": f"eq.{game['id']}",
            "player_id": f"eq.{player['id']}",
            "limit": "1"
        })

        if not links:
            st.error("Joueur introuvable dans game_players.")
            return False

        # Enregistre la réponse une seule fois.
        db_post("game_answers", {
            "game_id": game["id"],
            "player_id": player["id"],
            "question_id": question["id"],
            "answer_index": answer_index
        })

        if correct:
            awarded_points = max(0, int(points))
            current_score = int(links[0].get("score") or 0)
            new_score = current_score + awarded_points

            db_patch("game_players", {
                "game_id": f"eq.{game['id']}",
                "player_id": f"eq.{player['id']}"
            }, {
                "score": new_score
            })

            # Vérification réelle de l'écriture dans Supabase.
            check = db_get("game_players", {
                "game_id": f"eq.{game['id']}",
                "player_id": f"eq.{player['id']}",
                "limit": "1"
            })

            if not check or int(check[0].get("score") or 0) != new_score:
                raise Exception(
                    "Supabase n'a pas confirmé la mise à jour du score. "
                    "Vérifie les règles RLS et les droits UPDATE de game_players."
                )

        return correct

    except Exception as e:
        st.error(f"Erreur de réponse : {e}")
        return False


# ---------------- LEADERBOARD -------------------

def show_leaderboard():
    st.markdown("## 🏆 NEXORA // GLOBAL RANKING")
    st.caption("Classement global basé sur les points cumulés en multijoueur.")

    try:
        links = db_get("game_players", {
            "select": "player_id,score",
            "limit": "5000"
        })
        players = db_get("players", {
            "select": "id,pseudo",
            "limit": "5000"
        })

        player_names = {str(p["id"]): p["pseudo"] for p in players}
        # Start with all registered users at zero. Then add every room score.
        # This keeps newly registered players visible before their first match.
        scores = {pid: 0 for pid in player_names}

        for link in links:
            pid = str(link["player_id"])
            if pid in scores:
                scores[pid] += int(link.get("score") or 0)

        ranking = sorted(
            scores.items(),
            key=lambda item: item[1],
            reverse=True
        )

        ranking = [
            (pid, score, player_names[pid])
            for pid, score in ranking
            if pid in player_names
        ]

        if not ranking:
            st.info("Le classement est encore vide.")
            return

        top_cols = st.columns(3)
        podium = ranking[:3]
        medals = ["🥇", "🥈", "🥉"]
        labels = ["CHAMPION", "RUNNER-UP", "THIRD PLACE"]

        for idx, col in enumerate(top_cols):
            with col:
                if idx < len(podium):
                    _, score, pseudo = podium[idx]
                    st.markdown(
                        f"""
                        <div class="panel" style="text-align:center;min-height:145px;">
                            <div style="font-size:30px">{medals[idx]}</div>
                            <div style="font-size:11px;letter-spacing:2px;color:#8feeff">{labels[idx]}</div>
                            <div style="font-size:20px;font-weight:900;margin:9px 0">{pseudo}</div>
                            <div style="font-family:Orbitron;color:#50eaff;font-size:23px">{score:,} PTS</div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

        st.markdown("### ALL PLAYERS")
        for i, (pid, score, pseudo) in enumerate(ranking, 1):
            medal = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else "◆"
            st.markdown(
                f"""
                <div class="panel" style="padding:15px 20px;display:flex;justify-content:space-between;align-items:center;">
                    <span><b style="color:#50eaff">{i:02d}</b> &nbsp; {medal} &nbsp; <b>{pseudo}</b></span>
                    <span style="font-family:Orbitron;color:#50eaff;font-weight:800">{score:,} PTS</span>
                </div>
                """,
                unsafe_allow_html=True
            )

    except Exception as e:
        st.error(f"Classement indisponible : {e}")


# ==================================================
# APPLICATION
# ==================================================

st.markdown("""
<div class="hero">
<h1>NEXORA</h1>
<p>THE NEXT LEVEL OF KNOWLEDGE · PLAY · COMPETE · DOMINATE</p>
</div>
""", unsafe_allow_html=True)

player = st.session_state.player


# ---------------- LOGIN ----------------------------

if not player:

    st.markdown("## 👤 Bienvenue dans l'arène")

    st.markdown(
        '<div class="panel">Entre ton pseudo pour commencer à jouer.</div>',
        unsafe_allow_html=True
    )

    pseudo = st.text_input(
        "Ton pseudo",
        placeholder="Choisis ton pseudo..."
    )

    if st.button("ENTRER DANS L'ARÈNE"):
        login(pseudo)

    st.stop()


# ---------------- NAVIGATION -----------------------

col1, col2 = st.columns([4, 1])

with col1:
    st.markdown(f"### 👤 {player['pseudo']}")

with col2:
    if st.button("Déconnexion"):
        st.session_state.player = None
        st.session_state.game = None
        st.session_state.multi_timer_question = None
        st.session_state.multi_started_at = None
        navigate("home")

st.divider()


# ---------------- HOME -----------------------------

if st.session_state.page == "home":

    st.markdown("## WELCOME TO NEXORA")
    st.write("Entre dans l’arène. Réponds vite. Grimpe dans le classement.")

    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown("""
        <div class="panel">
        <h2>🎯 SOLO ARENA</h2>
        Entraîne-toi et bats ton record.
        </div>
        """, unsafe_allow_html=True)

        if st.button("JOUER EN SOLO"):
            navigate("solo_setup")

    with c2:
        st.markdown("""
        <div class="panel">
        <h2>⚡ MULTIPLAYER</h2>
        Défie tes amis en ligne.
        </div>
        """, unsafe_allow_html=True)

        if st.button("JOUER EN MULTI"):
            navigate("multi")

    with c3:
        st.markdown("""
        <div class="panel">
        <h2>🏆 GLOBAL RANKING</h2>
        Découvre les meilleurs joueurs.
        </div>
        """, unsafe_allow_html=True)

        if st.button("VOIR LE CLASSEMENT"):
            navigate("ranking")



# ---------------- SOLO SETUP ----------------------

elif st.session_state.page == "solo_setup":

    st.markdown("## 🎯 MODE SOLO")

    try:
        categories = ["Toutes"] + get_categories()

        category = st.selectbox(
            "Choisir une catégorie",
            categories
        )

        number = st.selectbox(
            "Nombre de questions",
            [5, 10, 15, 20]
        )

        if st.button("🚀 COMMENCER LA PARTIE"):

            questions = get_questions(category)

            if not questions:
                st.warning("Aucune question disponible.")

            else:
                random.shuffle(questions)

                st.session_state.solo_questions = questions[:number]
                st.session_state.solo_index = 0
                st.session_state.solo_score = 0
                st.session_state.solo_answered = False
                st.session_state.solo_feedback = None
                st.session_state.solo_points_earned = 0
                st.session_state.solo_timeout = False
                st.session_state.solo_started_at = None

                navigate("solo_game")
                st.rerun()

    except Exception as e:
        st.error(f"Erreur : {e}")


# ---------------- SOLO GAME -----------------------

elif st.session_state.page == "solo_game":

    st.markdown("## ⚡ NEXORA // SOLO ARENA")

    questions = st.session_state.get("solo_questions", [])

    if not questions:
        st.error("Aucune question disponible.")
        if st.button("RETOUR"):
            navigate("solo_setup")

    else:
        index = st.session_state.solo_index

        if "solo_score" not in st.session_state:
            st.session_state.solo_score = 0

        if st.session_state.get("solo_timer_index") != index:
            st.session_state.solo_timer_index = index
            st.session_state.solo_start_time = time.time()
            st.session_state.solo_answered = False
            st.session_state.solo_feedback = None
            st.session_state.solo_last_points = 0

        if index >= len(questions):
            st.markdown("## 🏆 RUN COMPLETE")
            st.metric("FINAL SCORE", f"{st.session_state.solo_score} points")
            st.write(f"Questions terminées : {len(questions)}")

            if st.button("REJOUER"):
                st.session_state.page = "solo_setup"
                st.rerun()

            if st.button("🏠 RETOUR À L'ACCUEIL", use_container_width=True):
                navigate("home")

        else:
            question = questions[index]
            options = get_options(question)

            st.progress((index + 1) / len(questions))
            st.caption(f"QUESTION {index + 1} / {len(questions)}")
            st.markdown("---")
            st.subheader(question.get("question", "Question introuvable"))

            if not st.session_state.solo_answered:
                elapsed, remaining = show_timer(
                    st.session_state.solo_start_time,
                    f"solo_timer_{index}"
                )

                if remaining <= 0:
                    st.session_state.solo_answered = True
                    st.session_state.solo_feedback = "timeout"
                    st.rerun()

            if not options:
                st.error("Aucune réponse disponible.")
            else:
                selected = st.radio(
                    "Choisis ta réponse :",
                    options,
                    key=f"solo_answer_{index}",
                    disabled=st.session_state.solo_answered
                )

                if not st.session_state.solo_answered:
                    if st.button("VALIDER MA RÉPONSE"):
                        elapsed = time.time() - st.session_state.solo_start_time

                        if elapsed >= TIME_LIMIT:
                            st.session_state.solo_feedback = "timeout"
                        else:
                            correct_index = int(question["correct_index"])
                            selected_index = options.index(selected)

                            if selected_index == correct_index:
                                points = calculate_points(elapsed)
                                st.session_state.solo_score += points
                                st.session_state.solo_feedback = "correct"
                                st.session_state.solo_last_points = points
                            else:
                                st.session_state.solo_feedback = "incorrect"

                        st.session_state.solo_answered = True
                        st.rerun()

            if st.session_state.solo_answered:
                correct_index = int(question["correct_index"])

                if st.session_state.solo_feedback == "correct":
                    st.success(
                        f"✅ Bonne réponse ! +{st.session_state.solo_last_points} points"
                    )
                elif st.session_state.solo_feedback == "incorrect":
                    st.error("❌ Mauvaise réponse.")
                else:
                    st.warning("⏰ Temps écoulé !")

                st.info(f"Bonne réponse : {options[correct_index]}")

                explanation = question.get("explanation")
                if explanation:
                    st.write("**Explication :**")
                    st.write(explanation)

                st.metric("SCORE ACTUEL", f"{st.session_state.solo_score} points")

                if st.button("QUESTION SUIVANTE ➜"):
                    st.session_state.solo_index += 1
                    st.rerun()


# ---------------- MULTIPLAYER MENU -----------------

elif st.session_state.page == "multi":

    st.markdown("## ⚡ MULTIJOUEUR")

    c1, c2 = st.columns(2)

    with c1:
        st.markdown("""
        <div class="panel">
        <h2>➕ CRÉER UNE SALLE</h2>
        Crée ta propre partie et invite tes amis.
        </div>
        """, unsafe_allow_html=True)

        if st.button("CRÉER UNE SALLE"):
            create_game()

    with c2:
        st.markdown("""
        <div class="panel">
        <h2>🔑 REJOINDRE</h2>
        Entre le code de ton ami.
        </div>
        """, unsafe_allow_html=True)

        code = st.text_input(
            "Code de la salle",
            max_chars=6
        )

        if st.button("REJOINDRE LA SALLE"):
            join_game(code)

    if st.button("RETOUR"):
        navigate("home")


# ---------------- LOBBY ----------------------------

elif st.session_state.page == "lobby":

    # Actualisation automatique : tous les joueurs détectent le lancement
    # sans devoir cliquer sur « Actualiser ».
    st_autorefresh(interval=1500, key=f"lobby_poll_{st.session_state.game['id']}")
    refresh_game()
    game = st.session_state.game

    if game.get("status") == "playing":
        st.session_state.multi_timer_question = None
        st.session_state.multi_started_at = None
        navigate("multiplayer")

    st.markdown("## 🎮 SALLE D'ATTENTE")

    st.markdown(
        f'<div class="code">{game["code"]}</div>',
        unsafe_allow_html=True
    )

    st.markdown("### 👥 JOUEURS CONNECTÉS")

    try:
        people = get_room_players(game["id"])

        for person in people:
            st.markdown(
                f"- 🟢 **{person['pseudo']}**"
            )

        st.caption(f"{len(people)} joueur(s)")

    except Exception as e:
        st.error(str(e))

    is_host = (
        str(game["host_id"]) == str(player["id"])
    )

    if is_host:

        if st.button("🚀 LANCER LA PARTIE"):
            try:
                start_game()
            except Exception as e:
                st.error(f"Impossible de lancer : {e}")

    else:
        st.info("En attente du lancement par l'hôte...")

    if st.button("ACTUALISER LA SALLE"):
        st.rerun()

    if st.button("QUITTER LA SALLE"):
        st.session_state.game = None
        navigate("multi")


# ---------------- MULTIPLAYER GAME -----------------

elif st.session_state.page == "multiplayer":

    refresh_game()
    game = st.session_state.game

    if game["status"] == "finished":

        st.markdown("## 🏁 PARTIE TERMINÉE")

        try:
            people = get_room_players(game["id"])

            for person in sorted(
                people,
                key=lambda x: x["score"],
                reverse=True
            ):
                st.write(
                    f"🏆 {person['pseudo']} — {person['score']} points"
                )

        except Exception as e:
            st.error(str(e))

        if st.button("ACCUEIL"):
            st.session_state.game = None
            st.session_state.multi_timer_question = None
            st.session_state.multi_started_at = None
            navigate("home")

    else:

        st.markdown("## ⚡ NEXORA // MULTIPLAYER ARENA")

        try:
            all_questions = get_questions()

            # get_questions() is ordered by id, so every client shuffles the
            # exact same source list with the same room seed.
            rng = random.Random(str(game["code"]))
            rng.shuffle(all_questions)

            questions = all_questions[:10]

            if not questions:
                st.warning("Aucune question disponible.")

            else:

                player_answers = db_get("game_answers", {
                    "game_id": f"eq.{game['id']}",
                    "player_id": f"eq.{player['id']}"
                })

                answered_ids = {
                    str(a["question_id"])
                    for a in player_answers
                }

                remaining_questions = [
                    q for q in questions
                    if str(q["id"]) not in answered_ids
                ]

                if not remaining_questions:

                    st.success(
                        "Tu as terminé toutes les questions !"
                    )

                    st.markdown("### 🏆 SCORES")

                    people = get_room_players(game["id"])

                    for person in sorted(
                        people,
                        key=lambda x: x["score"],
                        reverse=True
                    ):
                        st.write(
                            f"**{person['pseudo']}** — {person['score']} points"
                        )

                    if str(game["host_id"]) == str(player["id"]):

                        if st.button("TERMINER LA PARTIE"):

                            db_patch("games", {
                                "id": f"eq.{game['id']}"
                            }, {
                                "status": "finished"
                            })

                            st.rerun()

                    else:
                        st.info(
                            "En attente de la fin de partie par l'hôte."
                        )

                else:

                    q = remaining_questions[0]

                    timer_question = (
                        f"{game['id']}_{q['id']}"
                    )

                    # One timer per player and question.
                    if (
                        st.session_state.multi_timer_question
                        != timer_question
                    ):
                        st.session_state.multi_timer_question = timer_question
                        st.session_state.multi_started_at = time.time()

                    if st.session_state.multi_started_at is None:
                        st.session_state.multi_started_at = time.time()

                    elapsed, remaining_time = show_timer(
                        st.session_state.multi_started_at,
                        f"multi_timer_{timer_question}"
                    )

                    st.progress(
                        len(answered_ids) / len(questions)
                    )

                    st.caption(
                        f"QUESTION {len(answered_ids) + 1}/10"
                    )

                    st.markdown(f"## {q['question']}")

                    if remaining_time <= 0:

                        result = submit_multiplayer_answer(
                            q,
                            -1,
                            0
                        )

                        st.session_state.multi_timer_question = None
                        st.session_state.multi_started_at = None

                        st.warning(
                            "⏰ Temps écoulé. 0 point."
                        )

                        st.rerun()

                    options = get_options(q)
                    if not options:
                        st.error("Cette question ne contient aucune proposition de réponse.")
                        st.stop()

                    choice = st.radio(
                        "Ta réponse :",
                        options,
                        index=None,
                        key=f"multi_{game['id']}_{player['id']}_{q['id']}",
                        horizontal=False
                    )

                    if st.button("VALIDER MA RÉPONSE"):

                        elapsed = (
                            time.time()
                            - st.session_state.multi_started_at
                        )

                        if choice is None:
                            st.warning("Choisis une réponse.")

                        elif elapsed >= TIME_LIMIT:

                            submit_multiplayer_answer(
                                q,
                                -1,
                                0
                            )

                            st.session_state.multi_timer_question = None
                            st.session_state.multi_started_at = None

                            st.warning(
                                "⏰ Temps écoulé. 0 point."
                            )

                            st.rerun()

                        else:

                            answer_index = options.index(choice)

                            correct = (
                                answer_index
                                == int(q["correct_index"])
                            )

                            points = (
                                calculate_points(elapsed)
                                if correct else 0
                            )

                            result = submit_multiplayer_answer(
                                q,
                                answer_index,
                                points
                            )

                            st.session_state.multi_timer_question = None
                            st.session_state.multi_started_at = None

                            if result is True:
                                st.success(
                                    f"Bonne réponse ! +{points} points"
                                )

                            elif result is False:
                                st.info(
                                    "Réponse incorrecte. 0 point."
                                )

                            st.rerun()

                if st.button("ACTUALISER"):
                    st.rerun()

        except Exception as e:
            st.error(
                f"Erreur pendant la partie : {e}"
            )


# ---------------- LEADERBOARD ----------------------

elif st.session_state.page == "ranking":

    show_leaderboard()

    if st.button("RETOUR À L'ACCUEIL"):
        navigate("home")


# ---------------- FOOTER ---------------------------

st.divider()

st.markdown(
    """
    <p style="text-align:center;color:#8291b2">
    NEXORA · THINK FASTER · PLAY SMARTER
    </p>
    """,
    unsafe_allow_html=True
)
