import re
from datetime import date, datetime
from uuid import uuid4
from zoneinfo import ZoneInfo

STAGES = ("FEL 1", "FEL 2", "FEL 3", "Ingeniería de detalle", "Otra")
CURRENCIES = ("USD", "CLP", "EUR", "UF")
STATUSES = ("Borrador", "En desarrollo", "En revisión")

def today():
    return datetime.now(ZoneInfo("America/Santiago")).date()

def days_left(project, reference=None):
    return (project["due"] - (reference or today())).days

def save_project(records, values, project_id=None):
    """Validate and replace a session record. No database side effects."""
    values = {**values, "code": values["code"].strip().upper(), "name": values["name"].strip()}
    if not values["code"] or not values["name"]:
        raise ValueError("El código y el nombre son obligatorios.")
    if any(p["code"].casefold() == values["code"].casefold() and p["id"] != project_id for p in records):
        raise ValueError("El código de proyecto ya existe.")
    if values["due"] < values["start"]:
        raise ValueError("La fecha de entrega no puede ser anterior al inicio.")
    if values["stage"] not in STAGES or values["currency"] not in CURRENCIES:
        raise ValueError("Etapa o moneda inválida.")
    previous = next((p for p in records if p["id"] == project_id), None)
    if project_id and previous is None:
        raise ValueError("El proyecto ya no existe.")
    for field in ("client_reviewer_name", "client_reviewer_email"):
        values[field] = (values.get(field, (previous or {}).get(field, "")) or "").strip()
    email = values["client_reviewer_email"]
    if email and (len(email) > 254 or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email)):
        raise ValueError("Ingresa un correo válido para el responsable del cliente.")
    now = datetime.now(ZoneInfo("America/Santiago"))
    if previous:
        updated = {**previous, **values, "updated_at": now}
        return [updated if p["id"] == project_id else p for p in records], updated
    new = {**values, "id": str(uuid4()), "revision": "A", "status": "Borrador",
           "progress": 0, "contracts": [], "created_at": now, "updated_at": now}
    return [*records, new], new

def add_contract(records, project_id, description):
    description = description.strip()
    if not description:
        raise ValueError("Ingresa una descripción para la partida.")
    project = next((p for p in records if p["id"] == project_id), None)
    if project is None:
        raise ValueError("El proyecto ya no existe.")
    contracts = project.get("contracts", [])
    if any(c["description"].casefold() == description.casefold() for c in contracts):
        raise ValueError("Ya existe una partida con ese nombre en este proyecto.")
    sequence = max(project.get("contract_sequence", 0), max((int(c["code"]) for c in contracts), default=0)) + 1
    contract = {"id": str(uuid4()), "code": f"{sequence:03d}", "description": description}
    updated = {**project, "contracts": [*contracts, contract], "contract_sequence": sequence,
               "updated_at": datetime.now(ZoneInfo("America/Santiago"))}
    return [updated if p["id"] == project_id else p for p in records], contract

def change_contract(records, project_id, contract_id, description=None, *, remove=False):
    """Rename or remove a contract without changing the identifiers of other contracts."""
    project = next((p for p in records if p["id"] == project_id), None)
    if project is None:
        raise ValueError("El proyecto ya no existe.")
    contracts = project.get("contracts", [])
    contract = next((c for c in contracts if c["id"] == contract_id), None)
    if contract is None:
        raise ValueError("El contrato ya no existe.")
    sequence = max(project.get("contract_sequence", 0), max((int(c["code"]) for c in contracts), default=0))
    if remove:
        changed = [c for c in contracts if c["id"] != contract_id]
    else:
        description = (description or "").strip()
        if not description:
            raise ValueError("Ingresa una descripción para el contrato.")
        if any(c["id"] != contract_id and c["description"].casefold() == description.casefold() for c in contracts):
            raise ValueError("Ya existe un contrato con ese nombre.")
        changed = [{**c, "description": description} if c["id"] == contract_id else c for c in contracts]
    updated = {**project, "contracts": changed, "contract_sequence": sequence,
               "updated_at": datetime.now(ZoneInfo("America/Santiago"))}
    return [updated if p["id"] == project_id else p for p in records]
