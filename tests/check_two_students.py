"""Two independent browsers using the real application, API and MySQL.
Start FastAPI + Vite, then run .venv\Scripts\python tests/check_two_students.py.
"""
import sys
import uuid
from pathlib import Path
import httpx
from playwright.sync_api import sync_playwright, expect

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from support import cleanup_test_records
from datetime import datetime, timedelta, timezone

prefix = "twostudent" + uuid.uuid4().hex[:8]
password = uuid.uuid4().hex + "Aa1!"
users, headers, emails = [], [], []
origin = "http://127.0.0.1:8443"
results = Path("test-results")
results.mkdir(exist_ok=True)
errors = []
console_errors = []


def login(page, email):
    page.goto(origin)
    page.locator('[name="email"]').fill(email)
    page.locator('[name="password"]').fill(password)
    page.get_by_role("button", name="Ingresar", exact=True).click()
    expect(page.get_by_role("button", name="Cerrar sesión", exact=True)).to_be_visible()


def nav(page, label):
    page.get_by_role("button", name=label, exact=True).click()


def choose_zone(page, zone):
    nav(page, "Seleccionar ubicación actual")
    page.get_by_role("dialog").get_by_role("button", name=zone, exact=True).click()
    expect(page.get_by_role("dialog")).to_have_count(0)


def check_scroll(page, selector, controls):
    for width, height in ((320, 568), (390, 844), (768, 600), (1440, 900)):
        page.set_viewport_size({"width": width, "height": height})
        assert page.locator("#root").evaluate("el => el.scrollWidth <= el.clientWidth")
        boxes = [page.locator(control).bounding_box() for control in controls]
        page.locator(selector).evaluate("el => { el.scrollTop = el.scrollHeight }")
        for control, box in zip(controls, boxes):
            assert abs(page.locator(control).bounding_box()["y"] - box["y"]) < 1
    page.set_viewport_size({"width": 390, "height": 844})
    print("PASS: responsive layout and fixed controls:", selector)


