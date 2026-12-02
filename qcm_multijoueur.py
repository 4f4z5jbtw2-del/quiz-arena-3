
import streamlit as st
import requests
import random
import string
import time
import uuid
import json
import html
from streamlit_autorefresh import st_autorefresh

# ============================================================
# NEXORA 3.1 — SECRET HEADQUARTERS
# Solo + Multiplayer + Global Ranking
# ============================================================

st.set_page_config(
    page_title="NEXORA | Secret Headquarters",
    page_icon="🛰️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- CONFIGURATION ----------------

try:
    SUPABASE_URL = st.secrets["SUPABASE_URL"].strip().rstrip("/")
    SUPABASE_KEY = st.secrets["SUPABASE_KEY"].strip()
except Exception:
    st.error("Faltan SUPABASE_URL y SUPABASE_KEY en los secretos.")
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


# ---------------- DATABASE ----------------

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
        timeout=20
    )
    return check_response(response) or []


def db_post(table, data):
    response = requests.post(
        f"{API}/{table}",
        headers=HEADERS,
        json=data,
        timeout=20
    )
    return check_response(response) or []


def db_patch(table, params, data):
    response = requests.patch(
        f"{API}/{table}",
        headers=HEADERS,
        params=params,
        json=data,
        timeout=20
    )
    return check_response(response) or []


def db_rpc(function_name, payload):
    response = requests.post(
        f"{API}/rpc/{function_name}",
        headers=HEADERS,
        json=payload,
        timeout=25
    )
    return check_response(response)


# ---------------- DESIGN ----------------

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

h1,h2,h3,h4,p,label,span,div {
    color: inherit;
}

