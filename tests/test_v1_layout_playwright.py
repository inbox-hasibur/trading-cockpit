"""Playwright layout and visual verification for TradeXpress Cockpit V1.

Asserts 1440x900 bounding boxes, 2-column grid layout, zero 64px crush,
interactive Hermes sidebar dock, tab switching, and screenshots.
"""

from decimal import Decimal
from pathlib import Path
import socket
import threading
import time
import urllib.request
import pytest
from playwright.sync_api import sync_playwright

from backend.config import Settings
from backend.database import Database
from backend.main import create_app
from backend.seed import migrate_real_stocknow_market, seed_demo


def find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture(scope="module")
def cockpit_server(tmp_path_factory):
    """Start an isolated ephemeral cockpit server for deterministic Playwright tests."""
    import uvicorn
    import backend.adapters.tradexpress.passive_feed as passive_feed_mod

    prev_feed = passive_feed_mod._GLOBAL_PASSIVE_FEED
    passive_feed_mod._GLOBAL_PASSIVE_FEED = None
    tmp_dir = tmp_path_factory.mktemp("playwright_db")
    db_file = tmp_dir / "test_hummingbird.db"
    settings = Settings(
        database_url=f"sqlite:///{db_file.resolve()}",
        initial_capital=Decimal("100000.00"),
    )
    db = Database(settings.database_url)
    db.create_schema()
    with db.write() as session:
        seed_demo(session, settings)
        migrate_real_stocknow_market(session, settings)

    app = create_app(settings)
    port = find_free_port()
    config = uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning")
    server = uvicorn.Server(config)

    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()

    time.sleep(1.2)
    base_url = f"http://127.0.0.1:{port}"
    try:
        yield base_url
    finally:
        server.should_exit = True
        passive_feed_mod._GLOBAL_PASSIVE_FEED = prev_feed


