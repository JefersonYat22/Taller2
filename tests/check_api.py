"""Integration checks against the running API and configured MySQL, never SQLite/mocks.

Run from the project root: .venv\Scripts\python tests/check_api.py
Only accounts and related records created by this run are cleaned up afterwards.
"""
import sys
import uuid
from datetime import timedelta
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from support import cleanup_test_records
from backend.database import SessionLocal
from backend.modules.users.models import Usuario, Sesion
from backend.modules.users.auth import token_hash, utcnow, verify_password

prefix = "check" + uuid.uuid4().hex[:12]
password = uuid.uuid4().hex + "!Aa1"
created_users = []
created_chats = []
checks = 0


def check(response, expected, label):
    global checks
    assert response.status_code == expected, (label, response.status_code, response.text)
    checks += 1
    print("PASS:", label)
    return response


with httpx.Client(base_url="http://127.0.0.1:8000", timeout=20) as client:
    try:
        check(client.get("/health"), 200, "MySQL health")
        for endpoint in ("/users", "/users/me", "/interests", "/locations/active",
                         "/availability/currently-available", "/matches/1", "/chats/user/1"):
            check(client.get(endpoint), 401, "anonymous access blocked: " + endpoint)
        check(client.post("/users", json={}), 422, "required fields")
        for address in ("diana.chavez.p@uni.edu.pe", "diana.chavez.p@gmail.com", "diana.chavez.p@uni.edu", "diana.chavez.p@uni.pe.com"):
            check(client.post("/users", json={"nombre": "Diana", "apellido": "Prueba", "correo_uni": address, "password": password}), 422, "reject non-UNI registration: " + address)
        for number in range(3):
            email = f"{prefix}{number}@uni.pe"
            payload = {"nombre": "Prueba", "apellido": "Integracion", "correo_uni": email, "password": password}
            user = check(client.post("/users", json=payload), 201, "registration").json()
            assert "password_hash" not in user and "password" not in user
            created_users.append(user["id"])
        uid, other, outsider = created_users
        check(client.post("/users", json={**payload, "correo_uni": f" {prefix}0@UNI.PE "}), 409, "duplicate normalized email")
        check(client.post("/users/login", json={"correo_uni": f"{prefix}0@uni.pe", "password": "wrong"}), 401, "wrong password")
        check(client.post("/users/login", json={"correo_uni": f"missing{prefix}@uni.pe", "password": password}), 401, "unknown account")
        data = check(client.post("/users/login", json={"correo_uni": f" {prefix}0@UNI.PE ", "password": password}), 200, "login").json()
        token = data["access_token"]
        client.headers["Authorization"] = "Bearer " + token
        assert check(client.get("/users/me"), 200, "restore session").json()["id"] == uid
        assert check(client.get(f"/availability/user/{uid}?allow_missing=true"), 200, "empty availability without console 404").json() is None
        assert check(client.get(f"/locations/user/{uid}?allow_missing=true"), 200, "empty location without console 404").json() is None
        with SessionLocal() as db:
            user = db.get(Usuario, uid)
            assert user.password_hash != password and verify_password(password, user.password_hash)
            assert db.get(Sesion, token_hash(token)) is not None
        check(client.put(f"/users/{uid}", json={"descripcion": "Persisted integration check"}), 200, "save own profile")
        check(client.put(f"/users/{other}", json={"nombre": "Changed"}), 403, "cannot edit another account")
        check(client.put(f"/users/{uid}", json={"nombre": "  "}), 422, "blank name rejected")
        check(client.put(f"/users/{uid}", json={"correo_uni": None}), 422, "null email rejected")
        check(client.put(f"/locations/user/{uid}", json={"lugar": "Biblioteca FIIS", "activo": True}), 200, "save location")
        availability = check(client.put(f"/availability/user/{uid}", json={"disponible": True, "activo": True}), 200, "save availability").json()
        check(client.put(f"/availability/{availability['id']}", json={"disponible": False}), 200, "update availability by record")
        check(client.put(f"/locations/user/{other}", json={"lugar": "Changed"}), 403, "location ownership")
        check(client.get(f"/matches/{uid}"), 200, "real matches")
        check(client.get(f"/chats/user/{uid}"), 200, "real chats")
        chat = check(client.post("/chats", json={"participantes_ids": [uid, other]}), 201, "create conversation").json()
        created_chats.append(chat["id"])
        chat_id = chat["id"]
        check(client.post(f"/chats/{chat_id}/messages", json={"remitente_id": other, "contenido": "Spoof"}), 403, "cannot impersonate sender")
        check(client.post(f"/chats/{chat_id}/messages", json={"remitente_id": uid, "contenido": "Hello MySQL"}), 201, "persist message")
        history = check(client.get(f"/chats/{chat_id}/messages"), 200, "read message history").json()
        assert len(history) == 1 and history[0]["contenido"] == "Hello MySQL"
        outsider_login = client.post("/users/login", json={"correo_uni": f"{prefix}2@uni.pe", "password": password}).json()
        check(client.get(f"/chats/{chat_id}/messages", headers={"Authorization": "Bearer " + outsider_login["access_token"]}), 403, "private conversation membership")
        check(client.post("/users/logout"), 204, "logout revokes session")
        check(client.get("/users/me"), 401, "revoked token rejected")
        data = client.post("/users/login", json={"correo_uni": f"{prefix}0@uni.pe", "password": password}).json()
        with SessionLocal() as db:
            db.get(Sesion, token_hash(data["access_token"])).expira_en = utcnow() - timedelta(seconds=1)
            db.commit()
        check(client.get("/users/me", headers={"Authorization": "Bearer " + data["access_token"]}), 401, "expired session rejected")
        for origin in ("http://localhost:8443", "http://127.0.0.1:8443"):
            response = check(client.options("/users/login", headers={"Origin": origin, "Access-Control-Request-Method": "POST", "Access-Control-Request-Headers": "authorization,content-type"}), 200, "CORS " + origin)
            assert response.headers["access-control-allow-origin"] == origin
        print(f"All {checks} API checks passed against MySQL.")
    finally:
        cleanup_test_records(created_users, created_chats)
