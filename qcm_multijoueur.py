import streamlit as st
import requests, random, string, time, uuid, json
from datetime import datetime
from pathlib import Path
from streamlit_autorefresh import st_autorefresh

st.set_page_config(page_title="NEXORA", page_icon="🛡️", layout="wide")

# ---------- CONFIG ----------
try:
    SB_URL = st.secrets["SUPABASE_URL"].strip().rstrip("/")
    SB_KEY = st.secrets["SUPABASE_KEY"].strip()
except Exception:
    st.error("Configura SUPABASE_URL y SUPABASE_KEY en los Secrets de Streamlit.")
    st.stop()

API = SB_URL + "/rest/v1"
HEADERS = {"apikey": SB_KEY, "Authorization": "Bearer " + SB_KEY,
           "Content-Type": "application/json", "Prefer": "return=representation"}
TIME_LIMIT = 15
MULTI_COUNT = 10
LANGUAGES = {"Français": "fr", "English": "en", "Español": "es"}

# ---------- TRANSLATIONS ----------
TEXT = {
    "fr": {
        "access":"Accès joueur", "welcome":"Entre ou crée ton compte avec un pseudo et un mot de passe.",
        "pseudo":"Pseudo", "password":"Mot de passe", "login":"Connexion / Créer un compte",
        "password_hint":"Utilise un mot de passe d'au moins 8 caractères. Ne le partage pas.",
        "points":"Points", "home":"Accueil", "logout":"Déconnexion", "panel":"Espace joueur",
        "welcome_title":"Bienvenue sur NEXORA", "choose":"Choisis un mode et commence à jouer.",
        "solo":"Solo", "multi":"Multijoueur", "ranking":"Classement", "battle":"Passe de combat",
        "category":"Catégorie", "all_categories":"Toutes les catégories", "difficulty":"Difficulté",
        "all_difficulties":"Toutes les difficultés", "easy":"Facile", "medium":"Moyen", "hard":"Difficile", "expert":"Expert",
        "question_count":"Nombre de questions", "play_solo":"Jouer en solo", "no_questions":"Aucune question disponible dans cette catégorie.",
        "no_bank":"Aucune question n'est encore disponible.", "completed":"Opération terminée", "good_job":"Bien joué !",
        "earned":"Points gagnés", "back":"Retour à l'accueil", "correct":"Correct", "incorrect":"Mauvaise réponse",
        "your_answer":"Ta réponse :", "right_answer":"Bonne réponse :", "round_score":"Score de cette partie",
        "next":"Question suivante", "question":"Question", "of":"sur", "time":"Temps restant",
        "choose_answer":"Choisis une réponse", "confirm":"Confirmer la réponse", "select":"Sélectionne une réponse.",
        "room_create":"Créer une salle", "invite":"Invite tes amis avec un code.", "create":"Créer une salle",
        "room_code":"Code de la salle", "join":"Rejoindre une salle", "private":"Salle privée", "share":"Partage ce code",
        "host":"hôte", "start":"Lancer la partie", "leave":"Quitter la salle", "waiting":"Réponse enregistrée. En attente des autres joueurs…",
        "sync":"Synchronisation", "room_scores":"Scores de la salle", "finished":"Partie terminée.",
        "bad_code":"Code incorrect ou salle déjà lancée.", "host_only":"Seul l'hôte peut lancer la partie.",
        "ranking_title":"Classement mondial", "ranking_empty":"Le classement apparaîtra après les premières parties.",
        "battle_title":"NEXORA · Saison 01", "progress":"Progression", "level":"Niveau", "total":"Points cumulés",
        "next_level":"Progression vers le niveau suivant", "rewards":"Les récompenses et personnalisations seront ajoutées prochainement.",
        "level_word":"Niveau", "no_room":"Salle introuvable.", "load_error":"Impossible de charger les questions de cette salle.",
        "room_category":"Catégorie de la salle", "room_difficulty":"Difficulté de la salle", "language":"Langue"
    },
    "en": {
        "access":"Player access", "welcome":"Sign in or create an account with a username and password.",
        "pseudo":"Username", "password":"Password", "login":"Sign in / Create account",
        "password_hint":"Use a password of at least 8 characters. Do not share it.",
        "points":"Points", "home":"Home", "logout":"Log out", "panel":"Player hub",
        "welcome_title":"Welcome to NEXORA", "choose":"Choose a mode and start playing.",
        "solo":"Solo", "multi":"Multiplayer", "ranking":"Leaderboard", "battle":"Battle Pass",
        "category":"Category", "all_categories":"All categories", "difficulty":"Difficulty",
        "all_difficulties":"All difficulties", "easy":"Easy", "medium":"Medium", "hard":"Hard", "expert":"Expert",
        "question_count":"Number of questions", "play_solo":"Play solo", "no_questions":"No questions available in this category.",
        "no_bank":"No questions are available yet.", "completed":"Operation complete", "good_job":"Well played!",
        "earned":"Points earned", "back":"Back to home", "correct":"Correct", "incorrect":"Incorrect answer",
        "your_answer":"Your answer:", "right_answer":"Correct answer:", "round_score":"Game score",
        "next":"Next question", "question":"Question", "of":"of", "time":"Time left",
        "choose_answer":"Choose an answer", "confirm":"Confirm answer", "select":"Select an answer.",
        "room_create":"Create a room", "invite":"Invite friends with a code.", "create":"Create room",
        "room_code":"Room code", "join":"Join room", "private":"Private room", "share":"Share this code",
        "host":"host", "start":"Start game", "leave":"Leave room", "waiting":"Answer saved. Waiting for the other players…",
        "sync":"Sync", "room_scores":"Room scores", "finished":"Game finished.",
        "bad_code":"Incorrect code or room already started.", "host_only":"Only the host can start the game.",
        "ranking_title":"Global leaderboard", "ranking_empty":"The leaderboard will appear after the first games.",
        "battle_title":"NEXORA · Season 01", "progress":"Progression", "level":"Level", "total":"Total points",
        "next_level":"Progress to next level", "rewards":"Rewards and customizations will be added later.",
        "level_word":"Level", "no_room":"Room not found.", "load_error":"Could not load this room's questions.",
        "room_category":"Room category", "room_difficulty":"Room difficulty", "language":"Language"
    },
    "es": {
        "access":"Acceso de jugador", "welcome":"Entra o crea tu cuenta con pseudónimo y contraseña.",
        "pseudo":"Pseudónimo", "password":"Contraseña", "login":"Entrar / Crear cuenta",
        "password_hint":"Usa una contraseña de al menos 8 caracteres. No la compartas.",
        "points":"Puntos", "home":"Inicio", "logout":"Cerrar sesión", "panel":"Panel de jugador",
        "welcome_title":"Bienvenido a NEXORA", "choose":"Elige un modo y empieza a jugar.",
        "solo":"Solo", "multi":"Multijugador", "ranking":"Ranking", "battle":"Pase de batalla",
        "category":"Categoría", "all_categories":"Todas las categorías", "difficulty":"Dificultad",
        "all_difficulties":"Todas las dificultades", "easy":"Fácil", "medium":"Media", "hard":"Difícil", "expert":"Experto",
        "question_count":"Número de preguntas", "play_solo":"Jugar en solo", "no_questions":"No hay preguntas disponibles en esta categoría.",
        "no_bank":"Todavía no hay preguntas disponibles.", "completed":"Operación completada", "good_job":"¡Buen trabajo!",
        "earned":"Puntos ganados", "back":"Volver al inicio", "correct":"Correcto", "incorrect":"Respuesta incorrecta",
        "your_answer":"Tu respuesta:", "right_answer":"Respuesta correcta:", "round_score":"Puntuación de esta partida",
        "next":"Siguiente pregunta", "question":"Pregunta", "of":"de", "time":"Tiempo restante",
        "choose_answer":"Elige una respuesta", "confirm":"Confirmar respuesta", "select":"Selecciona una respuesta.",
        "room_create":"Crear sala", "invite":"Invita a tus amigos con un código.", "create":"Crear sala",
        "room_code":"Código de sala", "join":"Unirse a sala", "private":"Sala privada", "share":"Comparte este código",
        "host":"anfitrión", "start":"Iniciar partida", "leave":"Salir de la sala", "waiting":"Respuesta guardada. Esperando a los demás jugadores…",
        "sync":"Sincronización", "room_scores":"Puntuaciones de la sala", "finished":"Partida terminada.",
        "bad_code":"Código incorrecto o sala ya iniciada.", "host_only":"Solo el anfitrión puede iniciar.",
        "ranking_title":"Ranking mundial", "ranking_empty":"El ranking aparecerá cuando se jueguen las primeras partidas.",
        "battle_title":"NEXORA · Temporada 01", "progress":"Progresión", "level":"Nivel", "total":"Puntos acumulados",
        "next_level":"Progreso hacia el siguiente nivel", "rewards":"Las recompensas y personalizaciones se añadirán más adelante.",
        "level_word":"Nivel", "no_room":"Sala no encontrada.", "load_error":"No se pudieron cargar las preguntas de esta sala.",
        "room_category":"Categoría de la sala", "room_difficulty":"Dificultad de la sala", "language":"Idioma"
    }
}

