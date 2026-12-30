import streamlit as st
from datetime import timedelta
from project_model import today, days_left, save_project, STAGES, CURRENCIES, STATUSES

st.set_page_config(page_title="Engineering Portal", page_icon=":material/domain:",
                   layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
:root {--ink:#153044;--teal:#0f766e;}
[data-testid="stAppViewContainer"], .stApp {background:#f3f6f8;color:#153044;}
[data-testid="stHeader"] {background:rgba(243,246,248,.95);color:#153044;}
[data-testid="stSidebar"] {background:#142b3e;}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {color:#b4c6d3;}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {color:#b4c6d3;}
[data-testid="stSidebar"] button[kind="header"] {color:#f5f8fb;}
[data-testid="stSidebar"] hr {margin:.75rem 0;border-color:rgba(180,198,211,.18);}
.st-key-sidebar_nav [data-testid="stVerticalBlock"] {gap:3px;}
.st-key-sidebar_nav [data-testid="stButton"] {margin:0;}
.st-key-sidebar_nav button {display:flex;justify-content:center;align-items:center;text-align:center;width:100%;min-height:35px;padding:7px 12px;border:1px solid transparent;border-bottom:1px solid rgba(180,198,211,.12);border-left:3px solid transparent;border-radius:5px;background:transparent;color:#dbe7ef;font-size:13px;font-weight:400;line-height:1.25;box-shadow:none;}
.st-key-sidebar_nav button [data-testid="stMarkdownContainer"] {width:100%;}
.st-key-sidebar_nav button [data-testid="stMarkdownContainer"] p {color:#dbe7ef;font-size:13px;font-weight:400;text-align:center;margin:0;line-height:1.25;}
.st-key-sidebar_nav button:not(:disabled):hover {background:#203f53;border-color:transparent;border-left-color:#43877f;}
.st-key-sidebar_nav button[data-testid="stBaseButton-primary"], .st-key-sidebar_nav button[kind="primary"] {background:#285064;border:1px solid #30596c;border-left:3px solid #34b6a5;color:#f5f8fb;}
.st-key-sidebar_nav button:disabled {opacity:.55;cursor:not-allowed;}
.st-key-sidebar_nav button:focus-visible {outline:2px solid #34b6a5;outline-offset:1px;}
.block-container {max-width:1500px;padding-top:4.1rem;padding-bottom:3rem;}
h1,h2,h3 {color:#153044;letter-spacing:-.035em;}
h1 {font-size:2rem;}
[data-testid="stMetric"] {background:white;border:1px solid #dce5eb;border-radius:8px;padding:14px 18px;}
[data-testid="stMetricValue"] {font-size:1.7rem;color:#19765f;}
[data-testid="stMetricLabel"], [data-testid="stWidgetLabel"], [data-testid="stWidgetLabel"] p {color:#153044;}
[data-testid="stForm"], [data-testid="stVerticalBlockBorderWrapper"] {border-color:#dce5eb;border-radius:8px;}
[data-testid="stButton"] button {border-radius:7px;}
.brand {display:flex;gap:12px;align-items:center;margin-bottom:16px;}
.brandmark {background:#14b8a6;border-radius:9px;width:39px;height:39px;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:18px;color:#fff;}
.brandname {font-weight:700;font-size:15px;line-height:1.2;color:#f5f8fb;}
.brandversion {font-size:11px;color:#b4c6d3;}
</style>
""", unsafe_allow_html=True)

if "projects" not in st.session_state:
    st.session_state.projects = []
    st.session_state.screen = "home"
    st.session_state.selected = None
    st.session_state.notice = None

def go(screen, selected=None):
    st.session_state.screen = screen
    st.session_state.selected = selected
    st.rerun()

with st.sidebar:
    st.markdown('<div class="brand"><div class="brandmark">EP</div><div><div class="brandname">Engineering<br>Portal</div><div class="brandversion">V0.1 Alpha · Core</div></div></div>', unsafe_allow_html=True)
    st.caption("ESPACIO DE TRABAJO")
    screen = st.session_state.screen
    with st.container(key="sidebar_nav"):
        if st.button("Inicio", type="primary" if screen == "home" else "secondary", use_container_width=True):
            go("home")
        if st.button("Proyectos activos", type="secondary" if screen == "home" else "primary", use_container_width=True):
            go("projects")
        for name in ["Inspector", "Historial de proyectos", "Activos", "Análisis",
                     "Reportes", "Usuarios", "Configuración"]:
            st.button(name, disabled=True, use_container_width=True)
    st.divider()
    st.caption("Módulo 01 · Plataforma base")
    st.caption("Ambiente de demostración")

records = st.session_state.projects
if st.session_state.notice:
    st.success(st.session_state.notice)
    st.session_state.notice = None

def project_form(existing=None):
    current = existing or {}
    st.title("Editar proyecto" if existing else "Nuevo proyecto")
    st.caption("Identificación y planificación")
    with st.form("project_form"):
        a, b = st.columns([1, 2])
        code = a.text_input("Código de proyecto *", current.get("code", ""), max_chars=40)
        name = b.text_input("Nombre de proyecto *", current.get("name", ""), max_chars=180)
        a, b, c = st.columns(3)
        client = a.text_input("Cliente", current.get("client", ""))
        plant = b.text_input("Planta", current.get("plant", ""))
        location = c.text_input("Ubicación", current.get("location", ""))
        a, b, c = st.columns(3)
        stage = a.selectbox("Etapa de ingeniería", STAGES, index=STAGES.index(current.get("stage", "FEL 3")))
        currency = b.selectbox("Moneda de informe", CURRENCIES, index=CURRENCIES.index(current.get("currency", "USD")))
        doc = c.text_input("Código documento CAPEX", current.get("document", ""))
        a, b = st.columns(2)
        lead = a.text_input("Responsable del proyecto", current.get("lead", ""))
        capex_lead = b.text_input("Responsable CAPEX", current.get("capex_lead", ""))
        a, b = st.columns(2)
        start = a.date_input("Fecha de inicio", current.get("start", today()), format="DD/MM/YYYY")
        due = b.date_input("Fecha de entrega *", current.get("due", today() + timedelta(days=30)), format="DD/MM/YYYY")
        scope = st.text_area("Descripción y alcance", current.get("scope", ""))
        submitted = st.form_submit_button("Guardar proyecto", type="primary")
    if submitted:
        values = dict(code=code, name=name, client=client.strip(), plant=plant.strip(),
                      location=location.strip(), stage=stage, currency=currency,
                      document=doc.strip(), lead=lead.strip(), capex_lead=capex_lead.strip(),
                      start=start, due=due, scope=scope.strip())
        try:
            updated, project = save_project(records, values, current.get("id"))
        except ValueError as exc:
            st.error(str(exc))
        else:
            st.session_state.projects = updated
            st.session_state.notice = "Proyecto guardado en esta sesión."
            go("detail", project["id"])
    if st.button("← Cancelar"):
        go("detail", current["id"]) if existing else go("projects")

def project_list():
    a,b = st.columns([4,1])
    a.title("Proyectos activos")
    if b.button("＋ Nuevo proyecto", type="primary", use_container_width=True):
        go("new")
    st.caption("Busca y abre un proyecto para consultar su información.")
    query = st.text_input("Buscar proyecto", placeholder="Código, nombre, cliente o planta").strip().casefold()
    visible = [p for p in records if not query or query in " ".join(str(p[k]) for k in ("code","name","client","plant")).casefold()]
    if not visible:
        st.info("No se encontraron proyectos." if query else "No hay proyectos creados. Comienza con Nuevo proyecto.")
    for p in visible:
        with st.container(border=True):
            a,b,c,d = st.columns([4,2,2,1])
            a.markdown("**" + p["name"].replace("*", "\\*") + "**")
            a.caption(f'{p["code"]} · {p["stage"]} · Rev. {p["revision"]}')
            b.caption("Entrega")
            b.write(p["due"].strftime("%d-%m-%Y"))
            c.caption("Avance declarado")
            c.progress(p["progress"]/100, text=f'{p["progress"]}%')
            d.caption("Días restantes")
            d.write(str(days_left(p)))
            x,y = st.columns([4,1])
            x.caption(p["status"])
            if y.button("Abrir →", key="open_"+p["id"], use_container_width=True):
                go("detail", p["id"])

def detail(p):
    if st.button("← Volver a proyectos"):
        go("projects")
    st.title(p["name"])
    st.caption(f'{p["code"]} · Rev. {p["revision"]} · {p["stage"]}')
    a,b,c = st.columns(3)
    a.metric("Días restantes", days_left(p))
    b.metric("Avance declarado", f'{p["progress"]}%')
    c.metric("Estado", p["status"])
    if days_left(p) < 0:
        st.warning("Fecha de entrega vencida.")
    with st.container(border=True):
        st.subheader("Ficha de proyecto")
        a,b = st.columns(2)
        for label,key in [("Cliente","client"), ("Planta","plant"), ("Ubicación","location"),
                          ("Responsable de proyecto","lead"), ("Responsable CAPEX","capex_lead")]:
            a.caption(label)
            a.write(p[key] or "—")
        for label, val in [("Inicio",p["start"].strftime("%d-%m-%Y")), ("Entrega",p["due"].strftime("%d-%m-%Y")),
                           ("Moneda",p["currency"]), ("Documento CAPEX",p["document"] or "—")]:
            b.caption(label)
            b.write(val)
        st.caption("Alcance")
        st.write(p["scope"] or "—")
    with st.form("progress_"+p["id"]):
        a,b = st.columns(2)
        status = a.selectbox("Estado", STATUSES, index=STATUSES.index(p["status"]))
        progress = b.slider("Avance declarado (%)", 0,100,p["progress"])
        if st.form_submit_button("Actualizar avance"):
            from datetime import datetime
            from zoneinfo import ZoneInfo
            st.session_state.projects = [{**item,"progress":progress,"status":status,
                                          "updated_at":datetime.now(ZoneInfo("America/Santiago"))} if item["id"]==p["id"] else item for item in records]
            st.session_state.notice = "Avance actualizado."
            st.rerun()
    a,b = st.columns(2)
    if a.button("Editar ficha", use_container_width=True):
        go("edit",p["id"])
    b.button("Area Summary · Próximo módulo", disabled=True, use_container_width=True)
    with st.expander("Eliminar proyecto"):
        confirmed = st.checkbox("Confirmo eliminar este proyecto de la sesión.", key="confirm_"+p["id"])
        if st.button("Eliminar", disabled=not confirmed, key="delete_"+p["id"]):
            st.session_state.projects = [item for item in records if item["id"] != p["id"]]
            st.session_state.notice = "Proyecto eliminado de la sesión."
            go("projects")

screen = st.session_state.screen
if screen == "home":
    st.title("Engineering Portal")
    st.caption("Gestión de proyectos de ingeniería")
    a,b,c = st.columns(3)
    a.metric("Proyectos activos", len(records))
    b.metric("En desarrollo", sum(p["status"] == "En desarrollo" for p in records))
    c.metric("Entregas vencidas", sum(days_left(p) < 0 for p in records))
    if st.button("Ir a proyectos →", type="primary"):
        go("projects")
elif screen == "projects":
    project_list()
elif screen == "new":
    project_form()
else:
    selected = next((p for p in records if p["id"]==st.session_state.selected), None)
    if selected is None:
        go("projects")
    elif screen == "edit":
        project_form(selected)
    else:
        detail(selected)
st.divider()
st.caption("Datos ficticios únicamente. Guardado temporal por sesión; sin autenticación ni persistencia en Supabase.")
