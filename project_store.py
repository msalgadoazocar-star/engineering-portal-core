"""Supabase integration. No privileged credentials."""
import json
import time
from datetime import date, datetime
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode

URL = "https://jlngdoxxbnawpvjlhpol.supabase.co"
PUBLISHABLE_KEY = "sb_publishable_g0Q2UK8S9GPK-mEELPVquQ_JQvMIDJA"

class StoreError(Exception):
    pass

def request(path, method="GET", body=None, token=None, representation=False):
    headers = {"apikey": PUBLISHABLE_KEY, "Content-Type":"application/json", "Accept":"application/json"}
    if token:
        headers["Authorization"] = "Bearer " + token
    if representation:
        headers["Prefer"] = "return=representation"
    req = Request(URL + path, data=json.dumps(body).encode("utf-8") if body is not None else None,
                  headers=headers, method=method)
    try:
        with urlopen(req, timeout=15) as response:
            data = response.read()
            return json.loads(data) if data else None
    except HTTPError as exc:
        if exc.code == 409:
            raise StoreError("El código ya existe o hay un conflicto de datos.") from None
        if exc.code in (401, 403):
            raise StoreError("Acceso no autorizado o sesión vencida. Vuelve a iniciar sesión.") from None
        if exc.code == 429:
            raise StoreError("Demasiadas solicitudes. Intenta nuevamente en un momento.") from None
        raise StoreError("Supabase rechazó la operación. Verifica los datos.") from None
    except (URLError, TimeoutError, OSError, ValueError):
        raise StoreError("No se pudo confirmar la operación. Recarga los proyectos antes de reintentar.") from None

def encode_record(record):
    return json.loads(json.dumps(record, default=lambda v: v.isoformat() if isinstance(v,(date,datetime)) else str(v)))

def decode_record(payload):
    result = dict(payload)
    for field in ("start","due"):
        result[field] = date.fromisoformat(result[field])
    for field in ("created_at","updated_at"):
        result[field] = datetime.fromisoformat(result[field])
    return result

class ProjectStore:
    def __init__(self, session):
        self.session = session
        self.expires_at = time.time() + int(session.get("expires_in", 3600))
        self.versions = {}

    @classmethod
    def login(cls, email, password):
        try:
            session = request("/auth/v1/token?grant_type=password", method="POST",
                              body={"email":email.strip(), "password":password})
        except StoreError:
            raise StoreError("No se pudo iniciar sesión. Verifica correo, contraseña y conexión.") from None
        store = cls(session)
        if not store.authorized():
            store.logout()
            raise StoreError("Esta cuenta todavía no está habilitada para Engineering Portal.")
        return store

    def token(self):
        if time.time() >= self.expires_at - 60:
            self.session = request("/auth/v1/token?grant_type=refresh_token", method="POST",
                                   body={"refresh_token":self.session["refresh_token"]})
            self.expires_at = time.time() + int(self.session.get("expires_in",3600))
        return self.session["access_token"]

    def authorized(self):
        return bool(request("/rest/v1/portal_access?select=user_id", token=self.token()))

    def list_projects(self):
        if not self.authorized():
            raise StoreError("Esta cuenta no tiene acceso al portal.")
        result, versions, offset = [], {}, 0
        while True:
            query = urlencode({"select":"id,payload,row_version", "order":"id.asc", "limit":200, "offset":offset})
            rows = request("/rest/v1/portal_projects?" + query, token=self.token())
            for row in rows:
                result.append(decode_record(row["payload"]))
                versions[row["id"]] = row["row_version"]
            if len(rows) < 200:
                break
            offset += len(rows)
        self.versions = versions
        return sorted(result,key=lambda p:p["created_at"])

    def save_change(self, before, after):
        old = {p["id"]:p for p in before}
        new = {p["id"]:p for p in after}
        changed = [key for key in old.keys() | new.keys() if old.get(key) != new.get(key)]
        if not changed:
            return
        if len(changed) != 1:
            raise StoreError("Solo se permite guardar un proyecto por operación.")
        key = changed[0]
        token = self.token()
        if key not in old:
            record = new[key]
            rows = request("/rest/v1/portal_projects", method="POST", token=token,
                           body={"id":key,"code":record["code"],"payload":encode_record(record)}, representation=True)
        else:
            version = self.versions.get(key)
            if version is None:
                raise StoreError("Recarga los proyectos para obtener su versión actual.")
            query = urlencode({"id":"eq."+key,"row_version":"eq."+str(version)})
            if key not in new:
                rows = request("/rest/v1/portal_projects?"+query, method="DELETE", token=token, representation=True)
            else:
                record = new[key]
                rows = request("/rest/v1/portal_projects?"+query, method="PATCH", token=token,
                               body={"code":record["code"],"payload":encode_record(record),"row_version":version+1},
                               representation=True)
        if not isinstance(rows,list) or len(rows)!=1:
            raise StoreError("El proyecto cambió en otra sesión o no tienes permiso. Recarga los proyectos.")
        if key in new:
            self.versions[key] = rows[0]["row_version"]
        else:
            self.versions.pop(key,None)

    def logout(self):
        try:
            request("/auth/v1/logout?scope=local",method="POST",token=self.token())
        except StoreError:
            pass
        self.session = {}
        self.versions = {}
