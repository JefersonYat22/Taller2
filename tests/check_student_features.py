"""Integration checks against the running FastAPI server and real MySQL.
Run: .venv\Scripts\python tests/check_student_features.py
Only the accounts and records created by this run are removed afterwards.
"""
import sys
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import httpx

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from support import cleanup_test_records

prefix = "feature" + uuid.uuid4().hex[:10]
password = uuid.uuid4().hex + "Aa1!"
users, chats, headers = [], [], []
checks = 0


def checked(response, expected, label):
    global checks
    assert response.status_code == expected, (label, response.status_code, response.text)
    checks += 1
    print("PASS:", label)
    return response


with httpx.Client(base_url="http://127.0.0.1:8000", timeout=30, trust_env=False) as api:
    try:
        checked(api.get("/health"), 200, "MySQL connected")
        for index in range(3):
            email = f"{prefix}{index}@uni.pe"
            user = checked(api.post("/users", json={"nombre": f"Estudiante{index}", "apellido": prefix, "correo_uni": email, "password": password}), 201, "create actual test student").json()
            users.append(user["id"])
            token = api.post("/users/login", json={"correo_uni": email, "password": password}).json()["access_token"]
            headers.append({"Authorization": "Bearer " + token})
        a, b, c = users
        ha, hb, hc = headers
        for path in ("/schedules", "/workshops", "/locations/campus"):
            checked(api.get(path), 401, "anonymous access denied: " + path)
        course = {"curso": "Programacion real", "dia": 0, "inicio": "09:00", "fin": "10:00", "aula": "FIIS 301"}
        first = checked(api.post("/schedules", headers=ha, json=course), 201, "save class").json()
        second = checked(api.post("/schedules", headers=ha, json={**course, "curso": "IA", "inicio": "10:00", "fin": "11:00"}), 201, "adjacent class accepted").json()
        checked(api.post("/schedules", headers=ha, json={**course, "inicio": "09:30", "fin": "10:30"}), 409, "overlap rejected")
        checked(api.post("/schedules", headers=ha, json={**course, "inicio": "11:00", "fin": "10:00"}), 422, "reverse times rejected")
        checked(api.post("/schedules", headers=ha, json={**course, "curso": "   "}), 422, "blank course rejected")
        checked(api.post("/schedules", headers=ha, json={**course, "dia": 7}), 422, "invalid weekday rejected")
        checked(api.put(f"/schedules/{first['id']}", headers=ha, json={**course, "curso": "Programacion editada", "inicio": "11:00", "fin": "12:00"}), 200, "edit persisted class")
        checked(api.put(f"/schedules/{first['id']}", headers=hb, json=course), 404, "another student cannot edit class")
        checked(api.delete(f"/schedules/{first['id']}", headers=hb), 404, "another student cannot delete class")
        assert api.get("/schedules", headers=hb).json() == []
        assert len(api.get("/schedules", headers=ha).json()) == 2
        workshops = checked(api.get("/workshops", headers=ha), 200, "technology workshop catalog").json()
        assert len(workshops) >= 4
        workshop = workshops[0]
        checked(api.post(f"/workshops/{workshop['id']}/enrollment", headers=ha), 204, "save enrollment")
        checked(api.post(f"/workshops/{workshop['id']}/enrollment", headers=ha), 204, "duplicate enrollment is idempotent")
        updated = next(item for item in api.get("/workshops", headers=ha).json() if item["id"] == workshop["id"])
        assert updated["inscrito"] and updated["participantes"] == workshop["participantes"] + 1
        checked(api.delete(f"/workshops/{workshop['id']}/enrollment", headers=ha), 204, "cancel enrollment")
        for item in workshops:
            response = httpx.get("http://127.0.0.1:8443" + item["imagen"], timeout=10)
            checked(response, 200, "local technology illustration")
            assert "<svg" in response.text
        catalog = checked(api.get("/locations/campus", headers=ha), 200, "campus zone catalog").json()
        assert any(item["nombre"] == "Biblioteca FIIS" for item in catalog)
        checked(api.put(f"/locations/user/{a}/social", headers=ha, json={"activo": True}), 422, "cannot activate without a zone")
        checked(api.put(f"/locations/user/{a}/social", headers=hb, json={"activo": True, "lugar": "Alameda FIIS"}), 403, "social mode ownership")
        checked(api.put(f"/locations/user/{a}/social", headers=ha, json={"activo": True, "lugar": "Alameda FIIS"}), 200, "activate social mode atomically")
        checked(api.put(f"/locations/user/{b}/social", headers=hb, json={"activo": True, "lugar": "Biblioteca FIIS"}), 200, "second visible student")
        match = next(item for item in api.get(f"/matches/{a}", headers=ha).json() if item["id"] == b)
        assert match["zona_cercana"] and match["map_x"] == .5 and match["map_y"] == .61
        group = checked(api.post("/chats", headers=ha, json={"participantes_ids": [a, b, c]}), 201, "existing group conversation").json()
        chats.append(group["id"])
        def create_pair(index):
            return api.post("/chats", headers=ha if index % 2 == 0 else hb, json={"participantes_ids": [a, b] if index % 2 == 0 else [b, a]})
        with ThreadPoolExecutor(max_workers=4) as pool:
            responses = list(pool.map(create_pair, range(4)))
        direct_ids = set()
        for response in responses:
            data = checked(response, 201, "simultaneous direct conversation creation").json()
            direct_ids.add(data["id"])
        assert len(direct_ids) == 1 and group["id"] not in direct_ids
        direct = direct_ids.pop()
        chats.append(direct)
        first_message = checked(api.post(f"/chats/{direct}/messages", headers=ha, json={"remitente_id": a, "contenido": "Mensaje de A"}), 201, "persist student A message").json()
        checked(api.post(f"/chats/{direct}/messages", headers=hb, json={"remitente_id": b, "contenido": "Respuesta de B"}), 201, "persist student B reply")
        incoming = checked(api.get(f"/chats/{direct}/messages?after_id={first_message['id']}", headers=ha), 200, "incremental message delivery").json()
        assert len(incoming) == 1 and incoming[0]["contenido"] == "Respuesta de B"
        checked(api.get(f"/chats/{direct}/messages", headers=hc), 403, "group membership does not expose private direct chat")
        checked(api.post(f"/chats/{direct}/messages", headers=ha, json={"remitente_id": b, "contenido": "Impersonation"}), 403, "sender cannot be impersonated")
        checked(api.post(f"/chats/{direct}/messages", headers=ha, json={"remitente_id": a, "contenido": "   "}), 422, "blank messages rejected")
        checked(api.put(f"/locations/user/{b}/social", headers=hb, json={"activo": False}), 200, "deactivate social mode")
        assert all(item["id"] != b for item in api.get(f"/matches/{a}", headers=ha).json())
        assert not api.get(f"/availability/user/{b}", headers=hb).json()["disponible"]
        assert len(api.get(f"/chats/{direct}/messages", headers=hb).json()) == 2
        checked(api.delete(f"/schedules/{first['id']}", headers=ha), 204, "delete own class")
        assert all(item["id"] != first["id"] for item in api.get("/schedules", headers=ha).json())
        print(f"All {checks} student-feature checks passed with real MySQL.")
    finally:
        cleanup_test_records(users, chats)