# ---------- DESIGN: ORIGINAL NEXORA IDENTITY PRESERVED ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Orbitron:wght@500;600;700;800&display=swap');
:root { color-scheme: dark; }
.stApp { background: radial-gradient(ellipse at 50% -20%,#142b59 0%,transparent 42%),linear-gradient(145deg,#050817,#080d24 58%,#050817); color:#f4f7ff; }
[data-testid="stHeader"] {background:transparent;}
.block-container {max-width:1180px;padding-top:1.2rem;padding-bottom:3rem;}
h1,h2,h3,h4,p,label,span,div {color:inherit;}
h1,h2,h3 {font-family:Inter,sans-serif;font-weight:750;}
[data-testid="stSidebar"] {background:#080e25;border-right:1px solid #1c3267;}
[data-testid="stSidebar"] * {color:#edf3ff;}
.nx-top {display:flex;align-items:center;gap:14px;padding:12px 0 22px;border-bottom:1px solid #1b2b56;margin-bottom:24px;}
.nx-brand {font:800 27px Orbitron,sans-serif;letter-spacing:4px;color:#fff;}
.nx-kicker {font:600 10px Inter,sans-serif;letter-spacing:2px;color:#79aaff;text-transform:uppercase;}
.nx-hero {border:1px solid #294783;border-radius:20px;padding:28px;background:linear-gradient(115deg,#101d42,#0b1430 70%,#102454);box-shadow:0 16px 42px #0005;margin-bottom:22px;}
.nx-title {font:800 clamp(30px,5vw,48px) Orbitron,sans-serif;letter-spacing:3px;margin:0;color:#fff;}
.nx-sub {color:#a9c5ff;font-size:14px;margin-top:8px;}
.nx-card {background:linear-gradient(145deg,#101b3b,#0b132b);border:1px solid #1e3569;border-radius:16px;padding:20px;margin-bottom:14px;}
.nx-muted {color:#9eafd4;font-size:13px;}
.nx-code {font:800 34px Orbitron,sans-serif;letter-spacing:8px;text-align:center;padding:20px;border:1px dashed #568bff;border-radius:14px;background:#080f27;color:#fff;}
div.stButton>button {width:100%;border-radius:11px;min-height:48px;background:linear-gradient(100deg,#2463d7,#347fff);border:1px solid #5791ff;color:#fff;font-weight:750;font-size:15px;}
div.stButton>button:hover {background:linear-gradient(100deg,#347fff,#5594ff);border-color:#9bbcff;color:#fff;}
.stApp input,.stApp textarea,[data-baseweb="select"]>div {background:#0d1733!important;color:#fff!important;border-color:#294783!important;}
[data-testid="stMetric"] {background:#0d1733;border:1px solid #20396f;border-radius:13px;padding:14px;}
[data-testid="stMetricValue"] {color:#8db7ff;}
.stProgress>div>div>div {background:#3980ff;}
hr {border-color:#1b2d58;}
footer {visibility:hidden;}
/* NEXORA 5.0 — premium character lobby + touch-first layout */
.nx-lobby {display:grid;grid-template-columns:minmax(0,1.15fr) minmax(260px,.85fr);gap:22px;align-items:center;border:1px solid #294783;border-radius:22px;padding:22px;background:radial-gradient(circle at 72% 20%,#193a78 0%,transparent 38%),linear-gradient(125deg,#101d40,#080f25 70%);box-shadow:0 18px 48px #0006;margin:12px 0 22px;overflow:hidden;}
.nx-avatar-stage {min-height:320px;display:flex;align-items:center;justify-content:center;background:radial-gradient(ellipse at 50% 80%,#254b91 0%,#101d3c 42%,transparent 72%);border-radius:18px;}
.nx-avatar-stage img {max-height:390px;max-width:100%;object-fit:contain;filter:drop-shadow(0 18px 22px #0008);}
.nx-avatar-placeholder {font-size:110px;filter:drop-shadow(0 12px 20px #0008);}
.nx-stat {background:#0b1530;border:1px solid #294783;border-radius:13px;padding:14px;margin:7px 0;}
.nx-stat small {display:block;color:#9eb8e9;font-size:11px;letter-spacing:1.5px;text-transform:uppercase;}
.nx-stat strong {font:800 25px Orbitron,sans-serif;color:#eaf2ff;}
.nx-mode-card {border:1px solid #294783;border-radius:16px;background:linear-gradient(145deg,#101d40,#0b132b);padding:16px;min-height:120px;margin-bottom:12px;}
.nx-mode-card h3 {margin:0 0 6px;color:#fff;}
@media(max-width:760px){.block-container{padding-left: .8rem;padding-right:.8rem;padding-top:.7rem}.nx-lobby{grid-template-columns:1fr;padding:14px;gap:8px}.nx-avatar-stage{min-height:230px}.nx-avatar-stage img{max-height:270px}.nx-avatar-placeholder{font-size:82px}div.stButton>button{min-height:54px;font-size:16px}div[data-testid="stTabs"] button[role="tab"]{min-height:54px;padding:10px 12px;font-size:13px}}
/* Keep tap targets comfortable on phones */
.stRadio [role="radiogroup"] label{padding:10px 12px!important;border:1px solid #294783;border-radius:10px;margin:6px 0;background:#0d1733;}
.stRadio [role="radiogroup"] label:has(input:checked){border-color:#75a7ff;background:#142b59;}

/* Four original main sections: larger, equal and easier to enter */
div[data-testid="stTabs"] button[role="tab"] {min-height:62px;padding:13px 22px;border:1px solid #294783;border-radius:12px;background:linear-gradient(145deg,#101b3b,#0b132b);margin:3px;font-weight:800;font-size:15px;}
div[data-testid="stTabs"] button[role="tab"] p {font-size:15px;font-weight:800;}
div[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {background:linear-gradient(100deg,#1d4fae,#286bdc);border-color:#75a7ff;}
.nx-battle {border:1px solid #4774c4;border-radius:18px;padding:22px;background:linear-gradient(115deg,#172b55,#101b3b 65%,#263c70);box-shadow:0 12px 35px #0005;margin:12px 0 18px;}
.nx-level {border:1px solid #294783;background:#0b1530;border-radius:12px;padding:12px;margin:5px 0;}
</style>
""", unsafe_allow_html=True)

# ---------- DATABASE HELPERS ----------
def db_get(table, params=None):
    r=requests.get(f"{API}/{table}",headers=HEADERS,params=params or {},timeout=15)
    if not r.ok: raise Exception(r.text)
    return r.json() if r.text else []

def db_post(table,data):
    r=requests.post(f"{API}/{table}",headers=HEADERS,json=data,timeout=15)
    if not r.ok: raise Exception(r.text)
    return r.json() if r.text else []

def db_rpc(name,payload):
    r=requests.post(f"{API}/rpc/{name}",headers=HEADERS,json=payload,timeout=25)
    if not r.ok: raise Exception(r.text)
    return r.json() if r.text else None

def logo():
    p=Path(__file__).with_name("nexora_logo.png")
    if p.exists(): st.image(str(p),width=62)
    else: st.markdown("<div style='font:800 30px Orbitron;color:#fff'>⬡ N</div>",unsafe_allow_html=True)

def header():
    a,b=st.columns([1,8])
    with a: logo()
    with b:
        st.markdown('<div class="nx-kicker">Knowledge · Competition</div><div class="nx-title">NEXORA</div>',unsafe_allow_html=True)

def tr(key):
    lang=st.session_state.get("language","fr")
    return TEXT.get(lang,TEXT["fr"]).get(key,TEXT["fr"].get(key,key))

def init_state():
    defaults={"player":None,"mode":"home","game_id":None,"solo_questions":[],"solo_index":0,
              "solo_score":0,"solo_started":None,"solo_feedback":None,"solo_event":None,
              "language":"fr","solo_difficulty":"all","room_category":"Todas las categorías","room_difficulty":"all"}
    for k,v in defaults.items():
        if k not in st.session_state: st.session_state[k]=v
init_state()

def reset_mode():
    st.session_state.mode="home"; st.session_state.game_id=None
    st.session_state.solo_questions=[]; st.session_state.solo_index=0
    st.session_state.solo_score=0; st.session_state.solo_started=None
    st.session_state.solo_feedback=None; st.session_state.solo_event=None

def account_login(pseudo,password):
    data=db_rpc("nexora_login",{"p_pseudo":pseudo.strip(),"p_password":password})
    if isinstance(data,list) and data: data=data[0]
    if not isinstance(data,dict) or not data.get("id"): raise Exception("Réponse d'authentification invalide.")
    st.session_state.player=data
    st.session_state.mode="home"
    st.rerun()

def get_player():
    rows=db_get("players",{"id":f"eq.{st.session_state.player['id']}","select":"id,pseudo,total_score","limit":"1"})
    if not rows: st.session_state.player=None; return None
    st.session_state.player=rows[0]
    return rows[0]

def options_for(q):
    v=q.get("options") or []
    return json.loads(v) if isinstance(v,str) else v

def get_questions(category=None,ids=None,difficulty="all",language=None):
    params={"select":"id,category,question,options,correct_index,explanation,difficulty","limit":"1000"}
    if category and category not in ("Todas las categorías","Toutes les catégories","All categories"):
        params["category"]=f"eq.{category}"
    if difficulty and difficulty!="all": params["difficulty"]=f"eq.{difficulty}"
    rows=db_get("questions",params)
    if ids is not None:
        wanted=[str(x) for x in ids]
        by_id={str(q["id"]):q for q in rows}
        # Preserve the exact randomized order saved by the host in games.question_ids.
        rows=[by_id[x] for x in wanted if x in by_id]
    lang=language or st.session_state.get("language","fr")
    if rows and lang in ("fr","en","es"):
        qids=[str(q["id"]) for q in rows]
        translations=db_get("question_translations",{
            "select":"question_id,language,question,options,explanation",
            "language":f"eq.{lang}","question_id":"in.("+",".join(qids)+")","limit":"2000"})
        trans={str(t["question_id"]):t for t in translations}
        for q in rows:
            t=trans.get(str(q["id"]))
            if t:
                q["question"]=t.get("question") or q["question"]
                q["options"]=t.get("options") or q["options"]
                q["explanation"]=t.get("explanation") or q.get("explanation")
    return rows

def categories():
    return sorted({q["category"] for q in get_questions(language="fr") if q.get("category")})

def difficulty_options():
    return {tr("all_difficulties"):"all",tr("easy"):"easy",tr("medium"):"medium",tr("hard"):"hard",tr("expert"):"expert"}

def get_profile(player):
    try:
        rows=db_get("player_profiles",{"player_id":f"eq.{player['id']}","select":"player_id,avatar_name,skin_tone,hair_style,hair_color,jacket,pants,shoes,updated_at","limit":"1"})
        if rows: return rows[0]
    except Exception:
        return {"player_id":player["id"],"avatar_name":"NEXORA Rookie","skin_tone":"light","hair_style":"wavy","hair_color":"brown","jacket":"forest_green","pants":"beige_chinos","shoes":"nexora_court"}
    return {"player_id":player["id"],"avatar_name":"NEXORA Rookie","skin_tone":"light","hair_style":"wavy","hair_color":"brown","jacket":"forest_green","pants":"beige_chinos","shoes":"nexora_court"}

def save_profile(player, values):
    payload={"player_id":player["id"],**values,"updated_at":datetime.utcnow().isoformat()+"Z"}
    h=dict(HEADERS); h["Prefer"]="resolution=merge-duplicates,return=representation"
    r=requests.post(f"{API}/player_profiles?on_conflict=player_id",headers=h,json=payload,timeout=15)
    if not r.ok: raise Exception(r.text)
    return r.json() if r.text else []

def avatar_image():
    candidates=[Path(__file__).with_name("nexora_avatar.png"),Path(__file__).with_name("nexora_skin.png")]
    for path in candidates:
        if path.exists():
            st.image(str(path),use_container_width=True)
            return
    st.markdown('<div class="nx-avatar-placeholder">🧑🏻‍💻</div>',unsafe_allow_html=True)
    st.caption("Añade nexora_avatar.png junto al Python para mostrar tu skin personalizada.")

def profile_editor(player):
    st.subheader("PERSONAJE · PERSONALIZACIÓN")
    st.caption("Tu avatar se guarda en tu cuenta. Los objetos desbloqueados se conectarán al inventario en la siguiente fase.")
    profile=get_profile(player)
    left,right=st.columns([1,1.2])
    with left:
        st.markdown('<div class="nx-avatar-stage">',unsafe_allow_html=True)
        avatar_image()
        st.markdown('</div>',unsafe_allow_html=True)
    with right:
        with st.form("avatar_profile_form"):
            avatar_name=st.text_input("Nombre del personaje",value=profile.get("avatar_name") or "NEXORA Rookie",max_chars=24)
            skin_tone=st.selectbox("Tono de piel",["light","medium","tan","dark"],index=["light","medium","tan","dark"].index(profile.get("skin_tone","light")) if profile.get("skin_tone") in ["light","medium","tan","dark"] else 0)
            hair_style=st.selectbox("Peinado",["wavy","short","curly","flow","long"],index=["wavy","short","curly","flow","long"].index(profile.get("hair_style","wavy")) if profile.get("hair_style") in ["wavy","short","curly","flow","long"] else 0)
            hair_color=st.selectbox("Color de pelo",["brown","dark_brown","black","blond","auburn"],index=["brown","dark_brown","black","blond","auburn"].index(profile.get("hair_color","brown")) if profile.get("hair_color") in ["brown","dark_brown","black","blond","auburn"] else 0)
            jacket=st.selectbox("Chaqueta",["forest_green","navy","black","cream"],index=["forest_green","navy","black","cream"].index(profile.get("jacket","forest_green")) if profile.get("jacket") in ["forest_green","navy","black","cream"] else 0)
            pants=st.selectbox("Pantalón",["beige_chinos","dark_chinos","black_cargo"],index=["beige_chinos","dark_chinos","black_cargo"].index(profile.get("pants","beige_chinos")) if profile.get("pants") in ["beige_chinos","dark_chinos","black_cargo"] else 0)
            shoes=st.selectbox("Zapatillas",["nexora_court","nexora_high","nexora_runner"],index=["nexora_court","nexora_high","nexora_runner"].index(profile.get("shoes","nexora_court")) if profile.get("shoes") in ["nexora_court","nexora_high","nexora_runner"] else 0)
            submitted=st.form_submit_button("GUARDAR PERSONAJE")
        if submitted:
            try:
                save_profile(player,{"avatar_name":avatar_name.strip() or "NEXORA Rookie","skin_tone":skin_tone,"hair_style":hair_style,"hair_color":hair_color,"jacket":jacket,"pants":pants,"shoes":shoes})
                st.success("Personaje guardado.")
                st.rerun()
            except Exception as e: st.error("No se pudo guardar el personaje. Ejecuta primero la migración SQL NEXORA 5.0: "+str(e))

def leaderboard():
    st.subheader(tr("ranking_title"))
    rows=db_get("players",{"select":"pseudo,total_score","order":"total_score.desc","limit":"50"})
    rows=[x for x in rows if int(x.get("total_score") or 0)>0]
    if not rows: st.info(tr("ranking_empty")); return
    for i,p in enumerate(rows,1):
        st.markdown(f'<div class="nx-card" style="display:flex;justify-content:space-between"><b>#{i}　{p["pseudo"]}</b><b style="color:#8db7ff">{int(p["total_score"]):,} PTS</b></div>'.replace(","," "),unsafe_allow_html=True)

def solo_submit(q,answer_index,elapsed):
    if not st.session_state.solo_event: st.session_state.solo_event=str(uuid.uuid4())
    res=db_rpc("nexora_submit_solo",{"p_event_id":st.session_state.solo_event,
        "p_player_id":st.session_state.player["id"],"p_question_id":str(q["id"]),
        "p_answer_index":int(answer_index),"p_elapsed_seconds":float(elapsed)})
    if isinstance(res,list) and res: res=res[0]
    if not isinstance(res,dict): raise Exception("Réponse SQL inattendue.")
    opts=options_for(q); ci=int(q["correct_index"])
    # The SQL RPC is authoritative. Do not award points twice for an already-recorded event.
    points=0 if res.get("already_recorded") else int(res.get("points") or 0)
    st.session_state.solo_score+=points
    st.session_state.solo_feedback={"correct":bool(res.get("correct")),"points":points,
        "selected":opts[answer_index] if 0<=answer_index<len(opts) else "—",
        "good":opts[ci] if 0<=ci<len(opts) else "—","explanation":q.get("explanation") or ""}
    st.session_state.solo_event=None

def start_solo(category,amount,difficulty):
    qs=get_questions(category,difficulty=difficulty)
    random.shuffle(qs)
    if not qs: st.warning(tr("no_questions")); return
    st.session_state.solo_questions=qs[:amount]; st.session_state.solo_index=0
    st.session_state.solo_score=0; st.session_state.solo_feedback=None
    st.session_state.solo_event=None; st.session_state.solo_started=time.time()
    st.session_state.mode="solo"; st.rerun()

def render_solo():
    qs=st.session_state.solo_questions; i=st.session_state.solo_index
    if i>=len(qs):
        st.markdown(f'<div class="nx-card"><div class="nx-kicker">{tr("completed")}</div><h2>{tr("good_job")}</h2></div>',unsafe_allow_html=True)
        st.metric(tr("earned"),f"{st.session_state.solo_score:,}".replace(","," "))
        if st.button(tr("back")): reset_mode(); st.rerun()
        return
    q=qs[i]; opts=options_for(q)
    if st.session_state.solo_feedback:
        f=st.session_state.solo_feedback
        st.success(f"{tr('correct')} · +{f['points']} points" if f["correct"] else tr("incorrect"))
        st.write(tr("your_answer"),f["selected"]); st.write(tr("right_answer"),f["good"])
        if f["explanation"]: st.info(f["explanation"])
        st.metric(tr("round_score"),st.session_state.solo_score)
        if st.button(tr("next")):
            st.session_state.solo_feedback=None; st.session_state.solo_index+=1
            st.session_state.solo_started=time.time(); st.rerun()
        return
    if st.session_state.solo_started is None: st.session_state.solo_started=time.time()
    elapsed=time.time()-st.session_state.solo_started; remaining=max(0,TIME_LIMIT-elapsed)
    st.progress((i+1)/len(qs),text=f"{tr('question')} {i+1} {tr('of')} {len(qs)}")
    st.markdown(f'<div class="nx-card"><div class="nx-kicker">{q.get("category") or "General"} · {q.get("difficulty") or "medium"}</div><h3>{q["question"]}</h3></div>',unsafe_allow_html=True)
    st.write(f"{tr('time')}: **{remaining:0.1f} s**"); st.progress(remaining/TIME_LIMIT)
    with st.form(f"solo_answer_form_{i}"):
        choice=st.radio(tr("choose_answer"),opts,index=None,key=f"solo_choice_{i}")
        submitted=st.form_submit_button(tr("confirm"))
    if submitted:
        if choice is None: st.warning(tr("select"))
        else:
            try: solo_submit(q,opts.index(choice),min(elapsed,TIME_LIMIT)); st.rerun()
            except Exception as e: st.error(f"Save error: {e}")

def create_room(player):
    code="".join(random.choices(string.ascii_uppercase+string.digits,k=6))
    rows=db_post("games",{"code":code,"host_id":player["id"],"status":"waiting"})
    if not rows: raise Exception("Impossible de créer la salle.")
    game=rows[0]
    db_post("game_players",{"game_id":game["id"],"player_id":player["id"],"score":0})
    return game

def join_room(code,player):
    rows=db_get("games",{"code":f"eq.{code.upper()}","status":"eq.waiting","limit":"1"})
    if not rows: raise Exception(tr("bad_code"))
    game=rows[0]
    exists=db_get("game_players",{"game_id":f"eq.{game['id']}","player_id":f"eq.{player['id']}","limit":"1"})
    if not exists: db_post("game_players",{"game_id":game["id"],"player_id":player["id"],"score":0})
    return game

def room_questions(game):
    ids=game.get("question_ids") or []
    if not ids: return []
    return get_questions(ids=ids)

def start_room(game,player,category,difficulty):
    if game["host_id"]!=player["id"]: raise Exception(tr("host_only"))
    qs=get_questions(category,difficulty=difficulty,language="fr")
    if not qs: raise Exception(tr("no_questions"))
    random.shuffle(qs); chosen=qs[:min(MULTI_COUNT,len(qs))]
    db_rpc("nexora_start_game",{"p_game_id":game["id"],"p_host_id":player["id"],
                                "p_question_ids":[str(q["id"]) for q in chosen]})

def submit_multi(game,player,question_index,answer_index):
    return db_rpc("nexora_submit_answer",{"p_game_id":game["id"],"p_player_id":player["id"],
        "p_question_index":question_index,"p_answer_index":answer_index})

def participants(game_id):
    links=db_get("game_players",{"game_id":f"eq.{game_id}","select":"player_id,score","limit":"100"})
    out=[]
    for link in links:
        p=db_get("players",{"id":f"eq.{link['player_id']}","select":"id,pseudo","limit":"1"})
        if p: out.append({"id":link["player_id"],"pseudo":p[0]["pseudo"],"score":link["score"]})
    return out

def render_multi():
    gid=st.session_state.game_id; player=st.session_state.player
    game_rows=db_get("games",{"id":f"eq.{gid}","limit":"1"})
    if not game_rows: st.error(tr("no_room")); return
    game=game_rows[0]
    if game["status"]=="waiting":
        st.markdown(f'<div class="nx-card"><div class="nx-kicker">{tr("private")}</div><h2>{tr("share")}</h2><div class="nx-code">{game["code"]}</div></div>',unsafe_allow_html=True)
        for p in participants(gid): st.write(f"• **{p['pseudo']}**"+(f" — {tr('host')}" if p["id"]==game["host_id"] else ""))
        if player["id"]==game["host_id"]:
            st.markdown(f"**{tr('room_category')}:** {st.session_state.get('room_category_label','All categories')}")
            st.markdown(f"**{tr('room_difficulty')}:** {st.session_state.get('room_difficulty_label',tr('all_difficulties'))}")
            if st.button(tr("start")):
                try: start_room(game,player,st.session_state.get("room_category"),st.session_state.get("room_difficulty","all")); st.rerun()
                except Exception as e: st.error(f"Start error: {e}")
        if st.button(tr("leave")): reset_mode(); st.rerun()
        return
    if game["status"]=="playing":
        try: db_rpc("nexora_tick_game",{"p_game_id":gid})
        except Exception as e: st.warning(f"{tr('sync')}: {e}")
        game_rows=db_get("games",{"id":f"eq.{gid}","limit":"1"}); game=game_rows[0]
        if game["status"]=="finished": st.rerun()
        idx=int(game.get("current_question") or 0); qs=room_questions(game)
        if not qs: st.error(tr("load_error")); return
        if idx>=len(qs): st.info(tr("finished")); return
        answers=db_get("game_answers",{"game_id":f"eq.{gid}","player_id":f"eq.{player['id']}","question_index":f"eq.{idx}","limit":"1"})
        st.progress(idx/len(qs),text=f"{tr('question')} {idx+1} {tr('of')} {len(qs)}")
        if answers:
            st.success(tr("waiting")); st_autorefresh(interval=2200,key=f"wait_{gid}_{idx}")
        else:
            q=qs[idx]; opts=options_for(q)
            # Render question text in the language selected by this player.
            q_local=get_questions(ids=[q["id"]],language=st.session_state.language)
            if q_local: q=q_local[0]; opts=options_for(q)
            started=game.get("question_started_at")
            elapsed=max(0,(datetime.now().astimezone()-datetime.fromisoformat(started.replace("Z","+00:00"))).total_seconds()) if started else 0
            remaining=max(0,TIME_LIMIT-elapsed)
            st.markdown(f'<div class="nx-card"><div class="nx-kicker">{q.get("category") or "General"} · {q.get("difficulty") or "medium"}</div><h3>{q["question"]}</h3></div>',unsafe_allow_html=True)
            st.write(f"{tr('time')}: **{remaining:0.1f} s**"); st.progress(remaining/TIME_LIMIT)
            with st.form(f"multi_answer_form_{gid}_{idx}"):
                choice=st.radio(tr("choose_answer"),opts,index=None,key=f"multi_{gid}_{idx}_{st.session_state.language}")
                submitted=st.form_submit_button(tr("confirm"))
            if submitted:
                if choice is None: st.warning(tr("select"))
                else:
                    try: submit_multi(game,player,idx,opts.index(choice)); st.rerun()
                    except Exception as e: st.error(f"Submit error: {e}")
        st.subheader(tr("room_scores"))
        for p in sorted(participants(gid),key=lambda x:x["score"],reverse=True): st.write(f"**{p['pseudo']}** · {p['score']} pts")
    elif game["status"]=="finished":
        st.success(tr("finished"))
        for p in sorted(participants(gid),key=lambda x:x["score"],reverse=True): st.write(f"**{p['pseudo']}** · {p['score']} pts")
        if st.button(tr("back")): reset_mode(); st.rerun()

def battle_pass(player):
    st.subheader(tr("battle"))
    total=int(player.get("total_score") or 0)
    thresholds=[0,2500,6000,10000,16000,24000,35000,50000,70000,95000,125000]
    level=max(i for i,v in enumerate(thresholds) if total>=v)+1
    next_value=thresholds[level] if level<len(thresholds) else thresholds[-1]
    current_value=thresholds[level-1]
    progress=1.0 if level==len(thresholds) else (total-current_value)/max(1,next_value-current_value)
    st.markdown(f'<div class="nx-battle"><div class="nx-kicker">{tr("progress")}</div><h2 style="font-family:Orbitron;letter-spacing:2px">{tr("battle_title")}</h2><p style="color:#a9c5ff">NEXORA ELITE PROGRESSION</p></div>',unsafe_allow_html=True)
    c1,c2=st.columns(2); c1.metric(tr("level"),f"{level}"); c2.metric(tr("total"),f"{total:,}".replace(","," "))
    st.progress(min(1,max(0,progress)),text=tr("next_level"))
    st.caption(tr("rewards"))
    cols=st.columns(2)
    for n,threshold in enumerate(thresholds,1):
        with cols[(n-1)%2]:
            status="✓" if total>=threshold else "🔒"
            st.markdown(f'<div class="nx-level"><b>{status}　{tr("level_word")} {n}</b><br><span style="color:#8db7ff">{threshold:,} PTS</span></div>'.replace(","," "),unsafe_allow_html=True)

# ---------- APP ----------
header()
player=get_player() if st.session_state.player else None

# Language selector is in the sidebar, preserving the four original main tabs.
if not player:
    selected_login_language=st.selectbox(tr("language"),list(LANGUAGES.keys()),index=list(LANGUAGES.values()).index(st.session_state.language),key="login_language")
    st.session_state.language=LANGUAGES[selected_login_language]
    st.markdown(f'<div class="nx-hero"><div class="nx-kicker">{tr("access")}</div><h1 class="nx-title">NEXORA</h1><div class="nx-sub">{tr("welcome")}</div></div>',unsafe_allow_html=True)
    with st.form("login_form"):
        pseudo=st.text_input(tr("pseudo"),max_chars=20)
        password=st.text_input(tr("password"),type="password")
        submit=st.form_submit_button(tr("login"))
    if submit:
        try: account_login(pseudo,password)
        except Exception as e: st.error(str(e))
    st.caption(tr("password_hint"))
    st.stop()

with st.sidebar:
    logo()
    st.markdown("### "+player["pseudo"])
    st.metric(tr("points"),f"{int(player.get('total_score') or 0):,}".replace(","," "))
    current_label=next((k for k,v in LANGUAGES.items() if v==st.session_state.language),"Français")
    selected_language=st.selectbox(tr("language"),list(LANGUAGES.keys()),index=list(LANGUAGES.keys()).index(current_label),key="app_language")
    st.session_state.language=LANGUAGES[selected_language]
    if st.button("PERSONAJE" ): st.session_state.mode="profile"; st.rerun()
    if st.button(tr("home")): reset_mode(); st.rerun()
    if st.button(tr("logout")): st.session_state.player=None; reset_mode(); st.rerun()

if st.session_state.game_id:
    render_multi(); st.stop()
if st.session_state.mode=="solo":
    render_solo(); st.stop()
if st.session_state.mode=="profile":
    profile_editor(player); st.stop()
if st.session_state.mode=="ranking":
    leaderboard(); st.stop()
if st.session_state.mode=="battle":
    battle_pass(player); st.stop()

total_points=int(player.get("total_score") or 0)
level_thresholds=[0,2500,6000,10000,16000,24000,35000,50000,70000,95000,125000]
player_level=max(i for i,v in enumerate(level_thresholds) if total_points>=v)+1
st.markdown('<div class="nx-lobby"><div><div class="nx-kicker">PLAYER LOBBY · NEXORA</div><h1 class="nx-title">NEXORA</h1><div class="nx-sub">Bienvenido de nuevo, '+str(player.get("pseudo","PLAYER"))+'</div><div class="nx-stat"><small>NIVEL ACTUAL</small><strong>'+str(player_level)+'</strong></div><div class="nx-stat"><small>PUNTOS TOTALES</small><strong>'+format(total_points,",d").replace(","," ")+'</strong></div><div class="nx-sub">Elige tu modo de juego y sigue subiendo en el ranking mundial.</div></div><div class="nx-avatar-stage">',unsafe_allow_html=True)
avatar_image()
st.markdown('</div></div>',unsafe_allow_html=True)
t1,t2,t3,t4,t5=st.tabs([tr("solo"),tr("multi"),tr("ranking"),tr("battle"),"PERSONAJE"])
with t1:
    cats=[tr("all_categories")]+categories()
    cat=st.selectbox(tr("category"),cats,key="solo_category")
    cat_db=None if cat==tr("all_categories") else cat
    dmap=difficulty_options()
    difficulty_label=st.selectbox(tr("difficulty"),list(dmap.keys()),key="solo_difficulty_select")
    difficulty=dmap[difficulty_label]
    available=get_questions(cat_db,difficulty=difficulty)
    if available:
        counts=[n for n in [5,10,15,20,25,30] if n<=len(available)]
        counts.append(len(available)) if len(available)<5 else None
        counts=sorted(set(counts))
        amount=st.selectbox(tr("question_count"),counts)
        if st.button(tr("play_solo")): start_solo(cat_db,amount,difficulty)
    else: st.info(tr("no_questions"))
with t2:
    left,right=st.columns(2)
    with left:
        st.markdown(f'<div class="nx-card"><h3>{tr("room_create")}</h3><p class="nx-muted">{tr("invite")}</p></div>',unsafe_allow_html=True)
        cat_labels=[tr("all_categories")]+categories()
        room_cat_label=st.selectbox(tr("room_category"),cat_labels,key="room_cat_select")
        room_cat=None if room_cat_label==tr("all_categories") else room_cat_label
        dmap=difficulty_options()
        room_diff_label=st.selectbox(tr("room_difficulty"),list(dmap.keys()),key="room_diff_select")
        room_diff=dmap[room_diff_label]
        if st.button(tr("create")):
            try:
                g=create_room(player); st.session_state.game_id=g["id"]
                st.session_state.room_category=room_cat; st.session_state.room_category_label=room_cat_label
                st.session_state.room_difficulty=room_diff; st.session_state.room_difficulty_label=room_diff_label
                st.rerun()
            except Exception as e: st.error(str(e))
    with right:
        code=st.text_input(tr("room_code"),max_chars=6)
        if st.button(tr("join")):
            try: g=join_room(code,player); st.session_state.game_id=g["id"]; st.rerun()
            except Exception as e: st.error(str(e))
with t3: leaderboard()
with t4: battle_pass(player)
with t5: profile_editor(player)