with httpx.Client(base_url="http://127.0.0.1:8000", timeout=20, trust_env=False) as api:
    try:
        for index, name in enumerate(("EstudianteA", "EstudianteB")):
            email = f"{prefix}{index}@uni.pe"
            response = api.post("/users", json={"nombre": name, "apellido": prefix, "correo_uni": email, "password": password})
            assert response.status_code == 201, response.text
            users.append(response.json()["id"])
            emails.append(email)
            token = api.post("/users/login", json={"correo_uni": email, "password": password}).json()["access_token"]
            headers.append({"Authorization": "Bearer " + token})
        with sync_playwright() as p:
            browser = p.chromium.launch(channel="chrome", headless=True)
            context_a = browser.new_context(viewport={"width": 390, "height": 844})
            context_b = browser.new_context(viewport={"width": 390, "height": 844})
            a, b = context_a.new_page(), context_b.new_page()
            for page in (a, b):
                page.on("pageerror", lambda error: errors.append(str(error)))
                page.on("console", lambda message: console_errors.append(message.text) if message.type == "error" else None)
            login(a, emails[0]); login(b, emails[1])
            course = "Programación " + prefix
            nav(a, "Ver horario")
            nav(a, "Agregar clase")
            a.locator('[name="curso"]').fill(course)
            a.locator('[name="dia"]').select_option(str(datetime.now(timezone(timedelta(hours=-5))).weekday()))
            a.locator('[name="inicio"]').fill("09:00")
            a.locator('[name="fin"]').fill("10:00")
            a.locator('[name="aula"]').fill("FIIS 301")
            nav(a, "Guardar clase")
            expect(a.locator(".schedule-class h3")).to_have_text(course)
            check_scroll(a, ".schedule-content", [".app-header", ".bottom-nav", ".session-bar"])
            a.screenshot(path=str(results / "schedule-mobile.png"), animations="disabled")
            nav(a, "Inicio")
            expect(a.locator(".class-card__title")).to_have_text(course)
            expect(b.locator(".class-card__title")).to_have_count(0)
            a.get_by_role("button", name="Ver taller Python: de cero a tu primer proyecto", exact=True).click()
            dialog = a.get_by_role("dialog")
            nav(dialog, "Inscribirme al taller")
            expect(dialog.get_by_role("status")).to_have_text("Tu inscripción está guardada.")
            enrolled = api.get("/workshops", headers=headers[0]).json()
            assert next(item for item in enrolled if item["titulo"].startswith("Python:"))["inscrito"]
            nav(dialog, "Cancelar inscripción")
            expect(dialog.get_by_role("button", name="Inscribirme al taller", exact=True)).to_be_visible()
            nav(a, "Cerrar taller")
            print("PASS: schedule registration -> Home and real workshop enrollment/cancellation")
            nav(a, "Mapa"); choose_zone(a, "Alameda FIIS"); nav(a, "Activar modo social")
            nav(b, "Mapa"); choose_zone(b, "Biblioteca FIIS"); nav(b, "Activar modo social")
            marker = a.get_by_role("button", name=f"Ver a EstudianteB {prefix}", exact=True)
            expect(marker).to_be_visible(timeout=12000)
            svg = a.locator(".interactive-campus")
            previous_view = svg.get_attribute("viewBox")
            nav(a, "Acercar mapa")
            assert svg.get_attribute("viewBox") != previous_view
            nav(a, "Centrar mi zona")
            box = svg.bounding_box()
            previous_view = svg.get_attribute("viewBox")
            a.mouse.move(box["x"] + 60, box["y"] + box["height"] - 120)
            a.mouse.down(); a.mouse.move(box["x"] + 20, box["y"] + box["height"] - 80, steps=6); a.mouse.up()
            a.wait_for_function("previous => document.querySelector('.interactive-campus').getAttribute('viewBox') !== previous", arg=previous_view)
            nav(a, "Centrar mi zona")
            marker.click()
            a.screenshot(path=str(results / "social-map-mobile.png"), animations="disabled")
            nav(a, "Ver perfil")
            expect(a.locator(".profile-name")).to_have_text(f"EstudianteB {prefix}")
            nav(a, "Enviar mensaje")
            nav(b, "Chats")
            row = b.locator(".chat-row", has_text=f"EstudianteA {prefix}")
            expect(row).to_be_visible(timeout=12000)
            row.click()
            a.get_by_role("textbox", name="Escribe un mensaje").fill("Hola desde la cuenta A")
            expect(a.locator(".send-button")).to_be_enabled()
            nav(a, "Enviar mensaje")
            expect(b.locator(".message-bubble", has_text="Hola desde la cuenta A")).to_have_count(1, timeout=12000)
            b.get_by_role("textbox", name="Escribe un mensaje").fill("Respuesta real desde B")
            nav(b, "Enviar mensaje")
            expect(a.locator(".message-bubble", has_text="Respuesta real desde B")).to_have_count(1, timeout=12000)
            a.reload()
            expect(a.locator(".message-bubble", has_text="Respuesta real desde B")).to_have_count(1)
            check_scroll(a, ".messages", [".conversation-header", ".message-actions", ".session-bar"])
            a.screenshot(path=str(results / "chat-mobile.png"), animations="disabled")
            print("PASS: map -> profile -> direct chat, two-way automatic delivery and refresh persistence")
            nav(a, "Volver a chats"); nav(a, "Mapa")
            expect(marker).to_be_visible(timeout=12000)
            marker.click(); a.locator(".map-profile-sheet").get_by_role("button", name="Enviar mensaje", exact=True).click()
            expect(a.locator(".message-bubble", has_text="Respuesta real desde B")).to_have_count(1)
            assert len(api.get(f"/chats/user/{users[0]}", headers=headers[0]).json()) == 1
            nav(a, "Volver a chats"); nav(a, "Mapa")
            nav(b, "Volver a chats"); nav(b, "Mapa")
            choose_zone(b, "Estadio FIIS")
            expect(marker).to_have_count(0, timeout=12000)
            nav(a, "Mostrar todo el campus"); nav(a, "Ver todo el campus")
            expect(marker).to_be_visible(timeout=12000)
            nav(b, "Desactivar modo social")
            expect(marker).to_have_count(0, timeout=12000)
            print("PASS: direct map action reuses chat, proximity filter and hiding on social-mode off")
            nav(a, "Inicio"); nav(a, "Ver horario")
            a.get_by_role("button", name=f"Editar {course}", exact=True).click()
            updated_course = "IA " + prefix
            a.locator('[name="curso"]').fill(updated_course)
            nav(a, "Guardar clase")
            expect(a.locator(".schedule-class h3")).to_have_text(updated_course)
            a.once("dialog", lambda dialog: dialog.accept())
            a.get_by_role("button", name=f"Eliminar {updated_course}", exact=True).click()
            expect(a.locator(".schedule-class")).to_have_count(0)
            assert api.get("/schedules", headers=headers[0]).json() == []
            assert not errors, errors
            assert not console_errors, console_errors
            print("PASS: edit/delete own schedule; no JavaScript exceptions or browser console errors")
            browser.close()
    finally:
        cleanup_test_records(users, [])