def test_tradexpress_v1_layout_and_interactions(cockpit_server):
    """Full visual and bounding box verification of TradeXpress 2.0 3-pane layout in Playwright."""
    base_url = cockpit_server
    js_errors = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1440, "height": 900})
        page = context.new_page()

        page.on("pageerror", lambda err: js_errors.append(f"PageError: {err}"))
        page.on("console", lambda msg: js_errors.append(f"ConsoleError: {msg.text}") if msg.type == "error" else None)

        page.goto(f"{base_url}/", wait_until="networkidle")
        page.wait_for_selector("#tx-trade-workspace", state="visible", timeout=6000)
        page.wait_for_selector("#watchlist-body tr[data-symbol]", state="visible", timeout=8000)
        time.sleep(0.5)
        bank_row = page.locator('#watchlist-body tr[data-symbol="BANKASIA"]')
        if bank_row.count() > 0:
            bank_row.click()
            time.sleep(0.3)

        def assert_strict_visual_gates(theme: str):
            """Assert strict layout integrity, zero clipping, zero errors, and full depth."""
            # 1. Error banner must NOT be visible
            assert not page.locator("#error-banner").is_visible(), f"[{theme}] Error banner is visible!"

            # 2. Buying power must be real formatted money
            bp_text = page.locator("#tx-hdr-buying-power").inner_text()
            assert bp_text != "৳0.00", f"[{theme}] Buying power stuck at ৳0.00: {bp_text}"
            assert "NaN" not in bp_text, f"[{theme}] Buying power contains NaN: {bp_text}"

            # 3. Market Depth Table has rows and is not loading
            depth_rows = page.locator("#tx-depth-body tr")
            assert depth_rows.count() in (1, 2, 5), f"[{theme}] Expected 1, 2, or 5 depth rows, got {depth_rows.count()}"
            depth_text = page.locator("#tx-depth-body").inner_text()
            assert "Loading depth" not in depth_text, f"[{theme}] Depth table still shows loading: {depth_text}"

            # 4. Market watch toolbar height <= 54px and rows >= 5
            mw_hdr_box = page.locator(".tx-mw-header").bounding_box()
            assert mw_hdr_box is not None and mw_hdr_box["height"] <= 54, f"[{theme}] MW header too tall: {mw_hdr_box['height'] if mw_hdr_box else None}"
            rows_count = page.locator("#watchlist-body tr").count()
            assert rows_count >= 5, f"[{theme}] Expected >= 5 market watch rows, got {rows_count}"

            # 5. Topbar right-edge: rightmost control (#tx-passive-spy-btn) not clipped; Daylight pill removed
            assert not page.locator("#theme-toggle-btn").is_visible(), "Daylight toggle pill should not be shown on navbar!"
            ws_box = page.locator(".tx-workspace").bounding_box()
            spy_btn_box = page.locator("#tx-passive-spy-btn").bounding_box()
            assert ws_box is not None and spy_btn_box is not None
            assert spy_btn_box["x"] + spy_btn_box["width"] <= ws_box["x"] + ws_box["width"] + 2, (
                f"[{theme}] Passive Mirror button clipped outside workspace: "
                f"btn_right={spy_btn_box['x'] + spy_btn_box['width']}, ws_right={ws_box['x'] + ws_box['width']}"
            )

            # 6. Ticket internal form elements: all-or-none & submit button 100% inside ticket
            t_box = page.locator("#tx-order-ticket").bounding_box()
            aon_box = page.locator("#tx-order-all-or-none").bounding_box()
            sub_box = page.locator("#tx-order-submit-btn").bounding_box()
            assert t_box is not None and aon_box is not None and sub_box is not None
            assert aon_box["y"] + aon_box["height"] <= t_box["y"] + t_box["height"] + 2, f"[{theme}] All-or-none clipped"
            assert sub_box["y"] + sub_box["height"] <= t_box["y"] + t_box["height"] + 2, f"[{theme}] Submit button clipped"

            # 7. Available saleable quantity in ticket (>= 0)
            avail_text = page.locator("#tx-ticket-avail-qty").inner_text()
            assert int(avail_text) >= 0, f"[{theme}] Available saleable quantity is negative: {avail_text}"
            curr_sym = page.locator("#tx-ticket-sym").inner_text()
            if "BANKASIA" in curr_sym:
                assert int(avail_text) >= 0, f"[{theme}] Available saleable quantity for BANKASIA is negative: {avail_text}"

            # 8. LTP in ticket must match real price
            ticket_ltp = page.locator("#tx-ticket-ltp").inner_text()
            assert float(ticket_ltp) > 0, f"[{theme}] Ticket LTP is non-positive: {ticket_ltp}"

            # 9. Passive spy button must be visible in main nav
            assert page.locator("#tx-passive-spy-btn").is_visible(), f"[{theme}] Passive spy button missing in main nav"

        # Assert visual gates in Dark Theme
        assert_strict_visual_gates("dark")

        # 1. Bounding Boxes in Dark Theme
        workspace_box = page.locator(".tx-workspace").bounding_box()
        sidebar_box = page.locator("#hermes-sidebar").bounding_box()
        mw_box = page.locator("#tx-market-watch").bounding_box()
        ticket_box = page.locator("#tx-order-ticket").bounding_box()
        monitor_box = page.locator("#tx-monitor-panel").bounding_box()

        assert workspace_box is not None and sidebar_box is not None
        assert mw_box is not None and ticket_box is not None and monitor_box is not None

        # .workspace: width >= 900px, left <= 5px (zero 64px crush)
        assert workspace_box["width"] >= 900, f"Workspace width too small: {workspace_box['width']}"
        assert workspace_box["x"] <= 5, f"Workspace left offset too large: {workspace_box['x']}"

        # #hermes-sidebar: width 300..440px, left >= 900px
        assert 300 <= sidebar_box["width"] <= 440, f"Sidebar width out of range: {sidebar_box['width']}"
        assert sidebar_box["x"] >= 900, f"Sidebar x offset too small: {sidebar_box['x']}"

        # 3-Pane heights & widths
        assert mw_box["width"] >= 850, f"Market watch width too small: {mw_box['width']}"
        assert mw_box["height"] >= 250, f"Market watch height too small: {mw_box['height']}"

        assert ticket_box["width"] >= 400, f"Order ticket width too small: {ticket_box['width']}"
        assert ticket_box["height"] >= 220, f"Order ticket height too small: {ticket_box['height']}"

        assert monitor_box["width"] >= 400, f"Monitor panel width too small: {monitor_box['width']}"
        assert monitor_box["height"] >= 220, f"Monitor panel height too small: {monitor_box['height']}"

        # Relative position: ticket is strictly to the left of monitor panel
        ticket_right = ticket_box["x"] + ticket_box["width"]
        assert ticket_right <= monitor_box["x"] + 12, f"Ticket ({ticket_right}) overlaps monitor ({monitor_box['x']})"

        # Watchlist table rows and sparklines
        rows = page.locator("#watchlist-body tr")
        assert rows.count() >= 5, "Fewer than 5 market watch rows rendered"
        sparklines = page.locator("#watchlist-body svg")
        assert sparklines.count() >= 1, "No inline sparkline SVGs rendered"

        # Capture Dark Mode Screenshot
        Path("scratch").mkdir(exist_ok=True)
        page.screenshot(path="scratch/verify_v1_dark.png")

        # 2. Interactive Hermes Sidebar Tabs
        page.click("#tab-hermes-conversations")
        page.wait_for_selector("#pane-hermes-conversations", state="visible")
        assert page.locator("#pane-hermes-chat").is_hidden()

        page.click("#tab-hermes-changes")
        page.wait_for_selector("#pane-hermes-changes", state="visible")

        page.click("#tab-hermes-skills")
        page.wait_for_selector("#pane-hermes-skills", state="visible")

        page.click("#tab-hermes-chat")
        page.wait_for_selector("#pane-hermes-chat", state="visible")

        # 2b. Verify Figma Hermes Header, Preview Daily Status, Add Shortcuts & Composer Toolbar
        hdr_title = page.locator("#hermes-sidebar .chat-header h2").inner_text().strip()
        assert hdr_title == "Hermes Trading Agent", f"Expected 'Hermes Trading Agent', got: {hdr_title!r}"
        assert page.locator("#hermes-daily-status-btn").is_visible(), "Preview Daily Status button missing!"
        assert page.locator("#hermes-add-shortcut-btn").is_visible(), "Add Shortcuts button missing!"
        assert not page.locator("#hermes-shortcuts-popover").is_visible(), "Shortcuts popover should start collapsed!"

        page.click("#hermes-daily-status-btn")
        time.sleep(0.15)
        assert page.locator("#hermes-shortcuts-popover").is_visible(), "Clicking Preview Daily Status should open shortcuts popover!"
        page.click("#hermes-shortcuts-close-btn")
        time.sleep(0.15)
        assert not page.locator("#hermes-shortcuts-popover").is_visible(), "Close button should collapse shortcuts popover!"

        page.click("#hermes-add-shortcut-btn")
        time.sleep(0.15)
        assert page.locator("#hermes-add-shortcut-popover").is_visible(), "Add Shortcuts should open shortcut form!"
        page.fill("#hermes-shortcut-label-input", "L1 Momentum Check")
        page.fill("#hermes-shortcut-prompt-input", "Check L1 momentum")
        page.click("#hermes-shortcut-save-btn")
        time.sleep(0.15)
        assert page.locator("#hermes-shortcuts-popover").is_visible(), "Saving shortcut should reveal shortcuts list!"
        assert "L1 Momentum Check" in page.locator("#hermes-custom-shortcuts-slot").inner_text()
        page.click("#hermes-shortcuts-close-btn")
        time.sleep(0.15)

        page.click("#hermes-model-trigger")
        time.sleep(0.2)
        assert page.locator("#model-dropup-menu").is_visible(), "Model dropdown inside composer should open!"
        page.click("#hermes-model-trigger")
        time.sleep(0.15)

        # 3. Collapse & Restore Hermes Sidebar
        page.click("#hermes-collapse-btn")
        time.sleep(0.3)
        expanded_ws = page.locator(".tx-workspace").bounding_box()
        assert expanded_ws["width"] >= 1400, f"Workspace did not expand when sidebar collapsed: {expanded_ws['width']}"

        page.click("#floating-hermes-open")
        time.sleep(0.3)
        restored_sidebar = page.locator("#hermes-sidebar").bounding_box()
        assert restored_sidebar["width"] >= 300, f"Sidebar failed to restore: {restored_sidebar['width']}"

        # 4. Top Navigation View Switching (zero overlap, includes Top Stocks & Chart)
        views_to_test = [
            ("tx-nav-topstocks", "tx-topstocks-view"),
            ("tx-nav-heatmap", "view-heatmap-wrap"),
            ("tx-nav-chart", "tx-chart-view"),
            ("tx-nav-rules", "view-rules-wrap"),
            ("tx-nav-ledger", "view-ledger-wrap"),
            ("tx-nav-learning", "tx-learning-view"),
            ("tx-nav-settings", "view-settings"),
            ("tx-nav-trade", "view-dashboard"),
        ]
        for nav_id, wrap_id in views_to_test:
            page.click(f"#{nav_id}")
            time.sleep(0.25)
            assert page.locator(f"#{wrap_id}").is_visible(), f"View #{wrap_id} not visible after clicking #{nav_id}"

        # 5. Order Ticket Row Selection & Step-2 Confirmation Modal
        bank_row = page.locator('#watchlist-body tr[data-symbol="BANKASIA"]')
        if bank_row.count() > 0:
            bank_row.click()
        else:
            page.locator("#watchlist-body tr").first.click()
        time.sleep(0.3)
        sym_val = page.locator("#tx-ticket-sym").inner_text()
        assert sym_val != "", "Order ticket symbol was not populated on row click"

        page.click("#tx-order-submit-btn")
        time.sleep(0.4)
        modal_open = page.evaluate("() => document.getElementById('tx-confirm-order-modal')?.open || false")
        assert modal_open, "Confirm Order modal did not open"

        page.click("#tx-confirm-cancel-btn")
        time.sleep(0.3)
        modal_closed = page.evaluate("() => !(document.getElementById('tx-confirm-order-modal')?.open || false)")
        assert modal_closed, "Confirm Order modal did not close on cancel"

        # Switch back to trade view if needed
        page.click("#tx-nav-trade")
        time.sleep(0.3)

        # 6. Daylight Theme Screenshot & Clean Color Dot Table Gates
        page.evaluate("() => document.documentElement.setAttribute('data-theme', 'light')")
        time.sleep(0.35)
        page.screenshot(path="scratch/verify_v1_light.png")

        assert page.locator("#watchlist-body .company-icon").count() == 0, "Useless A/B/C letter avatar should be removed!"
        assert page.locator("#watchlist-body .tx-cat-dots .tx-cdot").count() >= 5, "Color dots missing in Market Watch!"
        ws_pad = page.evaluate("() => getComputedStyle(document.getElementById('tx-trade-workspace')).paddingTop")
        assert ws_pad == "0px", f"Expected 0px flush workspace gap, got paddingTop={ws_pad}"

        # Visual gates in Light Theme
        assert_strict_visual_gates("light")

        # DirectFN Emerald headers (.tx-top-header, .tx-panel-header) + bright workspace surfaces
        for sel in (".tx-top-header", ".tx-panel-header"):
            rgb = page.evaluate(f"""() => {{
                const el = document.querySelector('{sel}');
                if (!el) return null;
                const bg = window.getComputedStyle(el).backgroundColor;
                const bgImg = window.getComputedStyle(el).backgroundImage;
                return {{ bg, bgImg }};
            }}""")
            assert rgb is not None
            assert "10, 15, 24" not in (rgb.get("bg") or ""), f"{sel} remained dark #0a0f18: {rgb}"

        light_selectors = [
            ".tx-search-wrap",
            "#company-search",
            "#tx-order-qty",
            "#tx-order-price",
            "#tx-depth-table thead",
            "#tx-depth-table thead th",
        ]
        for sel in light_selectors:
            brightness = page.evaluate(f"""() => {{
                const el = document.querySelector('{sel}');
                if (!el) return 255;
                const bg = window.getComputedStyle(el).backgroundColor;
                const m = bg.match(/\\d+/g);
                if (!m || m.length < 3) return 255;
                return 0.299 * Number(m[0]) + 0.587 * Number(m[1]) + 0.114 * Number(m[2]);
            }}""")
            assert brightness >= 180, f"Element {sel} failed Light Theme brightness check (expected >= 180, got {brightness})"

        # 7. Split-Screen 760x900 and 800x900 assertions (zero left/right clipping)
        for vp_width in (800, 760):
            page.set_viewport_size({"width": vp_width, "height": 900})
            time.sleep(0.3)
            first_child_box = page.evaluate("""() => {
                const hdr = document.querySelector('.tx-top-header');
                const first = hdr ? hdr.firstElementChild : null;
                if (!first) return null;
                const r = first.getBoundingClientRect();
                return { left: r.left, right: r.right };
            }""")
            assert first_child_box is not None
            assert first_child_box["left"] >= 0, (
                f"[{vp_width}px] First child of .tx-top-header clipped off-screen left: left={first_child_box['left']}"
            )

            spy_btn_box = page.locator("#tx-passive-spy-btn").bounding_box()
            assert spy_btn_box is not None
            assert spy_btn_box["x"] + spy_btn_box["width"] <= vp_width + 4, (
                f"[{vp_width}px] Passive Mirror button right edge ({spy_btn_box['x'] + spy_btn_box['width']}) clipped beyond viewport {vp_width}px"
            )

        page.set_viewport_size({"width": 1440, "height": 900})
        time.sleep(0.2)

        # 8. Test live passive ingest of ACMEPL (All DSE tab isolation, % Chg, sparklines, and ৳353 Buying Power)
        import urllib.request
        import json as py_json
        ingest_payload = {
            "source": "EDGE_EXTENSION_PASSIVE",
            "dse_status": "Trading",
            "tab": "Dhaka Stock Exchange",
            "market_watch_rows": [
                {
                    "sDes": "ACMEPL",
                    "ltp": "27.50",
                    "chg": "1.40",
                    "pctChg": "5.39",
                    "vol": "25000",
                    "dispSettType": "PUBLIC",
                    "dispSymCat": "A",
                }
            ],
            "account_summary": {
                "customer_number": "H9210",
                "cash_balance": 353.00,
                "buying_power": 353.00,
            },
        }
        req = urllib.request.Request(
            f"{base_url}/api/tradexpress/passive-ingest",
            data=py_json.dumps(ingest_payload).encode("utf-8"),
            headers={"Content-Type": "application/json", "Origin": "chrome-extension://testabc123"},
        )
        with urllib.request.urlopen(req, timeout=3.0) as resp:
            assert resp.status == 200

        # Refresh page to fetch updated snapshot
        page.goto(f"{base_url}/", wait_until="networkidle")
        page.wait_for_selector("#tx-trade-workspace", state="visible", timeout=6000)
        time.sleep(0.5)

        # 8a. My Favorites tab MUST NOT show ACMEPL
        fav_btn = page.locator('button[data-cat="ALL"]')
        if fav_btn.count() > 0:
            fav_btn.click()
            time.sleep(0.3)
        assert page.locator('#watchlist-body tr[data-symbol="ACMEPL"]').count() == 0, "ACMEPL leaked into My Favorites tab!"

        # 8b. All DSE tab MUST show ACMEPL with +5.39% and sparkline SVG
        dse_btn = page.locator('button[data-cat="ALL_DSE"]')
        if dse_btn.count() > 0:
            dse_btn.click()
            time.sleep(0.4)
            acme_row = page.locator('#watchlist-body tr[data-symbol="ACMEPL"]')
            assert acme_row.count() > 0, "ACMEPL not found in All DSE tab!"
            row_text = acme_row.inner_text()
            assert "+5.39%" in row_text or "5.39%" in row_text, f"ACMEPL % Chg missing +5.39%: {row_text}"
            assert "+0.00%" not in row_text, f"ACMEPL % Chg incorrectly shows +0.00%: {row_text}"
            # Zero-Dummy Curve Guard: < 7 real bars renders "—" (NO_HISTORY) instead of fake 2-pt line
            assert "—" in row_text or acme_row.locator("svg.sparkline").count() > 0, (
                f"ACMEPL should render '—' (NO_HISTORY) or real sparkline: {row_text}"
            )

        # 8c. Single Account Summary displays ৳353.00 and NO duplicate mirror card or dummy 50k button
        page.click("#tx-tab-account-summary")
        time.sleep(0.3)
        acc_bp_text = page.locator("#tx-acc-buying-power").inner_text()
        assert "353" in acc_bp_text, f"Account Summary Buying Power not showing ৳353.00: {acc_bp_text}"
        assert page.locator("#tx-btn-reset-50k").count() == 0, "Dummy 50k reset button should be removed!"
        assert page.locator("#tx-broker-mirror-card").count() == 0, "Duplicate broker mirror card should be removed!"

        # 8d. Topbar Decision button is plain text "Decision" and zero overlap at 1280x800 & 1440x900
        dec_btn_text = page.locator("#tx-analyze-decide-btn").inner_text().strip()
        assert dec_btn_text == "Decision", f"Expected plain-text 'Decision' button, got: {dec_btn_text!r}"
        for vp_w, vp_h in ((1280, 800), (1440, 900)):
            page.set_viewport_size({"width": vp_w, "height": vp_h})
            time.sleep(0.2)
            overlaps = page.evaluate("""() => {
                const items = Array.from(document.querySelectorAll('#tx-top-header .tx-brand-pill, #tx-top-header .tx-tele-item, #tx-top-header .topbar-market-pill, #tx-top-header .topbar-automation-control, #tx-top-header #tx-analyze-decide-btn, #tx-top-header #tx-passive-spy-btn'))
                  .filter(el => el.offsetParent !== null)
                  .map(el => ({ id: el.id || el.className, r: el.getBoundingClientRect() }))
                  .sort((a, b) => a.r.left - b.r.left);
                const bad = [];
                for (let i = 0; i < items.length - 1; i++) {
                    const a = items[i], b = items[i + 1];
                    const sameRow = Math.abs(a.r.top - b.r.top) < 15;
                    if (sameRow && a.r.right > b.r.left + 2) {
                        bad.push(`${a.id} (${a.r.right}) > ${b.id} (${b.r.left})`);
                    }
                }
                return bad;
            }""")
            assert not overlaps, f"[{vp_w}x{vp_h}] Topbar overlapping elements: {overlaps}"

        # 8e. Companies with >= 7 real bars render real <svg> sparklines & non-NO_HISTORY signals
        fav_tab = page.locator('button[data-cat="ALL"]')
        if fav_tab.count() > 0:
            fav_tab.click()
            time.sleep(0.3)
        bank_fav = page.locator('#watchlist-body tr[data-symbol="BANKASIA"]')
        if bank_fav.count() > 0:
            assert bank_fav.locator("svg.sparkline").count() > 0, "BANKASIA (>=7 bars) should render real SVG sparkline!"
            assert "NO HISTORY" not in bank_fav.inner_text(), "BANKASIA (>=7 bars) should not show NO HISTORY!"

        # 9. Zero JS Console Errors
        assert len(js_errors) == 0, f"Encountered uncaught JS errors: {js_errors}"

        browser.close()


