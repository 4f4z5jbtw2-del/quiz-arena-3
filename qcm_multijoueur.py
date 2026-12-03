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

# ---------- DESIGN ----------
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
div.stButton>button {width:100%;border-radius:11px;min-height:44px;background:linear-gradient(100deg,#2463d7,#347fff);border:1px solid #5791ff;color:#fff;font-weight:750;}
div.stButton>button:hover {background:linear-gradient(100deg,#347fff,#5594ff);border-color:#9bbcff;color:#fff;}
.stApp input,.stApp textarea,[data-baseweb="select"]>div {background:#0d1733!important;color:#fff!important;border-color:#294783!important;}
[data-testid="stMetric"] {background:#0d1733;border:1px solid #20396f;border-radius:13px;padding:14px;}
[data-testid="stMetricValue"] {color:#8db7ff;}
.stProgress>div>div>div {background:#3980ff;}
hr {border-color:#1b2d58;}
footer {visibility:hidden;}
</style>
""", unsafe_allow_html=True)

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

def init_state():
    defaults={"player":None,"mode":"home","game_id":None,"solo_questions":[],"solo_index":0,
              "solo_score":0,"solo_started":None,"solo_feedback":None,"solo_event":None}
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
    if not isinstance(data,dict) or not data.get("id"): raise Exception("Respuesta de autenticación inválida.")
    st.session_state.player=data
    st.session_state.mode="home"
    st.rerun()

def get_player():
    rows=db_get("players",{"id":f"eq.{st.session_state.player['id']}","select":"id,pseudo,total_score","limit":"1"})
    if not rows: st.session_state.player=None; return None
    st.session_state.player=rows[0]
    return rows[0]

def get_questions(category=None,ids=None):
    params={"select":"id,category,question,options,correct_index,explanation","limit":"1000"}
    if category and category!="Todas las categorías": params["category"]=f"eq.{category}"
    if ids is not None:
        params["id"]="in.("+",".join(str(x) for x in ids)+")"
        params["order"]="id.asc"
    return db_get("questions",params)

def options_for(q):
    v=q.get("options") or []
    return json.loads(v) if isinstance(v,str) else v

def categories():
    return sorted({q["category"] for q in get_questions() if q.get("category")})

def leaderboard():
    st.subheader("Ranking mundial")
    rows=db_get("players",{"select":"pseudo,total_score","order":"total_score.desc","limit":"50"})
    rows=[x for x in rows if int(x.get("total_score") or 0)>0]
    if not rows: st.info("El ranking aparecerá cuando se jueguen las primeras partidas."); return
    for i,p in enumerate(rows,1):
        st.markdown(f'<div class="nx-card" style="display:flex;justify-content:space-between"><b>#{i}　{p["pseudo"]}</b><b style="color:#8db7ff">{int(p["total_score"]):,} PTS</b></div>'.replace(","," "),unsafe_allow_html=True)

def solo_submit(q,answer_index,elapsed):
    if not st.session_state.solo_event: st.session_state.solo_event=str(uuid.uuid4())
    res=db_rpc("nexora_submit_solo",{"p_event_id":st.session_state.solo_event,
        "p_player_id":st.session_state.player["id"],"p_question_id":str(q["id"]),
        "p_answer_index":int(answer_index),"p_elapsed_seconds":float(elapsed)})
    if isinstance(res,list) and res: res=res[0]
    if not isinstance(res,dict): raise Exception("Respuesta SQL inesperada.")
    opts=options_for(q); ci=int(q["correct_index"])
    st.session_state.solo_score+=int(res.get("points") or 0)
    st.session_state.solo_feedback={"correct":bool(res.get("correct")),"points":int(res.get("points") or 0),
        "selected":opts[answer_index] if 0<=answer_index<len(opts) else "Tiempo agotado",
        "good":opts[ci] if 0<=ci<len(opts) else "—","explanation":q.get("explanation") or ""}
    st.session_state.solo_event=None

def start_solo(category,amount):
    qs=get_questions(category)
    random.shuffle(qs)
    if not qs: st.warning("No hay preguntas disponibles."); return
    st.session_state.solo_questions=qs[:amount]; st.session_state.solo_index=0
    st.session_state.solo_score=0; st.session_state.solo_feedback=None
    st.session_state.solo_event=None; st.session_state.solo_started=time.time()
    st.session_state.mode="solo"; st.rerun()

def render_solo():
    qs=st.session_state.solo_questions; i=st.session_state.solo_index
    if i>=len(qs):
        st.markdown('<div class="nx-card"><div class="nx-kicker">Operación completada</div><h2>¡Buen trabajo!</h2></div>',unsafe_allow_html=True)
        st.metric("Puntos ganados",f"{st.session_state.solo_score:,}".replace(","," "))
        if st.button("Volver al inicio"): reset_mode(); st.rerun()
        return
    q=qs[i]; opts=options_for(q)
    if st.session_state.solo_feedback:
        f=st.session_state.solo_feedback
        st.success(f"Correcto · +{f['points']} puntos" if f["correct"] else "Respuesta incorrecta")
        st.write("Tu respuesta:",f["selected"]); st.write("Respuesta correcta:",f["good"])
        if f["explanation"]: st.info(f["explanation"])
        st.metric("Puntuación de esta partida",st.session_state.solo_score)
        if st.button("Siguiente pregunta"):
            st.session_state.solo_feedback=None; st.session_state.solo_index+=1
            st.session_state.solo_started=time.time(); st.rerun()
        return
    st_autorefresh(interval=400,key=f"solo_{i}")
    if st.session_state.solo_started is None: st.session_state.solo_started=time.time()
    elapsed=time.time()-st.session_state.solo_started; remaining=max(0,TIME_LIMIT-elapsed)
    st.progress((i+1)/len(qs),text=f"Pregunta {i+1} de {len(qs)}")
    st.markdown(f'<div class="nx-card"><div class="nx-kicker">{q.get("category") or "General"}</div><h3>{q["question"]}</h3></div>',unsafe_allow_html=True)
    st.write(f"Tiempo restante: **{remaining:0.1f} s**"); st.progress(remaining/TIME_LIMIT)
    choice=st.radio("Elige una respuesta",opts,index=None,key=f"solo_choice_{i}")
    if remaining<=0:
        try: solo_submit(q,-1,TIME_LIMIT); st.rerun()
        except Exception as e: st.error(f"No se pudo guardar: {e}")
        return
    if st.button("Confirmar respuesta"):
        if choice is None: st.warning("Selecciona una respuesta.")
        else:
            try: solo_submit(q,opts.index(choice),elapsed); st.rerun()
            except Exception as e: st.error(f"No se pudo guardar: {e}")

def create_room(player):
    code="".join(random.choices(string.ascii_uppercase+string.digits,k=6))
    rows=db_post("games",{"code":code,"host_id":player["id"],"status":"waiting"})
    if not rows: raise Exception("No se pudo crear la sala.")
    game=rows[0]
    db_post("game_players",{"game_id":game["id"],"player_id":player["id"],"score":0})
    return game

def join_room(code,player):
    rows=db_get("games",{"code":f"eq.{code.upper()}","status":"eq.waiting","limit":"1"})
    if not rows: raise Exception("Código incorrecto o sala ya iniciada.")
    game=rows[0]
    exists=db_get("game_players",{"game_id":f"eq.{game['id']}","player_id":f"eq.{player['id']}","limit":"1"})
    if not exists: db_post("game_players",{"game_id":game["id"],"player_id":player["id"],"score":0})
    return game

def room_questions(game):
    ids=game.get("question_ids") or []
    if not ids: return []
    return get_questions(ids=ids)

def start_room(game,player):
    if game["host_id"]!=player["id"]: raise Exception("Solo el anfitrión puede iniciar.")
    qs=get_questions()
    if not qs: raise Exception("No hay preguntas cargadas.")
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
    st_autorefresh(interval=800,key=f"multi_poll_{gid}")
    game_rows=db_get("games",{"id":f"eq.{gid}","limit":"1"})
    if not game_rows: st.error("Sala no encontrada."); return
    game=game_rows[0]
    if game["status"]=="waiting":
        st.markdown(f'<div class="nx-card"><div class="nx-kicker">Sala privada</div><h2>Comparte este código</h2><div class="nx-code">{game["code"]}</div></div>',unsafe_allow_html=True)
        for p in participants(gid): st.write(f"• **{p['pseudo']}**"+(" — anfitrión" if p["id"]==game["host_id"] else ""))
        if player["id"]==game["host_id"] and st.button("Iniciar partida"):
            try: start_room(game,player); st.rerun()
            except Exception as e: st.error(f"No se pudo iniciar: {e}")
        if st.button("Salir de la sala"): reset_mode(); st.rerun()
        return
    if game["status"]=="playing":
        try: db_rpc("nexora_tick_game",{"p_game_id":gid})
        except Exception as e: st.warning(f"Sincronización: {e}")
        game_rows=db_get("games",{"id":f"eq.{gid}","limit":"1"}); game=game_rows[0]
        if game["status"]=="finished": st.rerun()
        idx=int(game.get("current_question") or 0); qs=room_questions(game)
        if not qs: st.error("No se pudieron cargar las preguntas de esta sala."); return
        if idx>=len(qs): st.info("Partida finalizada."); return
        answers=db_get("game_answers",{"game_id":f"eq.{gid}","player_id":f"eq.{player['id']}","question_index":f"eq.{idx}","limit":"1"})
        st.progress(idx/len(qs),text=f"Pregunta {idx+1} de {len(qs)}")
        if answers:
            st.success("Respuesta guardada. Esperando a los demás jugadores…")
            st_autorefresh(interval=700,key=f"wait_{gid}_{idx}")
        else:
            q=qs[idx]; opts=options_for(q)
            started=game.get("question_started_at")
            # El cronómetro de interfaz es orientativo; el servidor decide el tiempo real.
            elapsed=max(0,(datetime.now().astimezone()-datetime.fromisoformat(started.replace("Z","+00:00"))).total_seconds()) if started else 0
            remaining=max(0,TIME_LIMIT-elapsed)
            st.markdown(f'<div class="nx-card"><div class="nx-kicker">{q.get("category") or "General"}</div><h3>{q["question"]}</h3></div>',unsafe_allow_html=True)
            st.write(f"Tiempo restante: **{remaining:0.1f} s**"); st.progress(remaining/TIME_LIMIT)
            choice=st.radio("Tu respuesta",opts,index=None,key=f"multi_{gid}_{idx}")
            if remaining<=0:
                try: submit_multi(game,player,idx,-1); st.rerun()
                except Exception as e: st.error(f"No se pudo enviar: {e}")
            elif st.button("Enviar respuesta"):
                if choice is None: st.warning("Selecciona una respuesta.")
                else:
                    try: submit_multi(game,player,idx,opts.index(choice)); st.rerun()
                    except Exception as e: st.error(f"No se pudo enviar: {e}")
        st.subheader("Puntuaciones de la sala")
        for p in sorted(participants(gid),key=lambda x:x["score"],reverse=True):
            st.write(f"**{p['pseudo']}** · {p['score']} pts")
    elif game["status"]=="finished":
        st.success("Partida terminada.")
        for p in sorted(participants(gid),key=lambda x:x["score"],reverse=True):
            st.write(f"**{p['pseudo']}** · {p['score']} pts")
        if st.button("Volver al inicio"): reset_mode(); st.rerun()

def battle_pass(player):
    st.subheader("Pase de batalla")
    total=int(player.get("total_score") or 0)
    # Solo estructura de niveles/progreso; recompensas y skins se añadirán después.
    thresholds=[0,2500,6000,10000,16000,24000,35000,50000,70000,95000,125000]
    level=max(i for i,v in enumerate(thresholds) if total>=v)+1
    next_value=thresholds[level] if level<len(thresholds) else thresholds[-1]
    current_value=thresholds[level-1]
    progress=1.0 if level==len(thresholds) else (total-current_value)/max(1,next_value-current_value)
    st.markdown('<div class="nx-card"><div class="nx-kicker">Progresión</div><h2>NEXORA · Temporada 01</h2></div>',unsafe_allow_html=True)
    c1,c2=st.columns(2); c1.metric("Nivel",f"{level}"); c2.metric("Puntos acumulados",f"{total:,}".replace(","," "))
    st.progress(min(1,max(0,progress)),text="Progreso hacia el siguiente nivel")
    st.caption("Las recompensas y personalizaciones se incorporarán más adelante.")
    for n,threshold in enumerate(thresholds,1):
        st.write(f"**Nivel {n}** · {threshold:,} puntos".replace(","," "))

# ---------- APP ----------
header()
player=get_player() if st.session_state.player else None

if not player:
    st.markdown('<div class="nx-hero"><div class="nx-kicker">Acceso de jugador</div><h1 class="nx-title">NEXORA</h1><div class="nx-sub">Entra o crea tu cuenta con pseudónimo y contraseña.</div></div>',unsafe_allow_html=True)
    with st.form("login_form"):
        pseudo=st.text_input("Pseudónimo",max_chars=20)
        password=st.text_input("Contraseña",type="password")
        submit=st.form_submit_button("Entrar / Crear cuenta")
    if submit:
        try: account_login(pseudo,password)
        except Exception as e: st.error(str(e))
    st.caption("Usa una contraseña de al menos 8 caracteres. No la compartas.")
    st.stop()

with st.sidebar:
    logo()
    st.markdown("### "+player["pseudo"])
    st.metric("Puntos",f"{int(player.get('total_score') or 0):,}".replace(","," "))
    if st.button("Inicio"): reset_mode(); st.rerun()
    if st.button("Cerrar sesión"): st.session_state.player=None; reset_mode(); st.rerun()

if st.session_state.game_id:
    render_multi(); st.stop()
if st.session_state.mode=="solo":
    render_solo(); st.stop()
if st.session_state.mode=="ranking":
    leaderboard(); st.stop()
if st.session_state.mode=="battle":
    battle_pass(player); st.stop()

st.markdown('<div class="nx-hero"><div class="nx-kicker">Panel de jugador</div><h1 class="nx-title">Bienvenido a NEXORA</h1><div class="nx-sub">Elige un modo y empieza a jugar.</div></div>',unsafe_allow_html=True)
t1,t2,t3,t4=st.tabs(["Solo","Multijugador","Ranking","Pase de batalla"])
with t1:
    cats=["Todas las categorías"]+categories()
    cat=st.selectbox("Categoría",cats)
    available=get_questions(cat)
    if available:
        amount=st.selectbox("Número de preguntas",[5,10,15,20,25,30] if len(available)>=30 else [min(5,len(available)),min(10,len(available))] if len(available)>=10 else [len(available)])
        if st.button("Jugar en solo"):
            start_solo(cat,amount)
    else: st.info("Aún no hay preguntas en esta categoría.")
with t2:
    left,right=st.columns(2)
    with left:
        st.markdown('<div class="nx-card"><h3>Crear sala</h3><p class="nx-muted">Invita a tus amigos con un código.</p></div>',unsafe_allow_html=True)
        if st.button("Crear sala"):
            try:
                g=create_room(player); st.session_state.game_id=g["id"]; st.rerun()
            except Exception as e: st.error(str(e))
    with right:
        code=st.text_input("Código de sala",max_chars=6)
        if st.button("Unirse a sala"):
            try: g=join_room(code,player); st.session_state.game_id=g["id"]; st.rerun()
            except Exception as e: st.error(str(e))
with t3: leaderboard()
with t4: battle_pass(player)
