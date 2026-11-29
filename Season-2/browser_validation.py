"""Browser validation of the supplied, local-only training exercises."""
from pathlib import Path
import importlib.util
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from functools import partial
from werkzeug.serving import make_server
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("space_lab", root / "Level-4" / "code.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
flask_server = make_server("127.0.0.1", 0, module.app)
static_server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(root / "Level-5")))
for server in (flask_server, static_server):
    threading.Thread(target=server.serve_forever, daemon=True).start()
try:
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        dialogs = []
        def on_dialog(dialog):
            dialogs.append(dialog.message)
            dialog.dismiss()
        page.on("dialog", on_dialog)
        # Use the original exercise's local-only test input.
        source = (root / "Level-4" / "hack.txt").read_text()
        payload = next(line for line in source.splitlines() if line.startswith("&lt"))
        page.goto(f"http://127.0.0.1:{flask_server.server_port}/")
        page.locator('[name="planet"]').fill(payload)
        page.locator('[name="planet"]').press("Enter")
        page.wait_for_selector("#name")
        assert "Unknown planet." in page.locator("body").inner_text()
        assert page.locator("#name").inner_text() == page.locator("#planet").inner_text()
        assert page.locator("#planet img").count() == 0
        assert not dialogs, dialogs
        print("PASS: Space-Crossing original browser security scenario")
        for i in range(1, 4):
            page.goto(f"http://127.0.0.1:{static_server.server_port}/index.html")
            # Run the supplied lab scripts in a disposable browser, not against any external site.
            script = (root / "Level-5" / f"hack-{i}.js").read_text()
            try:
                page.evaluate("() => {" + script + "\n}")
            except Exception as exc:
                if i != 1 or "Expected a string" not in str(exc):
                    raise
            assert not dialogs, dialogs
            print(f"PASS: Anarchy original browser scenario {i}")
        browser.close()
finally:
    flask_server.shutdown()
    static_server.shutdown()
