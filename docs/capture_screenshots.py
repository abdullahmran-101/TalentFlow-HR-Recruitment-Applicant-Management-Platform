"""Capture docs screenshots from a SEEDED local instance (python manage.py seed_demo; runserver).
Usage: python docs/capture_screenshots.py [base_url] [hr_password]   (needs: pip install playwright pillow)"""
import os, sys
from playwright.sync_api import sync_playwright
BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000"
PW = sys.argv[2] if len(sys.argv) > 2 else os.getenv("HR_DEMO_PASSWORD", "")
OUT = os.path.join(os.path.dirname(__file__), "screenshots"); os.makedirs(OUT, exist_ok=True)
PUBLIC = [("01-home", "/"), ("02-careers", "/careers/"), ("03-jobs", "/jobs/"), ("04-apply", "/apply/")]
HR = [("05-dashboard", "/hr/"), ("06-candidates", "/hr/candidates/"), ("07-pipeline", "/hr/pipeline/"), ("08-jobs", "/hr/jobs/"),
      ("09-analytics", "/hr/analytics/"), ("10-candidate-detail", "/hr/applications/1/")]
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1440, "height": 900})
    for n, u in PUBLIC: pg.goto(BASE + u); pg.wait_for_timeout(800); pg.screenshot(path=f"{OUT}/{n}.png", full_page=(n == "01-home"))
    pg.goto(BASE + "/hr/login/"); pg.fill("#id_username", "hr"); pg.fill("#id_password", PW); pg.click("button[type=submit]"); pg.wait_for_url("**/hr/")
    for n, u in HR: pg.goto(BASE + u); pg.wait_for_timeout(1200); pg.screenshot(path=f"{OUT}/{n}.png")
    m = b.new_page(viewport={"width": 390, "height": 844}); m.goto(BASE + "/"); m.wait_for_timeout(800); m.screenshot(path=f"{OUT}/11-mobile-home.png")
    b.close()
