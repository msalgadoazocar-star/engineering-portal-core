import streamlit as st
from datetime import timedelta
from project_model import today, days_left, save_project, add_contract, change_contract, STAGES, CURRENCIES
from html import escape
from project_store import ProjectStore, StoreError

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
.summary-wrap {overflow-x:auto;}
.summary-table {width:100%;border-collapse:collapse;font-size:12px;line-height:1.4;color:#153044;font-variant-numeric:tabular-nums;}
.summary-table th,.summary-table td {border:1px solid #dce5eb;padding:5px 7px;}
.summary-table th {background:#e8eef3;text-align:center;font-weight:650;}
.summary-table td {text-align:right;white-space:nowrap;}
.summary-table td:nth-child(-n+2) {text-align:left;white-space:normal;}
.summary-table .section td {background:#edf2f5;text-align:center;font-weight:700;}
.summary-table .subtotal td {background:#e3edf0;font-weight:700;}
.summary-table .combined td {background:#e6efe6;color:#24573e;font-weight:700;}
.summary-table .grand td {background:#153044;color:white;font-weight:700;padding:8px;}
.summary-table .empty td {text-align:center;color:#526a7b;padding:10px;}
.capex-total {text-align:right;color:#526a7b;line-height:1.2;padding-top:3px;}
.capex-total small {display:block;font-size:12px;font-weight:600;margin-bottom:5px;}
.capex-total strong {font-size:23px;font-weight:700;white-space:nowrap;}
.summary-table .detail-cell {width:34px;text-align:center;white-space:nowrap;}
.summary-table .detail-arrow {display:inline-block;border:1px solid #c4d0d9;border-radius:4px;padding:0 7px;background:#f5f7f9;color:#a0aeb8;line-height:19px;cursor:not-allowed;}
.summary-progress {height:8px;background:#dce5eb;border-radius:6px;margin-top:8px;}
[class*="st-key-project_card_"] [data-testid="stVerticalBlock"] {gap:3px;}
[class*="st-key-project_card_"] [data-testid="stMarkdownContainer"] p {margin-bottom:0;}
</style>
""", unsafe_allow_html=True)

if "project_store" not in st.session_state:
    st.title("Engineering Portal")
    st.caption("Acceso de desarrollo")
    left, center, right = st.columns([1, 1.35, 1])
    with center:
        with st.form("portal_login", clear_on_submit=True):
            st.subheader("Iniciar sesión")
            email = st.text_input("Correo electrónico")
            password = st.text_input("Contraseña", type="password")
            if st.form_submit_button("Entrar", type="primary", use_container_width=True):
                try:
                    store = ProjectStore.login(email, password)
                    loaded = store.list_projects()
                except StoreError as exc:
                    st.error(str(exc))
                else:
                    st.session_state.project_store = store
                    st.session_state.projects = loaded
                    st.session_state.screen = "home"
                    st.session_state.selected = None
                    st.session_state.notice = None
                    st.rerun()
        st.caption("Solo cuentas autorizadas. Usa datos de prueba.")
    st.stop()

store = st.session_state.project_store

def commit_records(updated):
    try:
        store.save_change(st.session_state.projects, updated)
    except StoreError as exc:
        st.error(str(exc))
        return False
    st.session_state.projects = updated
    return True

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
    if st.button("Cerrar sesión", use_container_width=True):
        store.logout()
        st.session_state.clear()
        st.rerun()

# Refresh callback runs before rendering so all views use fresh records.
def refresh_projects():
    try:
        st.session_state.projects = store.list_projects()
    except StoreError as exc:
        st.session_state.refresh_error = str(exc)

def refresh_button(col):
    editing = st.session_state.screen in ("new", "edit")
    col.button("Recargar proyectos", icon=":material/refresh:",
               key="global_refresh_projects", on_click=refresh_projects,
               disabled=editing,
               help="Guarda o cancela la edición antes de recargar." if editing
               else "Actualiza desde Supabase sin cambiar de pantalla.")

if st.session_state.screen not in ("detail", "summary"):
    refresh_col, _ = st.columns([1.5, 6])
    refresh_button(refresh_col)
if st.session_state.get("refresh_error"):
    st.error(st.session_state.pop("refresh_error"))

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
        client_reviewer_name = a.text_input("Nombre del responsable del cliente", current.get("client_reviewer_name", "") or "", max_chars=180)
        client_reviewer_email = b.text_input("Correo del responsable del cliente", current.get("client_reviewer_email", "") or "", max_chars=254)
        a, b = st.columns(2)
        start = a.date_input("Fecha de inicio", current.get("start", today()), format="DD/MM/YYYY")
        due = b.date_input("Fecha de entrega *", current.get("due", today() + timedelta(days=30)), format="DD/MM/YYYY")
        scope = st.text_area("Descripción y alcance", current.get("scope", ""))
        submitted = st.form_submit_button("Guardar proyecto", type="primary")
    if submitted:
        values = dict(code=code, name=name, client=client.strip(), plant=plant.strip(),
                      location=location.strip(), stage=stage, currency=currency,
                      document=doc.strip(), lead=lead.strip(), capex_lead=capex_lead.strip(),
                      client_reviewer_name=client_reviewer_name, client_reviewer_email=client_reviewer_email,
                      start=start, due=due, scope=scope.strip())
        try:
            updated, project = save_project(records, values, current.get("id"))
        except ValueError as exc:
            st.error(str(exc))
        else:
            if commit_records(updated):
                st.session_state.notice = "Proyecto guardado en Supabase."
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
        with st.container(border=True, key="project_card_"+p["id"]):
            a,b,c,d,e = st.columns([4,2,2,1.3,1.4], vertical_alignment="center")
            a.markdown("**" + p["name"].replace("*", "\\*") + "**")
            a.caption(f'{p["code"]} · {p["stage"]} · Rev. {p["revision"]} · {p["status"]}')
            b.caption("Entrega")
            b.write(p["due"].strftime("%d-%m-%Y"))
            c.caption("Avance automático")
            c.write("—")
            d.caption("Días restantes")
            d.write(str(days_left(p)))
            if e.button("Abrir →", key="open_"+p["id"], use_container_width=True):
                go("detail", p["id"])

def detail(p):
    back, refresh, _ = st.columns([1.3, 1.6, 6], vertical_alignment="center")
    if back.button("← Volver a proyectos"):
        go("projects")
    refresh_button(refresh)
    st.title(p["name"])
    st.caption(f'{p["code"]} · Rev. {p["revision"]} · {p["stage"]}')
    a,b,c = st.columns(3)
    a.metric("Días restantes", days_left(p))
    b.metric("Avance automático", "—")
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
        a, b = st.columns(2)
        a.caption("Responsable del cliente")
        a.text(p.get("client_reviewer_name") or "—")
        b.caption("Correo del responsable del cliente")
        b.text(p.get("client_reviewer_email") or "—")
        st.caption("Alcance")
        st.write(p["scope"] or "—")
    a,b = st.columns(2)
    if a.button("Editar ficha", use_container_width=True):
        go("edit",p["id"])
    if b.button("Area Summary →", type="primary", use_container_width=True):
        go("summary", p["id"])
    with st.expander("Eliminar proyecto"):
        confirmed = st.checkbox("Confirmo eliminar este proyecto y sus contratos de la base de datos.", key="confirm_"+p["id"])
        if st.button("Eliminar", disabled=not confirmed, key="delete_"+p["id"]):
            if commit_records([item for item in records if item["id"] != p["id"]]):
                st.session_state.notice = "Proyecto eliminado."
                go("projects")

def manage_contracts(p):
    contracts = p.get("contracts", [])
    with st.popover("⚙ Gestionar contratos", use_container_width=True):
        action = st.radio("Acción", ["Agregar", "Editar", "Eliminar"], horizontal=True,
                          key="contract_action_" + p["id"])
        if action == "Agregar":
            with st.form("new_contract_" + p["id"], clear_on_submit=True):
                description = st.text_input("Descripción", max_chars=180, placeholder="Ej. Contrato general de montaje")
                if st.form_submit_button("Agregar contrato", type="primary"):
                    try:
                        updated, contract = add_contract(records, p["id"], description)
                    except ValueError as exc:
                        st.error(str(exc))
                    else:
                        if commit_records(updated):
                            st.session_state.notice = f'Contrato {contract["code"]} agregado.'
                            st.rerun()
        elif not contracts:
            st.info("No hay contratos.")
        else:
            contract_map = {c["id"]: c for c in contracts}
            selected_id = st.selectbox("Contrato", list(contract_map),
                                       format_func=lambda key: f'{contract_map[key]["code"]} · {contract_map[key]["description"]}',
                                       key="manage_contract_" + p["id"])
            selected = contract_map[selected_id]
            if action == "Editar":
                with st.form("edit_contract_" + selected_id):
                    name = st.text_input("Descripción", selected["description"], max_chars=180)
                    if st.form_submit_button("Guardar cambios", type="primary"):
                        try:
                            updated = change_contract(records, p["id"], selected_id, name)
                        except ValueError as exc:
                            st.error(str(exc))
                        else:
                            if commit_records(updated):
                                st.session_state.notice = f'Contrato {selected["code"]} actualizado.'
                                st.rerun()
            else:
                st.warning("Se eliminará este contrato de la base de datos.")
                confirm = st.checkbox("Confirmo eliminar este contrato.", key="confirm_contract_" + selected_id)
                if st.button("Eliminar contrato", disabled=not confirm, key="remove_contract_" + selected_id):
                    try:
                        updated = change_contract(records, p["id"], selected_id, remove=True)
                    except ValueError as exc:
                        st.error(str(exc))
                    else:
                        if commit_records(updated):
                            st.session_state.notice = f'Contrato {selected["code"]} eliminado.'
                            st.rerun()

def area_summary(p):
    back, refresh, _ = st.columns([1.3, 1.6, 6], vertical_alignment="center")
    if back.button("← Volver a ficha"):
        go("detail", p["id"])
    refresh_button(refresh)
    head, tools, view, console, total = st.columns([3, 2.15, 1.35, 1.35, 2], vertical_alignment="center")
    head.title("Area Summary")
    with tools:
        manage_contracts(p)
    view.button("Visualizar", icon=":material/visibility:", disabled=True, use_container_width=True)
    console.button("Consola", icon=":material/terminal:", disabled=True, use_container_width=True)
    total.markdown('<div class="capex-total"><small>CAPEX total</small><strong>—</strong></div>', unsafe_allow_html=True)
    st.caption(f'{p["code"]} · {p["name"]} · Rev. {p["revision"]} · Moneda {p["currency"]}')
    with st.container(border=True):
        x,y,z,w = st.columns([1,1,1.3,1.15], vertical_alignment="center")
        x.caption("Entrega")
        x.write(p["due"].strftime("%d-%m-%Y"))
        y.caption("Plazo restante")
        days = days_left(p)
        y.markdown(f'**{days} días**' if days >= 0 else f'**{abs(days)} días de atraso**')
        z.caption("Avance del CAPEX · Pendiente")
        z.markdown('<div class="summary-progress" aria-label="Avance pendiente de cálculo"></div>', unsafe_allow_html=True)
        w.caption("Estado")
        w.write(p["status"])
    contracts = p.get("contracts", [])
    currency = escape(p["currency"])
    arrow = '<td class="detail-cell"><span class="detail-arrow" aria-label="Detalle aún no disponible" title="Detalle aún no disponible">→</span></td>'
    rows = ['<tr class="section"><td colspan="10">COSTOS DIRECTOS / CONTRATOS</td></tr>']
    for contract in contracts:
        rows.append('<tr><td>' + escape(contract["code"]) + '</td><td>' +
                    escape(contract["description"]) + '</td>' + '<td>—</td>' * 7 + arrow + '</tr>')
    if not contracts:
        rows.append('<tr class="empty"><td colspan="10">Sin contratos. Agrega el primero en Gestionar contratos.</td></tr>')
    rows.append('<tr class="subtotal"><td></td><td>TOTAL COSTOS DIRECTOS</td>' + '<td>—</td>' * 7 + arrow + '</tr>')
    rows.append('<tr class="section"><td colspan="10">COSTOS INDIRECTOS</td></tr>')
    for label in ("Fletes", "Permisos", "Estudios complementarios", "Ingeniería", "Administración de proyecto", "Otros"):
        rows.append('<tr><td></td><td>' + label + '</td>' + '<td></td>' * 5 + '<td>—</td><td></td><td></td></tr>')
    for style, label in (
        ("subtotal","TOTAL COSTOS INDIRECTOS"),
        ("combined","TOTAL COSTOS DIRECTOS E INDIRECTOS"),
        ("","Contingencia"),
        ("subtotal","TOTAL COSTOS DEL PROYECTO"),
        ("","TOTAL COSTOS EQUIPAMIENTOS I+D"),
        ("grand","CAPEX TOTAL"),
    ):
        rows.append(f'<tr class="{style}"><td></td><td>{label}</td>' + '<td></td>' * 5 + '<td>—</td><td></td>' + (arrow if label == "TOTAL COSTOS INDIRECTOS" else "<td></td>") + '</tr>')
    with st.container(border=True):
        st.markdown("**Resumen por contratos y costos indirectos**")
        st.markdown(
            '<div class="summary-wrap"><table class="summary-table"><thead><tr>'
            '<th rowspan="2">Contrato</th><th rowspan="2">Descripción</th>'
            '<th colspan="2">Compras directas</th><th>Compras contratista</th>'
            '<th colspan="2">Construcción</th><th rowspan="2">Total '+currency+'</th><th rowspan="2">%</th><th rowspan="2" aria-label="Detalle"></th>'
            '</tr><tr><th>Foráneo '+currency+'</th><th>Local '+currency+'</th>'
            '<th>Local '+currency+'</th><th>Costo '+currency+'</th><th>HH</th></tr></thead>'
            '<tbody>' + ''.join(rows) + '</tbody></table></div>',
            unsafe_allow_html=True)
        st.caption("Estructura de planificación. Importes y avance pendientes del motor de cálculo.")
    p1,p2,p3,p4 = st.columns(4)
    p1.button("Registro de partidas", icon=":material/list_alt:", disabled=True, use_container_width=True)
    p2.button("PU", icon=":material/calculate:", disabled=True, use_container_width=True)
    p3.button("Rates & Totals", icon=":material/request_quote:", disabled=True, use_container_width=True)
    p4.button("Bases y supuestos", icon=":material/description:", disabled=True, use_container_width=True)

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
    elif screen == "summary":
        area_summary(selected)
    else:
        detail(selected)
st.divider()
st.caption("Ambiente de pruebas · Datos ficticios únicamente · Almacenamiento en Supabase.")
