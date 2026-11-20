"""Real browser + API + MySQL end-to-end check. No network interception/mocks.

Start FastAPI and Vite, then run .venv\Scripts\python tests/check_authenticated_ui.py.
Requires the optional test dependencies: pip install playwright httpx.
Uses installed Google Chrome. Removes only the records created by this run.
"""
import sys
import uuid
from pathlib import Path
import httpx
from playwright.sync_api import sync_playwright, expect

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from support import cleanup_test_records

prefix = "browser" + uuid.uuid4().hex[:10]
email = prefix + ".chavez.p@uni.pe"
other_email = prefix + "other@uni.pe"
password = uuid.uuid4().hex + "!Aa1"
created_users = []
created_chats = []
errors = []
console_errors = []
sizes = [(320, 568), (390, 844), (768, 600), (1440, 900)]
results = Path("test-results")
results.mkdir(exist_ok=True)


def check_layout(page, content, fixed):
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "Horizontal page overflow"
    assert page.locator("#root").evaluate("el => el.scrollWidth <= el.clientWidth"), "Horizontal root overflow"
    positions = [page.locator(selector).bounding_box() for selector in fixed]
    page.locator(content).evaluate("el => { el.scrollTop = el.scrollHeight }")
    for selector, previous in zip(fixed, positions):
        current = page.locator(selector).bounding_box()
        assert abs(previous["y"] - current["y"]) < 1, (selector, previous, current)
        if selector == ".bottom-nav":
            root = page.locator("#root").bounding_box()
            assert abs(current["y"] + current["height"] - root["y"] - root["height"]) < 1, "Navigation must reach the viewport bottom"
    print("PASS: fixed controls and scroll for", content)


