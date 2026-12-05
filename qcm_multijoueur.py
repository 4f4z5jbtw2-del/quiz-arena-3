
# ============================================================
# NEXORA | THE ARENA OF KNOWLEDGE
# Streamlit application | Database V1
# ============================================================

import streamlit as st
import requests
import random
import string
import time
import uuid
import json
from pathlib import Path
from datetime import datetime, timezone
from streamlit_autorefresh import st_autorefresh

# ------------------------------------------------------------
# CONFIGURATION
# ------------------------------------------------------------

st.set_page_config(
    page_title="NEXORA",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

try:
    SB_URL = st.secrets["SUPABASE_URL"].strip().rstrip("/")
    SB_KEY = st.secrets["SUPABASE_SERVICE_ROLE_KEY"].strip()
except Exception:
    st.error(
        "Configure SUPABASE_URL et SUPABASE_SERVICE_ROLE_KEY "
        "dans les Secrets de Streamlit."
    )
    st.stop()

API = SB_URL + "/rest/v1"

HEADERS = {
    "apikey": SB_KEY,
    "Authorization": "Bearer " + SB_KEY,
    "Content-Type": "application/json",
    "Prefer": "return=representation"
}

TIME_LIMIT = 15
MULTI_COUNT = 10
LANGUAGES = {
    "Français": "fr",
    "English": "en",
    "Español": "es"
}

# ------------------------------------------------------------
# TRANSLATIONS
# ------------------------------------------------------------

TEXT = {
    "fr": {
        "language": "Langue",
        "access": "Accès joueur",
        "welcome": "Entre ou crée ton compte.",
        "pseudo": "Pseudo",
        "password": "Mot de passe",
        "login": "Connexion / Créer un compte",
        "password_hint": "Minimum 8 caractères.",
        "home": "Accueil",
        "logout": "Déconnexion",
        "points": "Points",
        "panel": "Espace joueur",
        "welcome_title": "Bienvenue sur NEXORA",
        "choose": "Choisis ton mode de jeu.",
        "solo": "Solo",
        "multi": "Multijoueur",
        "ranking": "Classement",
        "battle": "Passe de combat",
        "category": "Catégorie",
        "all_categories": "Toutes les catégories",
        "difficulty": "Difficulté",
        "all_difficulties": "Toutes les difficultés",
        "easy": "Facile",
        "medium": "Moyen",
        "hard": "Difficile",
        "expert": "Expert",
        "question_count": "Nombre de questions",
        "play_solo": "Jouer en solo",
        "no_questions": "Aucune question disponible.",
        "completed": "Opération terminée",
        "good_job": "Bien joué !",
        "earned": "Points gagnés",
        "back": "Retour à l'accueil",
        "correct": "Correct",
        "incorrect": "Mauvaise réponse",
        "your_answer": "Ta réponse :",
        "right_answer": "Bonne réponse :",
        "round_score": "Score de cette partie",
        "next": "Question suivante",
        "question": "Question",
        "of": "sur",
        "time": "Temps restant",
        "choose_answer": "Choisis une réponse",
        "confirm": "Confirmer la réponse",
        "select": "Sélectionne une réponse.",
        "room_create": "Créer une salle",
        "invite": "Invite tes amis avec un code.",
        "create": "Créer une salle",
        "room_code": "Code de la salle",
        "join": "Rejoindre une salle",
        "private": "Salle privée",
        "share": "Partage ce code",
        "host": "hôte",
        "start": "Lancer la partie",
        "leave": "Quitter la salle",
        "waiting": "Réponse enregistrée. En attente des autres joueurs…",
        "sync": "Synchronisation",
        "room_scores": "Scores de la salle",
        "finished": "Partie terminée.",
        "bad_code": "Code incorrect ou salle déjà lancée.",
        "host_only": "Seul l'hôte peut lancer la partie.",
        "ranking_title": "Classement mondial",
        "ranking_empty": "Le classement apparaîtra après les premières parties.",
        "battle_title": "NEXORA · Saison 01",
        "progress": "Progression",
        "level": "Niveau",
        "total": "Points cumulés",
        "next_level": "Progression vers le niveau suivant",
        "rewards": "Les récompenses arriveront prochainement.",
        "no_room": "Salle introuvable.",
        "load_error": "Impossible de charger les questions.",
        "room_category": "Catégorie de la salle",
        "room_difficulty": "Difficulté de la salle",
        "players": "Joueurs",
        "your_position": "Ta position",
        "waiting_host": "En attente du lancement par l'hôte.",
        "timeout": "Temps écoulé.",
        "game_results": "Résultats de la partie",
        "no_account": "Impossible de créer ou ouvrir le compte.",
        "statistics": "Statistiques"
    },

    "en": {
        "language": "Language",
        "access": "Player access",
        "welcome": "Sign in or create your account.",
        "pseudo": "Username",
        "password": "Password",
        "login": "Sign in / Create account",
        "password_hint": "Minimum 8 characters.",
        "home": "Home",
        "logout": "Log out",
        "points": "Points",
        "panel": "Player hub",
        "welcome_title": "Welcome to NEXORA",
        "choose": "Choose your game mode.",
        "solo": "Solo",
        "multi": "Multiplayer",
        "ranking": "Leaderboard",
        "battle": "Battle Pass",
        "category": "Category",
        "all_categories": "All categories",
        "difficulty": "Difficulty",
        "all_difficulties": "All difficulties",
        "easy": "Easy",
        "medium": "Medium",
        "hard": "Hard",
        "expert": "Expert",
        "question_count": "Number of questions",
        "play_solo": "Play solo",
        "no_questions": "No questions available.",
        "completed": "Operation complete",
        "good_job": "Well played!",
        "earned": "Points earned",
        "back": "Back to home",
        "correct": "Correct",
        "incorrect": "Incorrect answer",
        "your_answer": "Your answer:",
        "right_answer": "Correct answer:",
        "round_score": "Game score",
        "next": "Next question",
        "question": "Question",
        "of": "of",
        "time": "Time left",
        "choose_answer": "Choose an answer",
        "confirm": "Confirm answer",
        "select": "Select an answer.",
        "room_create": "Create a room",
        "invite": "Invite friends with a code.",
        "create": "Create room",
        "room_code": "Room code",
        "join": "Join room",
        "private": "Private room",
        "share": "Share this code",
        "host": "host",
        "start": "Start game",
        "leave": "Leave room",
        "waiting": "Answer saved. Waiting for other players…",
        "sync": "Synchronisation",
        "room_scores": "Room scores",
        "finished": "Game finished.",
        "bad_code": "Incorrect code or room already started.",
        "host_only": "Only the host can start the game.",
        "ranking_title": "Global leaderboard",
        "ranking_empty": "The leaderboard will appear after the first games.",
        "battle_title": "NEXORA · Season 01",
        "progress": "Progression",
        "level": "Level",
        "total": "Total points",
        "next_level": "Progress to next level",
        "rewards": "Rewards will arrive soon.",
        "no_room": "Room not found.",
        "load_error": "Could not load questions.",
        "room_category": "Room category",
        "room_difficulty": "Room difficulty",
        "players": "Players",
        "your_position": "Your position",
        "waiting_host": "Waiting for the host to start.",
        "timeout": "Time is up.",
        "game_results": "Game results",
        "no_account": "Could not create or open the account.",
        "statistics": "Statistics"
    },

    "es": {
        "language": "Idioma",
        "access": "Acceso de jugador",
        "welcome": "Entra o crea tu cuenta.",
        "pseudo": "Pseudónimo",
        "password": "Contraseña",
        "login": "Entrar / Crear cuenta",
        "password_hint": "Mínimo 8 caracteres.",
        "home": "Inicio",
        "logout": "Cerrar sesión",
        "points": "Puntos",
        "panel": "Panel de jugador",
        "welcome_title": "Bienvenido a NEXORA",
        "choose": "Elige tu modo de juego.",
        "solo": "Solo",
        "multi": "Multijugador",
        "ranking": "Ranking",
        "battle": "Pase de batalla",
        "category": "Categoría",
        "all_categories": "Todas las categorías",
        "all_difficulties": "Todas las dificultades",
        "difficulty": "Dificultad",
        "easy": "Fácil",
        "medium": "Media",
        "hard": "Difícil",
        "expert": "Experto",
        "question_count": "Número de preguntas",
        "play_solo": "Jugar en solo",
        "no_questions": "No hay preguntas disponibles.",
        "completed": "Operación completada",
        "good_job": "¡Buen trabajo!",
        "earned": "Puntos ganados",
        "back": "Volver al inicio",
        "correct": "Correcto",
        "incorrect": "Respuesta incorrecta",
        "your_answer": "Tu respuesta:",
        "right_answer": "Respuesta correcta:",
        "round_score": "Puntuación de esta partida",
        "next": "Siguiente pregunta",
        "question": "Pregunta",
        "of": "de",
        "time": "Tiempo restante",
        "choose_answer": "Elige una respuesta",
        "confirm": "Confirmar respuesta",
        "select": "Selecciona una respuesta.",
        "room_create": "Crear sala",
        "invite": "Invita a tus amigos con un código.",
        "create": "Crear sala",
        "room_code": "Código de sala",
        "join": "Unirse a sala",
        "private": "Sala privada",
        "share": "Comparte este código",
        "host": "anfitrión",
        "start": "Iniciar partida",
        "leave": "Salir de la sala",
        "waiting": "Respuesta guardada. Esperando a los demás jugadores…",
        "sync": "Sincronización",
        "room_scores": "Puntuaciones de la sala",
        "finished": "Partida terminada.",
        "bad_code": "Código incorrecto o sala ya iniciada.",
        "host_only": "Solo el anfitrión puede iniciar.",
        "ranking_title": "Ranking mundial",
        "ranking_empty": "El ranking aparecerá después de las primeras partidas.",
        "battle_title": "NEXORA · Temporada 01",
        "progress": "Progresión",
        "level": "Nivel",
        "total": "Puntos acumulados",
        "next_level": "Progreso hacia el siguiente nivel",
        "rewards": "Las recompensas llegarán próximamente.",
        "no_room": "Sala no encontrada.",
        "load_error": "No se pudieron cargar las preguntas.",
        "room_category": "Categoría de la sala",
        "room_difficulty": "Dificultad de la sala",
        "players": "Jugadores",
        "your_position": "Tu posición",
        "waiting_host": "Esperando a que el anfitrión inicie.",
        "timeout": "Tiempo agotado.",
        "game_results": "Resultados de la partida",
        "no_account": "No se pudo crear o abrir la cuenta.",
        "statistics": "Estadísticas"
    }
}

# ------------------------------------------------------------
# DESIGN
# ------------------------------------------------------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Orbitron:wght@500;600;700;800&display=swap');

:root { color-scheme: dark; }

.stApp {
    background:
        radial-gradient(ellipse at 50% -20%, #142b59 0%, transparent 42%),
        linear-gradient(145deg, #050817, #080d24 58%, #050817);
    color: #f4f7ff;
}

[data-testid="stHeader"] { background: transparent; }

.block-container {
    max-width: 1250px;
    padding-top: 1.3rem;
    padding-bottom: 3rem;
}

h1, h2, h3, h4, p, label { color: inherit; }

h1, h2, h3 {
    font-family: Inter, sans-serif;
    font-weight: 800;
}

[data-testid="stSidebar"] {
    background: #080e25;
    border-right: 1px solid #1c3267;
}

[data-testid="stSidebar"] * { color: #edf3ff; }

.nx-brand {
    font: 800 29px Orbitron, sans-serif;
    letter-spacing: 5px;
    color: #ffffff;
}

.nx-kicker {
    font: 700 10px Inter, sans-serif;
    letter-spacing: 2.5px;
    color: #79aaff;
    text-transform: uppercase;
}

.nx-hero {
    border: 1px solid #294783;
    border-radius: 22px;
    padding: 30px;
    background: linear-gradient(115deg, #101d42, #0b1430 70%, #102454);
    box-shadow: 0 16px 42px #0005;
    margin-bottom: 24px;
}

.nx-title {
    font: 800 clamp(30px, 5vw, 48px) Orbitron, sans-serif;
    letter-spacing: 3px;
    margin: 8px 0;
    color: #ffffff;
}

.nx-sub {
    color: #a9c5ff;
    font-size: 14px;
    margin-top: 8px;
}

.nx-card {
    background: linear-gradient(145deg, #101b3b, #0b132b);
    border: 1px solid #1e3569;
    border-radius: 17px;
    padding: 21px;
    margin-bottom: 15px;
}

.nx-code {
    font: 800 35px Orbitron, sans-serif;
    letter-spacing: 8px;
    text-align: center;
    padding: 22px;
    border: 1px dashed #568bff;
    border-radius: 14px;
    background: #080f27;
    color: #ffffff;
}

.nx-muted {
    color: #9eafd4;
    font-size: 13px;
}

.nx-battle {
    border: 1px solid #4774c4;
    border-radius: 19px;
    padding: 24px;
    background: linear-gradient(115deg, #172b55, #101b3b 65%, #263c70);
    margin: 12px 0 20px;
}

.nx-level {
    border: 1px solid #294783;
    background: #0b1530;
    border-radius: 12px;
    padding: 14px;
    margin: 5px 0;
}

div.stButton > button {
    width: 100%;
    border-radius: 12px;
    min-height: 50px;
    background: linear-gradient(100deg, #2463d7, #347fff);
    border: 1px solid #5791ff;
    color: #ffffff;
    font-weight: 800;
    font-size: 15px;
    transition: 0.2s ease;
}

div.stButton > button:hover {
    background: linear-gradient(100deg, #347fff, #5594ff);
    border-color: #9bbcff;
    color: #ffffff;
    transform: translateY(-1px);
}

.stApp input, .stApp textarea,
[data-baseweb="select"] > div {
    background: #0d1733 !important;
    color: #ffffff !important;
    border-color: #294783 !important;
}

[data-testid="stMetric"] {
    background: #0d1733;
    border: 1px solid #20396f;
    border-radius: 13px;
    padding: 14px;
}

[data-testid="stMetricValue"] { color: #8db7ff; }

.stProgress > div > div > div { background: #3980ff; }

div[data-testid="stTabs"] button[role="tab"] {
    min-height: 62px;
    padding: 13px 20px;
    border: 1px solid #294783;
    border-radius: 12px;
    background: linear-gradient(145deg, #101b3b, #0b132b);
    margin: 3px;
    font-weight: 800;
    font-size: 15px;
}

div[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {
    background: linear-gradient(100deg, #1d4fae, #286bdc);
    border-color: #75a7ff;
}

div[data-testid="stTabs"] button[role="tab"] p {
    font-size: 15px;
    font-weight: 800;
}

[data-testid="stRadio"] label {
    background: #0d1733;
    border: 1px solid #294783;
    border-radius: 11px;
    padding: 10px 13px;
    margin-bottom: 8px;
}

[data-testid="stRadio"] label:hover {
    border-color: #75a7ff;
}

hr { border-color: #1b2d58; }
footer { visibility: hidden; }

@media (max-width: 700px) {
    .block-container {
        padding-left: 0.8rem;
        padding-right: 0.8rem;
    }
    .nx-hero { padding: 20px; }
    .nx-title { letter-spacing: 1px; }
    .nx-code { font-size: 27px; letter-spacing: 5px; }
    div[data-testid="stTabs"] button[role="tab"] {
        padding: 8px 10px;
        min-height: 55px;
        font-size: 12px;
    }
}
</style>
""", unsafe_allow_html=True)

# ------------------------------------------------------------
# DATABASE HELPERS
# ------------------------------------------------------------

def db_get(table, params=None):
    response = requests.get(
        f"{API}/{table}",
        headers=HEADERS,
        params=params or {},
        timeout=20
    )
    if not response.ok:
        raise Exception(response.text)
    return response.json() if response.text else []


def db_post(table, data):
    response = requests.post(
        f"{API}/{table}",
        headers=HEADERS,
        json=data,
        timeout=20
    )
    if not response.ok:
        raise Exception(response.text)
    return response.json() if response.text else []


def db_rpc(name, payload):
    response = requests.post(
        f"{API}/rpc/{name}",
        headers=HEADERS,
        json=payload,
        timeout=25
    )
    if not response.ok:
        raise Exception(response.text)
    return response.json() if response.text else None


# ------------------------------------------------------------
# SESSION
# ------------------------------------------------------------

def init_state():
    defaults = {
        "player": None,
        "mode": "home",
        "game_id": None,
        "language": "fr",
        "solo_questions": [],
        "solo_index": 0,
        "solo_score": 0,
        "solo_started": None,
        "solo_feedback": None,
        "solo_event": None,
        "solo_category": None,
        "solo_difficulty": "all"
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


init_state()


def tr(key):
    language = st.session_state.get("language", "fr")
    return TEXT.get(language, TEXT["fr"]).get(
        key, TEXT["fr"].get(key, key)
    )


def reset_mode():
    st.session_state.mode = "home"
    st.session_state.game_id = None
    st.session_state.solo_questions = []
    st.session_state.solo_index = 0
    st.session_state.solo_score = 0
    st.session_state.solo_started = None
    st.session_state.solo_feedback = None
    st.session_state.solo_event = None


def logo():
    path = Path(__file__).with_name("nexora_logo.png")
    if path.exists():
        st.image(str(path), width=65)
    else:
        st.markdown(
            '<div class="nx-brand">⬡ NEXORA</div>',
            unsafe_allow_html=True
        )


def header():
    left, right = st.columns([1, 7])
    with left:
        logo()
    with right:
        st.markdown(
            '<div class="nx-kicker">THE ARENA OF KNOWLEDGE</div>'
            '<div class="nx-title">NEXORA</div>',
            unsafe_allow_html=True
        )


# ------------------------------------------------------------
# PLAYER / ACCOUNT
# ------------------------------------------------------------

def account_login(pseudo, password):
    result = db_rpc(
        "nexora_login",
        {
            "p_pseudo": pseudo.strip(),
            "p_password": password
        }
    )

    if isinstance(result, list) and result:
        result = result[0]

    if not isinstance(result, dict) or not result.get("id"):
        raise Exception(tr("no_account"))

    st.session_state.player = result
    st.session_state.mode = "home"
    st.rerun()


def get_player():
    if not st.session_state.player:
        return None

    rows = db_get(
        "players",
        {
            "id": f"eq.{st.session_state.player['id']}",
            "select": "id,pseudo,total_score,created_at",
            "limit": "1"
        }
    )

    if not rows:
        st.session_state.player = None
        return None

    st.session_state.player = rows[0]
    return rows[0]


# ------------------------------------------------------------
# QUESTIONS
# ------------------------------------------------------------

def options_for(question):
    value = question.get("options") or []

    if isinstance(value, str):
        value = json.loads(value)

    return value


def get_questions(
    category=None,
    ids=None,
    difficulty="all",
    language=None
):
    params = {
        "select": (
            "id,category,question,options,correct_index,"
            "explanation,difficulty,language"
        ),
        "active": "eq.true",
        "order": "created_at.asc",
        "limit": "1000"
    }

    if category:
        params["category"] = f"eq.{category}"

    if difficulty and difficulty != "all":
        params["difficulty"] = f"eq.{difficulty}"

    rows = db_get("questions", params)

    if ids is not None:
        wanted = [str(value) for value in ids]
        indexed = {str(q["id"]): q for q in rows}
        rows = [indexed[value] for value in wanted if value in indexed]

    lang = language or st.session_state.language

    if rows and lang in ("fr", "en", "es"):
        question_ids = [str(q["id"]) for q in rows]

        translations = db_get(
            "question_translations",
            {
                "select": (
                    "question_id,language,question,options,explanation"
                ),
                "language": f"eq.{lang}",
                "question_id": "in.(" + ",".join(question_ids) + ")",
                "limit": "2000"
            }
        )

        translated = {
            str(item["question_id"]): item
            for item in translations
        }

        for question in rows:
            translation = translated.get(str(question["id"]))

            if translation:
                question["question"] = (
                    translation.get("question")
                    or question["question"]
                )
                question["options"] = (
                    translation.get("options")
                    or question["options"]
                )
                question["explanation"] = (
                    translation.get("explanation")
                    or question.get("explanation")
                )

    return rows


def categories():
    rows = db_get(
        "questions",
        {
            "select": "category",
            "active": "eq.true",
            "limit": "1000"
        }
    )

    return sorted({
        row["category"]
        for row in rows
        if row.get("category")
    })


def difficulty_options():
    return {
        tr("all_difficulties"): "all",
        tr("easy"): "easy",
        tr("medium"): "medium",
        tr("hard"): "hard",
        tr("expert"): "expert"
    }


# ------------------------------------------------------------
# SOLO GAME
# ------------------------------------------------------------

def start_solo(category, amount, difficulty):
    questions = get_questions(
        category=category,
        difficulty=difficulty,
        language=st.session_state.language
    )

    random.shuffle(questions)

    if not questions:
        st.warning(tr("no_questions"))
        return

    st.session_state.solo_questions = questions[:amount]
    st.session_state.solo_index = 0
    st.session_state.solo_score = 0
    st.session_state.solo_feedback = None
    st.session_state.solo_event = None
    st.session_state.solo_started = time.time()
    st.session_state.mode = "solo"
    st.rerun()


def solo_submit(question, answer_index, elapsed):
    event_id = str(uuid.uuid4())

    result = db_rpc(
        "nexora_submit_solo",
        {
            "p_event_id": event_id,
            "p_player_id": st.session_state.player["id"],
            "p_question_id": str(question["id"]),
            "p_answer_index": int(answer_index),
            "p_elapsed_seconds": float(elapsed)
        }
    )

    if isinstance(result, list) and result:
        result = result[0]

    if not isinstance(result, dict):
        raise Exception("Réponse SQL invalide.")

    points = (
        0 if result.get("already_recorded")
        else int(result.get("points") or 0)
    )

    options = options_for(question)
    correct_index = int(question["correct_index"])

    selected = (
        options[answer_index]
        if 0 <= answer_index < len(options)
        else "—"
    )

    correct_answer = (
        options[correct_index]
        if 0 <= correct_index < len(options)
        else "—"
    )

    st.session_state.solo_score += points

    st.session_state.solo_feedback = {
        "correct": bool(result.get("correct")),
        "points": points,
        "selected": selected,
        "good": correct_answer,
        "explanation": question.get("explanation") or ""
    }


def render_solo():
    questions = st.session_state.solo_questions
    index = st.session_state.solo_index

    if index >= len(questions):
        st.markdown(
            f"""
            <div class="nx-card">
                <div class="nx-kicker">{tr("completed")}</div>
                <h2>{tr("good_job")}</h2>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.metric(
            tr("earned"),
            f"{st.session_state.solo_score:,}".replace(",", " ")
        )

        if st.button(tr("back")):
            reset_mode()
            st.rerun()

        return

    question = questions[index]
    options = options_for(question)

    if st.session_state.solo_feedback:
        feedback = st.session_state.solo_feedback

        if feedback["correct"]:
            st.success(
                f"{tr('correct')} · +{feedback['points']} points"
            )
        else:
            st.error(tr("incorrect"))

        st.write(tr("your_answer"), feedback["selected"])
        st.write(tr("right_answer"), feedback["good"])

        if feedback["explanation"]:
            st.info(feedback["explanation"])

        st.metric(tr("round_score"), st.session_state.solo_score)

        if st.button(tr("next")):
            st.session_state.solo_feedback = None
            st.session_state.solo_index += 1
            st.session_state.solo_started = time.time()
            st.rerun()

        return

    st_autorefresh(
        interval=350,
        key=f"solo_refresh_{index}"
    )

    if st.session_state.solo_started is None:
        st.session_state.solo_started = time.time()

    elapsed = time.time() - st.session_state.solo_started
    remaining = max(0, TIME_LIMIT - elapsed)

    st.progress(
        (index + 1) / len(questions),
        text=(
            f"{tr('question')} {index + 1} "
            f"{tr('of')} {len(questions)}"
        )
    )

    st.markdown(
        f"""
        <div class="nx-card">
            <div class="nx-kicker">
                {question.get("category", "General")}
                · {question.get("difficulty", "medium")}
            </div>
            <h3>{question["question"]}</h3>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.write(f"{tr('time')}: **{remaining:0.1f} s**")
    st.progress(remaining / TIME_LIMIT)

    choice = st.radio(
        tr("choose_answer"),
        options,
        index=None,
        key=f"solo_choice_{index}",
        label_visibility="visible"
    )

    if remaining <= 0:
        try:
            solo_submit(question, -1, TIME_LIMIT)
            st.rerun()
        except Exception as error:
            st.error(f"Save error: {error}")
        return

    if st.button(tr("confirm")):
        if choice is None:
            st.warning(tr("select"))
        else:
            try:
                solo_submit(
                    question,
                    options.index(choice),
                    min(elapsed, TIME_LIMIT)
                )
                st.rerun()
            except Exception as error:
                st.error(f"Save error: {error}")


# ------------------------------------------------------------
# MULTIPLAYER ROOMS
# ------------------------------------------------------------

def create_room(player, category, difficulty):
    code = "".join(
        random.choices(
            string.ascii_uppercase + string.digits,
            k=6
        )
    )

    rows = db_post(
        "games",
        {
            "code": code,
            "host_id": player["id"],
            "status": "waiting",
            "category": category,
            "difficulty": difficulty,
            "max_players": 20
        }
    )

    if not rows:
        raise Exception("Impossible de créer la salle.")

    game = rows[0]

    db_post(
        "game_players",
        {
            "game_id": game["id"],
            "player_id": player["id"],
            "score": 0
        }
    )

    return game


def join_room(code, player):
    code = code.strip().upper()

    if len(code) != 6:
        raise Exception(tr("bad_code"))

    rows = db_get(
        "games",
        {
            "code": f"eq.{code}",
            "status": "eq.waiting",
            "limit": "1"
        }
    )

    if not rows:
        raise Exception(tr("bad_code"))

    game = rows[0]

    existing = db_get(
        "game_players",
        {
            "game_id": f"eq.{game['id']}",
            "player_id": f"eq.{player['id']}",
            "limit": "1"
        }
    )

    if not existing:
        current_players = db_get(
            "game_players",
            {
                "game_id": f"eq.{game['id']}",
                "select": "player_id",
                "limit": "100"
            }
        )

        if len(current_players) >= int(game.get("max_players") or 20):
            raise Exception("Cette salle est complète.")

        db_post(
            "game_players",
            {
                "game_id": game["id"],
                "player_id": player["id"],
                "score": 0
            }
        )

    return game


def participants(game_id):
    links = db_get(
        "game_players",
        {
            "game_id": f"eq.{game_id}",
            "select": "player_id,score,joined_at",
            "limit": "100"
        }
    )

    if not links:
        return []

    ids = [str(row["player_id"]) for row in links]

    players = db_get(
        "players",
        {
            "select": "id,pseudo",
            "id": "in.(" + ",".join(ids) + ")",
            "limit": "100"
        }
    )

    player_map = {
        str(player["id"]): player
        for player in players
    }

    result = []

    for link in links:
        player = player_map.get(str(link["player_id"]))

        if player:
            result.append({
                "id": link["player_id"],
                "pseudo": player["pseudo"],
                "score": int(link.get("score") or 0)
            })

    return sorted(
        result,
        key=lambda item: item["score"],
        reverse=True
    )


def room_questions(game):
    ids = game.get("question_ids") or []

    if not ids:
        return []

    return get_questions(
        ids=ids,
        language=st.session_state.language
    )


def start_room(game, player):
    if str(game["host_id"]) != str(player["id"]):
        raise Exception(tr("host_only"))

    category = game.get("category")
    difficulty = game.get("difficulty") or "all"

    questions = get_questions(
        category=category,
        difficulty=difficulty,
        language="fr"
    )

    if not questions:
        raise Exception(tr("no_questions"))

    random.shuffle(questions)

    selected = questions[:min(MULTI_COUNT, len(questions))]

    result = db_rpc(
        "nexora_start_game",
        {
            "p_game_id": game["id"],
            "p_host_id": player["id"],
            "p_question_ids": [
                str(question["id"])
                for question in selected
            ]
        }
    )

    return result


def submit_multi(game, player, question_index, answer_index):
    return db_rpc(
        "nexora_submit_answer",
        {
            "p_game_id": game["id"],
            "p_player_id": player["id"],
            "p_question_index": int(question_index),
            "p_answer_index": int(answer_index)
        }
    )


def get_current_game(game_id):
    rows = db_get(
        "games",
        {
            "id": f"eq.{game_id}",
            "limit": "1"
        }
    )

    return rows[0] if rows else None


def get_player_answer(game_id, player_id, question_index):
    return db_get(
        "game_answers",
        {
            "game_id": f"eq.{game_id}",
            "player_id": f"eq.{player_id}",
            "question_index": f"eq.{question_index}",
            "limit": "1"
        }
    )


# ------------------------------------------------------------
# MULTIPLAYER INTERFACE
# ------------------------------------------------------------

def render_multi():
    game_id = st.session_state.game_id
    player = st.session_state.player

    st_autorefresh(
        interval=900,
        key=f"multi_poll_{game_id}"
    )

    game = get_current_game(game_id)

    if not game:
        st.error(tr("no_room"))
        if st.button(tr("back")):
            reset_mode()
            st.rerun()
        return

    status = game["status"]

    # WAITING ROOM
    if status == "waiting":
        st.markdown(
            f"""
            <div class="nx-card">
                <div class="nx-kicker">{tr("private")}</div>
                <h2>{tr("share")}</h2>
                <div class="nx-code">{game["code"]}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.caption(
            f"{tr('room_category')}: "
            f"{game.get('category') or tr('all_categories')}"
        )

        st.caption(
            f"{tr('room_difficulty')}: "
            f"{game.get('difficulty') or 'all'}"
        )

        players = participants(game_id)

        st.subheader(tr("players"))
        st.metric(tr("players"), len(players))

        for participant in players:
            host_label = (
                f" · {tr('host')}"
                if str(participant["id"]) == str(game["host_id"])
                else ""
            )

            st.markdown(
                f"""
                <div class="nx-card">
                    <b>{participant["pseudo"]}</b>
                    <span class="nx-muted">{host_label}</span>
                </div>
                """,
                unsafe_allow_html=True
            )

        is_host = (
            str(player["id"]) == str(game["host_id"])
        )

        if is_host:
            if st.button(tr("start")):
                try:
                    start_room(game, player)
                    st.rerun()
                except Exception as error:
                    st.error(f"Start error: {error}")
        else:
            st.info(tr("waiting_host"))

        if st.button(tr("leave")):
            reset_mode()
            st.rerun()

        return

    # PLAYING
    if status == "playing":
        try:
            db_rpc(
                "nexora_tick_game",
                {"p_game_id": game_id}
            )
        except Exception as error:
            st.warning(f"{tr('sync')}: {error}")

        game = get_current_game(game_id)

        if not game:
            st.error(tr("no_room"))
            return

        if game["status"] == "finished":
            st.rerun()

        index = int(game.get("current_question") or 0)
        questions = room_questions(game)

        if not questions:
            st.error(tr("load_error"))
            return

        if index >= len(questions):
            st.info(tr("finished"))
            st.rerun()

        question = questions[index]
        options = options_for(question)

        answers = get_player_answer(
            game_id,
            player["id"],
            index
        )

        st.progress(
            min(1, (index + 1) / len(questions)),
            text=(
                f"{tr('question')} {index + 1} "
                f"{tr('of')} {len(questions)}"
            )
        )

        if answers:
            st.success(tr("waiting"))

            st.info(
                "La réponse est enregistrée. "
                "La question suivante apparaîtra automatiquement."
            )

        else:
            started = game.get("question_started_at")

            if started:
                start_time = datetime.fromisoformat(
                    started.replace("Z", "+00:00")
                )

                elapsed = (
                    datetime.now(timezone.utc) - start_time
                ).total_seconds()
            else:
                elapsed = 0

            elapsed = max(0, elapsed)
            remaining = max(0, TIME_LIMIT - elapsed)

            st.markdown(
                f"""
                <div class="nx-card">
                    <div class="nx-kicker">
                        {question.get("category", "General")}
                        · {question.get("difficulty", "medium")}
                    </div>
                    <h3>{question["question"]}</h3>
                </div>
                """,
                unsafe_allow_html=True
            )

            st.write(
                f"{tr('time')}: **{remaining:0.1f} s**"
            )

            st.progress(remaining / TIME_LIMIT)

            choice = st.radio(
                tr("choose_answer"),
                options,
                index=None,
                key=(
                    f"multi_choice_{game_id}_{index}_"
                    f"{st.session_state.language}"
                )
            )

            if remaining <= 0:
                try:
                    db_rpc(
                        "nexora_tick_game",
                        {"p_game_id": game_id}
                    )
                    st.rerun()
                except Exception as error:
                    st.error(f"Sync error: {error}")

            elif st.button(tr("confirm")):
                if choice is None:
                    st.warning(tr("select"))
                else:
                    try:
                        submit_multi(
                            game,
                            player,
                            index,
                            options.index(choice)
                        )
                        st.rerun()
                    except Exception as error:
                        st.error(f"Submit error: {error}")

        st.subheader(tr("room_scores"))

        for position, participant in enumerate(
            participants(game_id),
            start=1
        ):
            st.markdown(
                f"""
                <div class="nx-card"
                     style="display:flex;justify-content:space-between">
                    <b>#{position} · {participant["pseudo"]}</b>
                    <b style="color:#8db7ff">
                        {participant["score"]:,} PTS
                    </b>
                </div>
                """.replace(",", " "),
                unsafe_allow_html=True
            )

        return

    # FINISHED
    if status == "finished":
        st.success(tr("finished"))
        st.subheader(tr("game_results"))

        final_players = participants(game_id)

        for position, participant in enumerate(
            final_players,
            start=1
        ):
            st.markdown(
                f"""
                <div class="nx-card"
                     style="display:flex;justify-content:space-between">
                    <b>#{position} · {participant["pseudo"]}</b>
                    <b style="color:#8db7ff">
                        {participant["score"]:,} PTS
                    </b>
                </div>
                """.replace(",", " "),
                unsafe_allow_html=True
            )

        if st.button(tr("back")):
            reset_mode()
            st.rerun()


# ------------------------------------------------------------
# LEADERBOARD
# ------------------------------------------------------------

def leaderboard():
    st.subheader(tr("ranking_title"))

    rows = db_get(
        "players",
        {
            "select": "id,pseudo,total_score",
            "order": "total_score.desc",
            "limit": "100"
        }
    )

    rows = [
        row for row in rows
        if int(row.get("total_score") or 0) > 0
    ]

    if not rows:
        st.info(tr("ranking_empty"))
        return

    current_id = (
        str(st.session_state.player["id"])
        if st.session_state.player
        else None
    )

    for position, item in enumerate(rows, start=1):
        is_me = str(item["id"]) == current_id
        border = "#5791ff" if is_me else "#1e3569"

        st.markdown(
            f"""
            <div class="nx-card"
                 style="display:flex;justify-content:space-between;
                        border-color:{border}">
                <b>#{position} · {item["pseudo"]}</b>
                <b style="color:#8db7ff">
                    {int(item["total_score"]):,} PTS
                </b>
            </div>
            """.replace(",", " "),
            unsafe_allow_html=True
        )


# ------------------------------------------------------------
# BATTLE PASS
# ------------------------------------------------------------

def battle_pass(player):
    st.subheader(tr("battle"))

    total = int(player.get("total_score") or 0)

    thresholds = [
        0, 2500, 6000, 10000, 16000,
        24000, 35000, 50000, 70000,
        95000, 125000
    ]

    level = 1

    for index, threshold in enumerate(thresholds):
        if total >= threshold:
            level = index + 1

    current_threshold = thresholds[level - 1]

    if level < len(thresholds):
        next_threshold = thresholds[level]
        progress = (
            (total - current_threshold)
            / max(1, next_threshold - current_threshold)
        )
    else:
        next_threshold = current_threshold
        progress = 1.0

    st.markdown(
        f"""
        <div class="nx-battle">
            <div class="nx-kicker">{tr("progress")}</div>
            <h2 style="font-family:Orbitron;letter-spacing:2px">
                {tr("battle_title")}
            </h2>
            <p style="color:#a9c5ff">
                NEXORA ELITE PROGRESSION
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    col1, col2 = st.columns(2)

    col1.metric(tr("level"), level)
    col2.metric(
        tr("total"),
        f"{total:,}".replace(",", " ")
    )

    st.progress(
        min(1, max(0, progress)),
        text=tr("next_level")
    )

    if level < len(thresholds):
        st.caption(
            f"{total:,} / {next_threshold:,} PTS".replace(",", " ")
        )

    st.caption(tr("rewards"))

    columns = st.columns(2)

    for number, threshold in enumerate(thresholds, start=1):
        unlocked = total >= threshold
        status = "✓" if unlocked else "🔒"

        with columns[(number - 1) % 2]:
            st.markdown(
                f"""
                <div class="nx-level">
                    <b>{status} · {tr("level")} {number}</b>
                    <br>
                    <span style="color:#8db7ff">
                        {threshold:,} PTS
                    </span>
                </div>
                """.replace(",", " "),
                unsafe_allow_html=True
            )


# ------------------------------------------------------------
# LOGIN SCREEN
# ------------------------------------------------------------

header()

player = get_player() if st.session_state.player else None

if not player:
    language_names = list(LANGUAGES.keys())
    language_codes = list(LANGUAGES.values())

    current_language_index = language_codes.index(
        st.session_state.language
    )

    selected = st.selectbox(
        tr("language"),
        language_names,
        index=current_language_index
    )

    st.session_state.language = LANGUAGES[selected]

    st.markdown(
        f"""
        <div class="nx-hero">
            <div class="nx-kicker">{tr("access")}</div>
            <h1 class="nx-title">NEXORA</h1>
            <div class="nx-sub">{tr("welcome")}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

    with st.form("nexora_login"):
        pseudo = st.text_input(
            tr("pseudo"),
            max_chars=20
        )

        password = st.text_input(
            tr("password"),
            type="password"
        )

        submitted = st.form_submit_button(
            tr("login"),
            use_container_width=True
        )

    if submitted:
        try:
            if not pseudo.strip():
                st.warning(tr("pseudo"))
            elif len(password) < 8:
                st.warning(tr("password_hint"))
            else:
                account_login(pseudo, password)

        except Exception as error:
            st.error(str(error))

    st.caption(tr("password_hint"))
    st.stop()


# ------------------------------------------------------------
# SIDEBAR
# ------------------------------------------------------------

with st.sidebar:
    logo()

    st.markdown(f"### {player['pseudo']}")

    st.metric(
        tr("points"),
        f"{int(player.get('total_score') or 0):,}".replace(",", " ")
    )

    language_names = list(LANGUAGES.keys())
    language_codes = list(LANGUAGES.values())

    current_language = next(
        (
            name for name, code in LANGUAGES.items()
            if code == st.session_state.language
        ),
        "Français"
    )

    selected_language = st.selectbox(
        tr("language"),
        language_names,
        index=language_names.index(current_language)
    )

    st.session_state.language = LANGUAGES[selected_language]

    st.divider()

    if st.button(tr("home")):
        reset_mode()
        st.rerun()

    if st.button(tr("logout")):
        st.session_state.player = None
        reset_mode()
        st.rerun()


# ------------------------------------------------------------
# ROUTING
# ------------------------------------------------------------

if st.session_state.game_id:
    render_multi()
    st.stop()

if st.session_state.mode == "solo":
    render_solo()
    st.stop()

if st.session_state.mode == "ranking":
    leaderboard()
    st.stop()

if st.session_state.mode == "battle":
    battle_pass(player)
    st.stop()


# ------------------------------------------------------------
# HOME / MAIN HUB
# ------------------------------------------------------------

st.markdown(
    f"""
    <div class="nx-hero">
        <div class="nx-kicker">{tr("panel")}</div>
        <h1 class="nx-title">{tr("welcome_title")}</h1>
        <div class="nx-sub">{tr("choose")}</div>
    </div>
    """,
    unsafe_allow_html=True
)

tab_solo, tab_multi, tab_ranking, tab_battle = st.tabs([
    tr("solo"),
    tr("multi"),
    tr("ranking"),
    tr("battle")
])


# ------------------------------------------------------------
# SOLO TAB
# ------------------------------------------------------------

with tab_solo:
    st.markdown(
        f'<div class="nx-card"><h3>{tr("solo")}</h3></div>',
        unsafe_allow_html=True
    )

    available_categories = categories()

    category_labels = [
        tr("all_categories")
    ] + available_categories

    selected_category = st.selectbox(
        tr("category"),
        category_labels,
        key="solo_category"
    )

    category_value = (
        None
        if selected_category == tr("all_categories")
        else selected_category
    )

    difficulty_map = difficulty_options()

    selected_difficulty_label = st.selectbox(
        tr("difficulty"),
        list(difficulty_map.keys()),
        key="solo_difficulty"
    )

    selected_difficulty = difficulty_map[
        selected_difficulty_label
    ]

    available_questions = get_questions(
        category=category_value,
        difficulty=selected_difficulty,
        language=st.session_state.language
    )

    if available_questions:
        available_count = len(available_questions)

        counts = [
            number
            for number in [5, 10, 15, 20, 25, 30]
            if number <= available_count
        ]

        if available_count < 5:
            counts.append(available_count)

        counts = sorted(set(counts))

        amount = st.selectbox(
            tr("question_count"),
            counts,
            key="solo_amount"
        )

        st.caption(
            f"{available_count} questions disponibles."
        )

        if st.button(
            tr("play_solo"),
            key="start_solo",
            use_container_width=True
        ):
            start_solo(
                category_value,
                amount,
                selected_difficulty
            )

    else:
        st.info(tr("no_questions"))


# ------------------------------------------------------------
# MULTIPLAYER TAB
# ------------------------------------------------------------

with tab_multi:
    left, right = st.columns(2)

    with left:
        st.markdown(
            f"""
            <div class="nx-card">
                <h3>{tr("room_create")}</h3>
                <p class="nx-muted">{tr("invite")}</p>
            </div>
            """,
            unsafe_allow_html=True
        )

        room_categories = [
            tr("all_categories")
        ] + categories()

        room_category_label = st.selectbox(
            tr("room_category"),
            room_categories,
            key="room_category_select"
        )

        room_category = (
            None
            if room_category_label == tr("all_categories")
            else room_category_label
        )

        room_difficulties = difficulty_options()

        room_difficulty_label = st.selectbox(
            tr("room_difficulty"),
            list(room_difficulties.keys()),
            key="room_difficulty_select"
        )

        room_difficulty = room_difficulties[
            room_difficulty_label
        ]

        if st.button(
            tr("create"),
            key="create_room",
            use_container_width=True
        ):
            try:
                game = create_room(
                    player,
                    room_category,
                    room_difficulty
                )

                st.session_state.game_id = game["id"]
                st.rerun()

            except Exception as error:
                st.error(str(error))

    with right:
        st.markdown(
            f"""
            <div class="nx-card">
                <h3>{tr("join")}</h3>
                <p class="nx-muted">
                    Entre le code de six caractères.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

        code = st.text_input(
            tr("room_code"),
            max_chars=6,
            key="join_room_code"
        ).upper()

        if st.button(
            tr("join"),
            key="join_room_button",
            use_container_width=True
        ):
            try:
                game = join_room(code, player)
                st.session_state.game_id = game["id"]
                st.rerun()

            except Exception as error:
                st.error(str(error))


# ------------------------------------------------------------
# RANKING TAB
# ------------------------------------------------------------

with tab_ranking:
    leaderboard()


# ------------------------------------------------------------
# BATTLE PASS TAB
# ------------------------------------------------------------

with tab_battle:
    battle_pass(player)


# ============================================================
# END NEXORA
# ============================================================