h1,h2,h3 {
    font-family: 'Rajdhani', sans-serif;
    font-weight: 700;
    color: #e8f0ed;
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
    background: linear-gradient(110deg,#0d191c,#162727);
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
    pointer-events: none;
}

.nexora-kicker,.eyebrow {
    font-family: 'Orbitron',sans-serif;
    font-size: 10px;
    letter-spacing: 3px;
    color: #c39b61 !important;
    font-weight: 700;
}

.nexora-title {
    font-family: 'Orbitron',sans-serif;
    font-size: clamp(32px,5vw,58px);
    font-weight: 900;
    letter-spacing: 4px;
    color: #f0eee3 !important;
    margin: 15px 0 8px;
    text-shadow: 0 0 25px #c39b6133;
}

.nexora-subtitle {
    color: #a9bbb3 !important;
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

.big-number {
    font-family: 'Orbitron',sans-serif;
    color: #e1bd7c !important;
    font-size: 25px;
    font-weight: 800;
}

.room-code {
    font-family: 'Orbitron',sans-serif;
    text-align: center;
    font-size: 36px;
    letter-spacing: 8px;
    color: #e5c58b !important;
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

.question-box h2,.question-box h3 {
    color: #f0eee3 !important;
}

.question-box h3 {
    font-size: 25px;
}

div.stButton > button {
    width: 100%;
    min-height: 46px;
    border-radius: 10px;
    border: 1px solid #89734f;
    background: linear-gradient(100deg,#a17b43,#71562f);
    color: #fff9ec !important;
    font-family: 'Rajdhani',sans-serif;
    font-size: 17px;
    font-weight: 700;
    letter-spacing: 1px;
}

div.stButton > button:hover {
    border-color: #e7c78b;
    background: linear-gradient(100deg,#c09a5c,#8b693b);
    color: white !important;
    box-shadow: 0 0 18px #c39b6133;
}

/* INPUTS: DARK BACKGROUND + LIGHT TEXT */

.stTextInput input,
.stNumberInput input,
.stTextArea textarea,
[data-baseweb="input"] input {
    background-color: #17252a !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    border: 1px solid #62736b !important;
    caret-color: #e5c58b !important;
}

.stTextInput input::placeholder,
.stTextArea textarea::placeholder {
    color: #a9b8b0 !important;
    -webkit-text-fill-color: #a9b8b0 !important;
}

/* SELECTBOX AND DROPDOWN */

[data-baseweb="select"] > div {
    background-color: #17252a !important;
    color: #ffffff !important;
    border-color: #62736b !important;
}

[data-baseweb="select"] span,
[data-baseweb="select"] input {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
}

[data-baseweb="popover"],
[data-baseweb="menu"],
[role="listbox"],
[role="option"] {
    background-color: #17252a !important;
    color: #ffffff !important;
}

[role="option"] * {
    color: #ffffff !important;
}

/* RADIO ANSWERS */

[data-testid="stRadio"] label {
    background: #17252a !important;
    border: 1px solid #52665f !important;
    padding: 10px 14px;
    border-radius: 9px;
    margin-bottom: 7px;
}

[data-testid="stRadio"] label,
[data-testid="stRadio"] label p,
[data-testid="stRadio"] label span {
    color: #f2f4ee !important;
}

/* METRICS */

div[data-testid="stMetric"] {
    background: #142126;
    border: 1px solid #3c5150;
    border-radius: 13px;
    padding: 16px;
}

div[data-testid="stMetricValue"] {
    color: #e3c18a !important;
    font-family: 'Orbitron',sans-serif;
}

div[data-testid="stMetricLabel"] {
    color: #dce8e2 !important;
}

/* ALERTS */

[data-testid="stAlert"] {
    border-radius: 10px;
}

[data-testid="stAlert"] p,
[data-testid="stAlert"] span {
    color: #f4f4ed !important;
}

.stProgress > div > div > div {
    background-color: #b18b52;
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


# ---------------- SESSION ----------------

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


# ---------------- PLAYERS ----------------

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


# ---------------- QUESTIONS ----------------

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
    Todos los dispositivos generan exactamente el mismo orden.
    El orden se calcula a partir del ID de la sala.
    """
    questions = get_questions()

    if not questions:
        return []

    questions = sorted(questions, key=lambda q: str(q["id"]))

    rng = random.Random(str(game_id))
    rng.shuffle(questions)

    return questions[:min(MULTI_QUESTION_COUNT, len(questions))]


# ---------------- LEADERBOARD ----------------

def get_leaderboard():
    return db_get("players", {
        "select": "id,pseudo,total_score",
        "order": "total_score.desc",
        "limit": "50"
    })


def show_leaderboard():
    st.markdown("## 🏆 CLASIFICACIÓN MUNDIAL")
    st.caption("Puntuaciones registradas en Supabase.")

    try:
        ranking = get_leaderboard()
        ranking = [
            p for p in ranking
            if int(p.get("total_score") or 0) > 0
        ]

        if not ranking:
            st.info("La clasificación aparecerá después de las primeras partidas.")
            return

        medals = {1: "🥇", 2: "🥈", 3: "🥉"}

        for position, player in enumerate(ranking, 1):
            medal = medals.get(position, f"#{position}")
            score = int(player.get("total_score") or 0)
            pseudo = html.escape(str(player.get("pseudo", "Jugador")))

            st.markdown(f"""
            <div class="panel">
                <div style="display:flex;justify-content:space-between;align-items:center">
                    <div>
                        <span style="color:#c39b61;font-size:21px">{medal}</span>
                        <strong style="font-size:19px;margin-left:12px">
                            {pseudo}
                        </strong>
                    </div>
                    <div class="big-number">{score:,} PTS</div>
                </div>
            </div>
            """.replace(",", " "), unsafe_allow_html=True)

    except Exception as e:
        st.error(f"Clasificación indisponible: {e}")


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
        raise Exception(f"Respuesta inesperada: {result}")

    points = int(result.get("points") or 0)
    correct = bool(result.get("correct"))

    st.session_state.solo_score += points

    options = get_options(question)
    correct_index = int(question["correct_index"])

    good_answer = (
        options[correct_index]
        if 0 <= correct_index < len(options)
        else "—"
    )

    selected = (
        options[answer_index]
        if 0 <= answer_index < len(options)
        else "Tiempo agotado"
    )

    st.session_state.solo_feedback = {
        "correct": correct,
        "points": points,
        "selected": selected,
        "good": good_answer,
        "explanation": question.get("explanation") or ""
    }

    st.session_state.solo_event = None


def start_solo(category, amount):
    questions = get_questions(category)

    if not questions:
        st.error("No hay preguntas disponibles.")
        return

    random.shuffle(questions)

    st.session_state.solo_questions = questions[:amount]
    st.session_state.solo_index = 0
    st.session_state.solo_score = 0
    st.session_state.solo_feedback = None
    st.session_state.solo_event = None
    st.session_state.solo_started = time.time()
    st.session_state.mode = "solo"

    st.rerun()


def render_solo():
    questions = st.session_state.solo_questions
    index = st.session_state.solo_index

    if index >= len(questions):
        st.markdown("## 🏁 MISIÓN TERMINADA")
        st.metric("PUNTUACIÓN FINAL", f"{st.session_state.solo_score:,} PTS")
        st.success("Tus respuestas se han registrado.")

        if st.button("VOLVER AL CUARTEL GENERAL"):
            reset_game_session()
            st.rerun()
        return

    question = questions[index]
    options = get_options(question)

    if st.session_state.solo_feedback is not None:
        feedback = st.session_state.solo_feedback

        if feedback["correct"]:
            st.success(f"¡Respuesta correcta! +{feedback['points']} puntos")
        else:
            st.error("Respuesta incorrecta.")

        st.markdown(f"**Tu respuesta:** {feedback['selected']}")
        st.markdown(f"**Respuesta correcta:** {feedback['good']}")

        if feedback["explanation"]:
            st.info(feedback["explanation"])

        st.metric("PUNTUACIÓN", f"{st.session_state.solo_score:,} PTS")

        if st.button("SIGUIENTE PREGUNTA"):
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

    st.progress(
        (index + 1) / len(questions),
        text=f"MISIÓN SOLO · PREGUNTA {index + 1}/{len(questions)}"
    )

    question_text = html.escape(str(question.get("question", "")))
    category_text = html.escape(str(question.get("category") or "GENERAL"))

    st.markdown(f"""
    <div class="question-box">
        <div class="eyebrow">PREGUNTA DE MISIÓN</div>
        <h2>{category_text}</h2>
        <h3>{question_text}</h3>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(f"### ⏱️ {remaining:04.1f} segundos restantes")
    st.progress(remaining / TIME_LIMIT)

    choice = st.radio(
        "Selecciona tu respuesta:",
        options,
        index=None,
        key=f"solo_choice_{index}"
    )

    if remaining <= 0:
        try:
            submit_solo_answer(question, -1, TIME_LIMIT)
            st.rerun()
        except Exception as e:
            st.error(f"Error al guardar la respuesta: {e}")
        return

    if st.button("VALIDAR MI RESPUESTA"):
        if choice is None:
            st.warning("Selecciona una respuesta.")
        else:
            answer_index = options.index(choice)
            try:
                submit_solo_answer(question, answer_index, elapsed)
                st.rerun()
            except Exception as e:
                st.error(f"No se pudo guardar: {e}")


# ---------------- MULTIPLAYER ROOMS ----------------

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
        raise Exception("No se pudo crear la sala.")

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
        raise Exception("Sala no encontrada o ya iniciada.")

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
                "player_id": str(link["player_id"]),
                "pseudo": people[0]["pseudo"],
                "score": int(link.get("score") or 0)
            })

    return participants


def start_room(game, player):
    if str(game["host_id"]) != str(player["id"]):
        raise Exception("Solo el anfitrión puede iniciar la partida.")

    if game["status"] != "waiting":
        return

    questions = prepare_multi_questions(game["id"])

    if not questions:
        raise Exception("No hay preguntas disponibles.")

    updated = db_patch("games", {
        "id": f"eq.{game['id']}",
        "status": "eq.waiting"
    }, {
        "status": "playing"
    })

    if not updated:
        raise Exception("Supabase no ha confirmado el inicio.")

    confirmed = get_game(game["id"])

    if not confirmed or confirmed["status"] != "playing":
        raise Exception("La partida no se ha iniciado correctamente.")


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
        raise Exception(f"Respuesta inesperada de Supabase: {result}")

    return result


# ---------------- MULTIPLAYER PROGRESS ----------------

def get_player_answers(game_id, player_id):
    """
    Recupera únicamente las respuestas del jugador actual.
    Cada jugador avanza independientemente.
    """
    return db_get("game_answers", {
        "game_id": f"eq.{game_id}",
        "player_id": f"eq.{player_id}",
        "select": "question_id",
        "limit": "5000"
    })


def get_all_game_answers(game_id):
    return db_get("game_answers", {
        "game_id": f"eq.{game_id}",
        "select": "player_id,question_id",
        "limit": "5000"
    })


def get_my_next_question(questions, answers):
    answered_ids = {
        str(row["question_id"])
        for row in answers
    }

    for index, question in enumerate(questions):
        if str(question["id"]) not in answered_ids:
            return index, question

    return len(questions), None


def all_players_finished(participants, questions, answers):
    if not participants or not questions:
        return False

    answered = {
        (str(row["player_id"]), str(row["question_id"]))
        for row in answers
    }

    for participant in participants:
        for question in questions:
            if (
                str(participant["player_id"]),
                str(question["id"])
            ) not in answered:
                return False

    return True


# ---------------- MULTIPLAYER SCREEN ----------------

def render_multi():
    game_id = st.session_state.game_id
    player = st.session_state.player

    st_autorefresh(
        interval=1000,
        key=f"multi_refresh_{game_id}"
    )

    try:
        game = get_game(game_id)

        if not game:
            st.error("Esta sala ya no existe.")
            if st.button("VOLVER AL CUARTEL GENERAL"):
                reset_game_session()
                st.rerun()
            return

        participants = get_participants(game_id)

        safe_code = html.escape(str(game.get("code", "")))

        st.markdown(f"""
        <div class="panel panel-gold">
            <div class="eyebrow">CONEXIÓN MULTIJUGADOR</div>
            <h2>SALA {safe_code}</h2>
            <p>Red segura · Sincronización activa</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("### 👥 AGENTES CONECTADOS")

        for participant in participants:
            host_mark = (
                " ★ ANFITRIÓN"
                if str(participant["player_id"]) == str(game["host_id"])
                else ""
            )

            st.write(
                f"**{participant['pseudo']}**{host_mark} "
                f"— {participant['score']:,} pts".replace(",", " ")
            )

        # WAITING ROOM

        if game["status"] == "waiting":
            st.markdown(
                f'<div class="room-code">{safe_code}</div>',
                unsafe_allow_html=True
            )

            st.info("Esperando a que el anfitrión inicie la misión.")

            if str(game["host_id"]) == str(player["id"]):
                if st.button("🚀 INICIAR PARTIDA"):
                    try:
                        start_room(game, player)
                        st.rerun()
                    except Exception as e:
                        st.error(f"No se pudo iniciar: {e}")
            else:
                st.caption("El anfitrión iniciará la partida. La pantalla se actualizará automáticamente.")

            if st.button("SALIR DE LA SALA"):
                reset_game_session()
                st.rerun()

            return

        # FINISHED ROOM

        if game["status"] == "finished":
            st.markdown("## 🏁 PARTIDA TERMINADA")
            st.success("La misión ha terminado.")

            scores = get_participants(game_id)
            scores.sort(key=lambda p: p["score"], reverse=True)

            for position, participant in enumerate(scores, 1):
                st.markdown(
                    f"**{position}. {participant['pseudo']}** "
                    f"— {participant['score']:,} pts".replace(",", " ")
                )

            if st.button("VOLVER AL CUARTEL GENERAL"):
                reset_game_session()
                st.rerun()

            return

        if game["status"] != "playing":
            st.warning(f"Estado de partida no reconocido: {game['status']}")
            return

        # LOAD IDENTICAL QUESTION ORDER ON ALL DEVICES

        questions = prepare_multi_questions(game_id)

        if not questions:
            st.error("No se han podido cargar las preguntas.")
            return

        # LOAD ONLY THIS PLAYER'S ANSWERS

        my_answers = get_player_answers(game_id, player["id"])

        question_index, question = get_my_next_question(
            questions,
            my_answers
        )

        # PLAYER HAS FINISHED THEIR OWN QUESTIONS

        if question is None:
            st.markdown("## 🏁 HAS TERMINADO TUS PREGUNTAS")
            st.success("Tus respuestas están guardadas. Esperando a los demás agentes...")

            st.progress(1.0, text="10/10 — MISIÓN PERSONAL COMPLETADA")

            all_answers = get_all_game_answers(game_id)

            if all_players_finished(participants, questions, all_answers):
                if str(game["host_id"]) == str(player["id"]):
                    db_patch("games", {
                        "id": f"eq.{game_id}",
                        "status": "eq.playing"
                    }, {
                        "status": "finished"
                    })
                    st.rerun()

                st.info("Todos los agentes han terminado. El anfitrión está cerrando la misión.")

            scores = get_participants(game_id)
            scores.sort(key=lambda p: p["score"], reverse=True)

            st.markdown("### 🏆 CLASIFICACIÓN DE LA SALA")

            for position, participant in enumerate(scores, 1):
                st.write(
                    f"**{position}. {participant['pseudo']}** "
                    f"— {participant['score']:,} pts".replace(",", " ")
                )

            if st.button("SALIR DE LA PARTIDA"):
                reset_game_session()
                st.rerun()

            return

        # QUESTION TIMER

        question_id = str(question["id"])
        timer_key = f"multi_start_{game_id}_{player['id']}_{question_id}"

        if timer_key not in st.session_state:
            st.session_state[timer_key] = time.time()

        elapsed = time.time() - st.session_state[timer_key]
        remaining = max(0, TIME_LIMIT - elapsed)

        st.progress(
            question_index / len(questions),
            text=f"MISIÓN MULTIJUGADOR · PREGUNTA {question_index + 1}/{len(questions)}"
        )

        question_text = html.escape(str(question.get("question", "")))
        category_text = html.escape(str(question.get("category") or "GENERAL"))

        st.markdown(f"""
        <div class="question-box">
            <div class="eyebrow">MISIÓN EN CURSO · AGENTE ACTIVO</div>
            <h2>{category_text}</h2>
            <h3>{question_text}</h3>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(f"### ⏱️ {remaining:04.1f} segundos restantes")
        st.progress(remaining / TIME_LIMIT)

        options = get_options(question)

        if not options:
            st.error("Esta pregunta no contiene respuestas.")
            return

        choice = st.radio(
            "Selecciona tu respuesta:",
            options,
            index=None,
            key=f"multi_choice_{game_id}_{player['id']}_{question_id}"
        )

        # AUTOMATIC TIMEOUT ANSWER

        if remaining <= 0:
            try:
                submit_multi_answer(
                    game,
                    player,
                    question,
                    -1,
                    TIME_LIMIT
                )

                st.session_state.pop(timer_key, None)
                st.rerun()

            except Exception as e:
                st.error(f"No se pudo guardar el tiempo agotado: {e}")

            return

        # MANUAL ANSWER

        if st.button("VALIDAR MI RESPUESTA"):
            if choice is None:
                st.warning("Selecciona una respuesta.")
            else:
                answer_index = options.index(choice)

                try:
                    submit_multi_answer(
                        game,
                        player,
                        question,
                        answer_index,
                        elapsed
                    )

                    st.session_state.pop(timer_key, None)
                    st.rerun()

                except Exception as e:
                    st.error(f"No se pudo guardar la respuesta: {e}")

        # LIVE ROOM SCOREBOARD

        st.divider()
        st.markdown("### 🏆 PUNTUACIONES DE LA SALA")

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

        if st.button("SALIR DE LA PARTIDA"):
            reset_game_session()
            st.rerun()

    except Exception as e:
        st.error(f"Error de conexión multijugador: {e}")
        st.caption("La partida no se ha eliminado. Puedes volver a intentarlo.")


# ---------------- MAIN INTERFACE ----------------

show_header()

player = st.session_state.player

if not player:
    st.markdown("""
    <div class="panel panel-gold">
        <div class="eyebrow">IDENTIFICACIÓN REQUERIDA</div>
        <h2>ACCESO AL CUARTEL GENERAL</h2>
        <p>Identifícate para acceder a las operaciones NEXORA.</p>
    </div>
    """, unsafe_allow_html=True)

    pseudo = st.text_input(
        "IDENTIFICADOR DE AGENTE",
        max_chars=20,
        placeholder="Tu nombre de jugador..."
    )

    if st.button("AUTENTICACIÓN"):
        login(pseudo)

    st.stop()


# ---------------- SIDEBAR ----------------

with st.sidebar:
    st.markdown("## 🛰️ NEXORA")
    st.markdown("### AGENTE IDENTIFICADO")
    st.success(player["pseudo"])

    st.caption(
        f"Score global : {int(player.get('total_score') or 0):,} pts"
        .replace(",", " ")
    )

    st.divider()

    if st.button("🏠 CUARTEL GENERAL"):
        reset_game_session()
        st.rerun()

    if st.button("🏆 CLASIFICACIÓN MUNDIAL"):
        reset_game_session()
        st.session_state.mode = "ranking"
        st.rerun()

    if st.button("🔄 CAMBIAR DE JUGADOR"):
        st.session_state.player = None
        reset_game_session()
        st.rerun()

    st.divider()
    st.caption("NEXORA NETWORK · SYSTEM ONLINE")


# ---------------- ROUTING ----------------

if st.session_state.game_id:
    render_multi()
    st.stop()

if st.session_state.mode == "solo":
    render_solo()
    st.stop()

if st.session_state.mode == "ranking":
    show_leaderboard()
    st.stop()


# ---------------- HOME ----------------

st.markdown("## CUARTEL GENERAL")
st.caption("Elige tu operación. Cada respuesta correcta aumenta tu puntuación global.")

col1, col2, col3 = st.columns(3)

col1.metric("MODO DE JUEGO", "SOLO")
col2.metric("MODO EN LÍNEA", "MULTI")
col3.metric("TIEMPO POR PREGUNTA", "15 SEC")

tab_solo, tab_multi, tab_ranking = st.tabs([
    "🎯 OPERACIÓN SOLO",
    "🌐 OPERACIÓN MULTIJUGADOR",
    "🏆 CLASIFICACIÓN"
])


# ---------------- SOLO TAB ----------------

with tab_solo:
    st.markdown("### 🎯 Entrenamiento individual")
    st.write("Responde rápido para ganar hasta 1.000 puntos por pregunta.")

    try:
        categories = ["Toutes les catégories"] + get_categories()

        category = st.selectbox(
            "Categoría de misión",
            categories,
            key="solo_category"
        )

        available = get_questions(category)

        if available:
            amount_options = (
                list(range(5, min(30, len(available)) + 1, 5))
                if len(available) >= 5
                else [len(available)]
            )

            amount = st.select_slider(
                "Número de preguntas",
                options=amount_options
            )

            st.caption(f"{len(available)} preguntas disponibles.")

            if st.button("🚀 COMENZAR OPERACIÓN SOLO"):
                start_solo(category, amount)

        else:
            st.warning("No hay preguntas disponibles en esta categoría.")

    except Exception as e:
        st.error(f"No se pudieron cargar las preguntas: {e}")


# ---------------- MULTIPLAYER TAB ----------------

with tab_multi:
    st.markdown("### 🌐 Operaciones en equipo")
    st.write("Crea una sala e invita a tus amigos con un código de seis caracteres.")

    left, right = st.columns(2)

    with left:
        st.markdown("""
        <div class="panel">
            <div class="eyebrow">NUEVA OPERACIÓN</div>
            <h3>🛰️ CREAR UNA SALA</h3>
            <p>Serás el anfitrión y podrás iniciar la misión.</p>
        </div>
        """, unsafe_allow_html=True)

        if st.button("CREAR MI SALA"):
            try:
                game = create_room(player)
                st.session_state.game_id = game["id"]
                st.session_state.mode = "multi"
                st.rerun()
            except Exception as e:
                st.error(f"No se pudo crear la sala: {e}")

    with right:
        st.markdown("""
        <div class="panel">
            <div class="eyebrow">UNIRSE A UNA OPERACIÓN</div>
            <h3>🎟️ INTRODUCIR CÓDIGO</h3>
            <p>Únete a una sala creada por otro jugador.</p>
        </div>
        """, unsafe_allow_html=True)

        code = st.text_input(
            "CÓDIGO DE SALA",
            max_chars=6,
            placeholder="ABC123"
        ).strip().upper()

        if st.button("UNIRSE A LA SALA"):
            if len(code) != 6:
                st.warning("El código debe tener seis caracteres.")
            else:
                try:
                    game = join_room(code, player)
                    st.session_state.game_id = game["id"]
                    st.session_state.mode = "multi"
                    st.rerun()
                except Exception as e:
                    st.error(f"No se pudo conectar: {e}")


# ---------------- RANKING TAB ----------------

with tab_ranking:
    show_leaderboard()


# ---------------- FOOTER ----------------

st.divider()

st.markdown("""
<div style="text-align:center;padding:20px">
    <div class="eyebrow">NEXORA · SECRET HEADQUARTERS</div>
    <p style="color:#81948a;font-size:12px;letter-spacing:2px">
        KNOWLEDGE · COMPETITION · INTELLIGENCE
    </p>
</div>
""", unsafe_allow_html=True)
