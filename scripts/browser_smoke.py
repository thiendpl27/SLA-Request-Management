import os
import secrets
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

src = Path.cwd()
with tempfile.TemporaryDirectory() as root:
    for name in ["config", "rms", "templates", "static", "scripts"]:
        shutil.copytree(src / name, Path(root) / name)
    shutil.copy(src / "manage.py", root)
    os.chdir(root)
    py = str(
        src / (".venv/Scripts/python.exe" if os.name == "nt" else ".venv/bin/python")
    )
    for cmd in ["migrate", "collectstatic"]:
        subprocess.run(
            [py, "manage.py", cmd, "--noinput"], check=True, stdout=subprocess.DEVNULL
        )
    pwd = secrets.token_urlsafe(20)
    subprocess.run(
        [
            py,
            "manage.py",
            "shell",
            "-c",
            "from unittest.mock import patch;from django.core.management import call_command;import os; patch('rms.management.commands.demo.getpass',return_value=os.environ['PWD_DEMO']).start();call_command('demo')",
        ],
        env={**os.environ, "PWD_DEMO": pwd},
        check=True,
    )
    proc = subprocess.Popen(
        [py, "-m", "waitress", "--listen=127.0.0.1:8975", "config.wsgi:application"]
    )
    try:
        time.sleep(1)
        with sync_playwright() as p:
            browser = p.chromium.launch(
                executable_path=os.environ.get("CHROMIUM_BIN", "/usr/bin/chromium")
            )
            page = browser.new_page(viewport=dict(width=1440, height=900))
            page.set_default_timeout(4000)
            base = "http://127.0.0.1:8975"
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.on(
                "response",
                lambda r: errors.append((r.url, r.status)) if r.status >= 400 else None,
            )
            page.route(
                "**/*",
                lambda route: (
                    route.continue_()
                    if route.request.url.startswith(base + "/")
                    else route.abort()
                ),
            )

            def login(role):
                page.goto(base + "/login/")
                page.fill("#id_username", "DEMO-" + role)
                page.fill("#id_password", pwd)
                page.click(".login .btn")
                page.wait_for_selector(".stats")
                page.evaluate("document.fonts.ready")
                page.screenshot(path=root + "/" + role + ".png")

            login("USER")
            page.select_option("header select", "vi")
            page.wait_for_selector("text=Tổng quan")
            page.select_option("header select", "en")
            page.wait_for_selector("text=Dashboard")
            page.goto(base + "/new/MR/")
            page.fill("#id_form-0-number", "0003")
            page.wait_for_function(
                "document.querySelector('#id_form-0-name').value==='FPC'"
            )
            page.fill("#id_form-0-quantity", "7")
            page.fill("#id_form-0-purpose", "DEMO")
            page.click("#add")
            page.click(".line:last-child .remove")
            page.click("#review")
            page.click("dialog .btn-primary")
            page.wait_for_selector(".PENDING")
            page.goto(base + "/new/PR/")
            page.fill(".find", "Cooling")
            page.click(".results button")
            assert page.input_value("#id_form-0-model") == "F491"
            page.click("[value=draft]")
            page.wait_for_selector(".DRAFT")
            page.click(".logout")
            login("ADMIN")
            page.goto(base + "/export/?kind=MR")
            page.click("#all")
            page.click("button.btn-primary.mt-3")
            page.wait_for_selector("[name=ticket]", state="attached")
            page.click("main .btn-primary")
            page.wait_for_selector("details")
            page.set_viewport_size(dict(width=390, height=844))
            page.goto(base + "/")
            page.click("#menu")
            page.wait_for_selector("aside")
            assert not errors, errors
            print("Browser OK")
            browser.close()
    finally:
        proc.terminate()
        proc.wait()