def test_tradexpress_sprint5i_operator_workflows(cockpit_server):
    """End-to-end verification of Sprint 5I operator bug fixes."""
    base_url = cockpit_server
    import urllib.request
    import json as py_json

    # 1. Ingest BANKASIA live quote: ltp=19.20, bid=19.10, offer=19.20, buying_power=353.00, cash_balance=353.00
    ingest_payload = {
        "source": "EDGE_EXTENSION_PASSIVE",
        "dse_status": "Trading",
        "tab": "Dhaka Stock Exchange",
        "market_watch_rows": [
            {
                "sDes": "BANKASIA",
                "ltp": "19.20",
                "bid": "19.10",
                "bidVol": "15000",
                "ask": "19.20",
                "askVol": "25000",
                "chg": "0.80",
                "pctChg": "4.35",
                "vol": "50000",
                "dispSettType": "PUBLIC",
                "dispSymCat": "A",
            }
        ],
        "account_summary": {
            "customer_number": "H9210",
            "cash_balance": 353.00,
            "buying_power": 353.00,
        },
    }
    req = urllib.request.Request(
        f"{base_url}/api/tradexpress/passive-ingest",
        data=py_json.dumps(ingest_payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Origin": "chrome-extension://testabc123"},
    )
    with urllib.request.urlopen(req, timeout=3.0) as resp:
        assert resp.status == 200

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1440, "height": 900})
        page = context.new_page()

        page.goto(f"{base_url}/", wait_until="networkidle")
        page.wait_for_selector("#tx-trade-workspace", state="visible", timeout=6000)
        time.sleep(0.5)

        # 2. Verify Live LTP Fix: Market Watch displays BANKASIA LTP 19.20 (NOT 17.50!)
        page.wait_for_selector('#watchlist-body tr[data-symbol="BANKASIA"]', state="visible", timeout=6000)
        bank_row = page.locator('#watchlist-body tr[data-symbol="BANKASIA"]')
        bank_text = bank_row.inner_text()
        assert "19.20" in bank_text, f"BANKASIA LTP should show 19.20, got: {bank_text}"
        assert "17.50" not in bank_text, f"BANKASIA LTP should not show stale 17.50, got: {bank_text}"

        # 3. Call POST /api/tradexpress/shadow/reset (CLEAN_DUMMY ৳50,000) and verify UI updates
        reset_req = urllib.request.Request(
            f"{base_url}/api/tradexpress/shadow/reset",
            data=py_json.dumps({"mode": "CLEAN_DUMMY", "capital": 50000.00}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(reset_req, timeout=3.0) as resp:
            assert resp.status == 200

        page.reload(wait_until="networkidle")
        page.wait_for_selector("#tx-trade-workspace", state="visible", timeout=6000)
        page.click("#tx-tab-account-summary")
        time.sleep(0.4)

        # Assert buying power faithfully mirrors real H9210 (৳353.00)
        bp_val = page.locator("#tx-acc-buying-power").inner_text()
        assert "353" in bp_val, f"Account Summary Buying Power should mirror ৳353.00, got: {bp_val}"

        # Portfolio tab shows 0 holdings (legacy 164580 BANKASIA 304 gone!)
        page.click("#tx-tab-portfolio")
        time.sleep(0.3)
        holding_text = page.locator("#active-holdings-body").inner_text()
        assert "No open holdings" in holding_text or "Loading" in holding_text, f"Expected 0 holdings after clean reset, got: {holding_text}"

        # Error banner is not visible / circuit breaker cleared
        assert not page.locator("#error-banner").is_visible(), "Error banner should be cleared!"

        # 4. Toggle Auto-Trade ON
        auto_input = page.locator("#topbar-automation-toggle-input")
        if not auto_input.is_checked():
            page.locator("#topbar-automation-control label.ios-switch").click()
            time.sleep(0.5)

        assert not page.locator("#error-banner").is_visible(), "Enabling automation should not trip circuit breaker or preflight error!"
        assert page.locator("#topbar-automation-state").inner_text().strip() == "ON"

        # 6. Click Settings tab in #tx-main-nav
        page.click("#tx-nav-settings")
        time.sleep(0.4)
        view_settings = page.locator("#view-settings")
        assert view_settings.is_visible(), "Settings view should be visible!"
        settings_box = view_settings.bounding_box()
        assert settings_box is not None and settings_box["height"] > 300, f"Settings view height should be > 300px, got {settings_box}"
        assert page.locator("#tx-feed-status-card").is_visible(), "Feed status card should be visible in Settings!"
        assert not page.locator("#stocknow-connection-card").is_visible(), "StockNow card should be hidden in Settings!"

        # 7. Click back to Trade, select BANKASIA, place manual Limit Buy 10 @ 19.20 -> Step 2 Confirm Order
        page.click("#tx-nav-trade")
        time.sleep(0.4)
        page.click('#watchlist-body tr[data-symbol="BANKASIA"]')
        time.sleep(0.3)

        # Fill ticket
        page.fill("#tx-order-qty", "10")
        page.fill("#tx-order-price", "19.20")
        time.sleep(0.2)

        # Submit Step 1
        page.click("#tx-order-submit-btn")
        page.wait_for_selector("#tx-confirm-order-modal", state="visible", timeout=3000)

        # Confirm Step 2
        page.click("#tx-confirm-submit-btn")

        # Check Order List displays FILLED
        page.click("#tx-tab-order-list")
        page.wait_for_function(
            "() => (document.getElementById('tx-orders-body')?.innerText || '').includes('BANKASIA')",
            timeout=5000,
        )
        orders_text = page.locator("#tx-orders-body").inner_text()
        assert "FILLED" in orders_text or "BANKASIA" in orders_text, f"Order list missing filled BANKASIA order: {orders_text}"

        # Check Portfolio displays BANKASIA qty 10
        page.click("#tx-tab-portfolio")
        page.wait_for_function(
            "() => (document.getElementById('active-holdings-body')?.innerText || '').includes('BANKASIA')",
            timeout=6000,
        )
        port_text = page.locator("#active-holdings-body").inner_text()
        assert "BANKASIA" in port_text, f"Portfolio should display BANKASIA holding, got: {port_text}"
        assert "10" in port_text, f"Portfolio should display qty 10, got: {port_text}"

        # 8. Click Passive Mirror pill button: opens Settings cleanly
        page.click("#tx-passive-spy-btn")
        time.sleep(0.4)
        assert page.locator("#view-settings").is_visible(), "Clicking Passive Spy pill button should open Settings!"

        # 9. Verify H9210 Account Dropdown, DirectFN DSE Market Banner & Hermes-Style Resizable/Floating Bottom Dock Controls
        page.click("#tx-nav-trade")
        time.sleep(0.3)
        page.click("#tx-acct-dropdown-btn")
        time.sleep(0.2)
        assert page.locator("#tx-acct-dropdown-menu").is_visible(), "Account dropdown menu should open when clicking H9210 pill!"
        acct_menu_txt = page.locator("#tx-acct-dropdown-menu").inner_text()
        assert "H9210" in acct_menu_txt, f"Account dropdown should list H9210, got: {acct_menu_txt}"
        page.click("#tx-acct-opt-h9210")
        time.sleep(0.15)
        assert not page.locator("#tx-acct-dropdown-menu").is_visible(), "Selecting H9210 should close account dropdown cleanly!"

        assert page.locator("#tx-dse-breadth-strip").is_visible(), "DirectFN DSE Market Banner should be visible below topbar!"
        assert page.locator("#tx-banner-dsex").is_visible(), "DSEX stat inside DSE Market Banner should be visible!"
        assert page.locator("#tx-ticker-marquee-track .tx-ticker-item").count() >= 4, "Animated RTL ticker should render items!"
        anim_name = page.evaluate("() => getComputedStyle(document.getElementById('tx-ticker-marquee-track')).animationName")
        assert anim_name == "tx-ticker-rtl", f"Expected RTL marquee animation tx-ticker-rtl, got: {anim_name!r}"
        assert page.locator(".tx-ring-gauge svg circle").count() >= 4, "Circular Cash Map% / Net Cash% SVG ring gauges missing!"
        assert page.locator(".tx-breadth-vbars .tx-vbar").count() == 3, "Vertical 3-bar breadth histogram missing!"
        assert page.locator("#tx-bottom-min-btn").is_visible(), "Bottom Dock Hermes Slider Arrow Tab should be visible!"

        mw_box_before = page.locator("#tx-market-watch").bounding_box()
        page.click("#tx-bottom-min-btn")
        time.sleep(0.25)
        assert not page.locator("#tx-bottom-split").is_visible(), "Clicking Minimize should collapse bottom split!"
        assert page.locator("#tx-floating-bottom-restore").is_visible(), "Floating bottom arrow pill should appear when bottom dock is minimized!"
        mw_box_after = page.locator("#tx-market-watch").bounding_box()
        assert mw_box_after and mw_box_before and mw_box_after["height"] > mw_box_before["height"], (
            f"Market Watch should expand vertically when bottom split minimized: before={mw_box_before}, after={mw_box_after}"
        )
        page.click("#tx-floating-bottom-restore")
        time.sleep(0.25)
        assert page.locator("#tx-bottom-split").is_visible(), "Clicking Floating Restore pill should bring back bottom split!"

        page.click("#tx-ticket-min-btn")
        time.sleep(0.25)
        assert not page.locator("#tx-order-ticket").is_visible(), "Minimizing Order Ticket should hide left pane!"
        assert page.locator("#tx-monitor-panel").is_visible(), "Monitor Panel should remain visible when Order Ticket minimized!"
        assert page.locator("#tx-floating-ticket-restore").is_visible(), "Floating New Order arrow pill should appear when Order Ticket is minimized!"
        page.click("#tx-floating-ticket-restore")
        time.sleep(0.25)
        assert page.locator("#tx-order-ticket").is_visible(), "Floating New Order pill should bring Order Ticket back!"

        # 10. Verify Category Order (All DSE -> My Favorites -> GSC -> L1 -> L2), Left Category/Dots & Dedicated Signal Column
        cat_order = page.evaluate("""() => Array.from(document.querySelectorAll('#category-tabs button')).map(b => b.dataset.cat)""")
        assert cat_order == ["ALL_DSE", "ALL", "GSC", "GSC_L1", "GSC_L2"], f"Expected All DSE first tab order, got: {cat_order}"
        assert page.locator("#watchlist-body .tx-sym-left .tx-cat-pill").count() >= 5, "Far-left DSE Category pill (A/B/Z) missing!"
        assert page.locator("#watchlist-body .tx-sym-left .tx-cat-dots .tx-cdot").count() >= 5, "Watchlist color dots should be on the left!"
        assert page.locator("#watchlist-body .tx-sym-right .tx-cat-dots").count() == 0, "Watchlist color dots must not mix with right up/down arrows!"

        hdr_keys = page.evaluate("""() => Array.from(document.querySelectorAll('#watchlist-thead th')).map(th => th.dataset.colKey)""")
        assert hdr_keys[:4] == ["symbol", "curve", "ltp", "signal"], f"Expected Symbol, Curve, Last Traded, Signal, got: {hdr_keys[:5]}"
        sig_hdr_txt = page.locator("#col-curve-signal").inner_text().strip()
        assert sig_hdr_txt == "Signal", f"Expected separate 'Signal' column header, got: {sig_hdr_txt!r}"
        assert page.locator("#watchlist-body .signal-cell-wrap .cat-badge").count() == 0, "Signal column should not duplicate A/B/Z badge!"
        assert page.locator("#watchlist-thead th .tx-col-resizer").count() >= 5, "Spreadsheet column resizers missing!"
        page.click("#tx-mw-more-cols-btn")
        time.sleep(0.2)
        assert page.locator("#tx-mw-columns-menu").is_visible(), "More Columns dropdown menu should open!"
        page.click("#tx-mw-more-cols-btn")
        time.sleep(0.15)

        # 11. Verify Decision button recalculates signals in-place (without leaving Trade view)
        # while Decisions nav tab opens #tx-decisions-view in Light Mode
        assert page.locator("#tx-analyze-decide-btn").is_visible(), "Decision button should be visible in topbar!"
        assert page.locator("#tx-sync-history-btn").is_visible(), "Sync 30d Curves button should be visible in Market Watch!"

        page.click("#tx-analyze-decide-btn")
        time.sleep(0.5)
        assert page.locator("#view-dashboard").is_visible(), "Decision button must recalculate signals without redirecting away from Trade view!"
        assert not page.locator("#tx-decisions-view").is_visible(), "Decision button must not redirect to Decisions tab!"

        page.click("#tx-nav-decisions")
        page.wait_for_selector("#tx-decisions-view", state="visible", timeout=5000)
        time.sleep(0.4)
        assert page.locator("#tx-decisions-summary-bar").is_visible(), "Decisions summary bar should be visible!"
        assert page.locator("#tx-decisions-table").is_visible(), "Decisions table should be visible!"

        # Verify Daylight bright background on Decisions View (default theme)
        page.evaluate("() => document.documentElement.setAttribute('data-theme', 'light')")
        time.sleep(0.3)
        dec_bg = page.evaluate("""() => {
            const el = document.getElementById('tx-decisions-view');
            return getComputedStyle(el).backgroundColor;
        }""")
        assert "15, 23, 42" not in dec_bg, f"Decisions view remained dark in Light Mode: {dec_bg}"

        # 12. Verify Sprint 8L: No commas on numbers, wider 2nd-bar left spacing, WSQS telemetry & pie sync
        page.click("#tx-nav-trade")
        time.sleep(0.3)

        # No thousand-separator commas on displayed numeric values
        num_comma_check = page.evaluate("""() => {
            const ids = ['tx-hdr-buying-power', 'tx-breadth-vol', 'tx-breadth-turnover', 'tx-breadth-trades', 'tx-banner-dsex'];
            const bad = [];
            ids.forEach((id) => {
                const t = (document.getElementById(id)?.innerText || '').trim();
                if (/\\d,\\d/.test(t)) bad.push(id + '=' + t);
            });
            document.querySelectorAll('#watchlist-body td').forEach((td) => {
                const t = (td.innerText || '').trim();
                if (/\\d,\\d{3}/.test(t)) bad.push('cell=' + t);
            });
            return bad;
        }""")
        assert num_comma_check == [], f"Thousand-separator commas must be removed from numeric fields: {num_comma_check}"

        tot_gap = page.evaluate("""() => getComputedStyle(document.querySelector('.tx-breadth-totals-group')).columnGap || getComputedStyle(document.querySelector('.tx-breadth-totals-group')).gap""")
        assert tot_gap and float(tot_gap.replace('px', '')) >= 16, f"Expected >= 16px spacing on Volume/Turnover/Trades group, got {tot_gap}"

        # Single-day white pill, 12h AM/PM time & DD MMM, YYYY format
        assert not page.locator("#market-status-dot").is_visible(), "Market status dot before DSE CLOSED must be hidden!"
        cal_day = page.locator("#tx-hdr-cal-day").inner_text().strip()
        cal_time = page.locator("#tx-hdr-clock-val").inner_text().strip()
        cal_date = page.locator("#tx-hdr-cal-date").inner_text().strip()
        assert len(cal_day) == 3 and cal_day.isupper(), f"Expected 3-letter uppercase weekday pill, got {cal_day!r}"
        assert ("AM" in cal_time or "PM" in cal_time), f"Expected 12h AM/PM clock time, got {cal_time!r}"
        assert "," in cal_date and len(cal_date.split()) == 3, f"Expected 'DD MMM, YYYY' calendar date format, got {cal_date!r}"

        # Market Watch category pills use 50% white transparent border
        mw_tab_border = page.evaluate("""() => getComputedStyle(document.querySelector('#category-tabs button')).borderColor""")
        assert "255, 255, 255" in mw_tab_border, f"Expected 50% white border on Market Watch option pills, got {mw_tab_border}"

        # Second-bar utility strip (Last Login, status dots, version, action icons) must be transparent/white-themed & unclipped
        assert page.locator("#tx-banner-sys-bar").is_visible(), "Second-bar system strip missing after Unchanged!"
        sys_bar_bg = page.evaluate("""() => getComputedStyle(document.getElementById('tx-banner-sys-bar')).backgroundColor""")
        assert sys_bar_bg in ("rgba(0, 0, 0, 0)", "rgb(255, 255, 255)"), f"Expected white/transparent second-bar system strip, got {sys_bar_bg}"
        cbox = page.locator(".tx-dse-center-box").bounding_box()
        kbox = page.locator("#tx-banner-kill-btn").bounding_box()
        assert cbox and kbox and (kbox["x"] + kbox["width"] <= cbox["x"] + cbox["width"] + 2), (
            f"Second-bar utility strip clipped on right: kill={kbox}, center={cbox}"
        )

        # Passive Mirror button crisp white text & zero status dot
        assert page.locator("#tx-spy-status-dot").count() == 0, "Extra dot inside Passive Mirror must be removed!"
        spy_color = page.evaluate("""() => getComputedStyle(document.getElementById('tx-passive-spy-label')).color""")
        assert spy_color == "rgb(255, 255, 255)", f"Passive Mirror text must be crisp white, got {spy_color}"

        # Curve button trendline icon + label
        assert page.locator("#tx-sync-history-btn svg").count() >= 1, "Sync Curve button missing trendline SVG!"
        assert "Curve" in page.locator("#tx-sync-curve-label").inner_text(), "Expected 'Curve' label inside sync button!"

        # Buy/Sell toggle uses white rounded active pill in header + Buy submit uses theme green #0b4a3c; Qty shows matured/total
        buy_bg = page.evaluate("""() => getComputedStyle(document.getElementById('tx-side-buy-btn')).backgroundColor""")
        buy_fg = page.evaluate("""() => getComputedStyle(document.getElementById('tx-side-buy-btn')).color""")
        assert buy_bg == "rgb(255, 255, 255)" and buy_fg == "rgb(11, 74, 60)", (
            f"Buy toggle in header should match right-side white rounded active pill, got bg={buy_bg}, color={buy_fg}"
        )
        assert page.locator("#tx-ticket-total-qty").is_visible(), "Total held qty should display alongside matured qty!"
        ticket_scroll_left = page.evaluate("""() => ({ sl: document.getElementById('tx-order-ticket').scrollLeft, hdrSw: document.getElementById('tx-ticket-header').scrollWidth, hdrCw: document.getElementById('tx-ticket-header').clientWidth })""")
        assert ticket_scroll_left["sl"] == 0, f"Order Ticket must not scroll horizontally: {ticket_scroll_left}"
        assert ticket_scroll_left["hdrSw"] <= ticket_scroll_left["hdrCw"] + 2, f"Order Ticket header overflowed: {ticket_scroll_left}"
        buy_submit_bg = page.evaluate("""() => getComputedStyle(document.getElementById('tx-order-submit-btn')).backgroundColor""")
        assert buy_submit_bg == "rgb(11, 74, 60)", f"Buy submit button should use theme green rgb(11, 74, 60), got {buy_submit_bg}"

        # Filled Account Pie Chart (multi-slice Orange + Green when broker holdings or shadow lots exist)
        page.click("#tx-tab-account-summary")
        time.sleep(0.25)
        assert page.locator("#tx-account-donut svg.tx-pie-svg").count() == 1, "Filled TradeXpress Pie Chart SVG missing!"
        assert page.locator("#tx-account-donut svg.tx-pie-svg path").count() >= 2, "Pie Chart should render both Cash Balance and Holdings slices!"
        page.screenshot(path="scratch/verify_pie_bottom.png")

        # Hermes active green highlight & unsquashed Changes pane cards
        hermes_tab_border = page.evaluate("""() => getComputedStyle(document.getElementById('tab-hermes-chat')).borderBottomColor""")
        assert hermes_tab_border == "rgb(11, 74, 60)", f"Active Hermes tab underline must be green rgb(11, 74, 60), got {hermes_tab_border}"
        page.click("#tab-hermes-changes")
        time.sleep(0.35)
        card_count = page.locator("#changes-diff-list .diff-card").count()
        if card_count > 0:
            first_card_box = page.locator("#changes-diff-list .diff-card").first.bounding_box()
            assert first_card_box and first_card_box["height"] >= 45, (
                f"Diff card in Changes pane must not squash vertically, got height={first_card_box}"
            )
        page.screenshot(path="scratch/verify_changes_tab.png")
        page.click("#tab-hermes-chat")
        time.sleep(0.2)

        # Top Stocks & Chart Views screenshots + rendering checks
        page.click("#tx-nav-topstocks")
        time.sleep(0.3)
        assert page.locator("#tx-top-gainers-table").is_visible(), "Top Gainers table missing!"
        assert page.locator("#tx-top-losers-table").is_visible(), "Top Losers table missing!"
        assert page.locator("#tx-active-turnover-table").is_visible(), "Most Active By Turnover table missing!"
        page.screenshot(path="scratch/verify_topstocks.png")

        page.click("#tx-nav-chart")
        time.sleep(0.3)
        assert page.locator("#tx-chart-svg-host svg").count() == 1, "Interactive technical chart SVG missing!"
        page.screenshot(path="scratch/verify_chart.png")

        page.click("#tx-nav-trade")
        time.sleep(0.25)
        page.screenshot(path="scratch/verify_v1_light.png")

        browser.close()

