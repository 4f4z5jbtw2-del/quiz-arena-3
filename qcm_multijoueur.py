
import streamlit as st
import requests
import random
import string
import time
import uuid
import json
from streamlit_autorefresh import st_autorefresh

# ============================================================
# NEXORA 3.0 — SECRET HEADQUARTERS
# Compatible con el SQL NEXORA que acabas de ejecutar.
# Tablas: players, games, game_players, questions,
#         game_answers, solo_answers
# RPC: nexora_submit_solo, nexora_submit_multi
# ============================================================

st.set_page_config(
    page_title="NEXORA | Secret Headquarters",
    page_icon="🛰️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- CONFIGURACIÓN ----------------

try:
    SUPABASE_URL = st.secrets["SUPABASE_URL"].strip().rstrip("/")
    SUPABASE_KEY = st.secrets["SUPABASE_KEY"].strip()
except Exception:
    st.error("Faltan SUPABASE_URL y SUPABASE_KEY en los secretos de Streamlit.")
    st.stop()

API = SUPABASE_URL + "/rest/v1"

HEADERS = {
    "apikey": SUPABASE_KEY,
    "Authorization": "Bearer " + SUPABASE_KEY,
    "Content-Type": "application/json",
    "Prefer": "return=representation"
}

TIME_LIMIT = 15
MULTI_QUESTION_COUNT = 10


# ---------------- BASE DE DATOS ----------------

def check_response(response):
    if not response.ok:
        raise Exception(response.text)
    if response.text:
        return response.json()
    return None


def db_get(table, params=None):
    response = requests.get(
        f"{API}/{table}",
        headers=HEADERS,
        params=params or {},
        timeout=15
    )
    return check_response(response) or []


def db_post(table, data):
    response = requests.post(
        f"{API}/{table}",
        headers=HEADERS,
        json=data,
        timeout=15
    )
    return check_response(response) or []


def db_patch(table, params, data):
    response = requests.patch(
        f"{API}/{table}",
        headers=HEADERS,
        params=params,
        json=data,
        timeout=15
    )
    return check_response(response) or []


def db_rpc(function_name, payload):
    response = requests.post(
        f"{API}/rpc/{function_name}",
        headers=HEADERS,
        json=payload,
        timeout=20
    )
    return check_response(response)


# ---------------- DISEÑO ----------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Rajdhani:wght@400;500;600;700&family=Orbitron:wght@400;500;600;700;800;900&display=swap');

.stApp {
    background:
        radial-gradient(ellipse at 50% -15%, #263c4b 0%, transparent 42%),
        radial-gradient(ellipse at 0% 50%, #172c35 0%, transparent 35%),
        linear-gradient(145deg,#070d12,#0b141a 55%,#080d12);
    color: #e8f0ed;
}

[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    max-width: 1250px;
    padding-top: 2rem;
    padding-bottom: 4rem;
}

h1,h2,h3,h4,p,label,span {
    color: #e8f0ed;
}

h1,h2,h3 {
    font-family: 'Rajdhani', sans-serif;
    font-weight: 700;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg,#101c22,#091116);
    border-right: 1px solid #293d42;
}

[data-testid="stSidebar"] * {
    color: #dce8e2;
}

.nexora-hero {
    position: relative;
    overflow: hidden;
    padding: 38px 35px;
    border: 1px solid #52675b;
    border-radius: 20px;
    background:
        linear-gradient(110deg,rgba(13,25,28,.98),rgba(22,39,39,.94)),
        #101c20;
    box-shadow: 0 15px 55px #0008;
    margin-bottom: 24px;
}

.nexora-hero:after {
    content: "";
    position: absolute;
    right: -80px;
    top: -150px;
    width: 400px;
    height: 400px;
    border: 1px solid #b68b4c33;
    border-radius: 50%;
    box-shadow: 0 0 0 35px #b68b4c0c,
                0 0 0 75px #b68b4c08;
}

.nexora-kicker {
    font-family: 'Orbitron', sans-serif;
    font-size: 10px;
    letter-spacing: 4px;
    color: #c39b61;
    font-weight: 700;
}

.nexora-title {
    font-family: 'Orbitron', sans-serif;
    font-size: clamp(32px,5vw,58px);
    font-weight: 900;
    letter-spacing: 4px;
    color: #f0eee3;
    margin: 15px 0 8px 0;
    text-shadow: 0 0 25px #c39b6133;
}

.nexora-subtitle {
    color: #a9bbb3;
    font-family: 'Rajdhani',sans-serif;
    font-size: 19px;
    letter-spacing: 1px;
}

.panel {
    background: linear-gradient(145deg,#17252a,#101b20);
    border: 1px solid #35494a;
    border-radius: 15px;
    padding: 22px;
    margin-bottom: 14px;
    box-shadow: 0 8px 24px #0004;
}

.panel-gold {
    border-color: #927344;
    background: linear-gradient(145deg,#29251c,#151d1e);
}

.eyebrow {
    color: #c39b61;
    font-family: 'Orbitron',sans-serif;
    font-size: 10px;
    letter-spacing: 2px;
}

.big-number {
    font-family: 'Orbitron',sans-serif;
    color: #e1bd7c;
    font-size: 30px;
    font-weight: 800;
}

.room-code {
    font-family: 'Orbitron',sans-serif;
    text-align: center;
    font-size: 36px;
    letter-spacing: 8px;
    color: #e5c58b;
    background: #111b1e;
    border: 1px dashed #b18b52;
    border-radius: 14px;
    padding: 22px;
}

.question-box {
    background: linear-gradient(145deg,#1b2b30,#111c21);
    border: 1px solid #64756a;
    border-radius: 18px;
    padding: 28px;
    margin: 18px 0;
}

div.stButton > button {
    width: 100%;
    min-height: 46px;
    border-radius: 10px;
    border: 1px solid #89734f;
    background: linear-gradient(100deg,#a17b43,#71562f);
    color: #fff9ec;
    font-family: 'Rajdhani',sans-serif;
    font-size: 17px;
    font-weight: 700;
    letter-spacing: 1px;
    transition: .2s;
}

div.stButton > button:hover {
    border-color: #e7c78b;
    background: linear-gradient(100deg,#c09a5c,#8b693b);
    color: white;
    box-shadow: 0 0 18px #c39b6133;
}

div[data-testid="stMetric"] {
    background: #142126;
    border: 1px solid #3c5150;
    border-radius: 13px;
    padding: 16px;
}

div[data-testid="stMetricValue"] {
    color: #e3c18a;
    font-family: 'Orbitron',sans-serif;
}

.stProgress > div > div > div {
    background-color: #b18b52;
}

[data-testid="stRadio"] label {
    background: #17252a;
    border: 1px solid #34494a;
    padding: 10px 14px;
    border-radius: 9px;
    margin-bottom: 7px;
}

hr {
    border-color: #34494a;
}

small {
    color: #9fb0a8;
}

footer {
    visibility: hidden;
}

/* ==========================================
   NEXORA FIX — VISIBILIDAD EN ORDENADOR
   ========================================== */

.stApp input,
.stApp textarea {
    background-color: #17252a !important;
    color: #e8f0ed !important;
    -webkit-text-fill-color: #e8f0ed !important;
    border-color: #52675b !important;
}

[data-baseweb="select"] > div {
    background-color: #17252a !important;
    color: #e8f0ed !important;
    border-color: #52675b !important;
}

[data-baseweb="select"] span {
    color: #e8f0ed !important;
}

[data-baseweb="popover"],
[data-baseweb="menu"],
[role="listbox"] {
    background-color: #17252a !important;
    color: #e8f0ed !important;
}

[role="option"] {
    background-color: #17252a !important;
    color: #e8f0ed !important;
}

[role="option"]:hover {
    background-color: #35494a !important;
    color: #ffffff !important;
}

[data-baseweb="select"] [role="option"] *,
[data-baseweb="menu"] * {
    color: #e8f0ed !important;
}

.stApp input::placeholder,
.stApp textarea::placeholder {
    color: #9fb0a8 !important;
    -webkit-text-fill-color: #9fb0a8 !important;
}

[data-testid="stSelectbox"],
[data-testid="stMultiSelect"],
[data-testid="stNumberInput"],
[data-testid="stTextInput"] {
    color: #e8f0ed !important;
}

</style>
""", unsafe_allow_html=True)


def show_header():
    st.markdown("""
    <div class="nexora-hero">
        <div class="nexora-kicker">CLASSIFIED NETWORK · ACCESS LEVEL 03</div>
        <div class="nexora-title">NEXORA</div>
        <div class="nexora-subtitle">
            SECRET HEADQUARTERS · KNOWLEDGE OPERATIONS
        </div>
    </div>
    """, unsafe_allow_html=True)


# ---------------- SESIÓN ----------------

DEFAULTS = {
    "player": None,
    "game_id": None,
    "mode": None,
    "solo_questions": [],
    "solo_index": 0,
    "solo_score": 0,
    "solo_started": None,
    "solo_feedback": None,
    "solo_event": None,
    "solo_saved": False,
    "message": None
}

for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value


def reset_game_session():
    st.session_state.game_id = None
    st.session_state.mode = None
    st.session_state.solo_questions = []
    st.session_state.solo_index = 0
    st.session_state.solo_score = 0
    st.session_state.solo_started = None
    st.session_state.solo_feedback = None
    st.session_state.solo_event = None
    st.session_state.solo_saved = False


# ---------------- JUGADORES ----------------

def login(pseudo):
    pseudo = pseudo.strip()

    if not pseudo:
        st.warning("Introduce un nombre de jugador.")
        return

    if len(pseudo) > 20:
        st.warning("El nombre no puede superar 20 caracteres.")
        return

    try:
        existing = db_get("players", {
            "pseudo": f"eq.{pseudo}",
            "limit": "1"
        })

        if existing:
            player = existing[0]
        else:
            created = db_post("players", {"pseudo": pseudo})
            if not created:
                raise Exception("Supabase no ha devuelto el jugador.")
            player = created[0]

        st.session_state.player = player
        st.rerun()

    except Exception as e:
        st.error(f"No se pudo entrar: {e}")


# ---------------- PREGUNTAS ----------------

def get_questions(category=None):
    params = {
        "select": "id,category,question,options,correct_index,explanation",
        "limit": "1000",
        "order": "id.asc"
    }

    if category and category != "Toutes les catégories":
        params["category"] = f"eq.{category}"

    return db_get("questions", params)


def get_options(question):
    options = question.get("options") or []

    if isinstance(options, str):
        options = json.loads(options)

    return options


def get_categories():
    rows = get_questions()
    return sorted(set(
        row["category"]
        for row in rows
        if row.get("category")
    ))


def prepare_multi_questions(game_id):
    """
    Tous les appareils créent exactement la même liste.
    Aucun champ supplémentaire dans games n'est nécessaire.
    """
    questions = get_questions()

    if not questions:
        return []

    questions = sorted(questions, key=lambda q: int(q["id"]))

    rng = random.Random(str(game_id))
    rng.shuffle(questions)

    return questions[:min(MULTI_QUESTION_COUNT, len(questions))]


# ---------------- CLASSEMENT ----------------

def get_leaderboard():
    return db_get("players", {
        "select": "id,pseudo,total_score",
        "order": "total_score.desc",
        "limit": "50"
    })


def show_leaderboard():
    st.markdown("## 🏆 CLASSEMENT MONDIAL")
    st.caption("Classement calculé avec les points réellement enregistrés dans Supabase.")

    try:
        ranking = get_leaderboard()
        ranking = [
            p for p in ranking
            if int(p.get("total_score") or 0) > 0
        ]

        if not ranking:
            st.info("Le classement apparaîtra après les premières parties.")
            return

        for position, player in enumerate(ranking, 1):
            medals = {1: "🥇", 2: "🥈", 3: "🥉"}
            medal = medals.get(position, f"#{position}")
            score = int(player.get("total_score") or 0)

            st.markdown(f"""
            <div class="panel">
                <div style="display:flex;justify-content:space-between;align-items:center">
                    <div>
                        <span style="color:#c39b61;font-size:21px">{medal}</span>
                        <strong style="font-size:19px;margin-left:12px">
                            {player.get("pseudo", "Joueur")}
                        </strong>
                    </div>
                    <div class="big-number">{score:,} PTS</div>
                </div>
            </div>
            """.replace(",", " "), unsafe_allow_html=True)

    except Exception as e:
        st.error(f"Classement indisponible : {e}")


# ---------------- SOLO ----------------

def submit_solo_answer(question, answer_index, elapsed):
    player = st.session_state.player

    if not st.session_state.solo_event:
        st.session_state.solo_event = str(uuid.uuid4())

    result = db_rpc("nexora_submit_solo", {
        "p_event_id": st.session_state.solo_event,
        "p_player_id": player["id"],
        "p_question_id": str(question["id"]),
        "p_answer_index": int(answer_index),
        "p_elapsed_seconds": float(max(0, elapsed))
    })

    if isinstance(result, list) and result:
        result = result[0]

    if not isinstance(result, dict):
        raise Exception(f"Réponse inattendue de Supabase : {result}")

    points = int(result.get("points") or 0)
    correct = bool(result.get("correct"))

    st.session_state.solo_score += points

    options = get_options(question)
    correct_index = int(question["correct_index"])
    good_answer = options[correct_index] if 0 <= correct_index < len(options) else "—"

    selected = (
        options[answer_index]
        if 0 <= answer_index < len(options)
        else "Temps écoulé"
    )

    st.session_state.solo_feedback = {
        "correct": correct,
        "points": points,
        "question": question.get("question", ""),
        "selected": selected,
        "good": good_answer,
        "explanation": question.get("explanation") or ""
    }

    st.session_state.solo_event = None


def start_solo(category, amount):
    questions = get_questions(category)

    if not questions:
        st.error("Aucune question disponible dans cette catégorie.")
        return

    random.shuffle(questions)

    st.session_state.solo_questions = questions[:amount]
    st.session_state.solo_index = 0
    st.session_state.solo_score = 0
    st.session_state.solo_feedback = None
    st.session_state.solo_event = None
    st.session_state.solo_saved = False
    st.session_state.solo_started = time.time()
    st.session_state.mode = "solo"
    st.rerun()


def render_solo():
    questions = st.session_state.solo_questions
    index = st.session_state.solo_index

    if index >= len(questions):
        st.markdown("## 🏁 MISSION TERMINÉE")

        st.metric("SCORE FINAL", f"{st.session_state.solo_score:,} PTS")

        correct_count = 0
        st.success("Tes réponses ont été enregistrées dans le classement global.")

        st.markdown("### Rapport de mission")

        if st.button("RETOUR AU QUARTIER GÉNÉRAL"):
            reset_game_session()
            st.rerun()

        return

    question = questions[index]
    options = get_options(question)

    if st.session_state.solo_feedback is not None:
        feedback = st.session_state.solo_feedback

        if feedback["correct"]:
            st.success(f"Bonne réponse ! +{feedback['points']} points")
        else:
            st.error("Réponse incorrecte.")

        st.markdown(f"**Ta réponse :** {feedback['selected']}")
        st.markdown(f"**Bonne réponse :** {feedback['good']}")

        if feedback["explanation"]:
            st.info(feedback["explanation"])

        st.metric("SCORE", f"{st.session_state.solo_score:,} PTS")

        if st.button("QUESTION SUIVANTE"):
            st.session_state.solo_feedback = None
            st.session_state.solo_index += 1
            st.session_state.solo_started = time.time()
            st.rerun()

        return

    st_autorefresh(interval=500, key=f"solo_timer_{index}")

    if st.session_state.solo_started is None:
        st.session_state.solo_started = time.time()

    elapsed = time.time() - st.session_state.solo_started
    remaining = max(0, TIME_LIMIT - elapsed)

    st.progress((index + 1) / len(questions),
                text=f"MISSION SOLO · QUESTION {index + 1}/{len(questions)}")

    st.markdown(f"""
    <div class="question-box">
        <div class="eyebrow">QUESTION DE MISSION</div>
        <h2>{question.get("category") or "GÉNÉRAL"}</h2>
        <h3>{question["question"]}</h3>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(f"### ⏱️ {remaining:04.1f} secondes restantes")
    st.progress(remaining / TIME_LIMIT)

    choice = st.radio(
        "Sélectionne ta réponse :",
        options,
        index=None,
        key=f"solo_choice_{index}"
    )

    if remaining <= 0:
        try:
            submit_solo_answer(question, -1, TIME_LIMIT)
            st.rerun()
        except Exception as e:
            st.error(f"Erreur d'enregistrement : {e}")
        return

    if st.button("VALIDER MA RÉPONSE"):
        if choice is None:
            st.warning("Sélectionne une réponse.")
        else:
            answer_index = options.index(choice)
            try:
                submit_solo_answer(question, answer_index, elapsed)
                st.rerun()
            except Exception as e:
                st.error(f"Impossible d'enregistrer la réponse : {e}")


# ---------------- MULTIJOUEUR ----------------

def new_room_code():
    return "".join(
        random.choices(string.ascii_uppercase + string.digits, k=6)
    )


def create_room(player):
    code = new_room_code()

    games = db_post("games", {
        "code": code,
        "host_id": player["id"],
        "status": "waiting"
    })

    if not games:
        raise Exception("La salle n'a pas été créée.")

    game = games[0]

    db_post("game_players", {
        "game_id": game["id"],
        "player_id": player["id"],
        "score": 0
    })

    return game


def join_room(code, player):
    code = code.strip().upper()

    games = db_get("games", {
        "code": f"eq.{code}",
        "status": "eq.waiting",
        "limit": "1"
    })

    if not games:
        raise Exception("Salle introuvable ou déjà lancée.")

    game = games[0]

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

    return game


def get_game(game_id):
    rows = db_get("games", {
        "id": f"eq.{game_id}",
        "limit": "1"
    })
    return rows[0] if rows else None


def get_participants(game_id):
    links = db_get("game_players", {
        "game_id": f"eq.{game_id}",
        "select": "player_id,score",
        "limit": "100"
    })

    participants = []

    for link in links:
        people = db_get("players", {
            "id": f"eq.{link['player_id']}",
            "select": "id,pseudo",
            "limit": "1"
        })

        if people:
            participants.append({
                "player_id": link["player_id"],
                "pseudo": people[0]["pseudo"],
                "score": int(link.get("score") or 0)
            })

    return participants


def start_room(game, player):
    if game["host_id"] != player["id"]:
        raise Exception("Seul l'hôte peut lancer la partie.")

    if game["status"] != "waiting":
        return

    questions = prepare_multi_questions(game["id"])

    if not questions:
        raise Exception("Aucune question disponible.")

    db_patch("games", {
        "id": f"eq.{game['id']}",
        "status": "eq.waiting"
    }, {
        "status": "playing"
    })

    updated = get_game(game["id"])

    if not updated or updated["status"] != "playing":
        raise Exception("Supabase n'a pas confirmé le lancement.")


def submit_multi_answer(game, player, question, answer_index, elapsed):
    result = db_rpc("nexora_submit_multi", {
        "p_game_id": game["id"],
        "p_player_id": player["id"],
        "p_question_id": str(question["id"]),
        "p_answer_index": int(answer_index),
        "p_elapsed_seconds": float(max(0, elapsed))
    })

    if isinstance(result, list) and result:
        result = result[0]

    if not isinstance(result, dict):
        raise Exception(f"Réponse inattendue de Supabase : {result}")

    return result


def get_multi_progress(game_id, participants, questions):
    """
    Une question est validée collectivement quand tous les joueurs
    ont une réponse enregistrée pour cette question.
    """
    answers = db_get("game_answers", {
        "game_id": f"eq.{game_id}",
        "select": "player_id,question_id",
        "limit": "5000"
    })

    answered = {
        (str(row["player_id"]), str(row["question_id"]))
        for row in answers
    }

    completed = 0

    for question in questions:
        qid = str(question["id"])

        everyone_answered = all(
            (str(p["player_id"]), qid) in answered
            for p in participants
        )

        if everyone_answered:
            completed += 1
        else:
            break

    return completed, answered


def render_multi():
    game_id = st.session_state.game_id
    player = st.session_state.player

    st_autorefresh(
        interval=1500,
        key=f"multi_refresh_{game_id}"
    )

    game = get_game(game_id)

    if not game:
        st.error("Cette salle n'existe plus.")
        if st.button("RETOUR AU QUARTIER GÉNÉRAL"):
            reset_game_session()
            st.rerun()
        return

    participants = get_participants(game_id)

    st.markdown(f"""
    <div class="panel panel-gold">
        <div class="eyebrow">CONNEXION MULTIJOUEUR</div>
        <h2>SALLE {game["code"]}</h2>
        <p>Réseau sécurisé · Synchronisation active</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### 👥 AGENTS CONNECTÉS")

    for participant in participants:
        host_mark = " ★ HÔTE" if participant["player_id"] == game["host_id"] else ""
        st.write(
            f"**{participant['pseudo']}**{host_mark} "
            f"— {participant['score']:,} pts".replace(",", " ")
        )

    if game["status"] == "waiting":
        st.markdown(
            f'<div class="room-code">{game["code"]}</div>',
            unsafe_allow_html=True
        )

        st.info("En attente du lancement de la mission par l'hôte.")

        if game["host_id"] == player["id"]:
            if st.button("🚀 LANCER LA PARTIE"):
                try:
                    start_room(game, player)
                    st.rerun()
                except Exception as e:
                    st.error(f"Impossible de lancer : {e}")
        else:
            st.caption("L'hôte lancera la partie. Ton écran se mettra à jour automatiquement.")

        if st.button("QUITTER LA SALLE"):
            reset_game_session()
            st.rerun()

        return

    questions = prepare_multi_questions(game_id)

    if not questions:
        st.error("Impossible de charger les questions.")
        return

    completed, answered = get_multi_progress(
        game_id, participants, questions
    )

    if completed >= len(questions):
        db_patch("games", {
            "id": f"eq.{game_id}"
        }, {
            "status": "finished"
        })
        st.rerun()
        return

    if game["status"] == "finished":
        st.rerun()
        return

    question = questions[completed]
    question_id = str(question["id"])
    already_answered = (
        str(player["id"]), question_id
    ) in answered

    if already_answered:
        st.success("Réponse enregistrée. En attente des autres agents...")
        st.progress(completed / len(questions))
        st.info(
            f"Question {completed + 1}/{len(questions)} — "
            "La prochaine question apparaîtra lorsque tous les joueurs auront répondu."
        )

    else:
        timer_key = f"multi_start_{game_id}_{question_id}"

        if timer_key not in st.session_state:
            st.session_state[timer_key] = time.time()

        elapsed = time.time() - st.session_state[timer_key]
        remaining = max(0, TIME_LIMIT - elapsed)

        st.progress(
            completed / len(questions),
            text=f"MISSION MULTIJOUEUR · QUESTION {completed + 1}/{len(questions)}"
        )

        options = get_options(question)

        st.markdown(f"""
        <div class="question-box">
            <div class="eyebrow">MISSION EN COURS</div>
            <h2>{question.get("category") or "GÉNÉRAL"}</h2>
            <h3>{question["question"]}</h3>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(f"### ⏱️ {remaining:04.1f} secondes restantes")
        st.progress(remaining / TIME_LIMIT)

        choice = st.radio(
            "Sélectionne ta réponse :",
            options,
            index=None,
            key=f"multi_choice_{game_id}_{question_id}"
        )

        if remaining <= 0:
            try:
                submit_multi_answer(
                    game, player, question, -1, TIME_LIMIT
                )
                st.rerun()
            except Exception as e:
                st.error(f"Erreur d'enregistrement : {e}")
            return

        if st.button("VALIDER MA RÉPONSE"):
            if choice is None:
                st.warning("Sélectionne une réponse.")
            else:
                answer_index = options.index(choice)
                try:
                    submit_multi_answer(
                        game, player, question,
                        answer_index, elapsed
                    )
                    st.rerun()
                except Exception as e:
                    st.error(f"Impossible d'enregistrer : {e}")

    st.markdown("### 🏆 SCORES DE LA SALLE")

    current_scores = get_participants(game_id)
    current_scores.sort(
        key=lambda p: p["score"],
        reverse=True
    )

    for position, participant in enumerate(current_scores, 1):
        st.write(
            f"**{position}. {participant['pseudo']}** "
            f"— {participant['score']:,} pts".replace(",", " ")
        )

    if st.button("QUITTER LA PARTIE"):
        reset_game_session()
        st.rerun()


# ---------------- INTERFACE PRINCIPALE ----------------

show_header()

player = st.session_state.player

if not player:
    st.markdown("""
    <div class="panel panel-gold">
        <div class="eyebrow">IDENTIFICATION REQUISE</div>
        <h2>ACCÈS AU QUARTIER GÉNÉRAL</h2>
        <p>Identifie-toi pour accéder aux opérations NEXORA.</p>
    </div>
    """, unsafe_allow_html=True)

    pseudo = st.text_input(
        "IDENTIFIANT AGENT",
        max_chars=20,
        placeholder="Ton pseudo..."
    )

    if st.button("AUTHENTIFICATION"):
        login(pseudo)

    st.stop()


# ---------------- BARRE LATÉRALE ----------------

with st.sidebar:
    st.markdown("## 🛰️ NEXORA")
    st.markdown("### AGENT IDENTIFIÉ")
    st.success(player["pseudo"])

    st.caption(
        f"Score global : {int(player.get('total_score') or 0):,} pts"
        .replace(",", " ")
    )

    st.divider()

    if st.button("🏠 QUARTIER GÉNÉRAL"):
        reset_game_session()
        st.rerun()

    if st.button("🏆 CLASSEMENT MONDIAL"):
        reset_game_session()
        st.session_state.mode = "ranking"
        st.rerun()

    if st.button("🔄 CHANGER DE JOUEUR"):
        st.session_state.player = None
        reset_game_session()
        st.rerun()

    st.divider()
    st.caption("NEXORA NETWORK · SYSTEM ONLINE")


# ---------------- ROUTAGE DES PARTIES ----------------

if st.session_state.game_id:
    render_multi()
    st.stop()

if st.session_state.mode == "solo":
    render_solo()
    st.stop()

if st.session_state.mode == "ranking":
    show_leaderboard()
    st.stop()


# ---------------- ACCUEIL ----------------

st.markdown("## QUARTIER GÉNÉRAL")
st.caption("Choisis ton opération. Chaque réponse correcte augmente ton score global.")

col1, col2, col3 = st.columns(3)

col1.metric("MODE DE JEU", "SOLO")
col2.metric("MODE EN LIGNE", "MULTI")
col3.metric("TEMPS PAR QUESTION", "15 SEC")

tab_solo, tab_multi, tab_ranking = st.tabs([
    "🎯 OPÉRATION SOLO",
    "🌐 OPÉRATION MULTIJOUEUR",
    "🏆 CLASSEMENT"
])


# ---------------- TAB SOLO ----------------

with tab_solo:
    st.markdown("### 🎯 Entraînement individuel")
    st.write("Réponds rapidement pour gagner jusqu'à 1 000 points par question.")

    try:
        categories = ["Toutes les catégories"] + get_categories()

        category = st.selectbox(
            "Catégorie de mission",
            categories,
            key="solo_category"
        )

        available = get_questions(category)

        if available:
            amount = st.select_slider(
                "Nombre de questions",
                options=list(range(5, min(30, len(available)) + 1, 5))
                if len(available) >= 5 else [len(available)]
            )

            st.caption(f"{len(available)} questions disponibles.")

            if st.button("🚀 COMMENCER L'OPÉRATION SOLO"):
                start_solo(category, amount)
        else:
            st.warning("Aucune question disponible dans cette catégorie.")

    except Exception as e:
        st.error(f"Impossible de charger les questions : {e}")


# ---------------- TAB MULTI ----------------

with tab_multi:
    st.markdown("### 🌐 Opérations en équipe")
    st.write("Crée une salle et invite tes amis avec un code à six caractères.")

    left, right = st.columns(2)

    with left:
        st.markdown("""
        <div class="panel">
            <div class="eyebrow">NOUVELLE OPÉRATION</div>
            <h3>🛰️ CRÉER UNE SALLE</h3>
            <p>Tu seras l'hôte et tu pourras lancer la mission.</p>
        </div>
        """, unsafe_allow_html=True)

        if st.button("CRÉER MON SALON"):
            try:
                game = create_room(player)
                st.session_state.game_id = game["id"]
                st.session_state.mode = "multi"
                st.rerun()
            except Exception as e:
                st.error(f"Création impossible : {e}")

    with right:
        st.markdown("""
        <div class="panel">
            <div class="eyebrow">REJOINDRE UNE OPÉRATION</div>
            <h3>🎟️ ENTRER UN CODE</h3>
            <p>Rejoins une salle créée par un autre joueur.</p>
        </div>
        """, unsafe_allow_html=True)

        code = st.text_input(
            "CODE DE SALLE",
            max_chars=6,
            placeholder="ABC123"
        ).strip().upper()

        if st.button("REJOINDRE LE SALON"):
            if len(code) != 6:
                st.warning("Le code doit contenir six caractères.")
            else:
                try:
                    game = join_room(code, player)
                    st.session_state.game_id = game["id"]
                    st.session_state.mode = "multi"
                    st.rerun()
                except Exception as e:
                    st.error(f"Connexion impossible : {e}")


# ---------------- TAB CLASSEMENT ----------------

with tab_ranking:
    show_leaderboard()


# ---------------- PIED DE PAGE ----------------

st.divider()

st.markdown("""
<div style="text-align:center;padding:20px">
    <div class="eyebrow">NEXORA · SECRET HEADQUARTERS</div>
    <p style="color:#81948a;font-size:12px;letter-spacing:2px">
        KNOWLEDGE · COMPETITION · INTELLIGENCE
    </p>
</div>
""", unsafe_allow_html=True)
