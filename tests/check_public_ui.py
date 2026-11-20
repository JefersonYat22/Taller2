"""Run with .venv\Scripts\python tests/check_public_ui.py while Vite is running."""
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(channel="chrome", headless=True)
    page = browser.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    for width, height in [(320, 568), (390, 844), (768, 600), (1440, 900)]:
        page.set_viewport_size({"width": width, "height": height})
        page.goto("http://127.0.0.1:8443/#home")
        expect(page.get_by_role("heading", name="Iniciar sesión")).to_be_visible()
        expect(page).to_have_url("http://127.0.0.1:8443/#signin")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.get_by_role("button", name="Crear una cuenta", exact=True).click()
        expect(page.get_by_role("heading", name="Crear cuenta")).to_be_visible()
        page.locator('[name="nombre"]').fill("Ana")
        page.locator('[name="apellido"]').fill("Prueba")
        page.locator('[name="email"]').fill("ana@uni.pe")
        page.locator('[name="password"]').fill("PruebaSegura123!")
        page.locator('[name="confirm"]').fill("OtraClave123!")
        page.get_by_role("button", name="Registrarme", exact=True).click()
        expect(page.get_by_role("alert")).to_have_text("Las contraseñas no coinciden.")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        for address in ["diana.chavez.p@uni.edu.pe", "diana.chavez.p@gmail.com", "diana.chavez.p@hotmail.com", "diana.chavez.p@uni.edu", "diana.chavez.p@uni.pe.com"]:
            page.locator('[name="email"]').fill(address)
            page.get_by_role("button", name="Registrarme", exact=True).click()
            expect(page.get_by_role("alert")).to_have_text("Usa tu correo institucional @uni.pe.")
            page.locator('[name="email"]').fill("diana.chavez.p@uni.pe")
            expect(page.get_by_role("alert")).to_have_count(0)
        for address in ["diana.chavez.p@uni.pe", "20241234@uni.pe", "nombre.apellido@uni.pe"]:
            page.locator('[name="email"]').fill(address)
            page.get_by_role("button", name="Registrarme", exact=True).click()
            expect(page.get_by_role("alert")).to_have_text("Las contraseñas no coinciden.")
        page.get_by_role("button", name="Ya tengo cuenta. Iniciar sesión").click()
        print(f"PASS: login, registration validation, route guard and overflow at {width}x{height}")
    Path("test-results").mkdir(exist_ok=True)
    page.screenshot(path="test-results/login-desktop.png")
    assert not errors, errors
    print("PASS: no JavaScript exceptions")
    browser.close()
