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

            page.goto(base + "/login/")
            assert page.locator('[data-mode=light]').get_attribute("aria-pressed") == "true"
            page.click('[data-mode=dark]')
            page.reload()
            assert page.locator('body').evaluate("e => getComputedStyle(e).backgroundColor") == "rgb(3, 32, 61)"
            login("USER")
            for mode in ["light", "dark"]:
                page.click(f'[data-mode={mode}]')
                page.wait_for_timeout(300)
                colors = page.locator(".heading a.btn").evaluate_all(
                    "els => els.map(e => getComputedStyle(e).backgroundColor)"
                )
                assert len(colors) == 2 and colors[0] == colors[1]
            assert page.locator('[data-mode=dark]').get_attribute("aria-pressed") == "true"
            page.select_option("header select", "zh-hans")
            page.wait_for_selector("text=概览")
            page.select_option("header select", "vi")
            page.wait_for_selector("text=Tổng quan")
            page.select_option("header select", "en")
            page.wait_for_selector("text=Dashboard")
            page.goto(base + "/new/MR/")
            material_widths = {}
            for width, columns in [(1440, 4), (1150, 3), (740, 2), (390, 1)]:
                page.set_viewport_size(dict(width=width, height=900))
                boxes = page.locator(".line .grid input,.line .grid textarea").evaluate_all(
                    "inputs => inputs.map(i => [i.offsetWidth, i.offsetHeight, i.offsetLeft])"
                )
                assert len(boxes) == 7 and {h for _, h, _ in boxes} == {43}
                assert len({x for _, _, x in boxes}) == columns
                widths = [w for w, _, _ in boxes]
                material_widths[width] = widths[0]
                assert max(widths) - min(widths) <= 1
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            page.set_viewport_size(dict(width=1440, height=900))
            page.fill("#id_form-0-number", "0003")
            page.wait_for_function(
                "document.querySelector('#id_form-0-name').value==='FPC'"
            )
            quantity = page.locator("#id_form-0-quantity")
            quantity.press_sequentially("a7e")
            quantity.press("ArrowUp")
            assert quantity.input_value() == "7"
            page.fill("#id_form-0-purpose", "DEMO")
            page.click('[data-mode=light]')
            assert page.input_value("#id_form-0-quantity") == "7"
            assert page.locator('body').evaluate("e => getComputedStyle(e).backgroundColor") == "rgb(229, 240, 249)"
            page.click("#add")
            page.click(".line:last-child .remove")
            page.click("#review")
            page.click("dialog .btn-primary")
            page.wait_for_selector(".PENDING")
            page.goto(base + "/new/PR/")
            from datetime import datetime
            from zoneinfo import ZoneInfo
            today = datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).date().isoformat()
            assert page.input_value("#id_form-0-rfq") == today
            page.fill("#id_form-0-rfq", "2024-01-02")
            page.click("#add")
            assert page.input_value("#id_form-1-rfq") == today
            assert page.input_value("#id_form-0-rfq") == "2024-01-02"
            page.locator(".line .remove").last.click()
            quantity = page.locator("#id_form-0-quantity")
            quantity.press_sequentially("a1e2.5")
            quantity.press("ArrowUp")
            assert quantity.input_value() == "12.5"
            page.goto(base + "/new/PR/")
            for width, columns in [(1440, 4), (1150, 3), (740, 2), (390, 1)]:
                page.set_viewport_size(dict(width=width, height=900))
                sizes = page.locator(".line .grid input,.line .grid textarea").evaluate_all(
                    "els => els.map(e => [e.offsetWidth,e.offsetHeight,e.offsetTop])"
                )
                assert len(sizes) == 11
                assert sizes[0][0] == material_widths[width]
                assert all(abs(w-sizes[0][0]) <= 1 and h == sizes[0][1] == 43 for w,h,y in sizes)
                assert all(y == sizes[i//columns*columns][2] for i,(_,_,y) in enumerate(sizes))
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            page.set_viewport_size(dict(width=1440,height=900))
            page.get_by_label("Search Equipment Database").fill("Cooling")
            page.click(".results button")
            assert page.input_value("#id_form-0-model") == "F491"
            page.locator("#id_form-0-image").set_input_files(root + "/USER.png")
            photo = page.locator(".field-notes .photo")
            photo.wait_for()
            assert photo.bounding_box()["y"] > page.locator("#id_form-0-image").bounding_box()["y"]
            assert not page.input_value(".find")
            page.fill("#id_form-0-model", "QA-NEW")
            assert photo.is_hidden()
            assert not page.input_value("#id_form-0-origin")
            assert not page.input_value("#id_form-0-image")
            page.locator("#id_form-0-image").set_input_files(root + "/USER.png")
            page.click("[value=draft]")
            page.wait_for_selector("#my-drafts .DRAFT")
            page.locator("#my-drafts a[href$='/edit/']").first.click()
            page.wait_for_selector("#id_form-0-model")
            assert page.input_value("#id_form-0-model") == "QA-NEW"
            page.click(".logout")
            login("ADMIN")
            assert "DEMO-USER" not in page.locator("tbody").inner_text()
            for status in ("PENDING", "IN_PROGRESS", "COMPLETED"):
                card = page.locator(f'.stats section:has(a[href$="={status}"])')
                count = int(card.locator("strong").inner_text())
                card.click(position={"x": 10, "y": 10})
                page.wait_for_url(f"**/requests/?status={status}")
                assert page.locator("tbody tr").count() == count
                assert page.locator(f"tbody .{status}").count() == count
                assert "DEMO-USER" not in page.locator("tbody").inner_text()
                page.goto(base + "/")
            for route in ["/requests/", "/export/"]:
                page.goto(base + route)
                assert page.input_value("#id_since") == page.input_value("#id_until") != ""
            page.goto(base + "/export/?kind=PR&all=1")
            assert page.locator("#preview").is_disabled()
            page.locator('input[value="PR"][type=radio]').nth(0).check()
            page.locator('input[value="MRO"][type=radio]').nth(1).check()
            assert "Purchasing (1) · MRO (1)" in page.locator("#totals").inner_text()
            page.click("#preview")
            page.wait_for_selector("input[name=ticket]", state="attached")
            assert page.locator("main table").count() == 2
            page.goto(base + "/requests/?kind=PR&status=PENDING")
            page.locator("tbody tr").first.locator("a").click()
            assert page.locator("button[value=reject]").evaluate(
                "e => {const [r,g,b]=getComputedStyle(e).backgroundColor.match(/\\d+/g).map(Number);return r>g*2 && r>b*2}"
            )
            rejected = page.locator("h1").inner_text()
            page.once("dialog", lambda dialog: dialog.accept())
            page.click("button[value=reject]")
            page.wait_for_selector(".REJECTED")
            page.click(".logout")
            login("USER")
            page.goto(base + "/requests/?status=REJECTED")
            page.get_by_role("link", name=rejected, exact=True).click()
            page.wait_for_selector(".REJECTED")
            assert not page.locator("button[value=reject]").count()
            page.click(".logout")
            login("ADMIN")
            page.goto(base + "/requests/?status=IN_PROGRESS")
            row = page.locator("tbody tr").first
            code = row.locator("a").inner_text()
            row.locator("td").nth(3).click()
            page.wait_for_selector("button[value=complete]")
            assert page.locator("h1").inner_text() == code
            page.click("button[value=complete]")
            # Wait for navigation before deciding whether confirmation is required.
            page.wait_for_selector(".COMPLETED, [name=confirm_unexported]", state="attached")
            if page.locator("[name=confirm_unexported]").count():
                page.click("button[value=complete]")
            page.wait_for_selector(".COMPLETED")
            page.goto(base + "/requests/?status=COMPLETED")
            page.get_by_role("link", name=code, exact=True).click()
            page.wait_for_selector(".COMPLETED")
            assert not page.locator("button[value=complete]").count()
            page.goto(base + "/catalog/PR/")
            assert page.locator(".equipment th").all_text_contents()[1:8] == [
                "Item Name", "Category", "Brand", "Model", "Specification", "Image", "Unit"
            ]
            for width in [1440, 390]:
                page.set_viewport_size(dict(width=width, height=900))
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                page.locator(".equipment-scroll").evaluate("e => e.scrollLeft=e.scrollWidth")
                assert page.locator(".equipment td:first-child").first.bounding_box()["x"] > 0
                assert page.locator(".equipment td:last-child").first.bounding_box()["x"] < width
            page.set_viewport_size(dict(width=1440, height=900))
            page.goto(base + "/settings/")
            with page.expect_download() as workbook:
                page.click('a[href="/settings/template/MR/"]')
            path = root + "/test.xlsx"
            workbook.value.save_as(path)
            upload = page.locator('form:has(input[value="MR"])')
            upload.locator('input[type="file"]').set_input_files(path)
            upload.locator("button").click()
            page.wait_for_selector("[name=activate]")
            assert page.input_value("#id_number") == "B"
            page.click("[name=activate]")
            page.wait_for_selector('a[href="/settings/template/MR/"]')
            page.goto(base + "/export/?kind=MR")
            page.click("#all")
            page.click("button.btn-primary.mt-3")
            page.wait_for_selector("[name=ticket]", state="attached")
            choices = page.locator("input[name=selected]")
            assert choices.count() >= 2
            choices.nth(0).check()
            choices.nth(1).check()
            page.click("button[value=merge]")
            page.wait_for_selector("button[value=undo]")
            page.click("button[value=undo]")
            assert not page.locator("button[value=undo]").count()
            page.click("main .btn-primary")
            page.wait_for_selector("#id_since")
            assert page.locator("thead th").count() == 3
            page.fill('input[name=q]', 'material')
            page.click('button[name=all]')
            page.wait_for_selector("tbody a[download]")
            with page.expect_download() as download:
                page.click("tbody a[download]")
            assert download.value.suggested_filename.endswith(".xlsx")
            page.set_viewport_size(dict(width=390, height=844))
            page.goto(base + "/")
            assert page.locator('[data-mode=light]').get_attribute("aria-pressed") == "true"
            page.click('[data-mode=dark]')
            assert page.locator("header").evaluate("e => e.scrollWidth <= e.clientWidth")
            page.click("#menu")
            page.wait_for_selector("aside")
            assert not errors, errors
            print("Browser OK")
            browser.close()
    finally:
        proc.terminate()
        proc.wait()
