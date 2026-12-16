"""Capture demo screenshots against a running dev server (fictional data only).
Usage: python manage.py runserver, then: HR_PASSWORD=... python docs/capture_screenshots.py"""
import os
from playwright.sync_api import sync_playwright

B = os.getenv("BASE_URL", "http://127.0.0.1:8000"); D = "docs/screenshots/"; PW = os.environ["HR_PASSWORD"]
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(B + "/"); pg.screenshot(path=D + "01-careers.png", full_page=True)
    pg.goto(B + "/apply/?position=Frontend%20Developer")
    pg.fill("#id_full_name", "Zainab Hussain"); pg.fill("#id_email", "zainab.hussain@example.com"); pg.fill("#id_phone", "+92 301 5550199")
    pg.fill("#id_city", "Multan"); pg.select_option("#id_qualification", "bachelors"); pg.fill("#id_experience", "2")
    pg.fill("#id_skills", "HTML, CSS, JavaScript, accessibility"); pg.fill("#id_introduction", "Frontend developer who enjoys building clear, accessible interfaces for the web.")
    pg.screenshot(path=D + "02-apply-form.png", full_page=True)
    pg.check("#id_consent"); pg.click("#submit-btn"); pg.wait_for_url("**/apply/success/**")
    pg.screenshot(path=D + "03-success.png", full_page=True); ref = pg.url.rstrip("/").split("/")[-1]; print("ref", ref)
    pg.goto(B + "/apply/"); pg.fill("#id_full_name", ""); pg.fill("#id_email", "bad-email"); pg.check("#id_consent"); pg.click("#submit-btn")
    pg.screenshot(path=D + "04-validation-errors.png", full_page=True)
    pg.goto(B + f"/track/?reference={ref}"); pg.screenshot(path=D + "05-track.png")
    pg.goto(B + "/hr/"); print("anonymous /hr/ ->", pg.url)
    pg.fill("#id_username", "hr"); pg.fill("#id_password", PW); pg.click("form.form button[type=submit]"); pg.wait_for_url(B + "/hr/")
    pg.screenshot(path=D + "06-hr-dashboard.png", full_page=True)
    pg.goto(B + "/hr/?status=received&position=Frontend%20Developer"); pg.screenshot(path=D + "07-dashboard-filtered.png")
    pg.click("text=Zainab Hussain"); pg.screenshot(path=D + "08-application-detail.png", full_page=True)
    pg.select_option("#st", "shortlisted"); pg.fill("#note", "Good fit for the role"); pg.click("#status-btn")
    pg.screenshot(path=D + "09-status-updated.png", full_page=True)
    m = b.new_page(viewport={"width": 390, "height": 844}); m.goto(B + "/"); m.screenshot(path=D + "10-mobile-careers.png", full_page=True)
    b.close()