with httpx.Client(base_url="http://127.0.0.1:8000", timeout=20) as api:
    try:
        assert api.get("/health").status_code == 200
        other = api.post("/users", json={"nombre": "Colega", "apellido": prefix,
                         "correo_uni": other_email, "password": password})
        assert other.status_code == 201, other.text
        other_id = other.json()["id"]
        created_users.append(other_id)
        other_token = api.post("/users/login", json={"correo_uni": other_email, "password": password}).json()["access_token"]
        other_headers = {"Authorization": "Bearer " + other_token}
        assert api.put(f"/availability/user/{other_id}", json={"disponible": True, "activo": True}, headers=other_headers).status_code == 200
        assert api.put(f"/locations/user/{other_id}", json={"lugar": "Biblioteca FIIS", "activo": True}, headers=other_headers).status_code == 200
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(channel="chrome", headless=True)
            context = browser.new_context(viewport={"width": 390, "height": 844})
            page = context.new_page()
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.on("console", lambda message: console_errors.append(message.text) if message.type == "error" else None)
            page.goto("http://127.0.0.1:8443/")
            page.get_by_role("button", name="Crear una cuenta", exact=True).click()
            page.locator('[name="nombre"]').fill("Ana")
            page.locator('[name="apellido"]').fill(prefix)
            page.locator('[name="email"]').fill(email)
            page.locator('[name="password"]').fill(password)
            page.locator('[name="confirm"]').fill(password)
            with page.expect_response(lambda response: response.url.endswith("/users") and response.request.method == "POST") as registration:
                page.get_by_role("button", name="Registrarme", exact=True).click()
            assert registration.value.status == 201
            created_users.append(registration.value.json()["id"])
            expect(page.get_by_role("heading", name="Iniciar sesión")).to_be_visible()
            page.locator('[name="password"]').fill(password)
            page.get_by_role("button", name="Ingresar", exact=True).click()
            expect(page.get_by_text("Hola, Ana", exact=False)).to_be_visible()
            token = page.evaluate("localStorage.getItem('conectauni.token')")
            assert token
            own_headers = {"Authorization": "Bearer " + token}
            print("PASS: registration -> login -> Home with the real account")
            for width, height in [(320, 568), (390, 844), (768, 600), (1440, 900)]:
                page.set_viewport_size({"width": width, "height": height})
                check_layout(page, ".home-content", [".app-header", ".bottom-nav", ".session-bar"])
            page.screenshot(path=str(results / "home-desktop.png"), animations="disabled")
            page.reload()
            expect(page.get_by_text("Hola, Ana", exact=False)).to_be_visible()
            page.goto("http://127.0.0.1:8443/#signin")
            expect(page).to_have_url("http://127.0.0.1:8443/#home")
            page.get_by_role("button", name="Perfil", exact=True).click()
            for name in ["Café", "Programación", "Estudiar en grupo"]:
                page.get_by_role("button", name=name, exact=True).click()
            for width, height in sizes:
                page.set_viewport_size({"width": width, "height": height})
                check_layout(page, ".setup-content", [".wizard-header", ".bottom-nav", ".session-bar"])
            page.get_by_role("button", name="Continuar", exact=True).click()
            page.locator("#icebreaker").fill("Mi perfil persistido en MySQL.")
            page.get_by_role("button", name="Guardar y explorar el mapa").click()
            expect(page).to_have_url("http://127.0.0.1:8443/#map")
            page.get_by_role("button", name="Seleccionar ubicación actual", exact=True).click()
            page.get_by_role("dialog").get_by_role("button", name="Alameda FIIS", exact=True).click()
            page.get_by_role("button", name="Activar modo social", exact=True).click()
            for width, height in sizes:
                page.set_viewport_size({"width": width, "height": height})
                check_layout(page, ".map-canvas", [".bottom-nav", ".session-bar"])
                page.get_by_role("button", name="Seleccionar ubicación actual", exact=True).click()
                expect(page.get_by_role("dialog")).to_be_visible()
                assert page.locator(".location-sheet").evaluate("el => el.scrollWidth <= el.clientWidth")
                page.screenshot(path=str(results / f"map-{width}.png"), animations="disabled")
                page.get_by_role("button", name="Cerrar selector de ubicación").click()
            page.get_by_role("button", name="Ver a Colega " + prefix, exact=True).click()
            page.get_by_role("button", name="Ver perfil", exact=True).click()
            expect(page.get_by_text("Colega " + prefix, exact=True)).to_be_visible()
            for width, height in sizes:
                page.set_viewport_size({"width": width, "height": height})
                check_layout(page, ".user-profile-page", [".floating-back", ".session-bar"])
            page.get_by_role("button", name="Enviar mensaje", exact=True).click()
            expect(page.locator(".composer .send-button")).to_be_disabled()
            page.get_by_role("textbox", name="Escribe un mensaje").fill("Mensaje real de demostración")
            expect(page.locator(".composer .send-button")).to_be_enabled()
            page.get_by_role("button", name="Enviar mensaje", exact=True).click()
            expect(page.locator(".message-bubble", has_text="Mensaje real de demostración")).to_have_count(1)
            chats = api.get(f"/chats/user/{created_users[1]}", headers=own_headers).json()
            created_chats.extend(chat["id"] for chat in chats)
            assert len(chats) == 1, "Opening a conversation must not create duplicate chats"
            history = api.get(f"/chats/{chats[0]['id']}/messages", headers=other_headers).json()
            assert len(history) == 1 and history[0]["contenido"] == "Mensaje real de demostración"
            for width, height in sizes:
                page.set_viewport_size({"width": width, "height": height})
                check_layout(page, ".messages", [".conversation-header", ".message-actions", ".session-bar"])
            page.get_by_role("button", name="Volver a chats").click()
            expect(page.locator(".chat-row")).to_have_count(1)
            for width, height in sizes:
                page.set_viewport_size({"width": width, "height": height})
                check_layout(page, ".chats-content", [".app-header", ".bottom-nav", ".session-bar"])
            second_tab = context.new_page()
            second_tab.goto("http://127.0.0.1:8443/#home")
            expect(second_tab.get_by_text("Hola, Ana", exact=False)).to_be_visible()
            with page.expect_response(lambda response: response.url.endswith("/users/logout")) as logged_out:
                page.get_by_role("button", name="Cerrar sesión", exact=True).click()
            assert logged_out.value.status == 204
            expect(page.get_by_role("heading", name="Iniciar sesión")).to_be_visible()
            expect(second_tab.get_by_role("heading", name="Iniciar sesión")).to_be_visible()
            assert page.evaluate("localStorage.getItem('conectauni.token')") is None
            assert api.get("/users/me", headers=own_headers).status_code == 401
            page.go_back()
            expect(page.get_by_role("heading", name="Iniciar sesión")).to_be_visible()
            page.goto("http://127.0.0.1:8443/#profile")
            expect(page.get_by_role("heading", name="Iniciar sesión")).to_be_visible()
            assert not errors, errors
            print("PASS: profile, map, real chat persistence, session reload, cross-tab logout and Back protection")
            print("PASS: no JavaScript exceptions")
            print("Browser console errors:", console_errors)
            browser.close()
    finally:
        cleanup_test_records(created_users, created_chats)
