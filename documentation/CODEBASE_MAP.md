# 🗺️ Codebase AST Knowledge Graph & Architecture Radar

> Auto-generated via `scripts/generate_code_map.py` (Zero-dependency stdlib AST inspection) on **2026-12-02 08:05:56 UTC**.
> **Core Strategy Invariants:**
> - **Strict No-Loss Guarantee:** Never sell at net loss (< 0% net P/L after round-trip 1.00% fees).
> - **Sequential No-Regret Selling:** 25% / 25% / 25% profit tiers (+1.5%, +3.5%, +6.0% net) + 25% runner.
> - **50/50 Pullback Split & Recovery Hold:** 50% profit lock on >= 3% pullback from peak; 50% recovery hold.
> - **3-Bucket Rolling Capital:** Sunday–Thursday DSE sessions partitioned into Buckets A, B, and C (T+2 rolling maturity).
> - **Crash Quarantine & 90/10 Canary Split:** Emergency quarantine on falling-knives; 90% profit exit, 10% observation probe. Hold if unrealized loss.
> - **TradeXpress 2-Touchpoint Hard Broker Firewall:** Passive CDP sniffing only on port 9222 (read-only, zero active requests); explicit 2-step limit confirmation. Zero automated login, zero credential handling, zero scraping.
> - **Verified DSE Market Schedule:** Continuous `10:00–14:00`, Post-Closing exact LTP only `14:00–14:10`, Market Close `14:10 Asia/Dhaka`.
> **Excluded Paths:** `vendor/`, `node_modules/`, `.venv/`, `venv/`, `.git/`, `__pycache__/`, `backend/data/`, `.pytest_cache/`, `dist/`, `build/`, `scratch/`
> **Pinned Vendor Commit (`vendor/hermes-agent`):** `b777adb7918713e5786cc9d95ad5b854074f2cb6`

---

## 1. Repository Topology, Automated ASCII File Tree & Extension Metrics

### 1.1 Automated Repository Directory Tree

```text
trading-cockpit/
├── backend/
│   ├── adapters/
│   │   ├── tradexpress/
│   │   │   ├── __init__.py
│   │   │   ├── cdp_daemon.py
│   │   │   ├── history_provider.py
│   │   │   ├── live_executor.py
│   │   │   ├── passive_feed.py
│   │   │   └── shadow_simulator.py
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── stocknow_adapter.py
│   │   ├── stocknow_api.py
│   │   ├── stocknow_client.py
│   │   ├── stocknow_executor.py
│   │   ├── stocknow_market_sync.py
│   │   ├── stocknow_portfolio_sync.py
│   │   └── stocknow_write_guard.py
│   ├── engine/
│   │   ├── __init__.py
│   │   ├── agent_actions.py
│   │   ├── auto_trader.py
│   │   ├── checkpoint.py
│   │   ├── circuit_breaker.py
│   │   ├── curve_analyzer.py
│   │   ├── decision_advisor.py
│   │   ├── heartbeat.py
│   │   ├── money.py
│   │   ├── preflight_service.py
│   │   ├── price_guard.py
│   │   ├── scheduler.py
│   │   ├── sequential_seller.py
│   │   ├── signals.py
│   │   ├── t2_ledger.py
│   │   ├── telegram_bot.py
│   │   └── trading_lock.py
│   ├── .env.example
│   ├── __init__.py
│   ├── config.py
│   ├── database.py
│   ├── hermes_bridge.py
│   ├── kernel_api.py
│   ├── logging_config.py
│   ├── main.py
│   ├── market_map.py
│   ├── models.json
│   ├── portfolio.py
│   ├── requirements-dev.txt
│   ├── requirements.txt
│   ├── routes_auth_settings.py
│   ├── routes_hermes.py
│   ├── routes_stocknow.py
│   ├── routes_tradexpress.py
│   ├── secret_guard.py
│   └── seed.py
├── documentation/
│   ├── About_Project.md
│   ├── Backlog.md
│   ├── CHANGELOG.md
│   ├── CODEBASE_MAP.md
│   ├── FRONTEND_MAP.md
│   ├── MVP_VERIFICATION.md
│   ├── STOCKNOW_SITE_MAP.md
│   └── TRADEXPRESS_CONTEXT.md
├── extension/
│   └── tradexpress_mirror/
│       ├── icons/
│       │   ├── icon128.png
│       │   ├── icon16.png
│       │   ├── icon32.png
│       │   └── icon48.png
│       ├── background.js
│       ├── content.js
│       ├── manifest.json
│       ├── network_tap.js
│       ├── order_executor.js
│       ├── popup.html
│       └── popup.js
├── frontend/
│   ├── app.js
│   ├── charts.js
│   ├── favicon.svg
│   ├── hermes_ui.js
│   ├── index.html
│   ├── styles.css
│   ├── theme_light_hermes.css
│   └── tradexpress_ui.js
├── logs/
│   ├── cockpit.log.1
│   ├── cockpit.log.2
│   ├── cockpit.log.3
│   ├── cockpit.log.4
│   └── cockpit.log.5
├── plugins/
│   └── humming_bird/
│       ├── skills/
│       │   ├── canary_90_10/
│       │   │   └── SKILL.md
│       │   ├── gsc_tiers/
│       │   │   └── SKILL.md
│       │   ├── sequential_no_regret/
│       │   │   └── SKILL.md
│       │   ├── stocknow_dse_quirks/
│       │   │   └── SKILL.md
│       │   └── tradexpress_passive_safety/
│       │       └── SKILL.md
│       ├── __init__.py
│       ├── hooks.py
│       ├── plugin.yaml
│       ├── schemas.py
│       └── tools.py
├── scripts/
│   ├── backup_db.py
│   ├── check_dse_market_open.py
│   ├── check_heartbeat.py
│   ├── clean_live_db.py
│   ├── generate_code_map.py
│   ├── generate_frontend_map.py
│   ├── inspect_tradexpress_passive.py
│   ├── install_autostart.ps1
│   ├── install_plugin.ps1
│   ├── open_tradexpress_browser.bat
│   ├── preflight.py
│   ├── restore_db.py
│   ├── test_google_models.py
│   ├── verify_chat_card.py
│   └── verify_step10_ui.py
├── tests/
│   ├── fixtures/
│   │   └── stocknow/
│   │       ├── har/
│   │       │   ├── stocknow_exploration.har
│   │       │   └── stocknow_write_contract.har
│   │       ├── config.json
│   │       ├── exploration_meta.json
│   │       ├── history_candles.json
│   │       ├── instruments.json
│   │       ├── portfolio_ledger.json
│   │       ├── portfolio_show.json
│   │       ├── portfolios.json
│   │       ├── sectors.json
│   │       ├── user.json
│   │       ├── user_lists.json
│   │       ├── write_contract_ledger.json
│   │       └── write_contract_results.json
│   ├── conftest.py
│   ├── test_api.py
│   ├── test_chat_order_preview_card.py
│   ├── test_code_map.py
│   ├── test_decision_advisor_and_real_history.py
│   ├── test_engine.py
│   ├── test_hermes_models_availability.py
│   ├── test_hermes_skills_origin.py
│   ├── test_humming_bird_plugin.py
│   ├── test_ingestion_switch.py
│   ├── test_kernel_api.py
│   ├── test_kernel_caps.py
│   ├── test_mvp_rules.py
│   ├── test_order_path.py
│   ├── test_portfolio_badge_and_watchlist.py
│   ├── test_portfolio_config.py
│   ├── test_preflight_and_backups.py
│   ├── test_price_guard.py
│   ├── test_reliability_and_safety.py
│   ├── test_run_modes_decisions.py
│   ├── test_secret_guard.py
│   ├── test_stocknow_api.py
│   ├── test_stocknow_api_sync.py
│   ├── test_stocknow_executor.py
│   ├── test_stocknow_portfolio_164580.py
│   ├── test_stocknow_step2_1.py
│   ├── test_stocknow_step2_2.py
│   ├── test_stocknow_step2_3.py
│   ├── test_stocknow_step2_4.py
│   ├── test_stocknow_step2_5.py
│   ├── test_stocknow_write_guard.py
│   ├── test_test_portfolio_guard.py
│   ├── test_tradexpress_cdp_daemon.py
│   ├── test_tradexpress_extension_mirror.py
│   ├── test_tradexpress_foundation.py
│   ├── test_tradexpress_live_executor.py
│   ├── test_tradexpress_shadow_and_learning.py
│   ├── test_tradexpress_ui_v1.py
│   ├── test_trading_mode.py
│   └── test_v1_layout_playwright.py
├── .agentignore
├── .cursorignore
├── .env.example
├── .gitignore
├── .opencodeignore
├── AGENTS.md
├── launch_tradexpress_edge.bat
├── package.json
├── pyproject.toml
├── README.md
├── run.bat
├── run.py
└── run.sh
```

### 1.2 File Count & Lines of Code Breakdown

| Extension / Type | File Count | Total Lines of Code | Description |
| :--- | :--- | :--- | :--- |
| `.py` | 104 | 35,600 | Python Core Kernel, Engine, Tests & Plugins |
| `.css` | 2 | 16,071 | Custom Dark / Light / Terminal Design System |
| `.js` | 9 | 10,272 | Vanilla ES6+ Reactive Terminal Controller & UI |
| `.md` | 15 | 6,818 | Architecture & Strategy Documentation |
| `.json` | 15 | 5,999 | Fixtures & Configuration |
| `.html` | 2 | 2,106 | Single Page Application DOM Structure |
| `.ps1` | 2 | 199 | Windows PowerShell Automation |
| `.bat` | 3 | 97 | Batch Launchers |
| `.yaml` | 1 | 35 | Manifest & Plugin Configuration |
| `.toml` | 1 | 13 | PyProject Configuration |
| `.txt` | 2 | 11 | Dependency Specifications |
| `.sh` | 1 | 9 | Shell Scripts |
| *other* | 18 | 335,911 | Other Configuration, Assets & Dotfiles |
| **TOTAL** | **175** | **413,141** | *Entire Humming Bird Repository* |

---

## 2. Reverse Dependency & Blast-Radius Radar

### 2.1 Module Blast-Radius Risk Radar (Impact Analysis)

| Module File | Direct Dependents | Dependents Count | Blast Radius Risk Level | Direct Consumers (Who Imports This) |
| :--- | :--- | :--- | :--- | :--- |
| [`backend/database.py`](/backend/database.py) | 31 | 31 | **CRITICAL** | `backend/adapters/stocknow_adapter.py`, `backend/adapters/stocknow_executor.py`, `backend/adapters/stocknow_market_sync.py`, `backend/adapters/stocknow_portfolio_sync.py`, `backend/adapters/tradexpress/cdp_daemon.py`, `backend/adapters/tradexpress/history_provider.py`, `backend/adapters/tradexpress/live_executor.py`, `backend/adapters/tradexpress/passive_feed.py`, `backend/adapters/tradexpress/shadow_simulator.py`, `backend/engine/agent_actions.py`, `backend/engine/auto_trader.py`, `backend/engine/checkpoint.py`, `backend/engine/circuit_breaker.py`, `backend/engine/decision_advisor.py`, `backend/engine/heartbeat.py`, `backend/engine/preflight_service.py`, `backend/engine/scheduler.py`, `backend/engine/signals.py`, `backend/engine/t2_ledger.py`, `backend/engine/telegram_bot.py`, `backend/kernel_api.py`, `backend/main.py`, `backend/portfolio.py`, `backend/routes_auth_settings.py`, `backend/routes_hermes.py`, `backend/routes_stocknow.py`, `backend/routes_tradexpress.py`, `backend/seed.py`, `scripts/check_heartbeat.py`, `scripts/clean_live_db.py`, `scripts/preflight.py` |
| [`backend/config.py`](/backend/config.py) | 27 | 27 | **CRITICAL** | `backend/adapters/stocknow_portfolio_sync.py`, `backend/adapters/stocknow_write_guard.py`, `backend/adapters/tradexpress/cdp_daemon.py`, `backend/adapters/tradexpress/live_executor.py`, `backend/adapters/tradexpress/passive_feed.py`, `backend/adapters/tradexpress/shadow_simulator.py`, `backend/database.py`, `backend/engine/agent_actions.py`, `backend/engine/auto_trader.py`, `backend/engine/circuit_breaker.py`, `backend/engine/decision_advisor.py`, `backend/engine/heartbeat.py`, `backend/engine/preflight_service.py`, `backend/engine/scheduler.py`, `backend/engine/signals.py`, `backend/engine/t2_ledger.py`, `backend/engine/telegram_bot.py`, `backend/kernel_api.py`, `backend/main.py`, `backend/portfolio.py`, `backend/routes_auth_settings.py`, `backend/routes_hermes.py`, `backend/routes_stocknow.py`, `backend/routes_tradexpress.py`, `backend/seed.py`, `scripts/check_heartbeat.py`, `scripts/preflight.py` |
| [`backend/engine/money.py`](/backend/engine/money.py) | 20 | 20 | **CRITICAL** | `backend/adapters/stocknow_adapter.py`, `backend/adapters/stocknow_market_sync.py`, `backend/adapters/stocknow_portfolio_sync.py`, `backend/adapters/tradexpress/history_provider.py`, `backend/adapters/tradexpress/live_executor.py`, `backend/adapters/tradexpress/passive_feed.py`, `backend/adapters/tradexpress/shadow_simulator.py`, `backend/engine/agent_actions.py`, `backend/engine/auto_trader.py`, `backend/engine/checkpoint.py`, `backend/engine/curve_analyzer.py`, `backend/engine/decision_advisor.py`, `backend/engine/sequential_seller.py`, `backend/engine/signals.py`, `backend/engine/t2_ledger.py`, `backend/kernel_api.py`, `backend/main.py`, `backend/portfolio.py`, `backend/routes_tradexpress.py`, `backend/seed.py` |
| [`backend/engine/t2_ledger.py`](/backend/engine/t2_ledger.py) | 13 | 13 | **CRITICAL** | `backend/adapters/stocknow_portfolio_sync.py`, `backend/adapters/tradexpress/shadow_simulator.py`, `backend/engine/agent_actions.py`, `backend/engine/auto_trader.py`, `backend/engine/checkpoint.py`, `backend/engine/decision_advisor.py`, `backend/engine/heartbeat.py`, `backend/engine/scheduler.py`, `backend/kernel_api.py`, `backend/portfolio.py`, `backend/routes_tradexpress.py`, `backend/seed.py`, `scripts/preflight.py` |
| [`backend/adapters/tradexpress/passive_feed.py`](/backend/adapters/tradexpress/passive_feed.py) | 11 | 11 | **CRITICAL** | `backend/adapters/tradexpress/cdp_daemon.py`, `backend/adapters/tradexpress/history_provider.py`, `backend/adapters/tradexpress/live_executor.py`, `backend/adapters/tradexpress/shadow_simulator.py`, `backend/engine/auto_trader.py`, `backend/engine/decision_advisor.py`, `backend/engine/scheduler.py`, `backend/kernel_api.py`, `backend/main.py`, `backend/portfolio.py`, `backend/routes_tradexpress.py` |
| [`backend/adapters/stocknow_client.py`](/backend/adapters/stocknow_client.py) | 8 | 8 | **CRITICAL** | `backend/adapters/__init__.py`, `backend/adapters/stocknow_adapter.py`, `backend/adapters/stocknow_market_sync.py`, `backend/adapters/stocknow_portfolio_sync.py`, `backend/engine/scheduler.py`, `backend/main.py`, `backend/routes_stocknow.py`, `scripts/preflight.py` |
| [`backend/engine/checkpoint.py`](/backend/engine/checkpoint.py) | 8 | 8 | **CRITICAL** | `backend/adapters/stocknow_portfolio_sync.py`, `backend/adapters/tradexpress/live_executor.py`, `backend/adapters/tradexpress/shadow_simulator.py`, `backend/kernel_api.py`, `backend/main.py`, `backend/routes_auth_settings.py`, `backend/routes_hermes.py`, `backend/routes_tradexpress.py` |
| [`backend/adapters/stocknow_market_sync.py`](/backend/adapters/stocknow_market_sync.py) | 7 | 7 | **HIGH** | `backend/adapters/__init__.py`, `backend/engine/price_guard.py`, `backend/engine/scheduler.py`, `backend/kernel_api.py`, `backend/main.py`, `backend/portfolio.py`, `backend/routes_stocknow.py` |
| [`backend/portfolio.py`](/backend/portfolio.py) | 7 | 7 | **HIGH** | `backend/adapters/stocknow_market_sync.py`, `backend/engine/scheduler.py`, `backend/kernel_api.py`, `backend/main.py`, `backend/routes_hermes.py`, `backend/routes_stocknow.py`, `backend/routes_tradexpress.py` |
| [`backend/adapters/base.py`](/backend/adapters/base.py) | 6 | 6 | **HIGH** | `backend/adapters/tradexpress/history_provider.py`, `backend/adapters/tradexpress/live_executor.py`, `backend/adapters/tradexpress/passive_feed.py`, `backend/adapters/tradexpress/shadow_simulator.py`, `backend/engine/decision_advisor.py`, `backend/portfolio.py` |
| [`backend/adapters/stocknow_adapter.py`](/backend/adapters/stocknow_adapter.py) | 6 | 6 | **HIGH** | `backend/adapters/__init__.py`, `backend/engine/auto_trader.py`, `backend/engine/signals.py`, `backend/kernel_api.py`, `backend/main.py`, `backend/portfolio.py` |
| [`backend/adapters/stocknow_api.py`](/backend/adapters/stocknow_api.py) | 5 | 5 | **HIGH** | `backend/adapters/stocknow_executor.py`, `backend/adapters/stocknow_market_sync.py`, `backend/adapters/stocknow_portfolio_sync.py`, `backend/kernel_api.py`, `backend/routes_stocknow.py` |
| [`backend/adapters/tradexpress/shadow_simulator.py`](/backend/adapters/tradexpress/shadow_simulator.py) | 5 | 5 | **HIGH** | `backend/adapters/tradexpress/cdp_daemon.py`, `backend/engine/auto_trader.py`, `backend/engine/scheduler.py`, `backend/kernel_api.py`, `backend/routes_tradexpress.py` |
| [`backend/engine/scheduler.py`](/backend/engine/scheduler.py) | 5 | 5 | **HIGH** | `backend/engine/auto_trader.py`, `backend/engine/heartbeat.py`, `backend/kernel_api.py`, `backend/main.py`, `backend/routes_stocknow.py` |
| [`backend/adapters/tradexpress/history_provider.py`](/backend/adapters/tradexpress/history_provider.py) | 4 | 4 | MEDIUM | `backend/adapters/tradexpress/passive_feed.py`, `backend/engine/decision_advisor.py`, `backend/portfolio.py`, `backend/routes_tradexpress.py` |
| [`backend/engine/curve_analyzer.py`](/backend/engine/curve_analyzer.py) | 4 | 4 | MEDIUM | `backend/engine/decision_advisor.py`, `backend/engine/signals.py`, `backend/kernel_api.py`, `backend/portfolio.py` |
| [`backend/hermes_bridge.py`](/backend/hermes_bridge.py) | 4 | 4 | MEDIUM | `backend/main.py`, `backend/portfolio.py`, `backend/routes_hermes.py`, `scripts/preflight.py` |
| [`backend/adapters/tradexpress/cdp_daemon.py`](/backend/adapters/tradexpress/cdp_daemon.py) | 3 | 3 | MEDIUM | `backend/kernel_api.py`, `backend/main.py`, `backend/routes_tradexpress.py` |
| [`backend/adapters/tradexpress/live_executor.py`](/backend/adapters/tradexpress/live_executor.py) | 3 | 3 | MEDIUM | `backend/engine/auto_trader.py`, `backend/kernel_api.py`, `backend/routes_tradexpress.py` |
| [`backend/engine/auto_trader.py`](/backend/engine/auto_trader.py) | 3 | 3 | MEDIUM | `backend/engine/scheduler.py`, `backend/kernel_api.py`, `backend/main.py` |
| [`backend/engine/circuit_breaker.py`](/backend/engine/circuit_breaker.py) | 3 | 3 | MEDIUM | `backend/engine/auto_trader.py`, `backend/kernel_api.py`, `backend/main.py` |
| [`backend/engine/telegram_bot.py`](/backend/engine/telegram_bot.py) | 3 | 3 | MEDIUM | `backend/engine/circuit_breaker.py`, `backend/engine/heartbeat.py`, `backend/main.py` |
| [`backend/engine/trading_lock.py`](/backend/engine/trading_lock.py) | 3 | 3 | MEDIUM | `backend/engine/auto_trader.py`, `backend/kernel_api.py`, `backend/main.py` |
| [`backend/secret_guard.py`](/backend/secret_guard.py) | 3 | 3 | MEDIUM | `backend/adapters/stocknow_client.py`, `backend/adapters/tradexpress/cdp_daemon.py`, `scripts/inspect_tradexpress_passive.py` |
| [`scripts/backup_db.py`](/scripts/backup_db.py) | 3 | 3 | MEDIUM | `scripts/clean_live_db.py`, `scripts/preflight.py`, `scripts/restore_db.py` |
| [`backend/adapters/stocknow_executor.py`](/backend/adapters/stocknow_executor.py) | 2 | 2 | MEDIUM | `backend/adapters/stocknow_adapter.py`, `backend/kernel_api.py` |
| [`backend/adapters/stocknow_portfolio_sync.py`](/backend/adapters/stocknow_portfolio_sync.py) | 2 | 2 | MEDIUM | `backend/kernel_api.py`, `backend/routes_stocknow.py` |
| [`backend/adapters/stocknow_write_guard.py`](/backend/adapters/stocknow_write_guard.py) | 2 | 2 | MEDIUM | `backend/adapters/stocknow_api.py`, `backend/adapters/stocknow_executor.py` |
| [`backend/engine/agent_actions.py`](/backend/engine/agent_actions.py) | 2 | 2 | MEDIUM | `backend/engine/auto_trader.py`, `backend/kernel_api.py` |
| [`backend/engine/decision_advisor.py`](/backend/engine/decision_advisor.py) | 2 | 2 | MEDIUM | `backend/kernel_api.py`, `backend/routes_tradexpress.py` |
| [`backend/engine/heartbeat.py`](/backend/engine/heartbeat.py) | 2 | 2 | MEDIUM | `backend/main.py`, `scripts/check_heartbeat.py` |
| [`backend/engine/preflight_service.py`](/backend/engine/preflight_service.py) | 2 | 2 | MEDIUM | `backend/kernel_api.py`, `backend/main.py` |
| [`backend/engine/signals.py`](/backend/engine/signals.py) | 2 | 2 | MEDIUM | `backend/engine/auto_trader.py`, `backend/portfolio.py` |
| [`backend/kernel_api.py`](/backend/kernel_api.py) | 2 | 2 | MEDIUM | `backend/main.py`, `backend/routes_stocknow.py` |
| [`backend/market_map.py`](/backend/market_map.py) | 2 | 2 | MEDIUM | `backend/main.py`, `backend/portfolio.py` |
| [`backend/seed.py`](/backend/seed.py) | 2 | 2 | MEDIUM | `backend/kernel_api.py`, `backend/main.py` |
| [`backend/engine/price_guard.py`](/backend/engine/price_guard.py) | 1 | 1 | LOW | `backend/kernel_api.py` |
| [`backend/engine/sequential_seller.py`](/backend/engine/sequential_seller.py) | 1 | 1 | LOW | `backend/engine/auto_trader.py` |
| [`backend/logging_config.py`](/backend/logging_config.py) | 1 | 1 | LOW | `backend/main.py` |
| [`backend/routes_auth_settings.py`](/backend/routes_auth_settings.py) | 1 | 1 | LOW | `backend/main.py` |
| [`backend/routes_hermes.py`](/backend/routes_hermes.py) | 1 | 1 | LOW | `backend/main.py` |
| [`backend/routes_stocknow.py`](/backend/routes_stocknow.py) | 1 | 1 | LOW | `backend/main.py` |
| [`backend/routes_tradexpress.py`](/backend/routes_tradexpress.py) | 1 | 1 | LOW | `backend/main.py` |
| [`plugins/humming_bird/tools.py`](/plugins/humming_bird/tools.py) | 1 | 1 | LOW | `plugins/humming_bird/hooks.py` |
| [`scripts/generate_frontend_map.py`](/scripts/generate_frontend_map.py) | 1 | 1 | LOW | `scripts/generate_code_map.py` |
| [`scripts/preflight.py`](/scripts/preflight.py) | 1 | 1 | LOW | `backend/engine/preflight_service.py` |
| [`backend/__init__.py`](/backend/__init__.py) | 0 | 0 | LEAF | *Leaf / Entrypoint* |
| [`backend/adapters/__init__.py`](/backend/adapters/__init__.py) | 0 | 0 | LEAF | *Leaf / Entrypoint* |
| [`backend/adapters/tradexpress/__init__.py`](/backend/adapters/tradexpress/__init__.py) | 0 | 0 | LEAF | *Leaf / Entrypoint* |
| [`backend/engine/__init__.py`](/backend/engine/__init__.py) | 0 | 0 | LEAF | *Leaf / Entrypoint* |
| [`backend/main.py`](/backend/main.py) | 0 | 0 | LEAF | *Leaf / Entrypoint* |
| [`plugins/humming_bird/__init__.py`](/plugins/humming_bird/__init__.py) | 0 | 0 | LEAF | *Leaf / Entrypoint* |
| [`plugins/humming_bird/hooks.py`](/plugins/humming_bird/hooks.py) | 0 | 0 | LEAF | *Leaf / Entrypoint* |
| [`plugins/humming_bird/schemas.py`](/plugins/humming_bird/schemas.py) | 0 | 0 | LEAF | *Leaf / Entrypoint* |
| [`scripts/check_dse_market_open.py`](/scripts/check_dse_market_open.py) | 0 | 0 | LEAF | *Leaf / Entrypoint* |
| [`scripts/check_heartbeat.py`](/scripts/check_heartbeat.py) | 0 | 0 | LEAF | *Leaf / Entrypoint* |
| [`scripts/clean_live_db.py`](/scripts/clean_live_db.py) | 0 | 0 | LEAF | *Leaf / Entrypoint* |
| [`scripts/generate_code_map.py`](/scripts/generate_code_map.py) | 0 | 0 | LEAF | *Leaf / Entrypoint* |
| [`scripts/inspect_tradexpress_passive.py`](/scripts/inspect_tradexpress_passive.py) | 0 | 0 | LEAF | *Leaf / Entrypoint* |
| [`scripts/restore_db.py`](/scripts/restore_db.py) | 0 | 0 | LEAF | *Leaf / Entrypoint* |
| [`scripts/test_google_models.py`](/scripts/test_google_models.py) | 0 | 0 | LEAF | *Leaf / Entrypoint* |
| [`scripts/verify_chat_card.py`](/scripts/verify_chat_card.py) | 0 | 0 | LEAF | *Leaf / Entrypoint* |
| [`scripts/verify_step10_ui.py`](/scripts/verify_step10_ui.py) | 0 | 0 | LEAF | *Leaf / Entrypoint* |


### 2.2 Internal Forward Import Dependency Graph

Shows intra-repo module dependencies within `backend/`, `plugins/`, and `scripts/`:

| Module File | Imported Internal Dependencies |
| :--- | :--- |
| [`backend/__init__.py`](/backend/__init__.py) | *Independent Core Module* |
| [`backend/adapters/__init__.py`](/backend/adapters/__init__.py) | `backend.adapters.stocknow_adapter.StockNowAdapter`, `backend.adapters.stocknow_client.StockNowLiveClient`, `backend.adapters.stocknow_client.get_safe_profile_dir`, `backend.adapters.stocknow_market_sync.extract_quotes_from_payload`, `backend.adapters.stocknow_market_sync.extract_quotes_from_stocknow`, `backend.adapters.stocknow_market_sync.sync_live_market_to_db` |
| [`backend/adapters/base.py`](/backend/adapters/base.py) | *Independent Core Module* |
| [`backend/adapters/stocknow_adapter.py`](/backend/adapters/stocknow_adapter.py) | `backend.adapters.stocknow_client.get_safe_profile_dir`, `backend.adapters.stocknow_executor.get_stocknow_executor`, `backend.database.CompanyProfile`, `backend.engine.money.ZERO`, `backend.engine.money.decimal` |
| [`backend/adapters/stocknow_api.py`](/backend/adapters/stocknow_api.py) | `backend.adapters.stocknow_write_guard.StockNowWriteGuardError`, `backend.adapters.stocknow_write_guard.verify_test_portfolio_post_guard` |
| [`backend/adapters/stocknow_client.py`](/backend/adapters/stocknow_client.py) | `backend.secret_guard.SecretGuard`, `backend.secret_guard.redact_secrets` |
| [`backend/adapters/stocknow_executor.py`](/backend/adapters/stocknow_executor.py) | `backend.adapters.stocknow_api.NotAuthenticatedError`, `backend.adapters.stocknow_api.RateLimitedError`, `backend.adapters.stocknow_api.SchemaChangedError`, `backend.adapters.stocknow_api.StockNowAPI`, `backend.adapters.stocknow_write_guard.StockNowWriteGuardError`, `backend.adapters.stocknow_write_guard.verify_test_portfolio_post_guard`, `backend.database.DecisionLog`, `backend.database.KernelAuditLog` |
| [`backend/adapters/stocknow_market_sync.py`](/backend/adapters/stocknow_market_sync.py) | `backend.adapters.stocknow_api.StockNowAPI`, `backend.adapters.stocknow_client.StockNowLiveClient`, `backend.database.CompanyProfile`, `backend.database.CustomRule`, `backend.database.Database`, `backend.database.portfolio_state`, `backend.engine.money.ZERO`, `backend.engine.money.decimal`, `backend.portfolio.COMPANY_FUNDAMENTALS`, `backend.portfolio.DEFAULT_FUNDAMENTALS` |
| [`backend/adapters/stocknow_portfolio_sync.py`](/backend/adapters/stocknow_portfolio_sync.py) | `backend.adapters.stocknow_api.SchemaChangedError`, `backend.adapters.stocknow_api.StockNowAPI`, `backend.adapters.stocknow_client.StockNowLiveClient`, `backend.config.Settings`, `backend.config.get_allowed_portfolios`, `backend.config.get_portfolio_name`, `backend.database.CompanyProfile`, `backend.database.CustomRule`, `backend.database.Database`, `backend.database.DecisionLog`, `backend.database.PortfolioState`, `backend.database.TaxLot`, `backend.database.TradeLog`, `backend.engine.checkpoint.CheckpointManager`, `backend.engine.money.decimal`, `backend.engine.money.money`, `backend.engine.money.price`, `backend.engine.money.purchase_amount`, `backend.engine.t2_ledger.BUCKETS`, `backend.engine.t2_ledger.TradingCalendar`, `backend.engine.t2_ledger.assert_ledger`, `backend.engine.t2_ledger.bucket_balances` |
| [`backend/adapters/stocknow_write_guard.py`](/backend/adapters/stocknow_write_guard.py) | `backend.config.test_portfolio_configured` |
| [`backend/adapters/tradexpress/__init__.py`](/backend/adapters/tradexpress/__init__.py) | *Independent Core Module* |
| [`backend/adapters/tradexpress/cdp_daemon.py`](/backend/adapters/tradexpress/cdp_daemon.py) | `backend.adapters.tradexpress.passive_feed.TradeXpressPassiveFeed`, `backend.adapters.tradexpress.passive_feed.get_global_passive_feed`, `backend.adapters.tradexpress.passive_feed.ingest_passive_snapshot`, `backend.adapters.tradexpress.shadow_simulator.TradeXpressShadowSimulator`, `backend.config.Settings`, `backend.config.utc_now_iso`, `backend.database.Database`, `backend.secret_guard.SecretGuard` |
| [`backend/adapters/tradexpress/history_provider.py`](/backend/adapters/tradexpress/history_provider.py) | `backend.adapters.base.from_tradexpress_symbol`, `backend.adapters.tradexpress.passive_feed.get_global_passive_feed`, `backend.database.CompanyProfile`, `backend.database.Database`, `backend.database.portfolio_state`, `backend.engine.money.ZERO`, `backend.engine.money.decimal` |
| [`backend/adapters/tradexpress/live_executor.py`](/backend/adapters/tradexpress/live_executor.py) | `backend.adapters.base.from_tradexpress_symbol`, `backend.adapters.base.to_tradexpress_symbol`, `backend.adapters.tradexpress.passive_feed.TradeXpressPassiveFeed`, `backend.adapters.tradexpress.passive_feed.get_global_passive_feed`, `backend.config.Settings`, `backend.config.utc_now_iso`, `backend.database.CompanyProfile`, `backend.database.Database`, `backend.database.OrderIdempotencyKey`, `backend.database.TradeLearningLog`, `backend.database.portfolio_state`, `backend.engine.checkpoint.CheckpointManager`, `backend.engine.money.ZERO`, `backend.engine.money.decimal`, `backend.engine.money.money`, `backend.engine.money.price` |
| [`backend/adapters/tradexpress/passive_feed.py`](/backend/adapters/tradexpress/passive_feed.py) | `backend.adapters.base.MarketFeedAdapter`, `backend.adapters.base.MarketQuote`, `backend.adapters.base.PortfolioHolding`, `backend.adapters.base.from_tradexpress_symbol`, `backend.adapters.base.to_tradexpress_symbol`, `backend.adapters.tradexpress.history_provider.parse_tradexpress_chart_payload`, `backend.adapters.tradexpress.history_provider.sanitize_price_history`, `backend.config.Settings`, `backend.config.utc_now_iso`, `backend.database.CompanyProfile`, `backend.database.CustomRule`, `backend.database.Database`, `backend.database.PortfolioState`, `backend.database.TaxLot`, `backend.database.TradeLog`, `backend.database.portfolio_state`, `backend.engine.money.ZERO`, `backend.engine.money.decimal`, `backend.engine.money.money`, `backend.engine.money.price` |
| [`backend/adapters/tradexpress/shadow_simulator.py`](/backend/adapters/tradexpress/shadow_simulator.py) | `backend.adapters.base.BrokerOrderExecutor`, `backend.adapters.base.MarketQuote`, `backend.adapters.base.from_tradexpress_symbol`, `backend.adapters.base.to_tradexpress_symbol`, `backend.adapters.base.validate_tradexpress_order_safety`, `backend.adapters.tradexpress.passive_feed.TradeXpressPassiveFeed`, `backend.adapters.tradexpress.passive_feed.get_global_passive_feed`, `backend.config.Settings`, `backend.config.utc_now_iso`, `backend.database.CompanyProfile`, `backend.database.Database`, `backend.database.KernelStateCheckpoint`, `backend.database.PortfolioState`, `backend.database.ShadowOrder`, `backend.database.TaxLot`, `backend.database.TradeLearningLog`, `backend.database.TradeLog`, `backend.database.portfolio_state`, `backend.engine.checkpoint.CheckpointManager`, `backend.engine.money.ZERO`, `backend.engine.money.allocated_basis`, `backend.engine.money.calculate_broker_fee_breakdown`, `backend.engine.money.decimal`, `backend.engine.money.money`, `backend.engine.money.price`, `backend.engine.money.whole_shares`, `backend.engine.t2_ledger.TradingCalendar`, `backend.engine.t2_ledger.assert_ledger`, `backend.engine.t2_ledger.bucket_balances` |
| [`backend/config.py`](/backend/config.py) | *Independent Core Module* |
| [`backend/database.py`](/backend/database.py) | `backend.config.utc_now_iso` |
| [`backend/engine/__init__.py`](/backend/engine/__init__.py) | *Independent Core Module* |
| [`backend/engine/agent_actions.py`](/backend/engine/agent_actions.py) | `backend.config.Settings`, `backend.config.get_active_target_portfolio`, `backend.database.CanaryThesis`, `backend.database.CompanyProfile`, `backend.database.CustomRule`, `backend.database.DecisionLog`, `backend.database.PortfolioState`, `backend.database.TaxLot`, `backend.database.TradeLog`, `backend.engine.money.ZERO`, `backend.engine.money.allocated_basis`, `backend.engine.money.decimal`, `backend.engine.money.money`, `backend.engine.money.price`, `backend.engine.money.purchase_amount`, `backend.engine.money.sale_amount`, `backend.engine.money.whole_shares`, `backend.engine.t2_ledger.TradingCalendar`, `backend.engine.t2_ledger.assert_ledger`, `backend.engine.t2_ledger.bucket_balances` |
| [`backend/engine/auto_trader.py`](/backend/engine/auto_trader.py) | `backend.adapters.stocknow_adapter.StockNowAdapter`, `backend.adapters.tradexpress.live_executor.TradeXpressLiveExecutor`, `backend.adapters.tradexpress.passive_feed.get_global_passive_feed`, `backend.adapters.tradexpress.shadow_simulator.TradeXpressShadowSimulator`, `backend.config.Settings`, `backend.config.get_active_target_portfolio`, `backend.config.get_allowed_portfolios`, `backend.database.AutomationCycle`, `backend.database.CompanyProfile`, `backend.database.CustomRule`, `backend.database.CycleRequestKey`, `backend.database.Database`, `backend.database.DecisionLog`, `backend.database.OrderIdempotencyKey`, `backend.database.TaxLot`, `backend.database.TradeLearningLog`, `backend.database.TradeLog`, `backend.database.portfolio_state`, `backend.engine.agent_actions.check_canary_theses`, `backend.engine.circuit_breaker.record_circuit_failure`, `backend.engine.circuit_breaker.record_circuit_success`, `backend.engine.money.HUNDRED`, `backend.engine.money.ZERO`, `backend.engine.money.decimal`, `backend.engine.money.money`, `backend.engine.money.price`, `backend.engine.money.purchase_amount`, `backend.engine.money.whole_shares`, `backend.engine.scheduler.is_dse_market_open`, `backend.engine.sequential_seller.SellState`, `backend.engine.sequential_seller.plan_sale`, `backend.engine.signals.BLOCK_ALL_TRADING`, `backend.engine.signals.assess_company`, `backend.engine.t2_ledger.TradingCalendar`, `backend.engine.t2_ledger.assert_ledger`, `backend.engine.t2_ledger.bucket_balances`, `backend.engine.trading_lock.acquire_trading_lock` |
| [`backend/engine/checkpoint.py`](/backend/engine/checkpoint.py) | `backend.database.CompanyProfile`, `backend.database.CustomRule`, `backend.database.KernelStateCheckpoint`, `backend.database.PortfolioState`, `backend.database.TaxLot`, `backend.database.TradeLog`, `backend.engine.money.decimal`, `backend.engine.t2_ledger.assert_ledger` |
| [`backend/engine/circuit_breaker.py`](/backend/engine/circuit_breaker.py) | `backend.config.Settings`, `backend.database.Database`, `backend.database.DecisionLog`, `backend.database.KernelAuditLog`, `backend.database.portfolio_state`, `backend.engine.telegram_bot.send_telegram_alert`, `backend.engine.telegram_bot.send_telegram_alert_sync` |
| [`backend/engine/curve_analyzer.py`](/backend/engine/curve_analyzer.py) | `backend.engine.money.HUNDRED`, `backend.engine.money.ZERO`, `backend.engine.money.decimal` |
| [`backend/engine/decision_advisor.py`](/backend/engine/decision_advisor.py) | `backend.adapters.base.to_tradexpress_symbol`, `backend.adapters.tradexpress.history_provider.sanitize_price_history`, `backend.adapters.tradexpress.passive_feed.TradeXpressPassiveFeed`, `backend.adapters.tradexpress.passive_feed.get_global_passive_feed`, `backend.config.Settings`, `backend.database.CompanyProfile`, `backend.database.CustomRule`, `backend.database.TaxLot`, `backend.database.portfolio_state`, `backend.engine.curve_analyzer.analyze_curve`, `backend.engine.money.HUNDRED`, `backend.engine.money.ZERO`, `backend.engine.money.decimal`, `backend.engine.t2_ledger.bucket_balances` |
| [`backend/engine/heartbeat.py`](/backend/engine/heartbeat.py) | `backend.config.Settings`, `backend.config.utc_now_iso`, `backend.database.DailySummaryLog`, `backend.database.Database`, `backend.database.DecisionLog`, `backend.database.KernelAuditLog`, `backend.database.SystemHeartbeat`, `backend.database.TradeLog`, `backend.database.portfolio_state`, `backend.engine.scheduler.DHAKA`, `backend.engine.scheduler.is_dse_market_open`, `backend.engine.t2_ledger.TradingCalendar`, `backend.engine.telegram_bot.send_telegram_alert`, `backend.engine.telegram_bot.send_telegram_alert_sync` |
| [`backend/engine/money.py`](/backend/engine/money.py) | *Independent Core Module* |
| [`backend/engine/preflight_service.py`](/backend/engine/preflight_service.py) | `backend.config.Settings`, `backend.config.utc_now_iso`, `backend.database.Database`, `backend.database.PreflightCheckLog`, `backend.database.portfolio_state`, `scripts.preflight.run_preflight` |
| [`backend/engine/price_guard.py`](/backend/engine/price_guard.py) | `backend.adapters.stocknow_market_sync._ALL_DSE_SHARES_CACHE` |
| [`backend/engine/scheduler.py`](/backend/engine/scheduler.py) | `backend.adapters.stocknow_client.StockNowLiveClient`, `backend.adapters.stocknow_market_sync.extract_quotes_from_stocknow`, `backend.adapters.stocknow_market_sync.fetch_stocknow_live_market_data`, `backend.adapters.stocknow_market_sync.sync_live_market_to_db`, `backend.adapters.tradexpress.passive_feed.get_global_passive_feed`, `backend.adapters.tradexpress.shadow_simulator.TradeXpressShadowSimulator`, `backend.config.DHAKA`, `backend.config.Settings`, `backend.database.Database`, `backend.database.DecisionLog`, `backend.database.portfolio_state`, `backend.engine.auto_trader.AutoTrader`, `backend.engine.t2_ledger.TradingCalendar`, `backend.portfolio.build_snapshot` |
| [`backend/engine/sequential_seller.py`](/backend/engine/sequential_seller.py) | `backend.engine.money.HUNDRED`, `backend.engine.money.ZERO`, `backend.engine.money.allocated_basis`, `backend.engine.money.sale_amount`, `backend.engine.money.whole_shares` |
| [`backend/engine/signals.py`](/backend/engine/signals.py) | `backend.adapters.stocknow_adapter.DemoQuote`, `backend.adapters.stocknow_adapter.QuoteError`, `backend.adapters.stocknow_adapter.StockNowAdapter`, `backend.config.Settings`, `backend.database.CompanyProfile`, `backend.database.CustomRule`, `backend.engine.curve_analyzer.CurveAnalysis`, `backend.engine.curve_analyzer.analyze_curve`, `backend.engine.money.decimal` |
| [`backend/engine/t2_ledger.py`](/backend/engine/t2_ledger.py) | `backend.config.get_active_target_portfolio`, `backend.database.PortfolioState`, `backend.database.TaxLot`, `backend.database.TradeLog`, `backend.engine.money.CENT`, `backend.engine.money.ZERO`, `backend.engine.money.money` |
| [`backend/engine/telegram_bot.py`](/backend/engine/telegram_bot.py) | `backend.config.Settings`, `backend.database.Database`, `backend.database.KernelAuditLog`, `backend.database.portfolio_state` |
| [`backend/engine/trading_lock.py`](/backend/engine/trading_lock.py) | *Independent Core Module* |
| [`backend/hermes_bridge.py`](/backend/hermes_bridge.py) | *Independent Core Module* |
| [`backend/kernel_api.py`](/backend/kernel_api.py) | `backend.adapters.stocknow_adapter.StockNowAdapter`, `backend.adapters.stocknow_api.StockNowError`, `backend.adapters.stocknow_executor.NoReceiptExecutionError`, `backend.adapters.stocknow_executor.StockNowExecutionError`, `backend.adapters.stocknow_executor.notify_order_failure`, `backend.adapters.stocknow_market_sync.extract_quotes_from_stocknow`, `backend.adapters.stocknow_market_sync.fetch_stocknow_live_market_data`, `backend.adapters.stocknow_market_sync.get_or_fetch_all_dse_shares`, `backend.adapters.stocknow_market_sync.sync_live_market_to_db`, `backend.adapters.stocknow_portfolio_sync.extract_hummingbird_portfolio`, `backend.adapters.stocknow_portfolio_sync.reconcile_portfolio_to_db`, `backend.adapters.stocknow_portfolio_sync.sync_stocknow_portfolio_via_api`, `backend.adapters.tradexpress.cdp_daemon.get_global_passive_daemon`, `backend.adapters.tradexpress.live_executor.TradeXpressLiveExecutor`, `backend.adapters.tradexpress.live_executor.probe_cdp_tradexpress_session`, `backend.adapters.tradexpress.passive_feed.get_global_passive_feed`, `backend.adapters.tradexpress.shadow_simulator.TradeXpressShadowSimulator`, `backend.config.Settings`, `backend.config.get_active_target_portfolio`, `backend.config.get_allowed_portfolios`, `backend.config.get_portfolio_name`, `backend.config.test_portfolio_configured`, `backend.database.CanaryThesis`, `backend.database.CompanyProfile`, `backend.database.CustomRule`, `backend.database.Database`, `backend.database.DecisionLog`, `backend.database.KernelAuditLog`, `backend.database.OrderIdempotencyKey`, `backend.database.PortfolioState`, `backend.database.RuleAudit`, `backend.database.TaxLot`, `backend.database.TradeLearningLog`, `backend.database.TradeLog`, `backend.database.portfolio_state`, `backend.engine.agent_actions.check_canary_theses`, `backend.engine.agent_actions.emergency_quarantine_and_canary`, `backend.engine.agent_actions.execute_agentic_buy`, `backend.engine.agent_actions.execute_agentic_sell`, `backend.engine.agent_actions.restore_quarantine`, `backend.engine.auto_trader.AutoTrader`, `backend.engine.checkpoint.CheckpointManager`, `backend.engine.circuit_breaker.reset_circuit_breaker`, `backend.engine.curve_analyzer.analyze_curve`, `backend.engine.decision_advisor.analyze_market_decisions`, `backend.engine.money.ZERO`, `backend.engine.money.allocated_basis`, `backend.engine.money.purchase_amount`, `backend.engine.money.sale_amount`, `backend.engine.preflight_service.are_caps_set`, `backend.engine.preflight_service.has_passing_preflight_within_24h`, `backend.engine.preflight_service.run_cockpit_preflight`, `backend.engine.price_guard.check_price_sanity`, `backend.engine.price_guard.get_market_quote`, `backend.engine.scheduler.get_active_scheduler`, `backend.engine.scheduler.is_dse_market_open`, `backend.engine.t2_ledger.assert_ledger`, `backend.engine.t2_ledger.bucket_balances`, `backend.engine.trading_lock.acquire_trading_lock`, `backend.portfolio.snapshot_from_session`, `backend.seed.seed_demo` |
| [`backend/logging_config.py`](/backend/logging_config.py) | *Independent Core Module* |
| [`backend/main.py`](/backend/main.py) | `backend.adapters.stocknow_adapter.StockNowAdapter`, `backend.adapters.stocknow_client.StockNowLiveClient`, `backend.adapters.stocknow_market_sync.extract_quotes_from_stocknow`, `backend.adapters.stocknow_market_sync.fetch_stocknow_live_market_data`, `backend.adapters.stocknow_market_sync.sync_live_market_to_db`, `backend.adapters.tradexpress.cdp_daemon.get_global_passive_daemon`, `backend.adapters.tradexpress.passive_feed.cleanup_polluted_gsc_symbols`, `backend.config.ROOT`, `backend.config.Settings`, `backend.config.VERSION`, `backend.config.get_active_target_portfolio`, `backend.config.get_allowed_portfolios`, `backend.config.get_portfolio_name`, `backend.database.CustomRule`, `backend.database.Database`, `backend.database.DecisionLog`, `backend.database.KernelAuditLog`, `backend.database.RuleAudit`, `backend.database.TradeLog`, `backend.database.portfolio_state`, `backend.engine.auto_trader.AutoTrader`, `backend.engine.auto_trader.AutomationPaused`, `backend.engine.checkpoint.CheckpointManager`, `backend.engine.circuit_breaker.reset_circuit_breaker`, `backend.engine.heartbeat.check_dead_man_switch`, `backend.engine.heartbeat.record_system_heartbeat`, `backend.engine.heartbeat.send_daily_summary_if_due`, `backend.engine.money.ZERO`, `backend.engine.preflight_service.are_caps_set`, `backend.engine.preflight_service.has_passing_preflight_within_24h`, `backend.engine.preflight_service.run_cockpit_preflight`, `backend.engine.scheduler.DSEMarketScheduler`, `backend.engine.scheduler.get_active_scheduler`, `backend.engine.telegram_bot.TelegramBotDaemon`, `backend.engine.trading_lock.acquire_trading_lock`, `backend.hermes_bridge.build_hermes_bridge_router`, `backend.kernel_api.CapsUpdateRequest`, `backend.kernel_api.build_kernel_router`, `backend.logging_config.setup_logging`, `backend.market_map.build_market_map_payload`, `backend.portfolio.build_snapshot`, `backend.portfolio.rule_view`, `backend.routes_auth_settings.KeysSettingsRequest`, `backend.routes_auth_settings.LoginRequest`, `backend.routes_auth_settings.build_auth_settings_router`, `backend.routes_hermes.CreateThreadRequest`, `backend.routes_hermes.build_hermes_router`, `backend.routes_stocknow.build_stocknow_router`, `backend.routes_tradexpress.build_tradexpress_router`, `backend.seed.migrate_real_stocknow_market`, `backend.seed.seed_demo` |
| [`backend/market_map.py`](/backend/market_map.py) | *Independent Core Module* |
| [`backend/portfolio.py`](/backend/portfolio.py) | `backend.adapters.base.to_tradexpress_symbol`, `backend.adapters.stocknow_adapter.StockNowAdapter`, `backend.adapters.stocknow_market_sync._ALL_DSE_SHARES_CACHE`, `backend.adapters.tradexpress.history_provider.sanitize_price_history`, `backend.adapters.tradexpress.passive_feed.get_global_passive_feed`, `backend.config.DHAKA`, `backend.config.Settings`, `backend.config.VERSION`, `backend.config.get_active_target_portfolio`, `backend.config.get_allowed_portfolios`, `backend.config.get_portfolio_name`, `backend.database.AutomationCycle`, `backend.database.CanaryThesis`, `backend.database.CompanyProfile`, `backend.database.CustomRule`, `backend.database.Database`, `backend.database.DecisionLog`, `backend.database.KernelStateCheckpoint`, `backend.database.RuleAudit`, `backend.database.TaxLot`, `backend.database.TradeLog`, `backend.database.portfolio_state`, `backend.engine.curve_analyzer.CurveAnalysis`, `backend.engine.money.HUNDRED`, `backend.engine.money.ZERO`, `backend.engine.money.decimal`, `backend.engine.money.money`, `backend.engine.money.sale_amount`, `backend.engine.signals.assess_company`, `backend.engine.t2_ledger.TradingCalendar`, `backend.engine.t2_ledger.bucket_balances`, `backend.hermes_bridge.read_hermes_state`, `backend.market_map.build_market_map_payload` |
| [`backend/routes_auth_settings.py`](/backend/routes_auth_settings.py) | `backend.config.DHAKA`, `backend.config.Settings`, `backend.database.Database`, `backend.database.portfolio_state`, `backend.engine.checkpoint.CheckpointManager` |
| [`backend/routes_hermes.py`](/backend/routes_hermes.py) | `backend.config.Settings`, `backend.database.Database`, `backend.database.KernelStateCheckpoint`, `backend.database.RuleAudit`, `backend.engine.checkpoint.CheckpointManager`, `backend.hermes_bridge.get_hermes_cmd`, `backend.hermes_bridge.get_hermes_dir`, `backend.hermes_bridge.read_hermes_state`, `backend.portfolio.portfolio_state` |
| [`backend/routes_stocknow.py`](/backend/routes_stocknow.py) | `backend.adapters.stocknow_api.StockNowError`, `backend.adapters.stocknow_client.StockNowLiveClient`, `backend.adapters.stocknow_market_sync.extract_quotes_from_stocknow`, `backend.adapters.stocknow_market_sync.fetch_stocknow_live_market_data`, `backend.adapters.stocknow_market_sync.get_or_fetch_all_dse_shares`, `backend.adapters.stocknow_market_sync.sync_live_market_to_db`, `backend.adapters.stocknow_portfolio_sync.extract_hummingbird_portfolio`, `backend.adapters.stocknow_portfolio_sync.extract_hummingbird_portfolio_from_browser`, `backend.adapters.stocknow_portfolio_sync.reconcile_portfolio_to_db`, `backend.adapters.stocknow_portfolio_sync.sync_stocknow_portfolio_via_api`, `backend.config.Settings`, `backend.config.get_active_target_portfolio`, `backend.database.CompanyProfile`, `backend.database.Database`, `backend.database.PortfolioState`, `backend.database.TaxLot`, `backend.database.TradeLog`, `backend.engine.scheduler.DSEMarketScheduler`, `backend.engine.scheduler.get_active_scheduler`, `backend.kernel_api.OrderRequest`, `backend.kernel_api.post_order`, `backend.portfolio.build_snapshot` |
| [`backend/routes_tradexpress.py`](/backend/routes_tradexpress.py) | `backend.adapters.tradexpress.cdp_daemon.get_global_passive_daemon`, `backend.adapters.tradexpress.history_provider.sync_watchlist_real_history`, `backend.adapters.tradexpress.live_executor.TradeXpressLiveExecutor`, `backend.adapters.tradexpress.live_executor.probe_cdp_tradexpress_session`, `backend.adapters.tradexpress.passive_feed.get_feed_health_and_guidance`, `backend.adapters.tradexpress.passive_feed.get_global_passive_feed`, `backend.adapters.tradexpress.passive_feed.ingest_passive_snapshot`, `backend.adapters.tradexpress.shadow_simulator.TradeXpressShadowSimulator`, `backend.config.Settings`, `backend.database.CycleRequestKey`, `backend.database.Database`, `backend.database.DecisionLog`, `backend.database.KernelStateCheckpoint`, `backend.database.OrderIdempotencyKey`, `backend.database.PortfolioState`, `backend.database.ShadowOrder`, `backend.database.TaxLot`, `backend.database.TradeLearningLog`, `backend.database.TradeLog`, `backend.database.portfolio_state`, `backend.engine.checkpoint.CheckpointManager`, `backend.engine.decision_advisor.analyze_market_decisions`, `backend.engine.money.ZERO`, `backend.engine.money.decimal`, `backend.engine.t2_ledger.assert_ledger`, `backend.portfolio.build_snapshot` |
| [`backend/secret_guard.py`](/backend/secret_guard.py) | *Independent Core Module* |
| [`backend/seed.py`](/backend/seed.py) | `backend.config.DHAKA`, `backend.config.Settings`, `backend.config.utc_now_iso`, `backend.database.CompanyProfile`, `backend.database.CustomRule`, `backend.database.DecisionLog`, `backend.database.PortfolioState`, `backend.database.PreflightCheckLog`, `backend.database.TaxLot`, `backend.database.TradeLog`, `backend.engine.money.decimal`, `backend.engine.money.money`, `backend.engine.money.price`, `backend.engine.money.purchase_amount`, `backend.engine.t2_ledger.TradingCalendar`, `backend.engine.t2_ledger.assert_ledger`, `backend.engine.t2_ledger.bucket_balances` |
| [`plugins/humming_bird/__init__.py`](/plugins/humming_bird/__init__.py) | *Independent Core Module* |
| [`plugins/humming_bird/hooks.py`](/plugins/humming_bird/hooks.py) | `plugins.humming_bird.tools._kernel_get` |
| [`plugins/humming_bird/schemas.py`](/plugins/humming_bird/schemas.py) | *Independent Core Module* |
| [`plugins/humming_bird/tools.py`](/plugins/humming_bird/tools.py) | *Independent Core Module* |
| [`scripts/backup_db.py`](/scripts/backup_db.py) | *Independent Core Module* |
| [`scripts/check_dse_market_open.py`](/scripts/check_dse_market_open.py) | *Independent Core Module* |
| [`scripts/check_heartbeat.py`](/scripts/check_heartbeat.py) | `backend.config.DEFAULT_DATABASE_URL`, `backend.config.Settings`, `backend.database.Database`, `backend.engine.heartbeat.check_dead_man_switch`, `backend.engine.heartbeat.record_system_heartbeat` |
| [`scripts/clean_live_db.py`](/scripts/clean_live_db.py) | `backend.database.CanaryThesis`, `backend.database.CompanyProfile`, `backend.database.CycleRequestKey`, `backend.database.Database`, `backend.database.DecisionLog`, `backend.database.OrderIdempotencyKey`, `backend.database.ShadowOrder`, `backend.database.TaxLot`, `backend.database.TradeLog`, `backend.database.portfolio_state`, `scripts.backup_db.backup_database`, `scripts.backup_db.get_default_db_path` |
| [`scripts/generate_code_map.py`](/scripts/generate_code_map.py) | `scripts.generate_frontend_map.generate_frontend_map` |
| [`scripts/generate_frontend_map.py`](/scripts/generate_frontend_map.py) | *Independent Core Module* |
| [`scripts/inspect_tradexpress_passive.py`](/scripts/inspect_tradexpress_passive.py) | `backend.secret_guard.SecretGuard` |
| [`scripts/preflight.py`](/scripts/preflight.py) | `backend.adapters.stocknow_client.get_safe_profile_dir`, `backend.config.DEFAULT_DATABASE_URL`, `backend.config.Settings`, `backend.config.test_portfolio_configured`, `backend.database.Database`, `backend.database.PortfolioState`, `backend.database.TaxLot`, `backend.engine.t2_ledger.assert_ledger`, `backend.engine.t2_ledger.bucket_balances`, `backend.hermes_bridge.get_hermes_dir`, `backend.hermes_bridge.read_hermes_state`, `plugins.humming_bird._TOOLS`, `scripts.backup_db.backup_database`, `scripts.backup_db.get_default_backup_dir`, `scripts.backup_db.get_default_db_path` |
| [`scripts/restore_db.py`](/scripts/restore_db.py) | `scripts.backup_db.backup_database`, `scripts.backup_db.get_default_backup_dir`, `scripts.backup_db.get_default_db_path` |
| [`scripts/test_google_models.py`](/scripts/test_google_models.py) | *Independent Core Module* |
| [`scripts/verify_chat_card.py`](/scripts/verify_chat_card.py) | *Independent Core Module* |
| [`scripts/verify_step10_ui.py`](/scripts/verify_step10_ui.py) | *Independent Core Module* |

---

## 3. Python AST X-Ray & Class/Function Registry

### 📄 [`backend/__init__.py`](/backend/__init__.py)

---

### 📄 [`backend/adapters/__init__.py`](/backend/adapters/__init__.py)

---

### 📄 [`backend/adapters/base.py`](/backend/adapters/base.py)

#### Classes & Methods

| Class | Line Range | Inherits | Docstring / Purpose | Methods Count |
| :--- | :--- | :--- | :--- | :--- |
| `OrderBookLevel` | `L18–L20` | `object` | — | 0 |
| `MarketQuote` | `L24–L56` | `object` | — | 0 |
| `PortfolioHolding` | `L60–L91` | `object` | — | 1 |
| `MarketFeedAdapter` | `L94–L105` | `ABC` | Abstract base interface for real-time market quote feeds. | 2 |
| `BrokerOrderExecutor` | `L108–L122` | `ABC` | Abstract base interface for executing orders against a brokerage. | 1 |


**Methods in `PortfolioHolding`:**

| Method | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `to_dict` | `L75–L91` | `(self...)` | `dict[str, Any]` | — | `Decimal`, `float`, `int` |


**Methods in `MarketFeedAdapter`:**

| Method | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `get_quote` | `L98–L100` | `(self, symbol: str...)` | `MarketQuote | None` | Fetch current quote for a single symbol. | — |
| `get_quotes` | `L103–L105` | `(self, symbols: list[str]...)` | `dict[str, MarketQuote]` | Fetch current quotes for multiple symbols. | — |


**Methods in `BrokerOrderExecutor`:**

| Method | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `execute_order` | `L112–L122` | `(self, symbol: str, side: str, quant...)` | `dict[str, Any]` | Execute or simulate order placement. | — |


#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `to_tradexpress_symbol` | `L125–L132` | `(symbol: str, board: str='PB'...)` | `str` | Normalize internal symbol to TradeXpress backtick board format (e.g. BANKASIA`PB). | `lstrip`, `strip`, `sub`, `upper` |
| `from_tradexpress_symbol` | `L135–L141` | `(raw_symbol: str...)` | `str` | Normalize raw TradeXpress symbol by stripping backtick or apostrophe board suffix. | `strip`, `sub`, `upper` |
| `validate_tradexpress_order_safety` | `L144–L236` | `(*, symbol: str, side: str, quantity...)` | `tuple[bool, list[str]]` | Strict preflight safety validation for TradeXpress order execution. | `Decimal`, `append`, `len`, `strip` |


---

### 📄 [`backend/adapters/stocknow_adapter.py`](/backend/adapters/stocknow_adapter.py)

#### Classes & Methods

| Class | Line Range | Inherits | Docstring / Purpose | Methods Count |
| :--- | :--- | :--- | :--- | :--- |
| `QuoteError` | `L15–L16` | `ValueError` | — | 0 |
| `LiveIntegrationNotImplemented` | `L19–L20` | `RuntimeError` | — | 0 |
| `DemoQuote` | `L24–L29` | `object` | — | 0 |
| `StockNowAdapter` | `L32–L164` | `object` | Sprint 1's explicitly synthetic data/paper-fill boundary. | 6 |
| `StockNowBrowserSession` | `L167–L193` | `object` | Opt-in persistent browser foundation, not a login or order implementation. | 2 |


**Methods in `StockNowAdapter`:**

| Method | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `__init__` | `L35–L37` | `(self, mode: str='DEMO'...)` | — | — | — |
| `quote` | `L39–L56` | `(self, company: CompanyProfile, as_o...)` | `DemoQuote` | — | `DemoQuote`, `QuoteError`, `decimal`, `is_finite` |
| `paper_fill` | `L58–L61` | `(self, quote: DemoQuote, quantity: i...)` | `Decimal` | — | `ValueError`, `startswith` |
| `read_virtual_portfolio` | `L63–L64` | `(self...)` | — | — | `LiveIntegrationNotImplemented` |
| `execute_order` | `L66–L127` | `(self, symbol: str, side: str, quant...)` | `dict` | — | `Decimal`, `execute_order`, `float`, `get_stocknow_executor` |
| `get_adapter_status` | `L129–L164` | `(self, ingestion_mode: str='BACKGROU...)` | `dict` | — | `get`, `get_safe_profile_dir`, `get_status`, `getattr` |


**Methods in `StockNowBrowserSession`:**

| Method | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `__init__` | `L175–L176` | `(self, profile_directory: Path...)` | — | — | — |
| `open` | `L179–L193` | `(self...)` | — | — | `async_playwright`, `close`, `launch_persistent_context`, `mkdir` |


---

### 📄 [`backend/adapters/stocknow_api.py`](/backend/adapters/stocknow_api.py)

#### Classes & Methods

| Class | Line Range | Inherits | Docstring / Purpose | Methods Count |
| :--- | :--- | :--- | :--- | :--- |
| `StockNowError` | `L28–L30` | `Exception` | Base exception for StockNow API errors. | 0 |
| `NotAuthenticatedError` | `L33–L35` | `StockNowError` | Raised on missing credentials, failed login, or persistent 401. | 0 |
| `RateLimitedError` | `L38–L40` | `StockNowError` | Raised on 429 Too Many Requests. | 0 |
| `SchemaChangedError` | `L43–L45` | `StockNowError` | Raised when an API response misses expected fields. Must stop trading. | 0 |
| `NetworkError` | `L48–L50` | `StockNowError` | Raised on transport failures, DNS errors, or timeouts after retries. | 0 |
| `_RateLimiter` | `L60–L76` | `object` | Async token bucket / interval limiter ensuring max 1 req/sec per host. | 2 |
| `StockNowAPI` | `L79–L608` | `object` | Async HTTP client for StockNow REST endpoints. | 16 |


**Methods in `_RateLimiter`:**

| Method | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `__init__` | `L63–L66` | `(self, interval: float=1.0...)` | `None` | — | `Lock`, `float`, `max` |
| `acquire` | `L68–L76` | `(self...)` | `None` | — | `get_event_loop`, `sleep`, `time` |


**Methods in `StockNowAPI`:**

| Method | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `__init__` | `L82–L116` | `(self, base_url: str='https://stockn...)` | `None` | — | `AsyncClient`, `_RateLimiter`, `rstrip` |
| `__aenter__` | `L118–L119` | `(self...)` | `StockNowAPI` | — | — |
| `__aexit__` | `L121–L122` | `(self, exc_type: Any, exc_val: Any, ...)` | `None` | — | `aclose` |
| `aclose` | `L124–L128` | `(self...)` | `None` | Close underlying HTTP client and wipe token from memory. | `aclose` |
| `login` | `L134–L195` | `(self...)` | `str` | Authenticate using credentials from environment (or constructor). | `NetworkError`, `NotAuthenticatedError`, `RateLimitedError`, `SchemaChangedError` |
| `logout` | `L197–L214` | `(self...)` | `None` | Terminate active session on server and clear token from memory. | `acquire`, `post`, `warning` |
| `ensure_authenticated` | `L216–L221` | `(self...)` | `str` | Ensure a valid, non-expired in-memory JWT token exists. | `login`, `time` |
| `_request` | `L227–L339` | `(self, method: str, path: str, *, pa...)` | `Any` | — | `NetworkError`, `NotAuthenticatedError`, `RateLimitedError`, `SchemaChangedError` |
| `_check_ledger_for_trade` | `L341–L380` | `(self, portfolio_id: str | int, expe...)` | `dict[str, Any] | None` | Read ledger to verify if an unconfirmed mutation was executed on the server. | `get`, `get_ledger`, `info`, `int` |
| `get_instruments` | `L386–L415` | `(self...)` | `dict[str, Any]` | Fetch complete DSE instruments catalog. | `SchemaChangedError`, `_request`, `any`, `isinstance` |
| `get_lists` | `L417–L432` | `(self...)` | `list[dict[str, Any]]` | Fetch operator watchlists (GSC, L1, L2). Validates expected schema. | `SchemaChangedError`, `_request`, `get`, `isinstance` |
| `get_history` | `L434–L471` | `(self, symbol: str, sessions: int=15...)` | `list[list[Any]]` | Fetch daily OHLCV candles for symbol sliced to requested sessions count. | `SchemaChangedError`, `_request`, `all`, `append` |
| `get_portfolio` | `L473–L490` | `(self, id: str | int...)` | `dict[str, Any]` | Fetch portfolio holdings and cash balance. Validates expected schema. | `SchemaChangedError`, `_request`, `isinstance`, `keys` |
| `get_ledger` | `L492–L510` | `(self, id: str | int...)` | `dict[str, Any]` | Fetch portfolio ledger transactions. Validates expected schema. | `SchemaChangedError`, `_request`, `get`, `isinstance` |
| `buy` | `L516–L561` | `(self, id: str | int, items: list[di...)` | `dict[str, Any]` | Execute Buy orders on StockNow portfolio. | `SchemaChangedError`, `ValueError`, `_request`, `float` |
| `sell` | `L563–L608` | `(self, id: str | int, items: list[di...)` | `dict[str, Any]` | Execute Sell orders on StockNow portfolio. | `SchemaChangedError`, `ValueError`, `_request`, `float` |


---

### 📄 [`backend/adapters/stocknow_client.py`](/backend/adapters/stocknow_client.py)

#### Classes & Methods

| Class | Line Range | Inherits | Docstring / Purpose | Methods Count |
| :--- | :--- | :--- | :--- | :--- |
| `StockNowLiveClient` | `L81–L606` | `object` | Persistent Playwright browser controller, auto-login assistant & XHR network sniffer. | 14 |


**Methods in `StockNowLiveClient`:**

| Method | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `__init__` | `L84–L112` | `(self, profile_directory: Path | str...)` | — | — | `Thread`, `_create_proactor_loop`, `get_safe_profile_dir`, `rstrip` |
| `_run_worker_loop` | `L114–L119` | `(self...)` | `None` | — | `debug`, `format_exception_str`, `run_forever`, `set_event_loop` |
| `_run_in_proactor` | `L121–L144` | `(self, coro: Any...)` | `Any` | Run a coroutine inside the dedicated proactor event loop thread. | `Thread`, `_create_proactor_loop`, `get_running_loop`, `hasattr` |
| `_handle_response` | `L146–L177` | `(self, response: Any...)` | `None` | Passively capture JSON responses from stocknow.com.bd. | `debug`, `format_exception_str`, `get`, `getattr` |
| `launch` | `L179–L181` | `(self, mode: str | None=None...)` | `dict[str, Any]` | Launch or attach persistent Chromium session on dedicated Proactor thread. | `_launch_internal`, `_run_in_proactor` |
| `_launch_internal` | `L183–L264` | `(self, mode: str | None=None...)` | `dict[str, Any]` | — | `RuntimeError`, `_handle_response`, `async_playwright`, `callable` |
| `close` | `L266–L268` | `(self...)` | `dict[str, Any]` | Close browser context and stop Playwright cleanly. | `_close_internal`, `_run_in_proactor` |
| `_close_internal` | `L270–L293` | `(self...)` | `dict[str, Any]` | — | `close`, `get_status`, `stop` |
| `ensure_authenticated` | `L295–L300` | `(self, phone: str='', password: str=...)` | `dict[str, Any]` | Inspect authentication state on stocknow.com.bd, filling credentials if needed. | `_ensure_authenticated_internal`, `_run_in_proactor` |
| `_ensure_authenticated_internal` | `L302–L490` | `(self, phone: str='', password: str=...)` | `dict[str, Any]` | — | `_discover_portfolio_internal`, `check`, `click`, `debug` |
| `logout` | `L492–L506` | `(self...)` | `dict[str, Any]` | Log out of StockNow session in Playwright browser and clear tokens. | `bool`, `evaluate`, `getattr`, `goto` |
| `discover_portfolio` | `L508–L510` | `(self...)` | `dict[str, Any]` | Discover 'Humming Bird' portfolio stats and ID from /portfolios. | `_discover_portfolio_internal`, `_run_in_proactor` |
| `_discover_portfolio_internal` | `L512–L577` | `(self...)` | `dict[str, Any]` | — | `debug`, `evaluate`, `format_exception_str`, `get` |
| `get_status` | `L579–L606` | `(self...)` | `dict[str, Any]` | Return structured telemetry for live session status endpoint. | `hasattr`, `is_closed`, `keys`, `len` |


#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `format_exception_str` | `L34–L37` | `(e: Exception | BaseException...)` | `str` | Format exception to guarantee non-empty diagnostic message. | `repr`, `str`, `strip`, `type` |
| `_create_proactor_loop` | `L40–L47` | `(...)` | `asyncio.AbstractEventLoop` | Create a new ProactorEventLoop on Windows or standard event loop on POSIX. | `WindowsProactorEventLoopPolicy`, `getattr`, `new_event_loop` |
| `get_safe_profile_dir` | `L50–L68` | `(custom_path: Path | str | None=None...)` | `Path` | Resolve an isolated Playwright profile directory outside OneDrive. | `Path`, `expanduser`, `lower`, `resolve` |
| `mask_phone` | `L71–L78` | `(phone: str...)` | `str` | Mask phone number for safe display and logging without revealing identity. | `isdigit`, `join`, `len`, `str` |


---

### 📄 [`backend/adapters/stocknow_executor.py`](/backend/adapters/stocknow_executor.py)

#### Classes & Methods

| Class | Line Range | Inherits | Docstring / Purpose | Methods Count |
| :--- | :--- | :--- | :--- | :--- |
| `StockNowExecutionError` | `L43–L50` | `Exception` | Base error for all StockNow execution failures. | 1 |
| `NotAuthenticatedExecutionError` | `L53–L55` | `StockNowExecutionError` | — | 1 |
| `SelectorMissingExecutionError` | `L58–L60` | `StockNowExecutionError` | — | 1 |
| `SchemaChangedExecutionError` | `L63–L65` | `StockNowExecutionError` | — | 1 |
| `TimeoutExecutionError` | `L68–L70` | `StockNowExecutionError` | — | 1 |
| `NoReceiptExecutionError` | `L73–L75` | `StockNowExecutionError` | — | 1 |
| `StockNowExecutor` | `L154–L198` | `ABC` | Abstract contract for StockNow order execution and ledger verification. | 5 |
| `ApiTransport` | `L205–L375` | `StockNowExecutor` | Executes orders via direct StockNow REST API (httpx async). | 6 |
| `BrowserTransport` | `L382–L635` | `StockNowExecutor` | Executes orders via live Playwright browser session. | 8 |
| `DemoPaperExecutor` | `L642–L698` | `StockNowExecutor` | Explicit DEMO paper fill. Only invoked when data source is strictly DEMO. | 5 |


**Methods in `StockNowExecutionError`:**

| Method | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `__init__` | `L46–L50` | `(self, error_code: str, message: str...)` | `None` | — | `__init__`, `super` |


**Methods in `NotAuthenticatedExecutionError`:**

| Method | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `__init__` | `L54–L55` | `(self, message: str='User not authen...)` | `None` | — | `__init__`, `super` |


**Methods in `SelectorMissingExecutionError`:**

| Method | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `__init__` | `L59–L60` | `(self, message: str='Expected DOM se...)` | `None` | — | `__init__`, `super` |


**Methods in `SchemaChangedExecutionError`:**

| Method | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `__init__` | `L64–L65` | `(self, message: str='StockNow respon...)` | `None` | — | `__init__`, `super` |


**Methods in `TimeoutExecutionError`:**

| Method | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `__init__` | `L69–L70` | `(self, message: str='StockNow order ...)` | `None` | — | `__init__`, `super` |


**Methods in `NoReceiptExecutionError`:**

| Method | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `__init__` | `L74–L75` | `(self, message: str='Order execution...)` | `None` | — | `__init__`, `super` |


**Methods in `StockNowExecutor`:**

| Method | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `execute_order` | `L158–L170` | `(self, symbol: str, side: str, quant...)` | `dict[str, Any]` | Execute buy/sell order, verify fill in ledger, and return receipt. | `Decimal` |
| `get_ledger` | `L173–L175` | `(self, portfolio_id: str | int...)` | `dict[str, Any]` | Fetch portfolio ledger. | — |
| `verify_fill` | `L178–L188` | `(self, portfolio_id: str | int, trad...)` | `dict[str, Any] | None` | Verify if a trade matching date, side, symbol, qty, price exists in the ledger. | — |
| `logout` | `L191–L193` | `(self...)` | `dict[str, Any]` | Log out of the session. | — |
| `is_authenticated` | `L196–L198` | `(self...)` | `bool` | Check if transport currently has an active authenticated session. | — |


**Methods in `ApiTransport`:**

| Method | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `__init__` | `L208–L211` | `(self, api_client: Any | None=None, ...)` | `None` | — | `StockNowAPI` |
| `is_authenticated` | `L213–L221` | `(self...)` | `bool` | — | `bool`, `ensure_authenticated`, `getattr` |
| `get_ledger` | `L223–L232` | `(self, portfolio_id: str | int...)` | `dict[str, Any]` | — | `NotAuthenticatedExecutionError`, `SchemaChangedExecutionError`, `StockNowExecutionError`, `get_ledger` |
| `verify_fill` | `L234–L253` | `(self, portfolio_id: str | int, trad...)` | `dict[str, Any] | None` | — | `get`, `get_ledger`, `match_ledger_entry`, `warning` |
| `execute_order` | `L255–L370` | `(self, symbol: str, side: str, quant...)` | `dict[str, Any]` | — | `Decimal`, `NoReceiptExecutionError`, `NotAuthenticatedExecutionError`, `SchemaChangedExecutionError` |
| `logout` | `L372–L375` | `(self...)` | `dict[str, Any]` | Terminate active session on server and wipe in-memory token. | `logout` |


**Methods in `BrowserTransport`:**

| Method | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `__init__` | `L385–L387` | `(self, stocknow_client: Any, configu...)` | `None` | — | — |
| `_ensure_dialog_handler` | `L389–L416` | `(self, page: Any...)` | `None` | Register dialog handler: accepts ONLY StockNow logout confirm and logs other dialogs. | `getattr`, `hasattr`, `on` |
| `_on_dialog` | `L395–L413` | `(dialog: Any...)` | `None` | — | `accept`, `any`, `dismiss`, `hasattr` |
| `is_authenticated` | `L418–L429` | `(self...)` | `bool` | — | `bool`, `evaluate`, `getattr` |
| `get_ledger` | `L431–L454` | `(self, portfolio_id: str | int...)` | `dict[str, Any]` | — | `NotAuthenticatedExecutionError`, `StockNowExecutionError`, `evaluate`, `get` |
| `verify_fill` | `L456–L475` | `(self, portfolio_id: str | int, trad...)` | `dict[str, Any] | None` | — | `get`, `get_ledger`, `match_ledger_entry`, `warning` |
| `execute_order` | `L477–L629` | `(self, symbol: str, side: str, quant...)` | `dict[str, Any]` | — | `Decimal`, `NoReceiptExecutionError`, `NotAuthenticatedExecutionError`, `SelectorMissingExecutionError` |
| `logout` | `L631–L635` | `(self...)` | `dict[str, Any]` | Log out of StockNow session in browser. | `hasattr`, `logout` |


**Methods in `DemoPaperExecutor`:**

| Method | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `is_authenticated` | `L645–L646` | `(self...)` | `bool` | — | — |
| `get_ledger` | `L648–L649` | `(self, portfolio_id: str | int...)` | `dict[str, Any]` | — | — |
| `verify_fill` | `L651–L667` | `(self, portfolio_id: str | int, trad...)` | `dict[str, Any] | None` | — | `float`, `int`, `str`, `time` |
| `execute_order` | `L669–L695` | `(self, symbol: str, side: str, quant...)` | `dict[str, Any]` | — | `Decimal`, `float`, `hasattr`, `isoformat` |
| `logout` | `L697–L698` | `(self...)` | `dict[str, Any]` | — | — |


#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `match_ledger_entry` | `L90–L147` | `(entry: dict[str, Any], trade_date: ...)` | `bool` | Verify if a ledger row strictly matches trade date, side, symbol, qty, price. | `abs`, `float`, `get`, `hasattr` |
| `get_stocknow_executor` | `L705–L737` | `(mode: str, stocknow_client: Any | N...)` | `StockNowExecutor` | Factory selecting the concrete transport based on the active run mode. | `ApiTransport`, `BrowserTransport`, `DemoPaperExecutor`, `NotAuthenticatedExecutionError` |
| `notify_order_failure` | `L744–L831` | `(session: Any, state: Any, settings:...)` | `None` | Record failure in DB audit, broadcast UI toast, and dispatch Telegram alert. | `AsyncClient`, `DecisionLog`, `KernelAuditLog`, `add` |


---

### 📄 [`backend/adapters/stocknow_market_sync.py`](/backend/adapters/stocknow_market_sync.py)

#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `_parse_positive_decimal` | `L32–L41` | `(val: Any...)` | `Decimal | None` | — | `decimal`, `is_finite`, `replace`, `str` |
| `_normalize_history_series` | `L44–L59` | `(raw_history: Any, fallback_price: D...)` | `list[dict[str, str]]` | Normalize 7-30 session curve observations into [{"date": "YYYY-MM-DD", "close": "XX.XX"}]. | `_parse_positive_decimal`, `append`, `get`, `isinstance` |
| `_extract_fundamentals_from_dict` | `L62–L123` | `(item: dict[str, Any]...)` | `dict[str, Any]` | — | `dict`, `float`, `get`, `int` |
| `extract_quotes_from_payload` | `L126–L213` | `(payload: Any, as_of_date: date | No...)` | `list[dict[str, Any]]` | Extract and normalize quotes from an arbitrary JSON payload. | `_extract_fundamentals_from_dict`, `_normalize_history_series`, `_parse_positive_decimal`, `append` |
| `fetch_stocknow_live_market_data` | `L221–L498` | `(client: Any=None, api_client: Any |...)` | `list[dict[str, Any]]` | Fetches real-time market data directly from stocknow.com.bd API. | `Decimal`, `StockNowAPI`, `_request`, `append` |
| `fetch_sym_history` | `L389–L440` | `(sym: str...)` | `tuple[str, list[dict[str, str]], str]` | — | `add`, `all`, `append`, `date` |
| `get_or_fetch_all_dse_shares` | `L501–L517` | `(client: Any=None, api_client: Any=N...)` | `dict[str, Any]` | Returns cached All DSE Shares catalog, populating it if not yet loaded. | `fetch_stocknow_live_market_data`, `isoformat`, `len`, `now` |
| `extract_quotes_from_stocknow` | `L521–L526` | `(client: Any, injected_payload: Any=...)` | `list[dict[str, Any]]` | Extracts live DSE ticker quotes from sniffer cache, page DOM or injected payload. | `_extract_quotes_from_stocknow_impl`, `_run_in_proactor`, `hasattr`, `isinstance` |
| `_extract_quotes_from_stocknow_impl` | `L529–L691` | `(client: Any, injected_payload: Any=...)` | `list[dict[str, Any]]` | — | `debug`, `evaluate`, `extract_quotes_from_payload`, `fetch_stocknow_live_market_data` |
| `_sync_in_session` | `L694–L796` | `(session: Any, quotes: list[dict[str...)` | `dict[str, Any]` | — | `CompanyProfile`, `CustomRule`, `add`, `append` |
| `sync_live_market_to_db` | `L799–L808` | `(target: Database | Any, quotes: lis...)` | `dict[str, Any]` | Synchronizes extracted live quotes into SQLite CompanyProfile records. | `_sync_in_session`, `hasattr`, `write` |


---

### 📄 [`backend/adapters/stocknow_portfolio_sync.py`](/backend/adapters/stocknow_portfolio_sync.py)

#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `parse_stocknow_ledger_date` | `L23–L44` | `(date_str: str...)` | `str` | Parse StockNow DD/MM/YY date string into YYYY-MM-DD ISO date. | `date`, `fromisoformat`, `group`, `int` |
| `_match_portfolio_name` | `L47–L48` | `(name: str...)` | `bool` | — | `lower`, `replace`, `strip` |
| `_find_portfolio_dict` | `L51–L67` | `(data: Any...)` | `dict[str, Any] | None` | — | `_find_portfolio_dict`, `_match_portfolio_name`, `get`, `isinstance` |
| `extract_hummingbird_portfolio` | `L70–L138` | `(client: Any | None=None, injected_p...)` | `dict[str, Any]` | Locate and extract 'Humming Bird' virtual portfolio from client or payload. | `Decimal`, `ValueError`, `_find_portfolio_dict`, `append` |
| `extract_hummingbird_portfolio_from_browser` | `L141–L146` | `(client: Any...)` | `dict[str, Any]` | Scrapes /portfolios/{id}/show and /portfolios/{id}/ledger from live Playwright session. | `_extract_hummingbird_portfolio_from_browser_impl`, `_run_in_proactor`, `hasattr`, `isinstance` |
| `_extract_hummingbird_portfolio_from_browser_impl` | `L149–L271` | `(client: Any...)` | `dict[str, Any]` | — | `RuntimeError`, `append`, `debug`, `decimal` |
| `_execute_reconciliation` | `L274–L443` | `(session: Session, settings: Setting...)` | `dict[str, Any]` | — | `CompanyProfile`, `CustomRule`, `Decimal`, `RuntimeError` |
| `reconcile_portfolio_to_db` | `L446–L453` | `(target: Database | Session, setting...)` | `dict[str, Any]` | Reconcile virtual portfolio holdings and cash balance into SQLite ledger. | `_execute_reconciliation`, `isinstance`, `write` |
| `sync_stocknow_portfolio_via_api` | `L456–L532` | `(portfolio_id: str | int, api_client...)` | `dict[str, Any]` | Sync target portfolio via StockNow REST API (GET /portfolios/{id} & ledger). | `SchemaChangedError`, `StockNowAPI`, `abs`, `dict` |


---

### 📄 [`backend/adapters/stocknow_write_guard.py`](/backend/adapters/stocknow_write_guard.py)

#### Classes & Methods

| Class | Line Range | Inherits | Docstring / Purpose | Methods Count |
| :--- | :--- | :--- | :--- | :--- |
| `StockNowWriteGuardError` | `L13–L17` | `PermissionError` | Raised when a POST operation attempts to target an unauthorized or non-test portfolio. | 1 |


**Methods in `StockNowWriteGuardError`:**

| Method | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `__init__` | `L15–L17` | `(self, message: str='TEST_PORTFOLIO_...)` | `None` | — | `__init__`, `super` |


#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `verify_test_portfolio_post_guard` | `L20–L80` | `(target_portfolio_id: str | int | No...)` | `str` | Enforce strict hard guard: refuses any POST unless portfolio_id equals the test id. | `StockNowWriteGuardError`, `getenv`, `str`, `strip` |


---

### 📄 [`backend/adapters/tradexpress/__init__.py`](/backend/adapters/tradexpress/__init__.py)

---

### 📄 [`backend/adapters/tradexpress/cdp_daemon.py`](/backend/adapters/tradexpress/cdp_daemon.py)

#### Classes & Methods

| Class | Line Range | Inherits | Docstring / Purpose | Methods Count |
| :--- | :--- | :--- | :--- | :--- |
| `TradeXpressPassiveDaemon` | `L155–L393` | `object` | Continuous read-only CDP spy daemon observing TradeXpress 2.0 via DevTools Protocol. | 8 |


**Methods in `TradeXpressPassiveDaemon`:**

| Method | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `__init__` | `L158–L186` | `(self, database: Database, settings:...)` | `None` | — | `get_global_passive_feed` |
| `get_status` | `L188–L201` | `(self...)` | `dict[str, Any]` | Returns comprehensive telemetry dictionary for UI and API clients. | `redact_secrets` |
| `start` | `L203–L214` | `(self, cdp_url: str='http://127.0.0....)` | `dict[str, Any]` | Idempotently starts the continuous passive spy background task. | `_run_loop`, `create_task`, `done`, `get_status` |
| `stop` | `L216–L250` | `(self...)` | `dict[str, Any]` | Idempotently stops background spy loop and safely disconnects CDP client. | `cancel`, `close`, `debug`, `done` |
| `_run_loop` | `L252–L393` | `(self, cdp_url: str...)` | `None` | Main resilient observation loop. Auto-reconnects on browser restarts. | `TradeXpressShadowSimulator`, `async_playwright`, `close`, `connect_over_cdp` |
| `on_web_socket` | `L315–L320` | `(ws: Any...)` | `None` | — | `on` |
| `on_frame_received` | `L316–L318` | `(_payload: Any...)` | `None` | — | `update_tab_timestamp` |
| `on_response` | `L325–L328` | `(res: Any...)` | `None` | — | `lower` |


#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `get_global_passive_daemon` | `L399–L414` | `(database: Database, settings: Setti...)` | `TradeXpressPassiveDaemon` | Singleton getter for the global TradeXpress passive CDP spy daemon. | `TradeXpressPassiveDaemon` |


---

### 📄 [`backend/adapters/tradexpress/history_provider.py`](/backend/adapters/tradexpress/history_provider.py)

#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `sanitize_price_history` | `L31–L51` | `(history: list[Any] | None, *, max_b...)` | `list[dict[str, Any]]` | Deduplicates by ISO date, drops invalid/non-positive closes, and sorts ascending. | `decimal`, `get`, `is_finite`, `isinstance` |
| `parse_daily_history_candles` | `L54–L163` | `(raw_payload: Any, sessions: int=30...)` | `list[dict[str, Any]]` | Parses StockNow or TradeXpress OHLCV candle arrays/dicts into sorted daily bars. | `all`, `append`, `date`, `decimal` |
| `parse_tradexpress_chart_payload` | `L166–L181` | `(payload: Any...)` | `tuple[str | None, list[dict[str, Any]]]` | Extracts (symbol, daily_bars) from a passive TradeXpress /web/chart payload. | `from_tradexpress_symbol`, `get`, `isinstance`, `parse_daily_history_candles` |
| `fetch_real_daily_history` | `L184–L210` | `(symbol: str, sessions: int=30, clie...)` | `list[dict[str, Any]]` | Fetches real 1D DSE candles from StockNow's public unauthenticated history API. | `AsyncClient`, `format`, `from_tradexpress_symbol`, `get` |
| `sync_watchlist_real_history` | `L213–L340` | `(db: Database, symbols: list[str] | ...)` | `dict[str, Any]` | Syncs real 30-day DSE daily candles across all watchlist and DSE symbols (never fabricates data). | `AsyncClient`, `Limits`, `Semaphore`, `_fetch_one` |
| `_fetch_one` | `L275–L280` | `(idx: int, sym: str, client: httpx.A...)` | `tuple[str, list[dict[str, Any]]]` | — | `fetch_real_daily_history`, `len`, `sleep` |


---

### 📄 [`backend/adapters/tradexpress/live_executor.py`](/backend/adapters/tradexpress/live_executor.py)

#### Classes & Methods

| Class | Line Range | Inherits | Docstring / Purpose | Methods Count |
| :--- | :--- | :--- | :--- | :--- |
| `TradeXpressLiveExecutor` | `L120–L649` | `object` | Stage 2 (TRADEXPRESS_LIVE) 2-Step Human-Paced Broker Executor over Local CDP. | 9 |


**Methods in `TradeXpressLiveExecutor`:**

| Method | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `__init__` | `L123–L133` | `(self, database: Database, settings:...)` | — | — | `get_global_passive_feed` |
| `validate_preflight` | `L135–L249` | `(self, symbol: str, side: str, quant...)` | `dict[str, Any]` | Runs deterministic preflight checks without touching the browser DOM. | `_check_with_session`, `append`, `decimal`, `float` |
| `_check_with_session` | `L157–L227` | `(s: Any...)` | `dict[str, Any]` | — | `Decimal`, `append`, `decimal`, `float` |
| `_human_pause` | `L252–L253` | `(min_s: float=0.35, max_s: float=0.8...)` | `None` | — | `sleep`, `uniform` |
| `_human_fill` | `L256–L263` | `(locator: Any, text: str...)` | `None` | — | `click`, `press`, `randint`, `sleep` |
| `_record_live_submission` | `L265–L323` | `(self, clean_sym: str, tx_sym: str, ...)` | `dict[str, Any]` | Records confirmed Stage 2 TradeXpress execution in idempotency store and checkpoints. | `_write_in_session`, `int`, `write` |
| `_write_in_session` | `L282–L318` | `(s: Any...)` | `dict[str, Any]` | — | `OrderIdempotencyKey`, `add`, `create_checkpoint`, `float` |
| `_execute_via_extension` | `L325–L379` | `(self, clean_sym: str, tx_sym: str, ...)` | `dict[str, Any]` | Dispatches humanized 2-step execution through connected TradeXpress Edge Extension. | `_record_live_submission`, `enqueue_extension_order`, `float`, `get` |
| `execute_live_order` | `L381–L649` | `(self, symbol: str, side: str, quant...)` | `dict[str, Any]` | 2-Step Live TradeXpress Execution via CDP or connected Edge Extension. | `_execute_via_extension`, `_human_fill`, `_human_pause`, `_parse_money_text` |


#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `_parse_money_text` | `L41–L50` | `(raw: str | None...)` | `float | None` | — | `float`, `replace`, `str`, `sub` |
| `verify_confirmation_modal_text` | `L53–L87` | `(modal_text: str, expected_symbol: s...)` | `tuple[bool, str]` | Read-back verifies Step 2 `#confirmationPopup-8-1-1-1` DOM text before clicking Confirm Order. | `float`, `from_tradexpress_symbol`, `int`, `search` |
| `probe_cdp_tradexpress_session` | `L90–L117` | `(cdp_url: str='http://127.0.0.1:9222...)` | `dict[str, Any]` | Read-only check whether local Edge/Chrome CDP exposes an authenticated itrade.lbsbd.com tab. | `AsyncClient`, `get`, `isinstance`, `json` |


---

### 📄 [`backend/adapters/tradexpress/passive_feed.py`](/backend/adapters/tradexpress/passive_feed.py)

#### Classes & Methods

| Class | Line Range | Inherits | Docstring / Purpose | Methods Count |
| :--- | :--- | :--- | :--- | :--- |
| `AccountSummary` | `L49–L77` | `object` | Live account balance telemetry from TradeXpress Account Summary tab. | 1 |
| `TradeXpressPassiveFeed` | `L346–L1061` | `MarketFeedAdapter` | Thread-safe in-memory cache and feed adapter for TradeXpress passive market data. | 37 |


**Methods in `AccountSummary`:**

| Method | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `to_dict` | `L64–L77` | `(self...)` | `dict[str, Any]` | — | `float` |


**Methods in `TradeXpressPassiveFeed`:**

| Method | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `__init__` | `L349–L383` | `(self, database: Database | None=Non...)` | `None` | — | `AccountSummary`, `Path`, `RLock`, `_load_mirror_cache` |
| `_can_persist_mirror_cache` | `L385–L389` | `(self...)` | `bool` | — | `endswith`, `getattr`, `getenv`, `replace` |
| `_save_mirror_cache` | `L391–L410` | `(self...)` | `None` | — | `_can_persist_mirror_cache`, `debug`, `dict`, `dumps` |
| `_load_mirror_cache` | `L412–L432` | `(self...)` | `None` | — | `_can_persist_mirror_cache`, `debug`, `exists`, `get` |
| `update_broker_order_list` | `L434–L459` | `(self, orders: list[dict[str, Any]]...)` | `None` | — | `_save_mirror_cache`, `append`, `float`, `from_tradexpress_symbol` |
| `get_broker_order_list` | `L461–L463` | `(self...)` | `list[dict[str, Any]]` | — | `list` |
| `update_order_ticket_depth` | `L465–L468` | `(self, symbol: str, depth_data: dict...)` | `None` | — | `from_tradexpress_symbol` |
| `get_order_ticket_depth` | `L470–L473` | `(self, symbol: str...)` | `dict[str, Any] | None` | — | `from_tradexpress_symbol`, `get` |
| `update_market_index` | `L475–L481` | `(self, index_data: dict[str, Any]...)` | `None` | — | `dict`, `items` |
| `get_market_index` | `L483–L485` | `(self...)` | `dict[str, Any]` | — | `dict` |
| `set_cdp_connected` | `L487–L489` | `(self, connected: bool...)` | `None` | — | — |
| `update_ingest_telemetry` | `L491–L507` | `(self, source: str, dse_status: str=...)` | `None` | — | `time`, `utc_now_iso` |
| `is_bridge_connected` | `L509–L514` | `(self, now_utc: float | None=None...)` | `bool` | — | `time` |
| `is_extension_execution_ready` | `L516–L524` | `(self, now_utc: float | None=None...)` | `bool` | True when the Edge Passive Mirror Extension is actively heartbeating to localhost. | `str`, `time`, `upper` |
| `enqueue_extension_order` | `L526–L559` | `(self, symbol: str, tradexpress_symb...)` | `tuple[str, threading.Event]` | Queues a confirmed 2-step order command for the connected Edge Extension. | `Event`, `float`, `get`, `int` |
| `has_pending_extension_order` | `L561–L567` | `(self...)` | `bool` | — | `any`, `float`, `get`, `time` |
| `claim_pending_extension_order` | `L569–L577` | `(self...)` | `dict[str, Any] | None` | — | `dict`, `float`, `get`, `sorted` |
| `complete_extension_order` | `L579–L587` | `(self, command_id: str, result: dict...)` | `bool` | — | `dict`, `get`, `set` |
| `get_extension_order_result` | `L589–L594` | `(self, command_id: str...)` | `dict[str, Any] | None` | — | `pop` |
| `get_telemetry` | `L596–L613` | `(self...)` | `dict[str, Any]` | — | `is_bridge_connected`, `len` |
| `record_net_tap_events` | `L615–L685` | `(self, events: list[dict[str, Any]]...)` | `dict[str, Any]` | Ingests a batch of passive network tap events, updates stats, and logs to JSONL. | `_try_extract_oms_telemetry`, `add`, `append`, `debug` |
| `_format_dhaka_ltt` | `L687–L698` | `(self, raw_hhmmss: Any...)` | `str` | Converts DirectFN UTC HHMMSS (e.g. '070544') to Dhaka BST HH:MM:SS. | `int`, `len`, `str`, `sub` |
| `_merge_quote` | `L700–L737` | `(self, existing: MarketQuote | None,...)` | `MarketQuote` | Non-destructively merges a newer MarketQuote onto existing cached telemetry. | `MarketQuote` |
| `_try_extract_oms_telemetry` | `L739–L923` | `(self, ev: dict[str, Any], endpoint:...)` | `None` | Passively decodes DSE quotes, index breadth, holdings, balances, and orders from WS/XHR frames. | `AccountSummary`, `Decimal`, `MarketQuote`, `_format_dhaka_ltt` |
| `get_net_tap_summary` | `L925–L936` | `(self...)` | `dict[str, Any]` | — | `len`, `list`, `sorted` |
| `update_tab_timestamp` | `L938–L940` | `(self, tab: str, timestamp: float | ...)` | `None` | — | `lower`, `time` |
| `update_quotes` | `L942–L970` | `(self, quotes: list[MarketQuote]...)` | `None` | — | `_merge_quote`, `append`, `float`, `get` |
| `get_intraday_series` | `L972–L975` | `(self, symbol: str...)` | `list[dict[str, Any]]` | — | `from_tradexpress_symbol`, `get`, `list` |
| `update_holdings` | `L977–L981` | `(self, holdings: list[PortfolioHoldi...)` | `None` | — | `_save_mirror_cache` |
| `update_account_summary` | `L983–L991` | `(self, summary: AccountSummary...)` | `None` | — | `_save_mirror_cache` |
| `get_account_summary` | `L993–L995` | `(self...)` | `AccountSummary` | — | — |
| `get_all_holdings` | `L997–L999` | `(self...)` | `dict[str, PortfolioHolding]` | — | `dict` |
| `get_all_quotes` | `L1001–L1003` | `(self...)` | `dict[str, MarketQuote]` | — | `dict` |
| `get_cached_quote` | `L1005–L1008` | `(self, symbol: str...)` | `MarketQuote | None` | — | `from_tradexpress_symbol`, `get` |
| `get_quote` | `L1010–L1043` | `(self, symbol: str...)` | `MarketQuote | None` | — | `Decimal`, `MarketQuote`, `from_tradexpress_symbol`, `get` |
| `get_quotes` | `L1045–L1051` | `(self, symbols: list[str]...)` | `dict[str, MarketQuote]` | — | `get_quote` |
| `get_health_and_guidance` | `L1053–L1061` | `(self, now_utc: float | None=None...)` | `dict[str, Any]` | — | `get_feed_health_and_guidance`, `is_bridge_connected` |


#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `parse_ember_market_watch_rows` | `L80–L204` | `(rows: list[dict[str, Any]], existin...)` | `list[MarketQuote]` | Pure parser mapping Ember.js dataObj rows to MarketQuote instances. | `MarketQuote`, `_opt_dec`, `_opt_int`, `append` |
| `_opt_dec` | `L152–L158` | `(val: Any...)` | `Decimal | None` | — | `decimal`, `replace`, `str`, `strip` |
| `_opt_int` | `L160–L166` | `(val: Any...)` | `int` | — | `float`, `int`, `replace`, `str` |
| `parse_ember_portfolio_rows` | `L207–L250` | `(rows: list[dict[str, Any]]...)` | `list[PortfolioHolding]` | Pure parser mapping Ember.js portfolio rows to PortfolioHolding instances. | `PortfolioHolding`, `_dec_opt`, `append`, `decimal` |
| `_dec_opt` | `L225–L231` | `(v: Any...)` | `Decimal | None` | — | `decimal`, `replace`, `str`, `strip` |
| `parse_account_summary_dict` | `L253–L279` | `(data: dict[str, Any]...)` | `AccountSummary` | Parses raw Account Summary payload into an AccountSummary dataclass. | `AccountSummary`, `decimal`, `float`, `get` |
| `get_feed_health_and_guidance` | `L282–L343` | `(tab_timestamps: dict[str, float], c...)` | `dict[str, Any]` | Evaluates freshness of CDP/extension connection & each tab, generating operator guidance. | `all`, `append`, `get`, `round` |
| `cleanup_polluted_gsc_symbols` | `L1091–L1136` | `(session: Session...)` | `int` | Resets accidental non-GSC symbols to watchlist_category='ALL_DSE' and favorite=False. | `get`, `limit`, `list`, `scalar` |
| `get_global_passive_feed` | `L1139–L1146` | `(database: Database | None=None...)` | `TradeXpressPassiveFeed` | Singleton getter for the global passive market feed adapter. | `TradeXpressPassiveFeed` |
| `ingest_passive_snapshot` | `L1149–L1454` | `(db: Database, snapshot_payload: dic...)` | `dict[str, Any]` | Ingests passively sniffed snapshot payload into SQLite and in-memory feed. | `CompanyProfile`, `CustomRule`, `Decimal`, `add` |


---

### 📄 [`backend/adapters/tradexpress/shadow_simulator.py`](/backend/adapters/tradexpress/shadow_simulator.py)

#### Classes & Methods

| Class | Line Range | Inherits | Docstring / Purpose | Methods Count |
| :--- | :--- | :--- | :--- | :--- |
| `TradeXpressShadowSimulator` | `L61–L871` | `BrokerOrderExecutor` | Realistic limit order simulator executing against passive Level-2 order depth. | 9 |


**Methods in `TradeXpressShadowSimulator`:**

| Method | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `__init__` | `L64–L73` | `(self, database: Database, settings:...)` | `None` | — | `TradingCalendar`, `get_global_passive_feed` |
| `validate_order` | `L75–L120` | `(self, session: Session, *, symbol: ...)` | `tuple[bool, list[str]]` | Validates order against TradeXpress and DSE safety invariants. | `from_tradexpress_symbol`, `get`, `get_all_quotes`, `getattr` |
| `execute_order` | `L122–L139` | `(self, symbol: str, side: str, quant...)` | `dict[str, Any]` | BrokerOrderExecutor interface entry point. | `submit_shadow_order` |
| `submit_shadow_order` | `L141–L225` | `(self, *, symbol: str, side: str, qu...)` | `dict[str, Any]` | Submits an order into the shadow simulator with 2-step verification support. | `_execute_shadow_order_in_session`, `calculate_broker_fee_breakdown`, `float`, `from_tradexpress_symbol` |
| `_execute_shadow_order_in_session` | `L227–L466` | `(self, session: Session, clean_symbo...)` | `dict[str, Any]` | — | `Decimal`, `ShadowOrder`, `TradeLearningLog`, `_process_fill` |
| `_process_fill` | `L468–L739` | `(self, session: Session, state: Port...)` | `dict[str, Any]` | Executes fill accounting, tax lot adjustments, and trade logs. | `Decimal`, `ShadowOrder`, `TaxLot`, `TradeLearningLog` |
| `reconcile_queued_orders` | `L741–L816` | `(self, session: Session, quotes: dic...)` | `list[dict[str, Any]]` | Evaluates pending QUEUED orders against fresh quote depth and expires at session close. | `_process_fill`, `append`, `create_checkpoint`, `flush` |
| `cancel_order` | `L818–L834` | `(self, order_ref: str...)` | `dict[str, Any]` | Cancels a resting QUEUED shadow order. | `flush`, `scalar`, `select`, `where` |
| `get_orders` | `L836–L871` | `(self, portfolio_id: str='H9210_SHAD...)` | `list[dict[str, Any]]` | Retrieves shadow orders for cockpit display (mirroring TradeXpress Order List). | `desc`, `float`, `isoformat`, `limit` |


---

### 📄 [`backend/config.py`](/backend/config.py)

#### Classes & Methods

| Class | Line Range | Inherits | Docstring / Purpose | Methods Count |
| :--- | :--- | :--- | :--- | :--- |
| `Settings` | `L26–L144` | `object` | — | 5 |


**Methods in `Settings`:**

| Method | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `operator_phone` | `L60–L61` | `(self...)` | `str` | — | — |
| `stocknow_mobile` | `L64–L65` | `(self...)` | `str` | — | — |
| `stocknow_password` | `L68–L69` | `(self...)` | `str` | — | — |
| `__post_init__` | `L71–L95` | `(self...)` | `None` | — | `Decimal`, `ValueError`, `any`, `is_finite` |
| `from_env` | `L98–L144` | `(cls...)` | `Settings` | — | `Decimal`, `cls`, `float`, `fromisoformat` |


#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `utc_now_iso` | `L21–L22` | `(...)` | `str` | — | `isoformat`, `now` |
| `get_allowed_portfolios` | `L147–L164` | `(settings: Settings | None=None...)` | `tuple[str, ...]` | Returns the allowlist of authorized StockNow portfolio IDs: [LIVE, TEST]. | `append`, `from_env`, `getenv`, `strip` |
| `get_active_target_portfolio` | `L167–L183` | `(trading_mode: str, settings: Settin...)` | `str | None` | Returns the active portfolio ID based on current trading mode: | `from_env`, `getenv`, `strip` |
| `get_portfolio_name` | `L186–L204` | `(portfolio_id: str, settings: Settin...)` | `str` | Returns human-readable portfolio name for a given portfolio ID. | `getattr`, `getenv`, `str`, `strip` |
| `test_portfolio_configured` | `L207–L213` | `(settings: Settings | None=None...)` | `bool` | Returns True when a portfolio id is configured for testing (can be same as live). | `bool`, `getenv`, `strip` |


---

### 📄 [`backend/database.py`](/backend/database.py)

#### Classes & Methods

| Class | Line Range | Inherits | Docstring / Purpose | Methods Count |
| :--- | :--- | :--- | :--- | :--- |
| `Base` | `L38–L39` | `DeclarativeBase` | — | 0 |
| `PortfolioState` | `L42–L71` | `Base` | — | 0 |
| `CompanyProfile` | `L74–L98` | `Base` | — | 0 |
| `CustomRule` | `L101–L112` | `Base` | — | 0 |
| `TaxLot` | `L115–L142` | `Base` | — | 0 |
| `AutomationCycle` | `L145–L154` | `Base` | — | 0 |
| `TradeLog` | `L157–L184` | `Base` | — | 0 |
| `CanaryThesis` | `L187–L199` | `Base` | — | 0 |
| `KernelStateCheckpoint` | `L202–L212` | `Base` | — | 0 |
| `CycleRequestKey` | `L215–L218` | `Base` | — | 0 |
| `DecisionLog` | `L221–L231` | `Base` | — | 0 |
| `RuleAudit` | `L234–L242` | `Base` | — | 0 |
| `KernelAuditLog` | `L245–L256` | `Base` | — | 0 |
| `OrderIdempotencyKey` | `L259–L267` | `Base` | — | 0 |
| `ShadowOrder` | `L270–L291` | `Base` | — | 0 |
| `TradeLearningLog` | `L294–L313` | `Base` | — | 0 |
| `ChatBudget` | `L316–L319` | `Base` | — | 0 |
| `SystemHeartbeat` | `L322–L332` | `Base` | — | 0 |
| `PreflightCheckLog` | `L335–L343` | `Base` | — | 0 |
| `DailySummaryLog` | `L346–L361` | `Base` | — | 0 |
| `Database` | `L364–L544` | `object` | — | 5 |


**Methods in `Database`:**

| Method | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `__init__` | `L365–L385` | `(self, url: str...)` | — | — | `Path`, `RLock`, `ValueError`, `create_engine` |
| `configure_sqlite` | `L378–L383` | `(connection: Any, _record: Any...)` | `None` | — | `close`, `cursor`, `execute`, `listens_for` |
| `create_schema` | `L387–L523` | `(self...)` | `None` | — | `commit`, `connect`, `create_all`, `execute` |
| `read` | `L526–L533` | `(self...)` | — | — | `execute`, `rollback`, `sessions`, `text` |
| `write` | `L536–L544` | `(self...)` | — | — | `commit`, `execute`, `rollback`, `sessions` |


#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `portfolio_state` | `L547–L551` | `(session: Session...)` | `PortfolioState` | — | `RuntimeError`, `get` |


---

### 📄 [`backend/engine/__init__.py`](/backend/engine/__init__.py)

---

### 📄 [`backend/engine/agent_actions.py`](/backend/engine/agent_actions.py)

#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `emergency_quarantine_and_canary` | `L25–L136` | `(session: Session, state: PortfolioS...)` | `dict` | — | `CanaryThesis`, `Decimal`, `TradeLog`, `TradingCalendar` |
| `restore_quarantine` | `L139–L167` | `(session: Session, state: PortfolioS...)` | `dict` | — | `ValueError`, `flush`, `get`, `len` |
| `check_canary_theses` | `L170–L200` | `(session: Session, state: PortfolioS...)` | `list[dict]` | — | `Decimal`, `append`, `float`, `flush` |
| `execute_agentic_buy` | `L203–L295` | `(session: Session, state: PortfolioS...)` | `dict` | — | `Decimal`, `TaxLot`, `TradeLog`, `TradingCalendar` |
| `execute_agentic_sell` | `L298–L408` | `(session: Session, state: PortfolioS...)` | `dict` | — | `Decimal`, `TradeLog`, `TradingCalendar`, `ValueError` |
| `cycle_key` | `L411–L412` | `(state: PortfolioState...)` | `str` | — | — |


---

### 📄 [`backend/engine/auto_trader.py`](/backend/engine/auto_trader.py)

#### Classes & Methods

| Class | Line Range | Inherits | Docstring / Purpose | Methods Count |
| :--- | :--- | :--- | :--- | :--- |
| `AutomationPaused` | `L39–L40` | `ValueError` | — | 0 |
| `CycleResult` | `L57–L62` | `dict` | Dictionary subclass that equals [] when trades are empty, ensuring backward compatibility with tests asserting trades == []. | 1 |
| `AutoTrader` | `L65–L931` | `object` | — | 8 |


**Methods in `CycleResult`:**

| Method | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `__eq__` | `L59–L62` | `(self, other...)` | — | — | `__eq__`, `get`, `isinstance`, `super` |


**Methods in `AutoTrader`:**

| Method | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `__init__` | `L66–L70` | `(self, database: Database, settings:...)` | — | — | `StockNowAdapter`, `TradingCalendar` |
| `run_cycle` | `L72–L82` | `(self, request_id: str | None=None, ...)` | `dict` | — | `_run_cycle_internal`, `acquire_trading_lock`, `write` |
| `_dispatch_order` | `L84–L177` | `(self, symbol: str, side: str, quant...)` | `dict | None` | — | `Decimal`, `RuntimeError`, `ThreadPoolExecutor`, `TradeXpressLiveExecutor` |
| `_run_cycle_internal` | `L179–L883` | `(self, session: Session, request_id:...)` | `dict` | — | `AutomationCycle`, `CycleRequestKey`, `CycleResult`, `Decimal` |
| `record` | `L387–L403` | `(symbol: str, action: str, reason: s...)` | — | — | `DecisionLog`, `add`, `append`, `startswith` |
| `buy_priority` | `L598–L604` | `(comp: CompanyProfile...)` | `tuple[int, str]` | — | `getattr` |
| `_trade_result` | `L886–L892` | `(trade: TradeLog, action: str...)` | `dict` | — | `float` |
| `advance_demo` | `L894–L931` | `(self, scenario: str...)` | `dict` | — | `Decimal`, `ValueError`, `add_sessions`, `assert_ledger` |


#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `default_custom_rule` | `L43–L54` | `(symbol: str...)` | `CustomRule` | — | `CustomRule`, `Decimal` |


---

### 📄 [`backend/engine/checkpoint.py`](/backend/engine/checkpoint.py)

#### Classes & Methods

| Class | Line Range | Inherits | Docstring / Purpose | Methods Count |
| :--- | :--- | :--- | :--- | :--- |
| `CheckpointManager` | `L25–L198` | `object` | Manages transactional state checkpoints and atomic rollback restoration. | 2 |


**Methods in `CheckpointManager`:**

| Method | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `create_checkpoint` | `L29–L86` | `(session: Session, state: PortfolioS...)` | `KernelStateCheckpoint` | — | `KernelStateCheckpoint`, `add`, `flush`, `get` |
| `rollback_last` | `L89–L198` | `(session: Session, state: PortfolioS...)` | `dict[str, Any]` | — | `TaxLot`, `TradeLog`, `ValueError`, `add` |


---

### 📄 [`backend/engine/circuit_breaker.py`](/backend/engine/circuit_breaker.py)

#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `record_circuit_failure` | `L29–L122` | `(db: Database, settings: Settings, f...)` | `bool` | Record an operational failure and trip the circuit breaker if thresholds are met. | `DecisionLog`, `KernelAuditLog`, `add`, `error` |
| `record_circuit_success` | `L125–L130` | `(db: Database...)` | `None` | Resets consecutive failure count on successful execution/cycle. | `portfolio_state`, `write` |
| `reset_circuit_breaker` | `L133–L175` | `(db: Database, settings: Settings | ...)` | `dict[str, Any]` | Manually resets the tripped circuit breaker. | `KernelAuditLog`, `add`, `hasattr`, `portfolio_state` |
| `is_circuit_breaker_tripped` | `L178–L182` | `(db: Database...)` | `tuple[bool, str | None]` | Checks whether the circuit breaker is currently tripped. | `bool`, `portfolio_state`, `read` |


---

### 📄 [`backend/engine/curve_analyzer.py`](/backend/engine/curve_analyzer.py)

#### Classes & Methods

| Class | Line Range | Inherits | Docstring / Purpose | Methods Count |
| :--- | :--- | :--- | :--- | :--- |
| `CurveAnalysis` | `L15–L31` | `object` | — | 1 |


**Methods in `CurveAnalysis`:**

| Method | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `to_dict` | `L27–L31` | `(self...)` | `dict[str, Any]` | — | `float`, `isinstance`, `items` |


#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `analyze_curve` | `L34–L117` | `(history: list[dict[str, str]], *, a...)` | `CurveAnalysis` | — | `CurveAnalysis`, `Decimal`, `ValueError`, `abs` |


---

### 📄 [`backend/engine/decision_advisor.py`](/backend/engine/decision_advisor.py)

#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `_tier_label` | `L26–L31` | `(cat: str...)` | `str` | — | — |
| `_clamp_limit` | `L34–L40` | `(val: Decimal, min_limit: Decimal | ...)` | `Decimal` | — | — |
| `analyze_market_decisions` | `L43–L293` | `(session: Session, settings: Setting...)` | `dict[str, Any]` | Produces deterministic BUY / SELL / WAIT / BLOCKED / NO_HISTORY decision table. | `Decimal`, `_clamp_limit`, `_tier_label`, `all` |


---

### 📄 [`backend/engine/heartbeat.py`](/backend/engine/heartbeat.py)

#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `record_system_heartbeat` | `L37–L62` | `(db: Database, settings: Settings | ...)` | `SystemHeartbeat` | Records a single 1-minute system heartbeat to SQLite and prunes entries older than 7 days. | `SystemHeartbeat`, `add`, `delete`, `execute` |
| `check_dead_man_switch` | `L65–L120` | `(db: Database, settings: Settings, n...)` | `bool` | Checks if the heartbeat is stale (>120s) during DSE market hours. | `desc`, `fromisoformat`, `is_dse_market_open`, `limit` |
| `send_daily_summary_if_due` | `L123–L234` | `(db: Database, settings: Settings, n...)` | `bool` | Generates and sends the 14:45 Asia/Dhaka daily session summary to Telegram and logs to SQLite. | `DailySummaryLog`, `Decimal`, `TradingCalendar`, `abs` |


---

### 📄 [`backend/engine/money.py`](/backend/engine/money.py)

#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `decimal` | `L11–L12` | `(value: object...)` | `Decimal` | — | `Decimal`, `isinstance`, `str` |
| `money` | `L15–L16` | `(value: Decimal...)` | `Decimal` | — | `quantize` |
| `price` | `L19–L20` | `(value: Decimal...)` | `Decimal` | — | `quantize` |
| `whole_shares` | `L23–L24` | `(value: Decimal...)` | `int` | — | `int`, `to_integral_value` |
| `purchase_amount` | `L27–L30` | `(quantity: int, unit_price: Decimal,...)` | `tuple[Decimal, Decimal]` | — | `money` |
| `sale_amount` | `L33–L36` | `(quantity: int, unit_price: Decimal,...)` | `tuple[Decimal, Decimal]` | — | `money` |
| `allocated_basis` | `L39–L44` | `(remaining_basis: Decimal, remaining...)` | `Decimal` | — | `ValueError`, `money` |
| `calculate_broker_fee_breakdown` | `L47–L68` | `(gross_amount: Decimal, *, commissio...)` | `dict[str, Decimal]` | Calculate exact gross, broker commission, VAT on commission, and exchange fees. | `Decimal`, `money`, `quantize` |
| `round_trip_breakeven_price` | `L71–L85` | `(buy_price: Decimal, *, buy_fee_rate...)` | `Decimal` | Computes exact minimum gross sell price required for net_profit >= 0 after both fees. | `Decimal`, `ValueError`, `money` |


---

### 📄 [`backend/engine/preflight_service.py`](/backend/engine/preflight_service.py)

#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `are_caps_set` | `L23–L40` | `(db: Database...)` | `bool` | Check whether all risk caps are configured and greater than zero. | `getattr`, `portfolio_state`, `read` |
| `has_passing_preflight_within_24h` | `L43–L57` | `(db: Database...)` | `bool` | Verifies if a passing preflight check was logged within the last 24 hours. | `desc`, `isoformat`, `limit`, `now` |
| `record_preflight_result` | `L60–L91` | `(db: Database, all_passed: bool, che...)` | `dict[str, Any]` | Records a preflight verification result into the preflight_check_logs table. | `PreflightCheckLog`, `add`, `flush`, `get` |
| `run_cockpit_preflight` | `L94–L119` | `(db: Database, settings: Settings, a...)` | `dict[str, Any]` | Executes the preflight check suite and persists the audit log. | `are_caps_set`, `bool`, `portfolio_state`, `read` |


---

### 📄 [`backend/engine/price_guard.py`](/backend/engine/price_guard.py)

#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `set_market_quote` | `L12–L25` | `(symbol: str, ltp: float | Decimal |...)` | `None` | Explicitly register an in-memory market quote for tests or runtime hooks. | `float`, `strip`, `upper` |
| `get_market_quote` | `L28–L55` | `(symbol: str, comp: Any=None...)` | `dict[str, Any] | None` | Retrieves cached live market quote for symbol. | `float`, `get`, `getattr`, `startswith` |
| `clear_market_quotes` | `L58–L60` | `(...)` | `None` | Clears in-memory market quotes registry. | `clear` |
| `check_price_sanity` | `L63–L121` | `(price: float | Decimal | int | str ...)` | `tuple[bool, str]` | Validates order price against market LTP and day range. | `abs`, `float` |


---

### 📄 [`backend/engine/scheduler.py`](/backend/engine/scheduler.py)

#### Classes & Methods

| Class | Line Range | Inherits | Docstring / Purpose | Methods Count |
| :--- | :--- | :--- | :--- | :--- |
| `DSEMarketScheduler` | `L91–L346` | `object` | Async background scheduler enforcing DSE market hours and periodic trading cycles. | 8 |


**Methods in `DSEMarketScheduler`:**

| Method | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `__init__` | `L94–L116` | `(self, database: Database, settings:...)` | — | — | `AutoTrader`, `hasattr` |
| `get_status` | `L118–L139` | `(self...)` | `dict[str, Any]` | Returns scheduler operational status, telemetry, and DSE market gate. | `getattr`, `is_dse_market_open`, `portfolio_state`, `read` |
| `run_scheduled_tick` | `L141–L241` | `(self, force: bool=False...)` | `dict[str, Any]` | Executes a single scheduler tick, enforcing gate & automation state unless force=True. | `DecisionLog`, `TradeXpressShadowSimulator`, `add`, `build_snapshot` |
| `run_scheduled_tick_sync` | `L243–L295` | `(self, force: bool=False, session: A...)` | `dict[str, Any]` | Synchronous version of tick execution (e.g. for Hermes chat turn). | `build_snapshot`, `debug`, `getattr`, `info` |
| `start` | `L297–L310` | `(self...)` | `dict[str, Any]` | Starts background periodic polling loop idempotently. | `_loop`, `cancel`, `create_task`, `done` |
| `stop_sync` | `L312–L320` | `(self...)` | `dict[str, Any]` | Stops background periodic polling loop gracefully (sync). | `cancel`, `done`, `get_status` |
| `stop` | `L322–L324` | `(self...)` | `dict[str, Any]` | Stops background periodic polling loop gracefully. | `stop_sync` |
| `_loop` | `L326–L346` | `(self...)` | `None` | Background periodic execution loop respecting configured polling interval. | `error`, `getattr`, `info`, `max` |


#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `get_active_scheduler` | `L30–L32` | `(...)` | `DSEMarketScheduler | None` | Returns the globally active scheduler singleton instance if registered. | — |
| `is_dse_market_open` | `L35–L88` | `(now_dhaka: datetime | None=None, se...)` | `dict[str, Any]` | Evaluates whether DSE is currently open for trading in Asia/Dhaka time. | `Settings`, `TradingCalendar`, `astimezone`, `date` |


---

### 📄 [`backend/engine/sequential_seller.py`](/backend/engine/sequential_seller.py)

#### Classes & Methods

| Class | Line Range | Inherits | Docstring / Purpose | Methods Count |
| :--- | :--- | :--- | :--- | :--- |
| `SellState` | `L13–L21` | `object` | — | 0 |
| `SellPlan` | `L25–L34` | `object` | — | 0 |


#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `plan_sale` | `L37–L141` | `(state: SellState, *, current_price:...)` | `SellPlan` | — | `Decimal`, `SellPlan`, `ValueError`, `allocated_basis` |


---

### 📄 [`backend/engine/signals.py`](/backend/engine/signals.py)

#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `assess_company` | `L15–L45` | `(company: CompanyProfile, rule: Cust...)` | `tuple[CurveAnalysis, DemoQuote | None]` | — | `CurveAnalysis`, `analyze_curve`, `decimal`, `lower` |


---

### 📄 [`backend/engine/t2_ledger.py`](/backend/engine/t2_ledger.py)

#### Classes & Methods

| Class | Line Range | Inherits | Docstring / Purpose | Methods Count |
| :--- | :--- | :--- | :--- | :--- |
| `TradingCalendar` | `L19–L51` | `object` | — | 5 |
| `BucketBalance` | `L55–L63` | `object` | — | 0 |


**Methods in `TradingCalendar`:**

| Method | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `is_session` | `L23–L24` | `(self, day: date...)` | `bool` | — | `weekday` |
| `on_or_before` | `L26–L29` | `(self, day: date...)` | `date` | — | `is_session`, `timedelta` |
| `add_sessions` | `L31–L37` | `(self, day: date, count: int...)` | `date` | — | `abs`, `is_session`, `range`, `timedelta` |
| `session_distance` | `L39–L46` | `(self, start: date, end: date...)` | `int` | — | `int`, `is_session`, `session_distance`, `timedelta` |
| `bucket_for` | `L48–L51` | `(self, day: date...)` | `str` | — | `ValueError`, `is_session`, `session_distance` |


#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `bucket_balances` | `L66–L116` | `(session: Session, state: PortfolioS...)` | `dict[str, BucketBalance]` | — | `BucketBalance`, `RuntimeError`, `all`, `distinct` |
| `assert_ledger` | `L119–L144` | `(session: Session, state: PortfolioS...)` | `None` | Book assets must equal initial capital plus realized P/L, to the paisa. | `RuntimeError`, `all`, `bucket_balances`, `distinct` |


---

### 📄 [`backend/engine/telegram_bot.py`](/backend/engine/telegram_bot.py)

#### Classes & Methods

| Class | Line Range | Inherits | Docstring / Purpose | Methods Count |
| :--- | :--- | :--- | :--- | :--- |
| `TelegramBotDaemon` | `L186–L247` | `object` | Long-polling daemon listening for operator Telegram commands. | 4 |


**Methods in `TelegramBotDaemon`:**

| Method | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `__init__` | `L189–L194` | `(self, db: Database, settings: Setti...)` | `None` | — | — |
| `start` | `L196–L205` | `(self...)` | `None` | — | `_poll_loop`, `create_task`, `debug`, `getattr` |
| `stop` | `L207–L211` | `(self...)` | `None` | — | `cancel`, `done`, `info` |
| `_poll_loop` | `L213–L247` | `(self...)` | `None` | — | `AsyncClient`, `debug`, `get`, `getattr` |


#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `send_telegram_alert` | `L29–L54` | `(text: str, settings: Settings | Non...)` | `bool` | Dispatches a message to the configured Telegram chat. | `AsyncClient`, `getattr`, `getenv`, `post` |
| `send_telegram_alert_sync` | `L57–L74` | `(text: str, settings: Settings | Non...)` | `bool` | Synchronous wrapper for sending Telegram alerts. | `ThreadPoolExecutor`, `get_running_loop`, `is_running`, `result` |
| `handle_telegram_command` | `L77–L183` | `(command: str, db: Database, setting...)` | `str` | Executes a text command received from Telegram operator and returns response text. | `KernelAuditLog`, `add`, `float`, `getattr` |


---

### 📄 [`backend/engine/trading_lock.py`](/backend/engine/trading_lock.py)

#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `acquire_trading_lock` | `L21–L30` | `(timeout: float=30.0...)` | `Generator[None, None, None]` | Acquires the single-writer trading lock with timeout protection. | `RuntimeError`, `acquire`, `error`, `release` |


---

### 📄 [`backend/hermes_bridge.py`](/backend/hermes_bridge.py)

#### Classes & Methods

| Class | Line Range | Inherits | Docstring / Purpose | Methods Count |
| :--- | :--- | :--- | :--- | :--- |
| `BridgeChatRequest` | `L76–L79` | `BaseModel` | — | 0 |


#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `get_hermes_dir` | `L28–L47` | `(profile: str='hummingbird'...)` | `Path` | Returns the Hermes profile directory (hummingbird profile if available, else hermes home). | `Path`, `exists`, `get`, `home` |
| `get_hermes_bin` | `L50–L60` | `(...)` | `str` | Returns path to the hermes executable, preferring vendor/hermes-agent editable in .venv. | `Path`, `exists`, `get`, `str` |
| `get_hermes_cmd` | `L63–L73` | `(...)` | `list[str]` | Returns command arguments for Hermes CLI, preferring python -m to bypass Windows AppControl (WinError 4551). | `exists`, `get_hermes_bin`, `run`, `str` |
| `stream_hermes_chat` | `L82–L148` | `(message: str, session_id: Optional[...)` | `AsyncGenerator[str, None]` | Streams SSE events from running Hermes gateway API server. | `AsyncClient`, `aiter_lines`, `append`, `aread` |
| `read_hermes_state` | `L151–L316` | `(...)` | `dict[str, Any]` | Reads skills, memory (USER.md / MEMORY.md), active model, and cron jobs from Hermes. | `Path`, `_extract_skill_meta`, `_get_bundled_skill_names`, `any` |
| `_extract_skill_meta` | `L319–L336` | `(path: Path...)` | `dict[str, Any]` | Extracts frontmatter metadata from a SKILL.md file. | `get`, `isinstance`, `len`, `read_text` |
| `_get_bundled_skill_names` | `L339–L375` | `(skills_root: Path | None=None...)` | `set[str]` | Resolves names of bundled Hermes skills via hidden manifest or vendor directory. | `add`, `append`, `exists`, `get_hermes_dir` |
| `run_hermes_cron_cmd` | `L378–L389` | `(*args: str...)` | `dict[str, Any]` | Runs a hermes cron sub-command synchronously on the hummingbird profile. | `get_hermes_cmd`, `run`, `str`, `strip` |
| `build_hermes_bridge_router` | `L392–L439` | `(database: Any=None, settings: Any=N...)` | `APIRouter` | Builds and returns the Hermes bridge router. | `APIRouter` |
| `bridge_chat` | `L397–L407` | `(body: BridgeChatRequest...)` | — | Streaming chat endpoint proxying to running Hermes. | `StreamingResponse`, `post`, `stream_hermes_chat` |
| `bridge_state` | `L411–L413` | `(...)` | — | Returns active model, skills, memory preview, and cron jobs directly from Hermes. | `get`, `read_hermes_state` |
| `bridge_cron_pause` | `L416–L421` | `(job_id: str...)` | — | Pauses a scheduled Hermes cron job. | `HTTPException`, `get`, `post`, `run_hermes_cron_cmd` |
| `bridge_cron_resume` | `L424–L429` | `(job_id: str...)` | — | Resumes a paused Hermes cron job. | `HTTPException`, `get`, `post`, `run_hermes_cron_cmd` |
| `bridge_cron_delete` | `L432–L437` | `(job_id: str...)` | — | Deletes a scheduled Hermes cron job. | `HTTPException`, `delete`, `get`, `run_hermes_cron_cmd` |


---

### 📄 [`backend/kernel_api.py`](/backend/kernel_api.py)

#### Classes & Methods

| Class | Line Range | Inherits | Docstring / Purpose | Methods Count |
| :--- | :--- | :--- | :--- | :--- |
| `SetTierRequest` | `L357–L359` | `BaseModel` | — | 0 |
| `SetAllocationRequest` | `L417–L420` | `BaseModel` | — | 0 |
| `QuarantineRequest` | `L486–L489` | `BaseModel` | — | 0 |
| `SyncRequest` | `L585–L587` | `BaseModel` | — | 0 |
| `OrderRequest` | `L777–L794` | `BaseModel` | — | 1 |
| `SetTradingModeRequest` | `L1549–L1551` | `BaseModel` | — | 0 |
| `SetAutomationConfigRequest` | `L1613–L1617` | `BaseModel` | — | 0 |
| `KernelHandoffRequest` | `L1717–L1718` | `BaseModel` | — | 0 |
| `SchedulerActionRequest` | `L1797–L1798` | `BaseModel` | — | 0 |
| `RunCycleRequest` | `L1870–L1872` | `BaseModel` | — | 0 |
| `StockNowSessionActionRequest` | `L1920–L1922` | `BaseModel` | — | 0 |
| `CapsUpdateRequest` | `L2004–L2010` | `BaseModel` | — | 0 |


**Methods in `OrderRequest`:**

| Method | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `handle_confirm_alias` | `L790–L794` | `(cls, data: Any...)` | `Any` | — | `isinstance`, `model_validator` |


#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `get_broadcaster` | `L74–L78` | `(request: Request | None=None...)` | `Any` | Resolve global or request broadcaster instance. | `hasattr` |
| `clear_order_idempotency_cache` | `L81–L84` | `(...)` | `None` | Clear order idempotency cache and preview tokens (for tests). | `clear` |
| `verify_kernel_auth` | `L87–L114` | `(request: Request, x_kernel_token: s...)` | `None` | Enforces 127.0.0.1 localhost binding and X-Kernel-Token / Bearer authentication. | `HTTPException`, `Header`, `getenv`, `replace` |
| `get_db` | `L117–L122` | `(request: Request...)` | `Database` | Extract database from app state or fallback to default. | `Database`, `get_settings`, `hasattr` |
| `get_settings` | `L125–L129` | `(request: Request...)` | `Settings` | Extract settings from app state or fallback to default. | `from_env`, `hasattr` |
| `get_stocknow_client` | `L132–L139` | `(request: Request...)` | `Any | None` | Extract live StockNow Playwright client if attached. | `get_active_scheduler`, `getattr`, `hasattr` |
| `get_portfolio` | `L151–L158` | `(request: Request, db: Database=Depe...)` | `dict[str, Any]` | Returns full portfolio snapshot with holdings, cash, and rolling buckets. | `Depends`, `get`, `read`, `snapshot_from_session` |
| `get_watchlist` | `L162–L217` | `(tier: str | None=Query(None, descri...)` | `list[dict[str, Any]]` | Returns watchlist companies, optionally filtered by tier, with live microstructure. | `Decimal`, `Depends`, `Query`, `append` |
| `get_curve` | `L221–L289` | `(symbol: str, db: Database=Depends(g...)` | `dict[str, Any]` | Returns price curve analysis, support floor, resistance ceiling, and sparkline points. | `Decimal`, `Depends`, `HTTPException`, `analyze_curve` |
| `get_market_open` | `L293–L295` | `(settings: Settings=Depends(get_sett...)` | `dict[str, Any]` | Returns real DSE trading hours and session status in Asia/Dhaka time. | `Depends`, `get`, `is_dse_market_open` |
| `get_canaries` | `L299–L317` | `(db: Database=Depends(get_db)...)` | `list[dict[str, Any]]` | Returns active and past 10% canary probe theses. | `Depends`, `desc`, `float`, `get` |
| `get_lots` | `L321–L349` | `(symbol: str | None=Query(None, desc...)` | `list[dict[str, Any]]` | Returns T+2 rolling tax lots with maturity status. | `Depends`, `Query`, `float`, `get` |
| `post_tier` | `L363–L414` | `(body: SetTierRequest, db: Database=...)` | `dict[str, Any]` | Updates a company's watchlist tier (GSC, GSC_L1, GSC_L2). | `Depends`, `HTTPException`, `KernelAuditLog`, `RuleAudit` |
| `post_allocation` | `L424–L483` | `(body: SetAllocationRequest, db: Dat...)` | `dict[str, Any]` | Updates buying allocation percentage for a company rule. | `Depends`, `HTTPException`, `KernelAuditLog`, `RuleAudit` |
| `post_quarantine` | `L493–L544` | `(body: QuarantineRequest, db: Databa...)` | `dict[str, Any]` | Places stock in 90% profit-lock + 10% canary quarantine, or restores it. | `Depends`, `HTTPException`, `KernelAuditLog`, `add` |
| `post_canary_evaluate` | `L548–L582` | `(db: Database=Depends(get_db)...)` | `dict[str, Any]` | Evaluates observing canary probe theses against recent price movements. | `Depends`, `KernelAuditLog`, `add`, `check_canary_theses` |
| `post_sync` | `L591–L682` | `(body: SyncRequest, db: Database=Dep...)` | `dict[str, Any]` | Syncs market prices, all-shares board, or virtual portfolio holdings. | `Depends`, `HTTPException`, `KernelAuditLog`, `add` |
| `_compute_order_reconcile_and_drift` | `L685–L745` | `(session: Any, state: PortfolioState...)` | `dict[str, Any]` | Verifies local ledger integrity and compares holdings with StockNow to detect drift. | `abs`, `assert_ledger`, `bool`, `bucket_balances` |
| `_record_order_rejection` | `L748–L774` | `(session: Any, state: PortfolioState...)` | `None` | Records DecisionLog and KernelAuditLog for any rejected order. | `DecisionLog`, `KernelAuditLog`, `add`, `commit` |
| `post_order` | `L798–L1512` | `(body: OrderRequest, request: Reques...)` | `dict[str, Any]` | Submits a virtual BUY or SELL order enforcing T+2 maturity, strict no-loss, and 0.5% fees. | `Decimal`, `Depends`, `HTTPException`, `KernelAuditLog` |
| `post_rollback` | `L1516–L1541` | `(db: Database=Depends(get_db)...)` | `dict[str, Any]` | Rolls back the last state checkpoint atomically. | `Depends`, `HTTPException`, `KernelAuditLog`, `add` |
| `get_trading_mode` | `L1555–L1563` | `(db: Database=Depends(get_db)...)` | `dict[str, Any]` | Returns current trading mode (TEST_OFFHOURS or LIVE_HOURS). | `Depends`, `get`, `getattr`, `portfolio_state` |
| `post_trading_mode` | `L1567–L1610` | `(body: SetTradingModeRequest, db: Da...)` | `dict[str, Any]` | Sets trading mode to TEST_OFFHOURS or LIVE_HOURS with snapshot and audit log. | `Depends`, `HTTPException`, `KernelAuditLog`, `add` |
| `get_automation_config` | `L1621–L1630` | `(db: Database=Depends(get_db)...)` | `dict[str, Any]` | Returns master buy/sell automation switch, paused state, ingestion mode, and polling interval. | `Depends`, `bool`, `get`, `getattr` |
| `post_automation_config` | `L1634–L1714` | `(body: SetAutomationConfigRequest, d...)` | `dict[str, Any]` | Updates master automation switch, paused state, ingestion mode, or polling interval with snapshot & audit. | `Depends`, `HTTPException`, `KernelAuditLog`, `add` |
| `post_automation_handoff` | `L1722–L1774` | `(body: KernelHandoffRequest, db: Dat...)` | `dict[str, Any]` | Single-writer run mode handoff: finishes current cycle under lock, then switches mode. | `Depends`, `HTTPException`, `KernelAuditLog`, `acquire_trading_lock` |
| `post_reset_circuit_breaker` | `L1778–L1784` | `(db: Database=Depends(get_db), setti...)` | `dict[str, Any]` | Manually resets the tripped circuit breaker and clears consecutive failure count. | `Depends`, `post`, `reset_circuit_breaker` |
| `post_run_preflight` | `L1788–L1794` | `(db: Database=Depends(get_db), setti...)` | `dict[str, Any]` | Executes the preflight check suite and returns the readiness audit. | `Depends`, `post`, `run_cockpit_preflight` |
| `get_scheduler_status` | `L1802–L1813` | `(settings: Settings=Depends(get_sett...)` | `dict[str, Any]` | Returns current scheduler operational status and telemetry. | `Depends`, `get`, `get_active_scheduler`, `get_status` |
| `post_scheduler_control` | `L1817–L1867` | `(body: SchedulerActionRequest, db: D...)` | `dict[str, Any]` | Controls background market scheduler (start, stop, status). | `Depends`, `KernelAuditLog`, `add`, `create_checkpoint` |
| `post_run_cycle` | `L1876–L1917` | `(body: RunCycleRequest, db: Database...)` | `dict[str, Any]` | Executes an automation trading cycle via AutoTrader under the single-writer trading lock. | `AutoTrader`, `Depends`, `KernelAuditLog`, `acquire_trading_lock` |
| `post_stocknow_session` | `L1926–L2001` | `(body: StockNowSessionActionRequest,...)` | `dict[str, Any]` | Controls live StockNow session (launch, status, login, logout). | `Depends`, `KernelAuditLog`, `add`, `create_checkpoint` |
| `get_caps` | `L2014–L2047` | `(db: Database=Depends(get_db), setti...)` | `dict[str, Any]` | Fetch current risk limits, kill switch status, and today's usage scoped by active portfolio. | `Decimal`, `Depends`, `abs`, `all` |
| `set_caps` | `L2051–L2138` | `(body: CapsUpdateRequest, db: Databa...)` | `dict[str, Any]` | Update risk limits in the kernel. May only lower limits by itself; raising a limit requires confirmation. | `Decimal`, `Depends`, `HTTPException`, `KernelAuditLog` |
| `get_feed_status` | `L2142–L2172` | `(request: Request, db: Database=Depe...)` | — | Returns TradeXpress passive feed status, daemon metrics, and operator guidance for Hermes. | `Depends`, `float`, `get`, `get_account_summary` |
| `get_learning_summary` | `L2176–L2225` | `(tier: str | None=Query(None, descri...)` | — | Returns TradeLearningLog review metrics, win rate, and recent logs for Hermes self-learning. | `Depends`, `Query`, `desc`, `float` |
| `kernel_analyze_decisions` | `L2234–L2244` | `(db: Database=Depends(get_db), setti...)` | `dict[str, Any]` | Returns deterministic real-data BUY/SELL/WAIT/BLOCKED decision table for Hermes. | `Depends`, `analyze_market_decisions`, `get`, `get_global_passive_feed` |
| `build_kernel_router` | `L2247–L2257` | `(database: Database, settings: Setti...)` | `APIRouter` | Builds the configured kernel router for inclusion in main app. | — |
| `create_kernel_app` | `L2260–L2283` | `(database: Database | None=None, set...)` | `FastAPI` | Creates a standalone FastAPI service for the trading kernel binding 127.0.0.1. | `Database`, `FastAPI`, `Settings`, `create_schema` |


---

### 📄 [`backend/logging_config.py`](/backend/logging_config.py)

#### Classes & Methods

| Class | Line Range | Inherits | Docstring / Purpose | Methods Count |
| :--- | :--- | :--- | :--- | :--- |
| `SecretRedactingFilter` | `L54–L68` | `logging.Filter` | Logging filter that scrubs sensitive credentials from log records. | 1 |


**Methods in `SecretRedactingFilter`:**

| Method | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `filter` | `L57–L68` | `(self, record: logging.LogRecord...)` | `bool` | — | `isinstance`, `items`, `redact_secrets`, `str` |


#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `redact_secrets` | `L34–L51` | `(text: str...)` | `str` | Sanitize secrets, phones, tokens and credentials from string. | `isinstance`, `str`, `sub` |
| `setup_logging` | `L71–L120` | `(log_dir: Path | str | None=None, lo...)` | `logging.Logger` | Configure rotating file and console logging with secret redaction. | `Formatter`, `Path`, `RotatingFileHandler`, `SecretRedactingFilter` |


---

### 📄 [`backend/main.py`](/backend/main.py)

#### Classes & Methods

| Class | Line Range | Inherits | Docstring / Purpose | Methods Count |
| :--- | :--- | :--- | :--- | :--- |
| `PauseRequest` | `L69–L71` | `BaseModel` | — | 0 |
| `AutomationConfigRequest` | `L74–L80` | `BaseModel` | — | 0 |
| `HandoffRequest` | `L83–L86` | `BaseModel` | — | 0 |
| `KillRequest` | `L89–L92` | `BaseModel` | — | 0 |
| `AdvanceRequest` | `L95–L97` | `BaseModel` | — | 0 |
| `AllocationRequest` | `L100–L103` | `BaseModel` | — | 0 |
| `EventBroadcaster` | `L106–L123` | `object` | — | 4 |
| `DevStaticFiles` | `L826–L832` | `StaticFiles` | — | 1 |


**Methods in `EventBroadcaster`:**

| Method | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `__init__` | `L107–L108` | `(self...)` | — | — | `set` |
| `subscribe` | `L110–L113` | `(self...)` | `asyncio.Queue` | — | `Queue`, `add` |
| `unsubscribe` | `L115–L116` | `(self, queue: asyncio.Queue...)` | — | — | `discard` |
| `publish` | `L118–L123` | `(self, event_type: str, data: dict...)` | — | — | `list`, `put_nowait` |


**Methods in `DevStaticFiles`:**

| Method | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `get_response` | `L827–L832` | `(self, path: str, scope...)` | — | — | `get_response`, `super` |


#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `create_app` | `L126–L846` | `(settings: Settings | None=None, dat...)` | `FastAPI` | — | `AutoTrader`, `DSEMarketScheduler`, `Database`, `DevStaticFiles` |
| `lifespan` | `L135–L189` | `(_app: FastAPI...)` | — | — | `TelegramBotDaemon`, `_heartbeat_worker`, `cancel`, `cleanup_polluted_gsc_symbols` |
| `_heartbeat_worker` | `L153–L163` | `(...)` | — | — | `check_dead_man_switch`, `debug`, `record_system_heartbeat`, `send_daily_summary_if_due` |
| `validation_exception_handler` | `L204–L215` | `(_req: Request, exc: RequestValidati...)` | — | — | `JSONResponse`, `append`, `errors`, `exception_handler` |
| `http_exception_handler` | `L218–L238` | `(_req: Request, exc: StarletteHTTPEx...)` | — | — | `JSONResponse`, `exception_handler`, `get`, `getattr` |
| `unhandled_exception_handler` | `L241–L246` | `(_req: Request, exc: Exception...)` | — | — | `JSONResponse`, `exception`, `exception_handler`, `str` |
| `local_security` | `L249–L313` | `(request: Request, call_next...)` | — | — | `JSONResponse`, `call_next`, `compare_digest`, `encode` |
| `health` | `L316–L348` | `(...)` | — | — | `AsyncClient`, `bool`, `get`, `get_status` |
| `portfolio` | `L351–L352` | `(...)` | — | — | `build_snapshot`, `get` |
| `cycle` | `L355–L393` | `(idempotency_key: Annotated[UUID | N...)` | — | — | `HTTPException`, `Header`, `build_snapshot`, `extract_quotes_from_stocknow` |
| `quick_kill` | `L396–L428` | `(body: KillRequest | None=None...)` | — | — | `DecisionLog`, `add`, `build_snapshot`, `create_checkpoint` |
| `automation_handoff` | `L431–L488` | `(body: HandoffRequest...)` | — | — | `HTTPException`, `acquire_trading_lock`, `are_caps_set`, `build_snapshot` |
| `pause` | `L491–L498` | `(body: PauseRequest...)` | — | — | `portfolio_state`, `post`, `publish`, `write` |
| `automation_config` | `L501–L592` | `(body: AutomationConfigRequest...)` | — | — | `HTTPException`, `StockNowAdapter`, `_bg_onscreen_attach`, `are_caps_set` |
| `_bg_onscreen_attach` | `L559–L571` | `(...)` | — | — | `ensure_authenticated`, `extract_quotes_from_stocknow`, `getattr`, `launch` |
| `reset_circuit_breaker_endpoint` | `L595–L597` | `(...)` | — | — | `post`, `reset_circuit_breaker` |
| `get_circuit_breaker_status` | `L600–L609` | `(...)` | — | — | `bool`, `get`, `getattr`, `int` |
| `run_preflight_endpoint` | `L612–L614` | `(...)` | — | — | `post`, `run_cockpit_preflight` |
| `get_preflight_status` | `L617–L622` | `(...)` | — | — | `are_caps_set`, `get`, `has_passing_preflight_within_24h` |
| `get_caps_public` | `L625–L654` | `(...)` | — | — | `Decimal`, `abs`, `all`, `bool` |
| `set_caps_public` | `L657–L742` | `(body: CapsUpdateRequest...)` | — | — | `Decimal`, `HTTPException`, `KernelAuditLog`, `add` |
| `advance` | `L745–L756` | `(body: AdvanceRequest...)` | — | — | `Decimal`, `advance_demo`, `build_market_map_payload`, `get` |
| `market_map_endpoint` | `L759–L760` | `(...)` | — | — | `build_market_map_payload`, `get` |
| `allocation` | `L763–L786` | `(symbol: str, body: AllocationReques...)` | — | — | `HTTPException`, `RuleAudit`, `add`, `get` |
| `event_stream` | `L799–L824` | `(request: Request...)` | — | — | `StreamingResponse`, `generator`, `get`, `subscribe` |
| `generator` | `L802–L814` | `(...)` | — | — | `dumps`, `get`, `is_disconnected`, `unsubscribe` |
| `cockpit` | `L835–L843` | `(...)` | — | — | `FileResponse`, `get` |


---

### 📄 [`backend/market_map.py`](/backend/market_map.py)

#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `build_market_map_payload` | `L208–L279` | `(scenario_bias: Decimal=Decimal('0')...)` | `dict[str, Any]` | Builds hierarchical treemap data and sector gainer stats for the visualizer. | `Decimal`, `append`, `float`, `items` |


---

### 📄 [`backend/portfolio.py`](/backend/portfolio.py)

#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `generate_extended_history` | `L239–L291` | `(history: list[dict[str, str]], fund...)` | `dict[str, list[dict[str, Any]]]` | Generates 7d, 1m, 6m, 1y series for TradingView-style deep trend views. | `add_sessions`, `append`, `cos`, `float` |
| `default_custom_rule` | `L294–L305` | `(symbol: str...)` | `CustomRule` | — | `CustomRule`, `Decimal` |
| `rule_view` | `L308–L320` | `(rule: CustomRule...)` | `dict` | — | `Decimal`, `bool`, `decimal`, `float` |
| `trade_view` | `L323–L352` | `(trade: TradeLog...)` | `dict` | — | `float`, `getattr`, `isoformat` |
| `period_totals` | `L355–L370` | `(trades: list[TradeLog], start: date...)` | `dict` | — | `float`, `isoformat`, `len`, `sum` |
| `build_snapshot` | `L373–L375` | `(database: Database, settings: Setti...)` | `dict` | — | `read`, `snapshot_from_session` |
| `snapshot_from_session` | `L378–L931` | `(session: Session, settings: Setting...)` | `dict` | — | `CurveAnalysis`, `Decimal`, `SimpleNamespace`, `StockNowAdapter` |
| `normalized_watchlist` | `L934–L953` | `(companies: list[dict]...)` | `list[dict]` | Equal-weight normalized PRICE index, explicitly not portfolio performance. | `any`, `append`, `decimal`, `float` |


---

### 📄 [`backend/routes_auth_settings.py`](/backend/routes_auth_settings.py)

#### Classes & Methods

| Class | Line Range | Inherits | Docstring / Purpose | Methods Count |
| :--- | :--- | :--- | :--- | :--- |
| `LoginRequest` | `L21–L24` | `BaseModel` | — | 0 |
| `KeysSettingsRequest` | `L27–L39` | `BaseModel` | — | 0 |


#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `build_auth_settings_router` | `L46–L191` | `(database: Database, settings: Setti...)` | `APIRouter` | — | `APIRouter` |
| `login` | `L50–L64` | `(body: LoginRequest...)` | — | — | `HTTPException`, `add`, `post`, `uuid4` |
| `logout` | `L67–L71` | `(request: Request...)` | — | — | `discard`, `get`, `post`, `replace` |
| `auth_session` | `L74–L86` | `(request: Request...)` | — | — | `bool`, `get`, `replace`, `strip` |
| `get_api_keys` | `L89–L128` | `(...)` | — | — | `bool`, `get`, `getattr`, `getenv` |
| `mask_single` | `L90–L95` | `(s: str...)` | `str` | — | `len` |
| `mask` | `L97–L103` | `(s: str...)` | `str` | — | `join`, `len`, `mask_single`, `replace` |
| `update_api_keys` | `L131–L189` | `(body: KeysSettingsRequest...)` | — | — | `__setattr__`, `append`, `create_checkpoint`, `getattr` |


---

### 📄 [`backend/routes_hermes.py`](/backend/routes_hermes.py)

#### Classes & Methods

| Class | Line Range | Inherits | Docstring / Purpose | Methods Count |
| :--- | :--- | :--- | :--- | :--- |
| `CreateThreadRequest` | `L24–L26` | `BaseModel` | — | 0 |
| `SwitchModelRequest` | `L29–L32` | `BaseModel` | — | 0 |


#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `_read_env_key_values` | `L50–L90` | `(settings: Settings | None=None...)` | `dict[str, str]` | Reads configured API key values from env, settings, and .env files (never logged or returned). | `Path`, `append`, `exists`, `extend` |
| `_read_configured_env_keys` | `L93–L95` | `(...)` | `set[str]` | Returns names of non-empty API key env vars from process env and .env files (never values). | `_read_env_key_values`, `keys`, `set` |
| `_probe_provider_live` | `L98–L156` | `(provider: str, env_values: dict[str...)` | `tuple[bool, str, set[str] | None]` | Probes live provider auth & accessible model IDs with a 120s cache (skipped under pytest). | `get`, `getenv`, `json`, `monotonic` |
| `is_provider_available` | `L159–L190` | `(provider: str, settings: Settings |...)` | `tuple[bool, str]` | Checks whether a provider has valid API key(s) configured. | `_probe_provider_live`, `_read_configured_env_keys`, `_read_env_key_values`, `add` |
| `_infer_provider` | `L193–L211` | `(model_id: str...)` | `str` | Infers provider ID from catalog or model naming conventions. | `lower`, `startswith`, `strip` |
| `_load_static_models` | `L214–L224` | `(...)` | `list[dict[str, Any]]` | Loads static model catalog and benchmark scores from backend/models.json. | `Path`, `exists`, `isinstance`, `loads` |
| `build_hermes_router` | `L508–L742` | `(database: Database, settings: Setti...)` | `APIRouter` | — | `APIRouter` |
| `list_conversations` | `L512–L514` | `(...)` | — | Returns conversation topics. | `get` |
| `create_conversation` | `L517–L525` | `(body: CreateThreadRequest...)` | — | Creates a local conversation topic stub. | `post` |
| `conversation_messages` | `L528–L530` | `(conversation_id: str...)` | — | Returns messages for a conversation topic. | `get` |
| `system_changes` | `L533–L605` | `(...)` | — | Returns git diff summary and recent kernel checkpoints. | `Path`, `append`, `desc`, `get` |
| `get_hermes_models` | `L608–L667` | `(...)` | — | Returns available models with live key/model verification, intelligence scores, and fallback chain. | `append`, `get`, `int`, `is_provider_available` |
| `switch_hermes_model` | `L670–L740` | `(body: SwitchModelRequest...)` | — | Switches active model and provider in Hermes profile and updates local state. | `HTTPException`, `_infer_provider`, `append`, `create_checkpoint` |


---

### 📄 [`backend/routes_stocknow.py`](/backend/routes_stocknow.py)

#### Classes & Methods

| Class | Line Range | Inherits | Docstring / Purpose | Methods Count |
| :--- | :--- | :--- | :--- | :--- |
| `StockNowSessionActionRequest` | `L36–L39` | `BaseModel` | — | 0 |
| `StockNowMarketSyncRequest` | `L42–L44` | `BaseModel` | — | 0 |
| `StockNowPortfolioSyncRequest` | `L47–L49` | `BaseModel` | — | 0 |
| `StockNowExecuteOrderRequest` | `L52–L71` | `BaseModel` | — | 1 |
| `StockNowSchedulerActionRequest` | `L74–L77` | `BaseModel` | — | 0 |


**Methods in `StockNowExecuteOrderRequest`:**

| Method | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `handle_confirm_alias` | `L67–L71` | `(cls, data: Any...)` | `Any` | — | `bool`, `get`, `isinstance`, `model_validator` |


#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `build_stocknow_router` | `L80–L302` | `(database: Database, settings: Setti...)` | `APIRouter` | — | `APIRouter`, `DSEMarketScheduler`, `StockNowLiveClient`, `get_active_scheduler` |
| `get_stocknow_status` | `L99–L100` | `(...)` | — | — | `get`, `get_status` |
| `get_stocknow_page` | `L103–L114` | `(...)` | — | — | `_get_info`, `_run_in_proactor`, `get`, `getattr` |
| `_get_info` | `L106–L111` | `(...)` | — | — | `evaluate`, `getattr`, `hasattr`, `title` |
| `post_stocknow_session` | `L117–L173` | `(body: StockNowSessionActionRequest...)` | — | — | `HTTPException`, `_background_auth`, `close`, `create_task` |
| `_background_auth` | `L134–L141` | `(...)` | — | — | `ensure_authenticated`, `get_status`, `publish`, `warning` |
| `post_stocknow_sync_market` | `L176–L188` | `(body: StockNowMarketSyncRequest | N...)` | — | — | `build_snapshot`, `extract_quotes_from_stocknow`, `fetch_stocknow_live_market_data`, `post` |
| `get_all_dse_shares` | `L191–L193` | `(...)` | — | Returns the full 470+ DSE shares catalog with live LTP, +/- %, and sparkline curves. | `get`, `get_or_fetch_all_dse_shares` |
| `get_stocknow_symbol_history` | `L196–L209` | `(symbol: str...)` | — | Returns real 400-candle daily history for any DSE company directly from StockNow. | `AsyncClient`, `HTTPException`, `get`, `json` |
| `post_stocknow_sync_portfolio` | `L212–L247` | `(body: StockNowPortfolioSyncRequest ...)` | — | — | `HTTPException`, `build_snapshot`, `error`, `extract_hummingbird_portfolio` |
| `post_stocknow_execute_order` | `L250–L285` | `(body: StockNowExecuteOrderRequest, ...)` | — | — | `OrderRequest`, `build_snapshot`, `get`, `post` |
| `get_stocknow_scheduler` | `L288–L289` | `(...)` | — | — | `get`, `get_status` |
| `post_stocknow_scheduler` | `L292–L300` | `(body: StockNowSchedulerActionReques...)` | — | — | `HTTPException`, `post`, `run_scheduled_tick`, `start` |


---

### 📄 [`backend/routes_tradexpress.py`](/backend/routes_tradexpress.py)

#### Classes & Methods

| Class | Line Range | Inherits | Docstring / Purpose | Methods Count |
| :--- | :--- | :--- | :--- | :--- |
| `BridgeControlRequest` | `L30–L32` | `BaseModel` | — | 0 |
| `ShadowOrderRequest` | `L35–L46` | `BaseModel` | — | 0 |
| `LiveOrderRequest` | `L49–L57` | `BaseModel` | — | 0 |
| `VenueSwitchRequest` | `L60–L61` | `BaseModel` | — | 0 |


#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `build_tradexpress_router` | `L64–L532` | `(database: Database, settings: Setti...)` | `APIRouter` | — | `APIRouter` |
| `get_tradexpress_status` | `L72–L111` | `(...)` | — | Returns passive feed connection status, tab freshness, Stage 2 CDP readiness, and operator guidance. | `bool`, `float`, `get`, `get_account_summary` |
| `post_bridge_control` | `L114–L131` | `(req: BridgeControlRequest...)` | — | Controls passive CDP spy daemon: attach, detach, or status. | `HTTPException`, `get_global_passive_daemon`, `get_status`, `lower` |
| `post_passive_ingest` | `L134–L163` | `(payload: dict[str, Any], request: R...)` | — | Ingests passively sniffed WebSocket / DOM snapshot and reconciles order queue. | `TradeXpressShadowSimulator`, `build_snapshot`, `debug`, `get` |
| `post_passive_net_tap` | `L166–L192` | `(payload: dict[str, Any], request: R...)` | — | Ingests a batch of passive WebSocket / XHR / Fetch network tap events. | `build_snapshot`, `get`, `get_account_summary`, `get_all_holdings` |
| `switch_execution_venue` | `L195–L219` | `(req: VenueSwitchRequest...)` | — | Switches active execution venue between TRADEXPRESS_LIVE (Stage 2) and SHADOW_DUMMY. | `HTTPException`, `build_snapshot`, `create_checkpoint`, `flush` |
| `submit_live_order` | `L222–L252` | `(req: LiveOrderRequest...)` | — | Stage 2 (TRADEXPRESS_LIVE) 2-Step Order Preview (confirm=False) and CDP Execution (confirm=True). | `HTTPException`, `TradeXpressLiveExecutor`, `build_snapshot`, `decimal` |
| `get_pending_live_order_command` | `L255–L259` | `(...)` | — | Extension-only localhost poll claiming at most one confirmed live order command. | `claim_pending_extension_order`, `get`, `get_global_passive_feed` |
| `post_live_order_result` | `L262–L269` | `(req: dict[str, Any]...)` | — | Extension callback delivering humanized 2-step execution & read-back verification result. | `HTTPException`, `complete_extension_order`, `get`, `get_global_passive_feed` |
| `get_net_tap_summary` | `L272–L275` | `(...)` | — | Returns in-memory network tap telemetry, seen channels, endpoints, and recent events. | `get`, `get_global_passive_feed`, `get_net_tap_summary` |
| `list_orders` | `L278–L291` | `(status: str | None=None, portfolio_...)` | — | Lists passive BROKER H9210 Order List alongside simulated shadow orders. | `TradeXpressShadowSimulator`, `get`, `get_broker_order_list`, `get_global_passive_feed` |
| `submit_shadow_order` | `L294–L309` | `(req: ShadowOrderRequest...)` | — | Submits 2-step limit order into shadow simulator (confirm=False preview, True commit). | `TradeXpressShadowSimulator`, `decimal`, `post`, `submit_shadow_order` |
| `cancel_shadow_order` | `L312–L318` | `(order_ref: str...)` | — | Cancels a resting QUEUED shadow order. | `HTTPException`, `TradeXpressShadowSimulator`, `cancel_order`, `get` |
| `post_shadow_reset` | `L321–L412` | `(req: dict[str, Any] | None=None...)` | — | Resets H9210_SHADOW tax lots, orders, trades, and restores initial capital with checkpoint. | `Decimal`, `assert_ledger`, `build_snapshot`, `create_checkpoint` |
| `get_learning_logs` | `L415–L460` | `(tier: str | None=None, limit: int=5...)` | — | Returns recent TradeLearningLog records and aggregated win-rate telemetry. | `desc`, `float`, `get`, `in_` |
| `post_sync_history` | `L463–L496` | `(req: dict[str, Any] | None=None...)` | — | Syncs real 30-day DSE daily candles for watchlist symbols. | `HTTPException`, `bool`, `build_snapshot`, `debug` |
| `get_decisions` | `L499–L505` | `(...)` | — | Returns deterministic BUY/SELL/WAIT/BLOCKED decision table from real quotes & curves. | `analyze_market_decisions`, `get`, `get_global_passive_feed`, `read` |
| `post_decisions_analyze` | `L508–L530` | `(req: dict[str, Any] | None=None...)` | — | Optionally syncs real 30d curves first, then returns full decision table. | `analyze_market_decisions`, `build_snapshot`, `debug`, `get` |


---

### 📄 [`backend/secret_guard.py`](/backend/secret_guard.py)

#### Classes & Methods

| Class | Line Range | Inherits | Docstring / Purpose | Methods Count |
| :--- | :--- | :--- | :--- | :--- |
| `SecurityViolation` | `L14–L16` | `PermissionError` | Raised when an operation attempts to inspect sensitive credentials or isolated files. | 0 |
| `SecretGuard` | `L40–L63` | `object` | — | 2 |


**Methods in `SecretGuard`:**

| Method | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `assert_safe_path` | `L42–L50` | `(target: str | Path...)` | `Path` | — | `Path`, `SecurityViolation`, `replace`, `resolve` |
| `redact_secrets` | `L53–L63` | `(text: str, custom_tokens: list[str]...)` | `str` | — | `len`, `replace`, `str`, `sub` |


#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `redact_secrets` | `L66–L67` | `(text: str, custom_tokens: list[str]...)` | `str` | — | `redact_secrets` |


---

### 📄 [`backend/seed.py`](/backend/seed.py)

#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `seed_demo` | `L35–L140` | `(session: Session, settings: Setting...)` | `None` | — | `CompanyProfile`, `CustomRule`, `Decimal`, `PortfolioState` |
| `migrate_real_stocknow_market` | `L160–L307` | `(session: Session, settings: Setting...)` | `None` | Migrates existing SQLite database on boot to real StockNow #164580 portfolio and watchlist. | `CompanyProfile`, `CustomRule`, `Decimal`, `TaxLot` |


---

### 📄 [`plugins/humming_bird/__init__.py`](/plugins/humming_bird/__init__.py)

#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `register` | `L92–L130` | `(ctx...)` | `None` | Register Humming Bird trading kernel tools and lifecycle hooks with Hermes. | `Path`, `exists`, `get`, `is_file` |


---

### 📄 [`plugins/humming_bird/hooks.py`](/plugins/humming_bird/hooks.py)

#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `check_dse_trading_hours` | `L13–L41` | `(dt: datetime | None=None...)` | `tuple[bool, str]` | Check if time falls within DSE trading hours (Sun-Thu 10:00 to 14:10 Asia/Dhaka). | `ZoneInfo`, `astimezone`, `now`, `replace` |
| `on_pre_tool_call` | `L44–L92` | `(tool_name: str, args: dict[str, Any...)` | `dict[str, Any] | None` | Pre-tool-call lifecycle hook. | `_kernel_get`, `check_dse_trading_hours`, `get`, `getenv` |


---

### 📄 [`plugins/humming_bird/schemas.py`](/plugins/humming_bird/schemas.py)

---

### 📄 [`plugins/humming_bird/tools.py`](/plugins/humming_bird/tools.py)

#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `_kernel_get` | `L17–L50` | `(endpoint: str, params: dict[str, An...)` | `str` | Perform authenticated GET request to local Humming Bird kernel API. | `Request`, `decode`, `dumps`, `get` |
| `_kernel_post` | `L53–L85` | `(endpoint: str, data: dict[str, Any]...)` | `str` | Perform authenticated POST request to local Humming Bird kernel API. | `Request`, `decode`, `dumps`, `encode` |
| `hb_portfolio` | `L90–L155` | `(args: dict[str, Any] | None=None, *...)` | `str` | Fetch current portfolio state from kernel API. | `_kernel_get`, `append`, `dumps`, `float` |
| `hb_watchlist` | `L158–L164` | `(args: dict[str, Any] | None=None, *...)` | `str` | Fetch watchlist filtered optionally by tier from kernel API. | `_kernel_get`, `dict`, `get`, `update` |
| `hb_inspect_curve` | `L167–L175` | `(args: dict[str, Any] | None=None, *...)` | `str` | Inspect price curve and support/resistance analysis for a symbol. | `_kernel_get`, `dict`, `dumps`, `get` |
| `hb_market_open` | `L178–L180` | `(args: dict[str, Any] | None=None, *...)` | `str` | Check if DSE market is currently open. | `_kernel_get` |
| `hb_canaries` | `L183–L185` | `(args: dict[str, Any] | None=None, *...)` | `str` | Retrieve active canary theses from kernel API. | `_kernel_get` |
| `hb_lots` | `L188–L194` | `(args: dict[str, Any] | None=None, *...)` | `str` | Fetch tax lots and T+2 maturity status. | `_kernel_get`, `dict`, `get`, `str` |
| `hb_set_tier` | `L199–L210` | `(args: dict[str, Any] | None=None, *...)` | `str` | Set watchlist tier for a company. | `_kernel_post`, `dict`, `dumps`, `get` |
| `hb_set_allocation` | `L213–L236` | `(args: dict[str, Any] | None=None, *...)` | `str` | Set buy allocation percentage for a symbol. | `_kernel_post`, `bool`, `dict`, `dumps` |
| `hb_quarantine_canary` | `L239–L252` | `(args: dict[str, Any] | None=None, *...)` | `str` | Trigger emergency crash quarantine (90% liquidation, 10% canary probe). | `_kernel_post`, `dict`, `dumps`, `get` |
| `hb_restore_quarantine` | `L255–L268` | `(args: dict[str, Any] | None=None, *...)` | `str` | Restore a company from crash quarantine back into active status. | `_kernel_post`, `dict`, `dumps`, `get` |
| `hb_sync` | `L271–L279` | `(args: dict[str, Any] | None=None, *...)` | `str` | Trigger sync with StockNow market data. | `_kernel_post`, `dict`, `dumps`, `get` |
| `_get_allowed_portfolios` | `L282–L291` | `(...)` | `tuple[str, ...]` | — | `append`, `getenv`, `strip`, `tuple` |
| `hb_place_order` | `L294–L373` | `(args: dict[str, Any] | None=None, *...)` | `str` | Submit virtual BUY or SELL order enforcing constraints and authorization. | `_get_allowed_portfolios`, `_kernel_post`, `bool`, `dict` |
| `hb_rollback_last` | `L376–L378` | `(args: dict[str, Any] | None=None, *...)` | `str` | Roll back the last state checkpoint atomically. | `_kernel_post` |
| `hb_automation_get` | `L381–L383` | `(args: dict[str, Any] | None=None, *...)` | `str` | Fetch current automation settings from the trading kernel. | `_kernel_get` |
| `hb_automation_set` | `L386–L415` | `(args: dict[str, Any] | None=None, *...)` | `str` | Configure trading automation switches, ingestion mode, or polling cadence. | `_kernel_post`, `dict`, `dumps`, `int` |
| `hb_scheduler` | `L418–L427` | `(args: dict[str, Any] | None=None, *...)` | `str` | Control or inspect the market scheduler background loop. | `_kernel_post`, `dict`, `dumps`, `get` |
| `hb_run_cycle` | `L430–L443` | `(args: dict[str, Any] | None=None, *...)` | `str` | Trigger an immediate AutoTrader cycle. | `_kernel_post`, `dict`, `get`, `isinstance` |
| `hb_stocknow_session` | `L446–L459` | `(args: dict[str, Any] | None=None, *...)` | `str` | Manage live Playwright session for StockNow integration. | `_kernel_post`, `dict`, `dumps`, `get` |
| `hb_mode_get` | `L462–L464` | `(args: dict[str, Any] | None=None, *...)` | `str` | Get active trading mode from kernel. | `_kernel_get` |
| `hb_mode_set` | `L467–L483` | `(args: dict[str, Any] | None=None, *...)` | `str` | Set trading mode in kernel (TEST_OFFHOURS or LIVE_HOURS). | `_kernel_post`, `bool`, `dict`, `dumps` |
| `hb_caps_get` | `L486–L488` | `(args: dict[str, Any] | None=None, *...)` | `str` | Get active risk caps and daily limits from kernel. | `_kernel_get` |
| `hb_caps_set` | `L491–L528` | `(args: dict[str, Any] | None=None, *...)` | `str` | Set or lower risk limits in kernel. Raising a limit requires confirm=true. | `_kernel_post`, `bool`, `dict`, `dumps` |
| `hb_feed_status` | `L531–L533` | `(args: dict[str, Any] | None=None, *...)` | `str` | Check TradeXpress passive feed freshness and get step-by-step operator tab guidance. | `_kernel_get` |
| `hb_learning_review` | `L536–L548` | `(args: dict[str, Any] | None=None, *...)` | `str` | Review trade learning logs, win rates by tier (L1 vs L2), slippage, and post-market reflection metrics. | `_kernel_get`, `dict`, `int`, `str` |
| `hb_analyze_market` | `L551–L553` | `(args: dict[str, Any] | None=None, *...)` | `str` | Fetch deterministic BUY/SELL/WAIT/BLOCKED decision table from real quotes and 30d DSE curves. | `_kernel_get` |


---

### 📄 [`scripts/backup_db.py`](/scripts/backup_db.py)

#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `get_default_db_path` | `L20–L22` | `(...)` | `Path` | Returns absolute path to hummingbird.db. | — |
| `get_default_backup_dir` | `L25–L27` | `(...)` | `Path` | Returns absolute path to backups directory. | — |
| `backup_database` | `L30–L82` | `(db_path: Path | None=None, backup_d...)` | `Path` | Creates a verified timestamped backup of the SQLite database. | `FileNotFoundError`, `RuntimeError`, `backup`, `close` |
| `prune_backups` | `L85–L116` | `(backup_dir: Path | None=None, keep_...)` | `list[Path]` | Prunes older hummingbird_*.db backups in backup_dir, keeping the newest keep_count. | `append`, `exists`, `get_default_backup_dir`, `glob` |
| `main` | `L119–L134` | `(...)` | `int` | — | `ArgumentParser`, `add_argument`, `backup_database`, `parse_args` |


---

### 📄 [`scripts/check_dse_market_open.py`](/scripts/check_dse_market_open.py)

#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `check_kernel_market_open` | `L24–L42` | `(...)` | `tuple[bool, str]` | Attempts to verify market status via local kernel API if reachable. | `Request`, `add_header`, `bool`, `decode` |
| `is_dse_time_open` | `L45–L60` | `(now: datetime...)` | `tuple[bool, str]` | Pure calendar and hours check against Dhaka time. | `strftime`, `strptime`, `time`, `weekday` |
| `main` | `L63–L85` | `(...)` | — | — | `check_kernel_market_open`, `dumps`, `exit`, `is_dse_time_open` |


---

### 📄 [`scripts/check_heartbeat.py`](/scripts/check_heartbeat.py)

#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `main` | `L22–L41` | `(...)` | `None` | — | `ArgumentParser`, `Database`, `Settings`, `add_argument` |


---

### 📄 [`scripts/clean_live_db.py`](/scripts/clean_live_db.py)

#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `clean_live_database` | `L36–L114` | `(db_path: Path | None=None, create_b...)` | `dict[str, object]` | Sanitizes the live SQLite database into zero-dummy SHADOW_DUMMY state. | `Database`, `Decimal`, `__import__`, `any` |


---

### 📄 [`scripts/generate_code_map.py`](/scripts/generate_code_map.py)

#### Classes & Methods

| Class | Line Range | Inherits | Docstring / Purpose | Methods Count |
| :--- | :--- | :--- | :--- | :--- |
| `AstVisitor` | `L216–L311` | `ast.NodeVisitor` | — | 9 |


**Methods in `AstVisitor`:**

| Method | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `__init__` | `L217–L224` | `(self, filepath: Path, code_lines: l...)` | — | — | — |
| `visit_Import` | `L226–L229` | `(self, node: ast.Import...)` | — | — | `append`, `generic_visit` |
| `visit_ImportFrom` | `L231–L235` | `(self, node: ast.ImportFrom...)` | — | — | `append`, `generic_visit` |
| `visit_ClassDef` | `L237–L252` | `(self, node: ast.ClassDef...)` | — | — | `append`, `generic_visit`, `get_docstring`, `getattr` |
| `visit_FunctionDef` | `L254–L255` | `(self, node: ast.FunctionDef...)` | — | — | `_record_func` |
| `visit_AsyncFunctionDef` | `L257–L258` | `(self, node: ast.AsyncFunctionDef...)` | — | — | `_record_func` |
| `_record_func` | `L260–L287` | `(self, node: ast.FunctionDef | ast.A...)` | — | — | `_compute_depth`, `append`, `generic_visit`, `get_docstring` |
| `visit_Call` | `L289–L298` | `(self, node: ast.Call...)` | — | — | `add`, `generic_visit`, `isinstance` |
| `_compute_depth` | `L300–L311` | `(self, node: ast.AST, current_depth:...)` | `int` | — | `_compute_depth`, `isinstance`, `iter_child_nodes` |


#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `is_excluded` | `L80–L112` | `(path: Path | str, repo_root: Path=R...)` | `bool` | Check if a path should be excluded based on directory rules. | `Path`, `as_posix`, `is_absolute`, `len` |
| `get_pinned_vendor_commit` | `L115–L145` | `(repo_root: Path=REPO_ROOT...)` | `str` | Retrieve pinned submodule commit for vendor/hermes-agent from git. | `len`, `run`, `str`, `strip` |
| `discover_files` | `L148–L184` | `(repo_root: Path=REPO_ROOT...)` | `list[Path]` | Discover files using git ls-files + untracked non-ignored files, | `Path`, `append`, `is_excluded`, `is_file` |
| `collect_file_metrics` | `L187–L213` | `(discovered_files: list[Path], repo_...)` | — | Collect file counts and LOC grouped by extension, grouping long-tail as 'other'. | `append`, `defaultdict`, `is_file`, `len` |
| `parse_python_files` | `L314–L332` | `(discovered_files: list[Path], repo_...)` | `dict[str, AstVisitor]` | Parse all discovered Python files in backend/, plugins/, scripts/ using AST. | `AstVisitor`, `as_posix`, `lower`, `parse` |
| `parse_fastapi_routes` | `L335–L373` | `(router_paths: list[Path], repo_root...)` | — | Parse route handlers from FastAPI router modules. | `append`, `as_posix`, `exists`, `get_docstring` |
| `parse_css_design` | `L376–L486` | `(styles_file: Path, light_file: Path...)` | — | — | `append`, `exists`, `get`, `group` |
| `scan_file` | `L432–L481` | `(css_text: str, filename: str...)` | — | — | `any`, `append`, `escape`, `get` |
| `parse_frontend` | `L489–L580` | `(repo_root: Path=REPO_ROOT...)` | — | Index frontend HTML IDs, JS functions, API invocations, and CSS stylesheets. | `add`, `any`, `append`, `compile` |
| `parse_frontend_dom_audit` | `L583–L613` | `(repo_root: Path=REPO_ROOT...)` | `dict[str, Any]` | Audit JS DOM bindings against index.html IDs to detect orphan queries. | `add`, `exists`, `findall`, `finditer` |
| `parse_plugin_tools` | `L616–L651` | `(repo_root: Path=REPO_ROOT...)` | `list[dict[str, Any]]` | Parse tools registered in plugins/humming_bird/tools.py using AST. | `append`, `exists`, `get_docstring`, `getattr` |
| `generate_ascii_tree` | `L654–L679` | `(discovered_files: list[Path], repo_...)` | `str` | Generate a clean ASCII directory tree from discovered files. | `_format`, `join`, `relative_to`, `setdefault` |
| `_format` | `L666–L676` | `(d: dict[str, Any], prefix: str=''...)` | — | — | `_format`, `append`, `enumerate`, `keys` |
| `compute_blast_radius` | `L682–L711` | `(parsed_py: dict[str, AstVisitor]...)` | `dict[str, dict[str, Any]]` | Compute reverse dependencies and blast-radius risk levels for each module. | `add`, `items`, `len`, `list` |
| `parse_sqlalchemy_schema` | `L714–L757` | `(repo_root: Path=REPO_ROOT...)` | `list[dict[str, Any]]` | Parse SQLAlchemy ORM entities in backend/database.py. | `append`, `exists`, `get_docstring`, `getattr` |
| `parse_pydantic_contracts` | `L760–L794` | `(discovered_files: list[Path], repo_...)` | `list[dict[str, Any]]` | Parse all Pydantic models across backend/ and plugins/. | `any`, `append`, `as_posix`, `endswith` |
| `parse_hermes_skills_graph` | `L797–L851` | `(repo_root: Path=REPO_ROOT...)` | `list[dict[str, Any]]` | Map Hermes tools in plugins/humming_bird/tools.py to kernel routes and procedural skills. | `append`, `exists`, `get`, `get_docstring` |
| `parse_environment_registry` | `L854–L872` | `(repo_root: Path=REPO_ROOT...)` | `list[dict[str, str]]` | Extract environment variables and configuration properties across the repository. | — |
| `generate_markdown` | `L875–L1170` | `(repo_root: Path=REPO_ROOT, output_f...)` | — | — | `append`, `collect_file_metrics`, `compute_blast_radius`, `discover_files` |


---

### 📄 [`scripts/generate_frontend_map.py`](/scripts/generate_frontend_map.py)

#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `audit_css_dark_light_parity` | `L24–L108` | `(...)` | `tuple[list[dict[str, str]], int]` | Audits dark backgrounds in styles.css vs light overrides in theme_light_hermes.css. | `add`, `any`, `append`, `bool` |
| `audit_backend_frontend_contracts` | `L111–L175` | `(...)` | `tuple[list[dict[str, Any]], int]` | Audits emitted backend snapshot keys against accessed keys in frontend JS. | `add`, `append`, `findall`, `isinstance` |
| `map_js_functions_and_endpoints` | `L178–L216` | `(...)` | `list[dict[str, Any]]` | Maps JS functions to DOM IDs and API endpoints across frontend JS. | `append`, `exists`, `findall`, `finditer` |
| `map_extension_sniffer` | `L219–L245` | `(...)` | `dict[str, Any]` | Extracts extension Manifest V3 configuration, DOM selectors, storage keys, and endpoints. | `exists`, `findall`, `get`, `loads` |
| `generate_frontend_map` | `L248–L344` | `(...)` | — | — | `append`, `audit_backend_frontend_contracts`, `audit_css_dark_light_parity`, `get` |


---

### 📄 [`scripts/inspect_tradexpress_passive.py`](/scripts/inspect_tradexpress_passive.py)

#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `run_passive_probe` | `L29–L292` | `(cdp_url: str, duration: int, output...)` | `dict` | Connect to existing browser over CDP and passively sniff TradeXpress. | `ZoneInfo`, `append`, `async_playwright`, `connect_over_cdp` |
| `on_web_socket` | `L83–L107` | `(ws...)` | — | — | `on`, `redact_secrets` |
| `on_frame_received` | `L86–L105` | `(payload...)` | — | — | `ZoneInfo`, `append`, `b64encode`, `decode` |
| `on_cdp_ws_frame` | `L116–L133` | `(params: dict...)` | — | — | `ZoneInfo`, `append`, `get`, `isoformat` |
| `main` | `L295–L318` | `(...)` | — | — | `ArgumentParser`, `Path`, `add_argument`, `parse_args` |


---

### 📄 [`scripts/preflight.py`](/scripts/preflight.py)

#### Classes & Methods

| Class | Line Range | Inherits | Docstring / Purpose | Methods Count |
| :--- | :--- | :--- | :--- | :--- |
| `CheckResult` | `L41–L44` | `NamedTuple` | — | 0 |


#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `check_gateway` | `L47–L64` | `(url: str='http://127.0.0.1:8642'...)` | `CheckResult` | Verifies Hermes Gateway HTTP service on port 8642. | `CheckResult`, `Request`, `get`, `rstrip` |
| `check_model_and_fallback` | `L67–L92` | `(...)` | `CheckResult` | Verifies primary inference model and fallback chain in Hermes configuration. | `CheckResult`, `get`, `join`, `read_hermes_state` |
| `check_plugin_tools` | `L95–L124` | `(...)` | `CheckResult` | Verifies humming_bird plugin registration and expected tool count. | `CheckResult`, `exists`, `get`, `get_hermes_dir` |
| `check_kernel_token` | `L127–L146` | `(...)` | `CheckResult` | Verifies KERNEL_TOKEN authorization configuration. | `CheckResult`, `exists`, `get`, `len` |
| `check_stocknow_session` | `L149–L217` | `(db: Database...)` | `CheckResult` | Verifies StockNow session state, credentials, and profile binding. | `CheckResult`, `Request`, `bool`, `close` |
| `check_portfolio_drift` | `L220–L260` | `(db: Database...)` | `CheckResult` | Verifies that book assets match initial capital with exact 0.00 paisa drift. | `CheckResult`, `Decimal`, `abs`, `all` |
| `check_trading_mode` | `L263–L285` | `(db: Database...)` | `CheckResult` | Verifies trading mode configuration. | `CheckResult`, `get`, `getattr`, `read` |
| `check_caps_set` | `L288–L317` | `(db: Database...)` | `CheckResult` | Verifies kernel risk caps and kill switch configuration. | `CheckResult`, `get`, `read` |
| `check_automation_state` | `L320–L336` | `(db: Database...)` | `CheckResult` | Verifies master automation switch, ingestion mode, and scheduler settings. | `CheckResult`, `get`, `read` |
| `check_and_create_db_backup` | `L339–L350` | `(db_path: Path...)` | `CheckResult` | Takes a fresh verified backup of hummingbird.db and confirms backup integrity. | `CheckResult`, `backup_database`, `stat` |
| `check_test_portfolio_configured` | `L353–L365` | `(...)` | `CheckResult` | Verifies that test portfolio is configured and distinct from live portfolio. | `CheckResult`, `test_portfolio_configured` |
| `run_preflight` | `L368–L423` | `(verbose: bool=False...)` | `tuple[list[CheckResult], bool]` | Runs all preflight checks and returns (results, all_passed). | `Database`, `Settings`, `all`, `check_and_create_db_backup` |
| `print_table` | `L426–L451` | `(checks: list[CheckResult], all_pass...)` | `None` | Formats and prints GO / NO-GO table. | `enumerate`, `len`, `print`, `sum` |
| `main` | `L454–L462` | `(...)` | `int` | — | `ArgumentParser`, `add_argument`, `parse_args`, `print_table` |


---

### 📄 [`scripts/restore_db.py`](/scripts/restore_db.py)

#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `find_latest_backup` | `L21–L31` | `(backup_dir: Path | None=None...)` | `Path` | Finds the most recent hummingbird_*.db backup file. | `FileNotFoundError`, `exists`, `get_default_backup_dir`, `glob` |
| `restore_database` | `L34–L121` | `(backup_file: Path | str | None=None...)` | `Path` | Restores database from specified or latest backup file. | `FileNotFoundError`, `Path`, `RuntimeError`, `backup` |
| `main` | `L124–L144` | `(...)` | `int` | — | `ArgumentParser`, `add_argument`, `get_default_db_path`, `parse_args` |


---

### 📄 [`scripts/test_google_models.py`](/scripts/test_google_models.py)

#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `get_google_api_key` | `L21–L45` | `(...)` | `str` | Finds Google / Gemini API key without printing or exposing it. | `Path`, `exists`, `getenv`, `home` |
| `list_gemini_models` | `L48–L70` | `(api_key: str...)` | `list[str]` | Queries Google API to list all available models. | `Request`, `any`, `append`, `decode` |
| `test_basic_generate` | `L73–L96` | `(model_id: str, api_key: str...)` | `tuple[bool, float, str]` | Tests basic text generation and measures round-trip latency in milliseconds. | `Request`, `decode`, `dumps`, `encode` |
| `test_tool_calling` | `L99–L149` | `(model_id: str, api_key: str...)` | `tuple[bool, float, str]` | Tests function calling support using hb_place_order schema. | `Request`, `decode`, `dumps`, `encode` |
| `main` | `L152–L232` | `(...)` | `None` | — | `Path`, `append`, `dumps`, `exit` |


---

### 📄 [`scripts/verify_chat_card.py`](/scripts/verify_chat_card.py)

#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `main` | `L8–L128` | `(...)` | — | — | `async_playwright`, `click`, `close`, `evaluate` |


---

### 📄 [`scripts/verify_step10_ui.py`](/scripts/verify_step10_ui.py)

#### Standalone Functions

| Function | Line Range | Signature | Return Type | Docstring | Internal Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `run` | `L9–L44` | `(...)` | — | — | `async_playwright`, `close`, `count`, `goto` |


---

## 4. Full SQLAlchemy Database Schema X-Ray (`backend/database.py`)

SQLAlchemy ORM Entities backing the deterministic ledger and state store:


### Table `portfolio_state` (Model `PortfolioState`)

- **File & Lines:** [`backend/database.py#L42`](/backend/database.py#L42-L71)
- **Purpose:** Managed transactional state

| Column Name | ORM Mapped Type | Constraints / Defaults / SQL Type |
| :--- | :--- | :--- |
| `id` | `Mapped[int]` | primary_key=True, default=1 |
| `name` | `Mapped[str]` | String(80), default='Humming Bird' |
| `mode` | `Mapped[str]` | String(16), default='DEMO' |
| `initial_capital` | `Mapped[Decimal]` | MONEY |
| `clock_date` | `Mapped[date]` | Date |
| `revision` | `Mapped[int]` | Integer, default=1 |
| `rules_revision` | `Mapped[int]` | Integer, default=1 |
| `paused` | `Mapped[bool]` | Boolean, default=False |
| `automation_enabled` | `Mapped[bool]` | Boolean, default=True |
| `ingestion_mode` | `Mapped[str]` | String(32), default='BACKGROUND_POLLING' |
| `polling_interval_sec` | `Mapped[int]` | Integer, default=120 |
| `active_model` | `Mapped[str]` | String(64), default='xiaomi/mimo-v2-flash' |
| `trading_mode` | `Mapped[str]` | String(32), default='LIVE_HOURS' |
| `max_order_bdt` | `Mapped[Decimal | None]` | MONEY, nullable=True, default=Decimal('20000.00') |
| `max_symbol_bdt` | `Mapped[Decimal | None]` | MONEY, nullable=True, default=Decimal('50000.00') |
| `daily_budget_bdt` | `Mapped[Decimal]` | MONEY, default=Decimal('4000.00') |
| `max_orders_per_day` | `Mapped[int]` | Integer, default=20 |
| `kill_switch_active` | `Mapped[bool]` | Boolean, default=False |
| `consecutive_failure_count` | `Mapped[int]` | Integer, default=0 |
| `circuit_breaker_tripped` | `Mapped[bool]` | Boolean, default=False |
| `circuit_breaker_reason` | `Mapped[str | None]` | String(255), nullable=True, default=None |
| `startup_health_passed` | `Mapped[bool]` | Boolean, default=True |
| `startup_health_status` | `Mapped[str]` | String(32), default='READY' |
| `calendar_holidays` | `Mapped[list[str]]` | JSON, default=list |
| `bucket_anchor` | `Mapped[date]` | Date |
| `execution_venue` | `Mapped[str]` | String(32), default='SHADOW_DUMMY' |
| `unsettled_sales_bdt` | `Mapped[Decimal]` | MONEY, default=Decimal('0.00') |
| `created_at` | `Mapped[str]` | String(40), default=utc_now_iso |


### Table `company_profiles` (Model `CompanyProfile`)

- **File & Lines:** [`backend/database.py#L74`](/backend/database.py#L74-L98)
- **Purpose:** Managed transactional state

| Column Name | ORM Mapped Type | Constraints / Defaults / SQL Type |
| :--- | :--- | :--- |
| `symbol` | `Mapped[str]` | String(32), primary_key=True |
| `name` | `Mapped[str]` | String(100) |
| `sector` | `Mapped[str]` | String(32) |
| `favorite` | `Mapped[bool]` | Boolean, default=True |
| `settlement_days` | `Mapped[int]` | Integer, default=2 |
| `last_price` | `Mapped[Decimal]` | PRICE |
| `price_history` | `Mapped[list[dict[str, str]]]` | JSON |
| `quote_on` | `Mapped[date]` | Date |
| `source` | `Mapped[str]` | String(32), default='DEMO_SEED' |
| `watchlist_category` | `Mapped[str]` | String(32), default='GSC' |
| `quarantined` | `Mapped[bool]` | Boolean, default=False |
| `quarantine_reason` | `Mapped[str]` | String(500), default='' |
| `bid` | `Mapped[Decimal]` | PRICE, default=Decimal('0.0') |
| `bid_qty` | `Mapped[int]` | Integer, default=0 |
| `offer` | `Mapped[Decimal]` | PRICE, default=Decimal('0.0') |
| `offer_qty` | `Mapped[int]` | Integer, default=0 |
| `min_limit` | `Mapped[Decimal | None]` | PRICE, nullable=True, default=None |
| `max_limit` | `Mapped[Decimal | None]` | PRICE, nullable=True, default=None |
| `settlement_type` | `Mapped[str]` | String(16), default='PUBLIC' |
| `symbol_category` | `Mapped[str]` | String(8), default='A' |
| `hit_52w_high` | `Mapped[bool]` | Boolean, default=False |
| `hit_upper_circuit` | `Mapped[bool]` | Boolean, default=False |
| `last_trade_time` | `Mapped[str]` | String(32), default='' |


### Table `custom_rules` (Model `CustomRule`)

- **File & Lines:** [`backend/database.py#L101`](/backend/database.py#L101-L112)
- **Purpose:** Managed transactional state

| Column Name | ORM Mapped Type | Constraints / Defaults / SQL Type |
| :--- | :--- | :--- |
| `symbol` | `Mapped[str]` | ForeignKey('company_profiles.symbol'), primary_key=True |
| `enabled` | `Mapped[bool]` | Boolean, default=True |
| `buy_allocation_pct` | `Mapped[Decimal]` | PERCENT |
| `profit_tiers` | `Mapped[list[str]]` | JSON, default=lambda: ['1.5', '3.5', '6.0'] |
| `tier_slices` | `Mapped[list[str]]` | JSON, default=lambda: ['25', '25', '25'] |
| `pullback_pct` | `Mapped[Decimal]` | PERCENT, default=Decimal('3') |
| `buy_zone_fraction` | `Mapped[Decimal]` | PERCENT, default=Decimal('0.35') |
| `crash_daily_pct` | `Mapped[Decimal]` | PERCENT, default=Decimal('8') |
| `crash_drawdown_pct` | `Mapped[Decimal]` | PERCENT, default=Decimal('15') |


### Table `tax_lots` (Model `TaxLot`)

- **File & Lines:** [`backend/database.py#L115`](/backend/database.py#L115-L142)
- **Purpose:** Managed transactional state

| Column Name | ORM Mapped Type | Constraints / Defaults / SQL Type |
| :--- | :--- | :--- |
| `id` | `Mapped[int]` | primary_key=True |
| `symbol` | `Mapped[str]` | ForeignKey('company_profiles.symbol') |
| `bucket` | `Mapped[str]` | String(1) |
| `acquired_on` | `Mapped[date]` | Date |
| `matures_on` | `Mapped[date]` | Date |
| `original_qty` | `Mapped[int]` | Integer |
| `remaining_qty` | `Mapped[int]` | Integer |
| `buy_price` | `Mapped[Decimal]` | PRICE |
| `buy_fee` | `Mapped[Decimal]` | MONEY |
| `original_cost_basis` | `Mapped[Decimal]` | MONEY |
| `remaining_cost_basis` | `Mapped[Decimal]` | MONEY |
| `cycle_base_qty` | `Mapped[int]` | Integer |
| `next_tier` | `Mapped[int]` | Integer, default=0 |
| `last_sale_revision` | `Mapped[int]` | Integer, default=0 |
| `peak_price` | `Mapped[Decimal]` | PRICE |
| `phase` | `Mapped[str]` | String(24), default='ACTIVE' |
| `recovery_anchor` | `Mapped[Decimal | None]` | PRICE, nullable=True |
| `portfolio_id` | `Mapped[str]` | String(32), default='164580' |


### Table `automation_cycles` (Model `AutomationCycle`)

- **File & Lines:** [`backend/database.py#L145`](/backend/database.py#L145-L154)
- **Purpose:** Managed transactional state

| Column Name | ORM Mapped Type | Constraints / Defaults / SQL Type |
| :--- | :--- | :--- |
| `id` | `Mapped[str]` | String(36), primary_key=True |
| `request_id` | `Mapped[str | None]` | String(36), unique=True, nullable=True |
| `signal_key` | `Mapped[str]` | String(100), unique=True |
| `session_on` | `Mapped[date]` | Date |
| `market_revision` | `Mapped[int]` | Integer |
| `rules_revision` | `Mapped[int]` | Integer |
| `result` | `Mapped[dict[str, Any]]` | JSON, default=dict |
| `created_at` | `Mapped[str]` | String(40), default=utc_now_iso |


### Table `trade_logs` (Model `TradeLog`)

- **File & Lines:** [`backend/database.py#L157`](/backend/database.py#L157-L184)
- **Purpose:** Managed transactional state

| Column Name | ORM Mapped Type | Constraints / Defaults / SQL Type |
| :--- | :--- | :--- |
| `id` | `Mapped[int]` | primary_key=True |
| `trade_key` | `Mapped[str]` | String(160), unique=True |
| `cycle_id` | `Mapped[str | None]` | ForeignKey('automation_cycles.id'), nullable=True |
| `lot_id` | `Mapped[int]` | ForeignKey('tax_lots.id') |
| `symbol` | `Mapped[str]` | ForeignKey('company_profiles.symbol') |
| `side` | `Mapped[str]` | String(4) |
| `quantity` | `Mapped[int]` | Integer |
| `price` | `Mapped[Decimal]` | PRICE |
| `gross_amount` | `Mapped[Decimal]` | MONEY |
| `fee` | `Mapped[Decimal]` | MONEY |
| `net_cash_change` | `Mapped[Decimal]` | MONEY |
| `realized_pnl` | `Mapped[Decimal]` | MONEY, default=Decimal('0') |
| `bucket` | `Mapped[str]` | String(1) |
| `trade_on` | `Mapped[date]` | Date |
| `settles_on` | `Mapped[date]` | Date |
| `reason` | `Mapped[str]` | String(500) |
| `source` | `Mapped[str]` | String(32), default='DEMO_PAPER' |
| `portfolio_id` | `Mapped[str]` | String(32), default='164580' |
| `created_at` | `Mapped[str]` | String(40), default=utc_now_iso |


### Table `canary_theses` (Model `CanaryThesis`)

- **File & Lines:** [`backend/database.py#L187`](/backend/database.py#L187-L199)
- **Purpose:** Managed transactional state

| Column Name | ORM Mapped Type | Constraints / Defaults / SQL Type |
| :--- | :--- | :--- |
| `id` | `Mapped[int]` | primary_key=True |
| `symbol` | `Mapped[str]` | ForeignKey('company_profiles.symbol'), index=True |
| `thesis` | `Mapped[str]` | String(500) |
| `created_on` | `Mapped[date]` | Date |
| `entry_price` | `Mapped[Decimal]` | PRICE |
| `canary_qty` | `Mapped[int]` | Integer, default=0 |
| `status` | `Mapped[str]` | String(32), default='OBSERVING' |
| `observations_count` | `Mapped[int]` | Integer, default=0 |
| `last_price_observed` | `Mapped[Decimal]` | PRICE |
| `notes` | `Mapped[str]` | String(500), default='' |
| `created_at` | `Mapped[str]` | String(40), default=utc_now_iso |


### Table `kernel_state_checkpoints` (Model `KernelStateCheckpoint`)

- **File & Lines:** [`backend/database.py#L202`](/backend/database.py#L202-L212)
- **Purpose:** Managed transactional state

| Column Name | ORM Mapped Type | Constraints / Defaults / SQL Type |
| :--- | :--- | :--- |
| `id` | `Mapped[str]` | String(36), primary_key=True |
| `action` | `Mapped[str]` | String(64) |
| `description` | `Mapped[str]` | String(500) |
| `snapshot_payload` | `Mapped[dict[str, Any]]` | JSON |
| `diff_payload` | `Mapped[dict[str, Any] | None]` | JSON, nullable=True |
| `actor` | `Mapped[str]` | String(32), default='Kernel API' |
| `session_on` | `Mapped[date]` | Date |
| `reverted` | `Mapped[bool]` | Boolean, default=False |
| `created_at` | `Mapped[str]` | String(40), default=utc_now_iso |


### Table `cycle_request_keys` (Model `CycleRequestKey`)

- **File & Lines:** [`backend/database.py#L215`](/backend/database.py#L215-L218)
- **Purpose:** Managed transactional state

| Column Name | ORM Mapped Type | Constraints / Defaults / SQL Type |
| :--- | :--- | :--- |
| `request_id` | `Mapped[str]` | String(36), primary_key=True |
| `cycle_id` | `Mapped[str]` | ForeignKey('automation_cycles.id') |


### Table `decision_logs` (Model `DecisionLog`)

- **File & Lines:** [`backend/database.py#L221`](/backend/database.py#L221-L231)
- **Purpose:** Managed transactional state

| Column Name | ORM Mapped Type | Constraints / Defaults / SQL Type |
| :--- | :--- | :--- |
| `id` | `Mapped[int]` | primary_key=True |
| `cycle_id` | `Mapped[str | None]` | ForeignKey('automation_cycles.id'), nullable=True, index=True, default=None |
| `symbol` | `Mapped[str]` | String(40), index=True |
| `lot_id` | `Mapped[int | None]` | ForeignKey('tax_lots.id'), nullable=True |
| `action` | `Mapped[str]` | String(40) |
| `quantity` | `Mapped[int]` | Integer, default=0 |
| `reason` | `Mapped[str]` | String(600) |
| `trading_mode` | `Mapped[str]` | String(32), default='LIVE_HOURS' |
| `created_at` | `Mapped[str]` | String(40), default=utc_now_iso |


### Table `rule_audit` (Model `RuleAudit`)

- **File & Lines:** [`backend/database.py#L234`](/backend/database.py#L234-L242)
- **Purpose:** Managed transactional state

| Column Name | ORM Mapped Type | Constraints / Defaults / SQL Type |
| :--- | :--- | :--- |
| `id` | `Mapped[int]` | primary_key=True |
| `symbol` | `Mapped[str]` | ForeignKey('company_profiles.symbol') |
| `before` | `Mapped[dict[str, Any]]` | JSON |
| `after` | `Mapped[dict[str, Any]]` | JSON |
| `session_on` | `Mapped[date]` | Date |
| `trading_mode` | `Mapped[str]` | String(32), default='LIVE_HOURS' |
| `created_at` | `Mapped[str]` | String(40), default=utc_now_iso |


### Table `kernel_audit_logs` (Model `KernelAuditLog`)

- **File & Lines:** [`backend/database.py#L245`](/backend/database.py#L245-L256)
- **Purpose:** Managed transactional state

| Column Name | ORM Mapped Type | Constraints / Defaults / SQL Type |
| :--- | :--- | :--- |
| `id` | `Mapped[int]` | primary_key=True |
| `endpoint` | `Mapped[str]` | String(80) |
| `action` | `Mapped[str]` | String(80) |
| `symbol` | `Mapped[str | None]` | String(20), nullable=True |
| `payload` | `Mapped[dict[str, Any]]` | JSON |
| `result` | `Mapped[dict[str, Any]]` | JSON |
| `checkpoint_id` | `Mapped[str | None]` | String(64), nullable=True |
| `session_on` | `Mapped[date]` | Date |
| `trading_mode` | `Mapped[str]` | String(32), default='LIVE_HOURS' |
| `created_at` | `Mapped[str]` | String(40), default=utc_now_iso |


### Table `order_idempotency_keys` (Model `OrderIdempotencyKey`)

- **File & Lines:** [`backend/database.py#L259`](/backend/database.py#L259-L267)
- **Purpose:** Managed transactional state

| Column Name | ORM Mapped Type | Constraints / Defaults / SQL Type |
| :--- | :--- | :--- |
| `idempotency_key` | `Mapped[str]` | String(128), primary_key=True |
| `symbol` | `Mapped[str]` | String(32) |
| `side` | `Mapped[str]` | String(10) |
| `quantity` | `Mapped[int]` | Integer |
| `price` | `Mapped[Decimal]` | PRICE |
| `response_payload` | `Mapped[dict[str, Any]]` | JSON |
| `created_at` | `Mapped[str]` | String(40), default=utc_now_iso |


### Table `shadow_orders` (Model `ShadowOrder`)

- **File & Lines:** [`backend/database.py#L270`](/backend/database.py#L270-L291)
- **Purpose:** Managed transactional state

| Column Name | ORM Mapped Type | Constraints / Defaults / SQL Type |
| :--- | :--- | :--- |
| `id` | `Mapped[int]` | primary_key=True, autoincrement=True |
| `order_ref` | `Mapped[str]` | String(64), unique=True, index=True |
| `symbol` | `Mapped[str]` | String(32), index=True |
| `side` | `Mapped[str]` | String(4) |
| `order_type` | `Mapped[str]` | String(16), default='LIMIT' |
| `tif` | `Mapped[str]` | String(8), default='DAY' |
| `quantity` | `Mapped[int]` | Integer |
| `filled_qty` | `Mapped[int]` | Integer, default=0 |
| `pending_qty` | `Mapped[int]` | Integer |
| `limit_price` | `Mapped[Decimal]` | PRICE |
| `avg_fill_price` | `Mapped[Decimal]` | PRICE, default=Decimal('0.0') |
| `order_value` | `Mapped[Decimal]` | MONEY |
| `estimated_fee` | `Mapped[Decimal]` | MONEY |
| `status` | `Mapped[str]` | String(24), default='QUEUED' |
| `actor` | `Mapped[str]` | String(32), default='AUTOTRADER' |
| `reason` | `Mapped[str]` | String(500), default='' |
| `session_on` | `Mapped[date]` | Date |
| `portfolio_id` | `Mapped[str]` | String(32), default='H9210_SHADOW' |
| `created_at` | `Mapped[str]` | String(40), default=utc_now_iso |
| `updated_at` | `Mapped[str]` | String(40), default=utc_now_iso |


### Table `trade_learning_logs` (Model `TradeLearningLog`)

- **File & Lines:** [`backend/database.py#L294`](/backend/database.py#L294-L313)
- **Purpose:** Managed transactional state

| Column Name | ORM Mapped Type | Constraints / Defaults / SQL Type |
| :--- | :--- | :--- |
| `id` | `Mapped[int]` | primary_key=True, autoincrement=True |
| `symbol` | `Mapped[str]` | String(32), index=True |
| `tier` | `Mapped[str]` | String(16), default='L1' |
| `side` | `Mapped[str]` | String(8) |
| `outcome_type` | `Mapped[str]` | String(24) |
| `entry_price` | `Mapped[Decimal]` | PRICE |
| `exit_price` | `Mapped[Decimal | None]` | PRICE, nullable=True, default=None |
| `net_pnl_pct` | `Mapped[Decimal | None]` | PERCENT, nullable=True, default=None |
| `bid_offer_spread_pct` | `Mapped[Decimal | None]` | PERCENT, nullable=True, default=None |
| `support_distance_pct` | `Mapped[Decimal | None]` | PERCENT, nullable=True, default=None |
| `hit_52w_high` | `Mapped[bool]` | Boolean, default=False |
| `hold_sessions` | `Mapped[int]` | Integer, default=0 |
| `actor` | `Mapped[str]` | String(32), default='AUTOTRADER' |
| `operator_override` | `Mapped[bool]` | Boolean, default=False |
| `context_json` | `Mapped[dict[str, Any]]` | JSON, default=dict |
| `lesson_summary` | `Mapped[str]` | String(600), default='' |
| `session_on` | `Mapped[date]` | Date |
| `created_at` | `Mapped[str]` | String(40), default=utc_now_iso |


### Table `chat_budget` (Model `ChatBudget`)

- **File & Lines:** [`backend/database.py#L316`](/backend/database.py#L316-L319)
- **Purpose:** Managed transactional state

| Column Name | ORM Mapped Type | Constraints / Defaults / SQL Type |
| :--- | :--- | :--- |
| `day` | `Mapped[date]` | Date, primary_key=True |
| `calls` | `Mapped[int]` | Integer, default=0 |


### Table `system_heartbeats` (Model `SystemHeartbeat`)

- **File & Lines:** [`backend/database.py#L322`](/backend/database.py#L322-L332)
- **Purpose:** Managed transactional state

| Column Name | ORM Mapped Type | Constraints / Defaults / SQL Type |
| :--- | :--- | :--- |
| `id` | `Mapped[int]` | primary_key=True |
| `status` | `Mapped[str]` | String(32), default='OK' |
| `ingestion_mode` | `Mapped[str]` | String(32), default='BACKGROUND_POLLING' |
| `trading_mode` | `Mapped[str]` | String(32), default='LIVE_HOURS' |
| `automation_enabled` | `Mapped[bool]` | Boolean, default=True |
| `kill_switch_active` | `Mapped[bool]` | Boolean, default=False |
| `circuit_breaker_tripped` | `Mapped[bool]` | Boolean, default=False |
| `details` | `Mapped[dict[str, Any]]` | JSON, default=dict |
| `created_at` | `Mapped[str]` | String(40), default=utc_now_iso, index=True |


### Table `preflight_check_logs` (Model `PreflightCheckLog`)

- **File & Lines:** [`backend/database.py#L335`](/backend/database.py#L335-L343)
- **Purpose:** Managed transactional state

| Column Name | ORM Mapped Type | Constraints / Defaults / SQL Type |
| :--- | :--- | :--- |
| `id` | `Mapped[int]` | primary_key=True |
| `status` | `Mapped[str]` | String(20) |
| `passed_count` | `Mapped[int]` | Integer |
| `total_count` | `Mapped[int]` | Integer |
| `checks` | `Mapped[list[dict[str, Any]]]` | JSON |
| `actor` | `Mapped[str]` | String(40), default='System' |
| `created_at` | `Mapped[str]` | String(40), default=utc_now_iso, index=True |


### Table `daily_summary_logs` (Model `DailySummaryLog`)

- **File & Lines:** [`backend/database.py#L346`](/backend/database.py#L346-L361)
- **Purpose:** Managed transactional state

| Column Name | ORM Mapped Type | Constraints / Defaults / SQL Type |
| :--- | :--- | :--- |
| `id` | `Mapped[int]` | primary_key=True |
| `session_date` | `Mapped[date]` | Date, index=True |
| `orders_count` | `Mapped[int]` | Integer, default=0 |
| `buys_count` | `Mapped[int]` | Integer, default=0 |
| `sells_count` | `Mapped[int]` | Integer, default=0 |
| `buy_spend_bdt` | `Mapped[Decimal]` | MONEY, default=ZERO |
| `sell_proceeds_bdt` | `Mapped[Decimal]` | MONEY, default=ZERO |
| `skips_count` | `Mapped[int]` | Integer, default=0 |
| `skips_breakdown` | `Mapped[dict[str, Any]]` | JSON, default=dict |
| `drift_bdt` | `Mapped[Decimal]` | MONEY, default=ZERO |
| `errors_count` | `Mapped[int]` | Integer, default=0 |
| `errors_summary` | `Mapped[list[str]]` | JSON, default=list |
| `telegram_sent` | `Mapped[bool]` | Boolean, default=False |
| `created_at` | `Mapped[str]` | String(40), default=utc_now_iso |


---

## 5. Pydantic Model Contract Registry

Indexed **32** Pydantic contract and request/response models across `backend/` and `plugins/`:


| Model Class | Defined In | Line | Category | Fields Count | Key Fields | Docstring / Purpose |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `BridgeChatRequest` | [`backend/hermes_bridge.py`](/backend/hermes_bridge.py#L76) | `L76` | Request Model | 2 | `message`: str, `session_id`: Optional[str] | Request Model |
| `SetTierRequest` | [`backend/kernel_api.py`](/backend/kernel_api.py#L357) | `L357` | Request Model | 2 | `symbol`: str, `tier`: str | Request Model |
| `SetAllocationRequest` | [`backend/kernel_api.py`](/backend/kernel_api.py#L417) | `L417` | Request Model | 3 | `symbol`: str, `buy_allocation_pct`: Decimal, `enabled`: bool | Request Model |
| `QuarantineRequest` | [`backend/kernel_api.py`](/backend/kernel_api.py#L486) | `L486` | Request Model | 3 | `symbol`: str, `action`: str, `reason`: str | Request Model |
| `SyncRequest` | [`backend/kernel_api.py`](/backend/kernel_api.py#L585) | `L585` | Request Model | 2 | `target`: str, `payload`: dict[str, Any] \| list[Any] \| None | Request Model |
| `OrderRequest` | [`backend/kernel_api.py`](/backend/kernel_api.py#L777) | `L777` | Request Model | 9 | `idempotency_key`: str, `symbol`: str, `side`: str... | Request Model |
| `SetTradingModeRequest` | [`backend/kernel_api.py`](/backend/kernel_api.py#L1549) | `L1549` | Request Model | 2 | `trading_mode`: Literal['TEST_OFFHOURS', 'LIVE_HOURS'], `confirm`: bool | Request Model |
| `SetAutomationConfigRequest` | [`backend/kernel_api.py`](/backend/kernel_api.py#L1613) | `L1613` | Request Model | 4 | `automation_enabled`: bool \| None, `paused`: bool \| None, `ingestion_mode`: str \| None... | Request Model |
| `KernelHandoffRequest` | [`backend/kernel_api.py`](/backend/kernel_api.py#L1717) | `L1717` | Request Model | 1 | `target_mode`: str | Request Model |
| `SchedulerActionRequest` | [`backend/kernel_api.py`](/backend/kernel_api.py#L1797) | `L1797` | Request Model | 1 | `action`: str | Request Model |
| `RunCycleRequest` | [`backend/kernel_api.py`](/backend/kernel_api.py#L1870) | `L1870` | Request Model | 2 | `dry_run`: bool, `idempotency_key`: str \| None | Request Model |
| `StockNowSessionActionRequest` | [`backend/kernel_api.py`](/backend/kernel_api.py#L1920) | `L1920` | Request Model | 2 | `action`: str, `mode`: str \| None | Request Model |
| `CapsUpdateRequest` | [`backend/kernel_api.py`](/backend/kernel_api.py#L2004) | `L2004` | Request Model | 6 | `max_order_bdt`: Decimal \| float \| None, `max_symbol_bdt`: Decimal \| float \| None, `daily_budget_bdt`: Decimal \| float \| None... | Request Model |
| `PauseRequest` | [`backend/main.py`](/backend/main.py#L69) | `L69` | Request Model | 1 | `paused`: StrictBool | Request Model |
| `AutomationConfigRequest` | [`backend/main.py`](/backend/main.py#L74) | `L74` | Request Model | 5 | `automation_enabled`: bool \| None, `paused`: bool \| None, `ingestion_mode`: Literal['BACKGROUND_POLLING', 'ONSCREEN_LIVE', 'SIDE_BY_SIDE_LIVE', 'BACKGROUND_24_7', 'BACKGROUND 24/7'] \| None... | Request Model |
| `HandoffRequest` | [`backend/main.py`](/backend/main.py#L83) | `L83` | Request Model | 2 | `target_mode`: Literal['BACKGROUND_POLLING', 'ONSCREEN_LIVE', 'BACKGROUND_24_7', 'BACKGROUND 24/7'], `reason`: str \| None | Request Model |
| `KillRequest` | [`backend/main.py`](/backend/main.py#L89) | `L89` | Request Model | 2 | `active`: bool, `reason`: str \| None | Request Model |
| `AdvanceRequest` | [`backend/main.py`](/backend/main.py#L95) | `L95` | Request Model | 1 | `scenario`: Literal['NORMAL', 'RALLY', 'PULLBACK', 'CRASH', 'RECOVERY'] | Request Model |
| `AllocationRequest` | [`backend/main.py`](/backend/main.py#L100) | `L100` | Request Model | 2 | `buy_allocation_pct`: Decimal, `enabled`: StrictBool | Request Model |
| `LoginRequest` | [`backend/routes_auth_settings.py`](/backend/routes_auth_settings.py#L21) | `L21` | Request Model | 2 | `username`: str, `password`: str | Request Model |
| `KeysSettingsRequest` | [`backend/routes_auth_settings.py`](/backend/routes_auth_settings.py#L27) | `L27` | Request Model | 11 | `openrouter_key`: str \| None, `gemini_key`: str \| None, `groq_key`: str \| None... | Request Model |
| `CreateThreadRequest` | [`backend/routes_hermes.py`](/backend/routes_hermes.py#L24) | `L24` | Request Model | 1 | `title`: str | Request Model |
| `SwitchModelRequest` | [`backend/routes_hermes.py`](/backend/routes_hermes.py#L29) | `L29` | Request Model | 2 | `model`: str, `provider`: str \| None | Request Model |
| `StockNowSessionActionRequest` | [`backend/routes_stocknow.py`](/backend/routes_stocknow.py#L36) | `L36` | Request Model | 2 | `action`: Literal['launch', 'check_auth', 'close'], `mode`: Literal['ONSCREEN_LIVE', 'BACKGROUND_POLLING'] \| None | Request Model |
| `StockNowMarketSyncRequest` | [`backend/routes_stocknow.py`](/backend/routes_stocknow.py#L42) | `L42` | Request Model | 1 | `payload`: Any \| None | Request Model |
| `StockNowPortfolioSyncRequest` | [`backend/routes_stocknow.py`](/backend/routes_stocknow.py#L47) | `L47` | Request Model | 1 | `injected_portfolio`: Any \| None | Request Model |
| `StockNowExecuteOrderRequest` | [`backend/routes_stocknow.py`](/backend/routes_stocknow.py#L52) | `L52` | Request Model | 10 | `symbol`: str, `side`: Literal['BUY', 'SELL', 'buy', 'sell'], `quantity`: int... | Request Model |
| `StockNowSchedulerActionRequest` | [`backend/routes_stocknow.py`](/backend/routes_stocknow.py#L74) | `L74` | Request Model | 2 | `action`: Literal['start', 'stop', 'tick_now'], `force`: bool | Request Model |
| `BridgeControlRequest` | [`backend/routes_tradexpress.py`](/backend/routes_tradexpress.py#L30) | `L30` | Request Model | 2 | `action`: str, `cdp_url`: str | Request Model |
| `ShadowOrderRequest` | [`backend/routes_tradexpress.py`](/backend/routes_tradexpress.py#L35) | `L35` | Request Model | 11 | `symbol`: str, `side`: str, `quantity`: int... | Request Model |
| `LiveOrderRequest` | [`backend/routes_tradexpress.py`](/backend/routes_tradexpress.py#L49) | `L49` | Request Model | 8 | `symbol`: str, `side`: str, `quantity`: int... | Request Model |
| `VenueSwitchRequest` | [`backend/routes_tradexpress.py`](/backend/routes_tradexpress.py#L60) | `L60` | Request Model | 1 | `execution_venue`: str | Request Model |

---

## 6. Frontend DOM, JS Controller, CSS Design & UI Tool Integration

### 6.1 Theme Color & Layout Tokens Table (`:root` Dark vs Light Mode)

| CSS Custom Property | Category | Dark Mode (`:root`) | Light Mode (`[data-theme="light"]`) |
| :--- | :--- | :--- | :--- |
| `--amber` | Color | `#fbbf24` | `#d97706` |
| `--amber-bg` | Surface / Background | `rgba(251, 191, 36, 0.15)` | `#fffbeb` |
| `--bg` | Surface / Background | `#0a1018` | `#f1f5f9` |
| `--blue` | Color | `#8dacf0` | `#1d4ed8` |
| `--brand` | Color | `#5de4c7` | `#0d9488` |
| `--brand-bg` | Surface / Background | `#15362f` | `#f0fdfa` |
| `--buy` | Color | `#60a5fa` | `#1d4ed8` |
| `--buy-bg` | Surface / Background | `rgba(96, 165, 250, 0.15)` | `#dbeafe` |
| `--chart-crosshair` | Color | `#5de4c7` | `#0d9488` |
| `--chart-grid` | Border / Divider | `#1c2837` | `#cbd5e1` |
| `--dim` | Typography | `#8393a6` | `#475569` |
| `--font-mono` | Color | `ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Noto Sans Bengali", "Nirmala UI", "Vrinda", monospace` | `ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Noto Sans Bengali", "Nirmala UI", "Vrinda", monospace` |
| `--font-sans` | Color | `Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans Bengali", "Nirmala UI", "Vrinda", sans-serif` | `Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans Bengali", "Nirmala UI", "Vrinda", sans-serif` |
| `--fs-lg` | Color | `14px` | `14px` |
| `--fs-md` | Color | `13px` | `13px` |
| `--fs-sm` | Color | `12px` | `12px` |
| `--fs-xs` | Color | `11px` | `11px` |
| `--glow-down` | Glow / Shadow | `rgba(239, 68, 68, 0.35)` | `rgba(220, 38, 38, 0.25)` |
| `--glow-up` | Glow / Shadow | `rgba(34, 197, 94, 0.35)` | `rgba(13, 148, 136, 0.25)` |
| `--green` | Color | `#34d399` | `#059669` |
| `--green-bg` | Surface / Background | `rgba(52, 211, 153, 0.15)` | `#ecfdf5` |
| `--line` | Border / Divider | `#202c39` | `#e2e8f0` |
| `--modal-bg` | Surface / Background | `rgba(10, 16, 24, 0.88)` | `rgba(15, 23, 42, 0.65)` |
| `--modal-border` | Border / Divider | `#233547` | `#cbd5e1` |
| `--modal-panel` | Surface / Background | `#111a24` | `#ffffff` |
| `--muted` | Typography | `#9aabbd` | `#64748b` |
| `--nav-bg` | Surface / Background | `#0d141d` | `#f8fafc` |
| `--panel` | Surface / Background | `#101822` | `#ffffff` |
| `--panel-hover` | Surface / Background | `#141f2b` | `#f8fafc` |
| `--radius` | Shape / Radius | `10px` | `10px` |
| `--red` | Color | `#f87171` | `#dc2626` |
| `--red-bg` | Surface / Background | `rgba(248, 113, 113, 0.15)` | `#fef2f2` |
| `--sell` | Color | `#fbbf24` | `#b45309` |
| `--sell-bg` | Surface / Background | `rgba(251, 191, 36, 0.15)` | `#fef3c7` |
| `--sim-bg` | Surface / Background | `#14202d` | `#f8fafc` |
| `--sim-border` | Border / Divider | `#233446` | `#cbd5e1` |
| `--soft-line` | Border / Divider | `#1a2531` | `#f1f5f9` |
| `--teal` | Color | `#5de4c7` | `#0d9488` |
| `--teal-bg` | Surface / Background | `#15362f` | `#ccfbf1` |
| `--text` | Typography | `#e5edf5` | `#0f172a` |
| `--tile-neutral` | Color | `#334155` | `#cbd5e1` |


### 6.2 Component CSS Selector Map

| Component Selector | Stylesheet File | Line | Display | Grid / Layout | Position | Background / Color | Flex Wrap |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `.app-shell` | [`frontend/styles.css`](/frontend/styles.css#L276) | `L276` | `grid` | `minmax(0, 1fr) var(--hermes-width, 380px) !important` | — | — | — |
| `.nav-rail` | [`frontend/styles.css`](/frontend/styles.css#L296) | `L296` | `none !important` | — | — | — | — |
| `.nav-rail` | [`frontend/styles.css`](/frontend/styles.css#L303) | `L303` | `flex` | — | — | `var(--nav-bg)` | — |
| `.workspace` | [`frontend/styles.css`](/frontend/styles.css#L437) | `L437` | — | — | `relative` | — | — |
| `.topbar` | [`frontend/styles.css`](/frontend/styles.css#L468) | `L468` | `flex` | — | `sticky` | `rgba(10, 16, 24, 0.88)` | `nowrap` |
| `.topbar-right` | [`frontend/styles.css`](/frontend/styles.css#L516) | `L516` | `flex` | — | — | — | `nowrap` |
| `.topbar` | [`frontend/styles.css`](/frontend/styles.css#L526) | `L526` | `flex` | — | — | — | `nowrap` |
| `.topbar` | [`frontend/styles.css`](/frontend/styles.css#L535) | `L535` | — | — | — | — | — |
| `.topbar` | [`frontend/styles.css`](/frontend/styles.css#L904) | `L904` | — | — | — | — | — |
| `.engine-controls` | [`frontend/styles.css`](/frontend/styles.css#L1098) | `L1098` | `flex` | — | — | — | — |
| `.session-bar` | [`frontend/styles.css`](/frontend/styles.css#L1160) | `L1160` | `flex` | — | — | `#0e161f` | `wrap` |
| `.metric-card` | [`frontend/styles.css`](/frontend/styles.css#L1250) | `L1250` | — | — | — | `var(--panel)` | — |
| `.app-shell` | [`frontend/styles.css`](/frontend/styles.css#L3113) | `L3113` | — | `minmax(0, 1fr) var(--hermes-width, 380px) !important` | — | — | — |
| `.metric-card` | [`frontend/styles.css`](/frontend/styles.css#L3128) | `L3128` | — | — | — | — | — |
| `.app-shell` | [`frontend/styles.css`](/frontend/styles.css#L3138) | `L3138` | — | `minmax(0, 1fr) var(--hermes-width, 380px) !important` | — | — | — |
| `.metric-card` | [`frontend/styles.css`](/frontend/styles.css#L3153) | `L3153` | — | — | — | — | — |
| `.engine-controls` | [`frontend/styles.css`](/frontend/styles.css#L3175) | `L3175` | — | — | — | — | — |
| `.topbar` | [`frontend/styles.css`](/frontend/styles.css#L3235) | `L3235` | `none` | — | — | — | — |
| `.topbar` | [`frontend/styles.css`](/frontend/styles.css#L3239) | `L3239` | — | — | — | — | — |
| `.app-shell` | [`frontend/styles.css`](/frontend/styles.css#L3244) | `L3244` | — | `minmax(0, 1fr) var(--hermes-width, 380px) !important` | — | — | — |
| `.nav-rail` | [`frontend/styles.css`](/frontend/styles.css#L3266) | `L3266` | — | — | — | — | — |
| `.chat-messages` | [`frontend/styles.css`](/frontend/styles.css#L3270) | `L3270` | — | — | — | — | — |
| `.engine-controls` | [`frontend/styles.css`](/frontend/styles.css#L3334) | `L3334` | — | — | — | — | — |
| `.engine-controls` | [`frontend/styles.css`](/frontend/styles.css#L3339) | `L3339` | — | — | — | — | — |
| `.app-shell` | [`frontend/styles.css`](/frontend/styles.css#L3390) | `L3390` | `block` | — | — | — | — |
| `.nav-rail` | [`frontend/styles.css`](/frontend/styles.css#L3394) | `L3394` | `none` | — | — | — | — |
| `.workspace` | [`frontend/styles.css`](/frontend/styles.css#L3398) | `L3398` | — | — | — | — | — |
| `.topbar` | [`frontend/styles.css`](/frontend/styles.css#L3402) | `L3402` | — | — | — | — | — |
| `.topbar-right` | [`frontend/styles.css`](/frontend/styles.css#L3407) | `L3407` | — | — | — | — | — |
| `.topbar-right` | [`frontend/styles.css`](/frontend/styles.css#L3411) | `L3411` | — | — | — | — | — |
| `.engine-controls` | [`frontend/styles.css`](/frontend/styles.css#L3437) | `L3437` | — | — | — | — | — |
| `.engine-controls` | [`frontend/styles.css`](/frontend/styles.css#L3443) | `L3443` | — | — | — | — | — |
| `.engine-controls` | [`frontend/styles.css`](/frontend/styles.css#L3448) | `L3448` | — | — | — | — | — |
| `.session-bar` | [`frontend/styles.css`](/frontend/styles.css#L3452) | `L3452` | — | — | — | — | — |
| `.metric-card` | [`frontend/styles.css`](/frontend/styles.css#L3485) | `L3485` | — | — | — | — | — |
| `.chat-messages` | [`frontend/styles.css`](/frontend/styles.css#L3674) | `L3674` | — | — | — | — | — |
| `.skills-drawer` | [`frontend/styles.css`](/frontend/styles.css#L3927) | `L3927` | — | — | — | `var(--panel)` | — |
| `.model-dropup-menu` | [`frontend/styles.css`](/frontend/styles.css#L5902) | `L5902` | — | — | `absolute` | `var(--panel, #111a24)` | — |
| `.tx-topbar` | [`frontend/styles.css`](/frontend/styles.css#L7847) | `L7847` | `flex` | — | — | `#0d1522` | — |
| `.tx-bottom-split` | [`frontend/styles.css`](/frontend/styles.css#L8075) | `L8075` | `flex` | — | — | — | — |
| `.tx-top-header` | [`frontend/styles.css`](/frontend/styles.css#L8094) | `L8094` | `flex !important` | — | `relative !important` | `#0a0f18 !important` | `wrap !important` |
| `.tx-topbar` | [`frontend/styles.css`](/frontend/styles.css#L8095) | `L8095` | `flex !important` | — | `relative !important` | `#0a0f18 !important` | `wrap !important` |
| `.tx-top-header` | [`frontend/styles.css`](/frontend/styles.css#L8135) | `L8135` | — | — | — | — | `wrap !important` |
| `.tx-topbar` | [`frontend/styles.css`](/frontend/styles.css#L8136) | `L8136` | — | — | — | — | `wrap !important` |
| `.tx-topbar` | [`frontend/styles.css`](/frontend/styles.css#L8221) | `L8221` | — | — | — | — | — |
| `.tx-mw-header` | [`frontend/styles.css`](/frontend/styles.css#L8230) | `L8230` | `flex` | — | — | `#0a0f18` | `nowrap` |
| `.tx-ticket-strip` | [`frontend/styles.css`](/frontend/styles.css#L8472) | `L8472` | `flex` | — | — | `#0d1522` | — |
| `.tx-depth-pane` | [`frontend/styles.css`](/frontend/styles.css#L8684) | `L8684` | `flex` | — | — | `#090e17` | — |
| `#tx-confirm-order-modal` | [`frontend/styles.css`](/frontend/styles.css#L8886) | `L8886` | — | — | — | `#0f172a` | — |
| `.session-bar` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L69) | `L69` | — | — | — | `#ffffff` | — |
| `.metric-card` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L95) | `L95` | — | — | — | `#ffffff` | — |
| `.nav-rail` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L509) | `L509` | — | — | — | `#f8fafc !important` | — |
| `.chat-messages` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L567) | `L567` | — | — | — | `#ffffff !important` | — |
| `.diff-card` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L606) | `L606` | — | — | — | `#ffffff !important` | — |
| `.nav-rail` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L819) | `L819` | — | — | — | `#ccfbf1 !important` | — |
| `.topbar` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L882) | `L882` | — | — | — | `rgba(226, 232, 240, 0.92)` | — |
| `#hermes-resizer` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L969) | `L969` | — | — | `absolute` | `transparent` | — |
| `.app-shell` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L1010) | `L1010` | — | — | — | — | — |
| `.chat-messages` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L1119) | `L1119` | — | — | — | — | — |
| `.diff-card` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L1672) | `L1672` | — | — | — | `var(--panel)` | — |
| `.model-dropup-menu` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L1810) | `L1810` | — | — | `absolute` | `var(--panel, #111a24)` | — |
| `.model-dropup-menu` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L1827) | `L1827` | — | — | — | `#ffffff` | — |
| `.workspace` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L1961) | `L1961` | — | — | — | — | — |
| `.skills-drawer` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L2313) | `L2313` | — | — | — | `#ffffff !important` | — |
| `.skills-drawer` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L3074) | `L3074` | — | — | — | `var(--panel)` | — |
| `.workspace` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L3124) | `L3124` | — | — | `relative !important` | `#ffffff !important` | — |
| `.tx-topbar` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L3132) | `L3132` | — | — | `relative` | `linear-gradient(90deg, #0b4a3c 0%, #0f5...` | — |
| `.tx-top-header` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L3133) | `L3133` | — | — | `relative` | `linear-gradient(90deg, #0b4a3c 0%, #0f5...` | — |
| `.tx-mw-header` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L3339) | `L3339` | `flex !important` | — | — | `linear-gradient(90deg, #0d5241 0%, #146...` | `nowrap !important` |
| `.tx-mw-header` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L3375) | `L3375` | — | — | — | `transparent !important` | — |
| `.tx-mw-header` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L3382) | `L3382` | — | — | — | — | — |
| `.tx-mw-header` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L3383) | `L3383` | — | — | — | — | — |
| `.tx-mw-header` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L3393) | `L3393` | — | — | — | `#8f1d2c !important` | — |
| `.tx-mw-header` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L3398) | `L3398` | — | — | — | `#059669 !important` | — |
| `.tx-mw-header` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L3403) | `L3403` | — | — | — | `#2563eb !important` | — |
| `.tx-mw-header` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L3408) | `L3408` | — | — | — | `#c2410c !important` | — |
| `.tx-mw-header` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L3413) | `L3413` | — | — | — | `#0b4a3c !important` | — |
| `.tx-mw-header` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L3418) | `L3418` | — | — | — | — | — |
| `.tx-mw-header` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L3423) | `L3423` | — | — | — | — | — |
| `.tx-mw-header` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L3424) | `L3424` | — | — | — | — | — |
| `.tx-mw-header` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L3430) | `L3430` | — | — | — | `transparent !important` | — |
| `.tx-mw-header` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L3431) | `L3431` | — | — | — | `transparent !important` | — |
| `.tx-mw-header` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L3432) | `L3432` | — | — | — | `transparent !important` | — |
| `.tx-mw-header` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L3437) | `L3437` | — | — | — | `transparent !important` | — |
| `.tx-ticket-strip` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L3779) | `L3779` | — | — | — | `#e6f6f0 !important` | — |
| `.tx-depth-pane` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L3839) | `L3839` | — | — | — | `#ffffff` | — |
| `#tx-confirm-order-modal` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L3848) | `L3848` | — | — | — | `#ffffff` | — |
| `#tx-order-ticket` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L3882) | `L3882` | — | — | — | `#ffffff !important` | — |
| `.tx-ticket-strip` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L3888) | `L3888` | — | — | — | `#f8fafc !important` | — |
| `.tx-depth-pane` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L3933) | `L3933` | — | — | — | `#ffffff !important` | — |
| `#tx-order-ticket` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L4025) | `L4025` | — | — | — | `linear-gradient(90deg, #0f5c4a 0%, #167...` | — |
| `#tx-order-ticket` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L4026) | `L4026` | — | — | — | `linear-gradient(90deg, #0f5c4a 0%, #167...` | — |
| `.tx-ticket-strip` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L4144) | `L4144` | — | — | — | — | `wrap !important` |
| `.tx-depth-pane` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L4160) | `L4160` | — | — | — | — | — |
| `.tx-top-header` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L4294) | `L4294` | — | — | — | `linear-gradient(90deg, #0b4a3c 0%, #0f5...` | — |
| `.tx-topbar` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L4295) | `L4295` | — | — | — | `linear-gradient(90deg, #0b4a3c 0%, #0f5...` | — |
| `.tx-top-header` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L4335) | `L4335` | — | — | — | `transparent !important` | — |
| `.tx-top-header` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L4351) | `L4351` | — | — | — | `#0d5241 !important` | — |
| `.tx-top-header` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L4352) | `L4352` | — | — | — | `#0d5241 !important` | — |
| `.tx-top-header` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L4353) | `L4353` | — | — | — | `#0d5241 !important` | — |
| `.tx-top-header` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L4366) | `L4366` | — | — | — | `#146a55 !important` | — |
| `.tx-top-header` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L4367) | `L4367` | — | — | — | `#146a55 !important` | — |
| `.tx-top-header` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L4372) | `L4372` | — | — | — | — | — |
| `.tx-top-header` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L4373) | `L4373` | — | — | — | — | — |
| `.tx-top-header` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L4374) | `L4374` | — | — | — | — | — |
| `.tx-top-header` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L4375) | `L4375` | — | — | — | — | — |
| `.tx-top-header` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L4376) | `L4376` | — | — | — | — | — |
| `.tx-top-header` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L4380) | `L4380` | — | — | — | — | — |
| `.tx-top-header` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L4385) | `L4385` | — | — | — | `rgba(255, 255, 255, 0.28) !important` | — |
| `.tx-top-header` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L4390) | `L4390` | — | — | — | `#10b981 !important` | — |
| `.tx-top-header` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L4395) | `L4395` | — | — | — | `#ffffff !important` | — |
| `.tx-top-header` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L4399) | `L4399` | — | — | — | `rgba(16, 185, 129, 0.22) !important` | — |
| `.tx-top-header` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L4406) | `L4406` | — | — | — | `rgba(245, 158, 11, 0.24) !important` | — |
| `.tx-bottom-split` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L4893) | `L4893` | — | — | — | — | — |
| `.chat-messages` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L5318) | `L5318` | — | — | — | `#ffffff !important` | — |
| `.model-dropup-menu` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L5733) | `L5733` | — | — | — | `#ffffff !important` | — |
| `.tx-topbar` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L5814) | `L5814` | — | — | — | — | `wrap !important` |
| `.tx-top-header` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L5815) | `L5815` | — | — | — | — | `wrap !important` |
| `.tx-top-header` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L5856) | `L5856` | `inline-flex !important` | — | — | `transparent !important` | — |
| `.tx-top-header` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L5872) | `L5872` | — | — | — | — | — |
| `.tx-top-header` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L5877) | `L5877` | — | — | — | `rgba(255, 255, 255, 0.1) !important` | — |
| `.tx-top-header` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L5896) | `L5896` | — | — | — | — | — |
| `.tx-top-header` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L5907) | `L5907` | `inline-flex` | — | — | `#dc2626 !important` | — |
| `.tx-top-header` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L5921) | `L5921` | `none !important` | — | — | — | — |
| `.tx-top-header` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L6048) | `L6048` | — | — | — | `#0d5241 !important` | — |
| `.tx-top-header` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L6059) | `L6059` | — | — | — | — | — |
| `.tx-top-header` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L6060) | `L6060` | — | — | — | — | — |
| `#tx-order-ticket` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L6186) | `L6186` | `flex !important` | — | — | — | `nowrap !important` |
| `#tx-order-ticket` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L6267) | `L6267` | — | — | — | `rgba(255, 255, 255, 0.14) !important` | — |
| `#tx-order-ticket` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L6277) | `L6277` | — | — | — | `#fef2f2 !important` | — |
| `.tx-depth-pane` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L6366) | `L6366` | `flex` | — | — | `#ffffff !important` | — |
| `.diff-card` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L6502) | `L6502` | — | — | — | `#ffffff !important` | — |
| `.tx-bottom-split` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L6942) | `L6942` | — | — | — | — | — |
| `.app-shell` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L6963) | `L6963` | — | `minmax(0, 1fr) !important` | — | — | — |
| `.tx-mw-header` | [`frontend/theme_light_hermes.css`](/frontend/theme_light_hermes.css#L6970) | `L6970` | — | — | — | — | — |


### 6.3 DOM Identifiers Index (`frontend/index.html`)

Complete catalog of all **567** distinct element IDs in `frontend/index.html` for UI element location:

| DOM Element ID (`id="..."`) | HTML Tag | Line Number |
| :--- | :--- | :--- |
| `#nav-system-control` | `<a>` | [`frontend/index.html#L31`](/frontend/index.html#L31) |
| `#user-avatar-btn` | `<button>` | [`frontend/index.html#L33`](/frontend/index.html#L33) |
| `#tx-top-header` | `<header>` | [`frontend/index.html#L40`](/frontend/index.html#L40) |
| `#tx-acct-wrap` | `<div>` | [`frontend/index.html#L47`](/frontend/index.html#L47) |
| `#tx-acct-dropdown-btn` | `<button>` | [`frontend/index.html#L48`](/frontend/index.html#L48) |
| `#tx-hdr-client-ac` | `<span>` | [`frontend/index.html#L50`](/frontend/index.html#L50) |
| `#tx-acct-dropdown-menu` | `<div>` | [`frontend/index.html#L52`](/frontend/index.html#L52) |
| `#tx-acct-opt-h9210` | `<button>` | [`frontend/index.html#L54`](/frontend/index.html#L54) |
| `#tx-acct-opt-bp` | `<small>` | [`frontend/index.html#L58`](/frontend/index.html#L58) |
| `#tx-hdr-buying-power` | `<span>` | [`frontend/index.html#L67`](/frontend/index.html#L67) |
| `#tx-hdr-gain-loss` | `<span>` | [`frontend/index.html#L71`](/frontend/index.html#L71) |
| `#tx-hdr-dsex-item` | `<div>` | [`frontend/index.html#L73`](/frontend/index.html#L73) |
| `#tx-hdr-dsex-val` | `<span>` | [`frontend/index.html#L75`](/frontend/index.html#L75) |
| `#topbar-clock-widget` | `<button>` | [`frontend/index.html#L81`](/frontend/index.html#L81) |
| `#market-status-dot` | `<span>` | [`frontend/index.html#L83`](/frontend/index.html#L83) |
| `#market-status-text` | `<span>` | [`frontend/index.html#L84`](/frontend/index.html#L84) |
| `#topbar-tmode-badge` | `<span>` | [`frontend/index.html#L85`](/frontend/index.html#L85) |
| `#market-countdown-text` | `<span>` | [`frontend/index.html#L87`](/frontend/index.html#L87) |
| `#tx-hdr-clock-widget` | `<div>` | [`frontend/index.html#L91`](/frontend/index.html#L91) |
| `#tx-hdr-cal-day` | `<span>` | [`frontend/index.html#L93`](/frontend/index.html#L93) |
| `#tx-hdr-clock-val` | `<span>` | [`frontend/index.html#L94`](/frontend/index.html#L94) |
| `#tx-hdr-cal-widget` | `<div>` | [`frontend/index.html#L96`](/frontend/index.html#L96) |
| `#tx-hdr-cal-date` | `<span>` | [`frontend/index.html#L97`](/frontend/index.html#L97) |
| `#topbar-automation-control` | `<div>` | [`frontend/index.html#L102`](/frontend/index.html#L102) |
| `#topbar-automation-toggle-input` | `<input>` | [`frontend/index.html#L105`](/frontend/index.html#L105) |
| `#topbar-automation-state` | `<span>` | [`frontend/index.html#L108`](/frontend/index.html#L108) |
| `#tx-analyze-decide-btn` | `<button>` | [`frontend/index.html#L112`](/frontend/index.html#L112) |
| `#tx-passive-spy-btn` | `<button>` | [`frontend/index.html#L115`](/frontend/index.html#L115) |
| `#tx-passive-spy-label` | `<span>` | [`frontend/index.html#L115`](/frontend/index.html#L115) |
| `#tx-dse-breadth-strip` | `<section>` | [`frontend/index.html#L120`](/frontend/index.html#L120) |
| `#tx-banner-session` | `<span>` | [`frontend/index.html#L127`](/frontend/index.html#L127) |
| `#tx-banner-date` | `<span>` | [`frontend/index.html#L128`](/frontend/index.html#L128) |
| `#tx-banner-dsex-spark` | `<div>` | [`frontend/index.html#L138`](/frontend/index.html#L138) |
| `#tx-banner-dsex-arrow` | `<span>` | [`frontend/index.html#L150`](/frontend/index.html#L150) |
| `#tx-banner-dsex` | `<strong>` | [`frontend/index.html#L151`](/frontend/index.html#L151) |
| `#tx-banner-dsex-chg` | `<span>` | [`frontend/index.html#L153`](/frontend/index.html#L153) |
| `#tx-banner-dsex-pct` | `<span>` | [`frontend/index.html#L154`](/frontend/index.html#L154) |
| `#tx-banner-ticker-strip` | `<div>` | [`frontend/index.html#L160`](/frontend/index.html#L160) |
| `#tx-ticker-marquee-track` | `<div>` | [`frontend/index.html#L161`](/frontend/index.html#L161) |
| `#tx-breadth-vol` | `<strong>` | [`frontend/index.html#L167`](/frontend/index.html#L167) |
| `#tx-breadth-turnover` | `<strong>` | [`frontend/index.html#L168`](/frontend/index.html#L168) |
| `#tx-breadth-trades` | `<strong>` | [`frontend/index.html#L169`](/frontend/index.html#L169) |
| `#tx-breadth-ytd` | `<strong>` | [`frontend/index.html#L170`](/frontend/index.html#L170) |
| `#tx-breadth-total` | `<strong>` | [`frontend/index.html#L174`](/frontend/index.html#L174) |
| `#tx-breadth-bar-up` | `<span>` | [`frontend/index.html#L176`](/frontend/index.html#L176) |
| `#tx-breadth-bar-down` | `<span>` | [`frontend/index.html#L177`](/frontend/index.html#L177) |
| `#tx-breadth-bar-flat` | `<span>` | [`frontend/index.html#L178`](/frontend/index.html#L178) |
| `#tx-breadth-up` | `<strong>` | [`frontend/index.html#L180`](/frontend/index.html#L180) |
| `#tx-breadth-down` | `<strong>` | [`frontend/index.html#L181`](/frontend/index.html#L181) |
| `#tx-breadth-unchanged` | `<strong>` | [`frontend/index.html#L182`](/frontend/index.html#L182) |
| `#tx-banner-sys-bar` | `<div>` | [`frontend/index.html#L184`](/frontend/index.html#L184) |
| `#tx-banner-last-login` | `<strong>` | [`frontend/index.html#L187`](/frontend/index.html#L187) |
| `#tx-dot-bridge-srv` | `<span>` | [`frontend/index.html#L191`](/frontend/index.html#L191) |
| `#tx-dot-bridge-spy` | `<span>` | [`frontend/index.html#L192`](/frontend/index.html#L192) |
| `#tx-banner-ver` | `<span>` | [`frontend/index.html#L195`](/frontend/index.html#L195) |
| `#tx-banner-settings-btn` | `<button>` | [`frontend/index.html#L198`](/frontend/index.html#L198) |
| `#tx-banner-fullscreen-btn` | `<button>` | [`frontend/index.html#L199`](/frontend/index.html#L199) |
| `#tx-banner-kill-btn` | `<button>` | [`frontend/index.html#L200`](/frontend/index.html#L200) |
| `#tx-ring-cashmap-arc` | `<circle>` | [`frontend/index.html#L213`](/frontend/index.html#L213) |
| `#tx-banner-cashmap` | `<span>` | [`frontend/index.html#L215`](/frontend/index.html#L215) |
| `#tx-ring-netcash-arc` | `<circle>` | [`frontend/index.html#L223`](/frontend/index.html#L223) |
| `#tx-banner-netcash` | `<span>` | [`frontend/index.html#L225`](/frontend/index.html#L225) |
| `#tx-main-nav` | `<nav>` | [`frontend/index.html#L236`](/frontend/index.html#L236) |
| `#tx-nav-trade` | `<button>` | [`frontend/index.html#L237`](/frontend/index.html#L237) |
| `#tx-nav-decisions` | `<button>` | [`frontend/index.html#L238`](/frontend/index.html#L238) |
| `#tx-nav-topstocks` | `<button>` | [`frontend/index.html#L239`](/frontend/index.html#L239) |
| `#tx-nav-heatmap` | `<button>` | [`frontend/index.html#L240`](/frontend/index.html#L240) |
| `#tx-nav-chart` | `<button>` | [`frontend/index.html#L241`](/frontend/index.html#L241) |
| `#tx-nav-rules` | `<button>` | [`frontend/index.html#L242`](/frontend/index.html#L242) |
| `#tx-nav-ledger` | `<button>` | [`frontend/index.html#L243`](/frontend/index.html#L243) |
| `#tx-nav-learning` | `<button>` | [`frontend/index.html#L244`](/frontend/index.html#L244) |
| `#tx-nav-settings` | `<button>` | [`frontend/index.html#L245`](/frontend/index.html#L245) |
| `#stocknow-connection-card` | `<article>` | [`frontend/index.html#L250`](/frontend/index.html#L250) |
| `#stocknow-api-status` | `<strong>` | [`frontend/index.html#L257`](/frontend/index.html#L257) |
| `#stocknow-browser-status` | `<strong>` | [`frontend/index.html#L258`](/frontend/index.html#L258) |
| `#stocknow-prices-synced` | `<strong>` | [`frontend/index.html#L259`](/frontend/index.html#L259) |
| `#stocknow-portfolio-synced` | `<strong>` | [`frontend/index.html#L260`](/frontend/index.html#L260) |
| `#stocknow-active-portfolio` | `<strong>` | [`frontend/index.html#L261`](/frontend/index.html#L261) |
| `#btn-stocknow-launch` | `<button>` | [`frontend/index.html#L264`](/frontend/index.html#L264) |
| `#btn-stocknow-auth` | `<button>` | [`frontend/index.html#L265`](/frontend/index.html#L265) |
| `#btn-stocknow-sync` | `<button>` | [`frontend/index.html#L266`](/frontend/index.html#L266) |
| `#btn-stocknow-logout` | `<button>` | [`frontend/index.html#L267`](/frontend/index.html#L267) |
| `#btn-stocknow-sync-portfolio` | `<button>` | [`frontend/index.html#L268`](/frontend/index.html#L268) |
| `#topbar-kill-btn` | `<button>` | [`frontend/index.html#L271`](/frontend/index.html#L271) |
| `#topbar-handoff-btn` | `<button>` | [`frontend/index.html#L272`](/frontend/index.html#L272) |
| `#topbar-handoff-label` | `<span>` | [`frontend/index.html#L273`](/frontend/index.html#L273) |
| `#topbar-kill-label` | `<span>` | [`frontend/index.html#L274`](/frontend/index.html#L274) |
| `#topbar-status-text` | `<span>` | [`frontend/index.html#L275`](/frontend/index.html#L275) |
| `#topbar-master-toggle` | `<div>` | [`frontend/index.html#L276`](/frontend/index.html#L276) |
| `#topbar-overflow-btn` | `<button>` | [`frontend/index.html#L277`](/frontend/index.html#L277) |
| `#topbar-overflow-menu` | `<div>` | [`frontend/index.html#L278`](/frontend/index.html#L278) |
| `#trading-mode-toggle` | `<div>` | [`frontend/index.html#L279`](/frontend/index.html#L279) |
| `#header-mode-slider` | `<div>` | [`frontend/index.html#L280`](/frontend/index.html#L280) |
| `#topbar-master-label` | `<span>` | [`frontend/index.html#L281`](/frontend/index.html#L281) |
| `#footer-mode-tag` | `<div>` | [`frontend/index.html#L282`](/frontend/index.html#L282) |
| `#bucket-stack` | `<div>` | [`frontend/index.html#L283`](/frontend/index.html#L283) |
| `#holdings-settled-cash` | `<span>` | [`frontend/index.html#L284`](/frontend/index.html#L284) |
| `#holdings-buy-cost` | `<span>` | [`frontend/index.html#L285`](/frontend/index.html#L285) |
| `#holdings-sell-value` | `<span>` | [`frontend/index.html#L286`](/frontend/index.html#L286) |
| `#holdings-unrealized-gain` | `<span>` | [`frontend/index.html#L287`](/frontend/index.html#L287) |
| `#watchlist-source-label` | `<span>` | [`frontend/index.html#L288`](/frontend/index.html#L288) |
| `#overflow-mode-live` | `<button>` | [`frontend/index.html#L289`](/frontend/index.html#L289) |
| `#overflow-mode-polling` | `<button>` | [`frontend/index.html#L290`](/frontend/index.html#L290) |
| `#overflow-tmode-live` | `<button>` | [`frontend/index.html#L291`](/frontend/index.html#L291) |
| `#overflow-tmode-test` | `<button>` | [`frontend/index.html#L292`](/frontend/index.html#L292) |
| `#hdr-mode-live` | `<button>` | [`frontend/index.html#L293`](/frontend/index.html#L293) |
| `#hdr-mode-polling` | `<button>` | [`frontend/index.html#L294`](/frontend/index.html#L294) |
| `#hdr-tmode-dot` | `<span>` | [`frontend/index.html#L295`](/frontend/index.html#L295) |
| `#hdr-tmode-label` | `<span>` | [`frontend/index.html#L296`](/frontend/index.html#L296) |
| `#hdr-tmode-live` | `<button>` | [`frontend/index.html#L297`](/frontend/index.html#L297) |
| `#hdr-tmode-pill` | `<div>` | [`frontend/index.html#L298`](/frontend/index.html#L298) |
| `#hdr-tmode-test` | `<button>` | [`frontend/index.html#L299`](/frontend/index.html#L299) |
| `#pause-button` | `<button>` | [`frontend/index.html#L300`](/frontend/index.html#L300) |
| `#rollback-button` | `<button>` | [`frontend/index.html#L301`](/frontend/index.html#L301) |
| `#run-cycle` | `<button>` | [`frontend/index.html#L302`](/frontend/index.html#L302) |
| `#run-label` | `<span>` | [`frontend/index.html#L302`](/frontend/index.html#L302) |
| `#portfolio-header-badge` | `<span>` | [`frontend/index.html#L303`](/frontend/index.html#L303) |
| `#portfolio-header-badge-dot` | `<span>` | [`frontend/index.html#L304`](/frontend/index.html#L304) |
| `#portfolio-header-badge-text` | `<span>` | [`frontend/index.html#L305`](/frontend/index.html#L305) |
| `#topbar-run-mode-switch` | `<div>` | [`frontend/index.html#L307`](/frontend/index.html#L307) |
| `#topbar-mode-btn-background` | `<button>` | [`frontend/index.html#L308`](/frontend/index.html#L308) |
| `#topbar-mode-btn-onscreen` | `<button>` | [`frontend/index.html#L309`](/frontend/index.html#L309) |
| `#topbar-switching-state` | `<span>` | [`frontend/index.html#L311`](/frontend/index.html#L311) |
| `#settings-handoff-btn` | `<button>` | [`frontend/index.html#L312`](/frontend/index.html#L312) |
| `#settings-handoff-label` | `<span>` | [`frontend/index.html#L313`](/frontend/index.html#L313) |
| `#skills-drawer` | `<div>` | [`frontend/index.html#L314`](/frontend/index.html#L314) |
| `#skills-toggle` | `<button>` | [`frontend/index.html#L315`](/frontend/index.html#L315) |
| `#close-skills` | `<button>` | [`frontend/index.html#L316`](/frontend/index.html#L316) |
| `#adapter-dot` | `<span>` | [`frontend/index.html#L317`](/frontend/index.html#L317) |
| `#adapter-status-text` | `<span>` | [`frontend/index.html#L318`](/frontend/index.html#L318) |
| `#daily-limit-slider` | `<input>` | [`frontend/index.html#L319`](/frontend/index.html#L319) |
| `#key-daily-limit` | `<span>` | [`frontend/index.html#L320`](/frontend/index.html#L320) |
| `#save-keys-btn` | `<button>` | [`frontend/index.html#L321`](/frontend/index.html#L321) |
| `#hermes-model-btn` | `<button>` | [`frontend/index.html#L322`](/frontend/index.html#L322) |
| `#hermes-bottom-model-btn` | `<button>` | [`frontend/index.html#L323`](/frontend/index.html#L323) |
| `#hermes-model-display` | `<span>` | [`frontend/index.html#L324`](/frontend/index.html#L324) |
| `#hermes-resize-handle` | `<div>` | [`frontend/index.html#L325`](/frontend/index.html#L325) |
| `#skills-count` | `<span>` | [`frontend/index.html#L326`](/frontend/index.html#L326) |
| `#lock-cockpit-btn` | `<button>` | [`frontend/index.html#L327`](/frontend/index.html#L327) |
| `#theme-toggle-btn` | `<button>` | [`frontend/index.html#L328`](/frontend/index.html#L328) |
| `#theme-name` | `<span>` | [`frontend/index.html#L328`](/frontend/index.html#L328) |
| `#login-form` | `<form>` | [`frontend/index.html#L329`](/frontend/index.html#L329) |
| `#login-username` | `<input>` | [`frontend/index.html#L330`](/frontend/index.html#L330) |
| `#login-password` | `<input>` | [`frontend/index.html#L331`](/frontend/index.html#L331) |
| `#login-error-msg` | `<span>` | [`frontend/index.html#L332`](/frontend/index.html#L332) |
| `#login-autofill-btn` | `<button>` | [`frontend/index.html#L333`](/frontend/index.html#L333) |
| `#op-backdrop` | `<div>` | [`frontend/index.html#L335`](/frontend/index.html#L335) |
| `#error-banner` | `<div>` | [`frontend/index.html#L338`](/frontend/index.html#L338) |
| `#error-text` | `<span>` | [`frontend/index.html#L338`](/frontend/index.html#L338) |
| `#reset-breaker-btn` | `<button>` | [`frontend/index.html#L338`](/frontend/index.html#L338) |
| `#dismiss-error` | `<button>` | [`frontend/index.html#L338`](/frontend/index.html#L338) |
| `#view-dashboard` | `<div>` | [`frontend/index.html#L340`](/frontend/index.html#L340) |
| `#tx-trade-workspace` | `<div>` | [`frontend/index.html#L341`](/frontend/index.html#L341) |
| `#tx-market-watch` | `<section>` | [`frontend/index.html#L343`](/frontend/index.html#L343) |
| `#category-tabs` | `<div>` | [`frontend/index.html#L347`](/frontend/index.html#L347) |
| `#cat-dse-count` | `<span>` | [`frontend/index.html#L348`](/frontend/index.html#L348) |
| `#cat-all-count` | `<span>` | [`frontend/index.html#L349`](/frontend/index.html#L349) |
| `#cat-gsc-count` | `<span>` | [`frontend/index.html#L350`](/frontend/index.html#L350) |
| `#cat-l1-count` | `<span>` | [`frontend/index.html#L351`](/frontend/index.html#L351) |
| `#cat-l2-count` | `<span>` | [`frontend/index.html#L352`](/frontend/index.html#L352) |
| `#company-count` | `<span>` | [`frontend/index.html#L356`](/frontend/index.html#L356) |
| `#company-search` | `<input>` | [`frontend/index.html#L363`](/frontend/index.html#L363) |
| `#tx-mw-board-select` | `<select>` | [`frontend/index.html#L365`](/frontend/index.html#L365) |
| `#tx-mw-inst-pills` | `<div>` | [`frontend/index.html#L370`](/frontend/index.html#L370) |
| `#tx-mw-sector-select` | `<select>` | [`frontend/index.html#L377`](/frontend/index.html#L377) |
| `#tx-mw-settlement-select` | `<select>` | [`frontend/index.html#L380`](/frontend/index.html#L380) |
| `#filter-hide-z-spot` | `<input>` | [`frontend/index.html#L386`](/frontend/index.html#L386) |
| `#filter-held-only` | `<input>` | [`frontend/index.html#L389`](/frontend/index.html#L389) |
| `#filter-today-traded` | `<input>` | [`frontend/index.html#L394`](/frontend/index.html#L394) |
| `#tx-sync-history-btn` | `<button>` | [`frontend/index.html#L396`](/frontend/index.html#L396) |
| `#tx-sync-curve-label` | `<span>` | [`frontend/index.html#L396`](/frontend/index.html#L396) |
| `#tx-mw-more-cols-btn` | `<button>` | [`frontend/index.html#L398`](/frontend/index.html#L398) |
| `#tx-mw-columns-menu` | `<div>` | [`frontend/index.html#L399`](/frontend/index.html#L399) |
| `#watchlist` | `<table>` | [`frontend/index.html#L406`](/frontend/index.html#L406) |
| `#watchlist-thead` | `<thead>` | [`frontend/index.html#L407`](/frontend/index.html#L407) |
| `#col-curve-signal` | `<th>` | [`frontend/index.html#L412`](/frontend/index.html#L412) |
| `#col-held-mature` | `<th>` | [`frontend/index.html#L435`](/frontend/index.html#L435) |
| `#col-buy-cap` | `<th>` | [`frontend/index.html#L437`](/frontend/index.html#L437) |
| `#watchlist-body` | `<tbody>` | [`frontend/index.html#L440`](/frontend/index.html#L440) |
| `#watchlist-pagination` | `<div>` | [`frontend/index.html#L445`](/frontend/index.html#L445) |
| `#watchlist-prev-page` | `<button>` | [`frontend/index.html#L446`](/frontend/index.html#L446) |
| `#watchlist-page-info` | `<span>` | [`frontend/index.html#L447`](/frontend/index.html#L447) |
| `#watchlist-next-page` | `<button>` | [`frontend/index.html#L448`](/frontend/index.html#L448) |
| `#tx-vertical-splitter` | `<div>` | [`frontend/index.html#L453`](/frontend/index.html#L453) |
| `#tx-bottom-min-btn` | `<button>` | [`frontend/index.html#L455`](/frontend/index.html#L455) |
| `#tx-bottom-split` | `<div>` | [`frontend/index.html#L459`](/frontend/index.html#L459) |
| `#tx-order-ticket` | `<section>` | [`frontend/index.html#L461`](/frontend/index.html#L461) |
| `#tx-ticket-header` | `<div>` | [`frontend/index.html#L462`](/frontend/index.html#L462) |
| `#tx-order-side-toggle` | `<div>` | [`frontend/index.html#L464`](/frontend/index.html#L464) |
| `#tx-side-buy-btn` | `<button>` | [`frontend/index.html#L465`](/frontend/index.html#L465) |
| `#tx-side-sell-btn` | `<button>` | [`frontend/index.html#L466`](/frontend/index.html#L466) |
| `#tx-ticket-header-title` | `<h2>` | [`frontend/index.html#L468`](/frontend/index.html#L468) |
| `#tx-ticket-bp` | `<strong>` | [`frontend/index.html#L471`](/frontend/index.html#L471) |
| `#tx-ticket-gainloss` | `<span>` | [`frontend/index.html#L472`](/frontend/index.html#L472) |
| `#tx-ticket-min-btn` | `<button>` | [`frontend/index.html#L474`](/frontend/index.html#L474) |
| `#tx-ticket-max-btn` | `<button>` | [`frontend/index.html#L475`](/frontend/index.html#L475) |
| `#tx-ticket-symbol-info` | `<div>` | [`frontend/index.html#L481`](/frontend/index.html#L481) |
| `#tx-ticket-cat` | `<span>` | [`frontend/index.html#L482`](/frontend/index.html#L482) |
| `#tx-ticket-sym` | `<strong>` | [`frontend/index.html#L482`](/frontend/index.html#L482) |
| `#tx-acct-chip` | `<div>` | [`frontend/index.html#L483`](/frontend/index.html#L483) |
| `#tx-ticket-avail-qty` | `<strong>` | [`frontend/index.html#L483`](/frontend/index.html#L483) |
| `#tx-ticket-total-qty` | `<strong>` | [`frontend/index.html#L483`](/frontend/index.html#L483) |
| `#tx-ticket-ltp` | `<strong>` | [`frontend/index.html#L484`](/frontend/index.html#L484) |
| `#tx-ticket-chgpct` | `<strong>` | [`frontend/index.html#L484`](/frontend/index.html#L484) |
| `#tx-ticket-minmax` | `<strong>` | [`frontend/index.html#L485`](/frontend/index.html#L485) |
| `#tx-ticket-bidoffer` | `<strong>` | [`frontend/index.html#L486`](/frontend/index.html#L486) |
| `#tx-ticket-lowhigh` | `<strong>` | [`frontend/index.html#L487`](/frontend/index.html#L487) |
| `#tx-order-type` | `<select>` | [`frontend/index.html#L498`](/frontend/index.html#L498) |
| `#tx-order-qty` | `<input>` | [`frontend/index.html#L502`](/frontend/index.html#L502) |
| `#tx-order-price` | `<input>` | [`frontend/index.html#L507`](/frontend/index.html#L507) |
| `#tx-price-up` | `<button>` | [`frontend/index.html#L509`](/frontend/index.html#L509) |
| `#tx-price-down` | `<button>` | [`frontend/index.html#L510`](/frontend/index.html#L510) |
| `#tx-order-tif` | `<select>` | [`frontend/index.html#L520`](/frontend/index.html#L520) |
| `#tx-order-disclosed-qty` | `<input>` | [`frontend/index.html#L524`](/frontend/index.html#L524) |
| `#tx-order-min-fill` | `<input>` | [`frontend/index.html#L528`](/frontend/index.html#L528) |
| `#tx-order-all-or-none` | `<input>` | [`frontend/index.html#L535`](/frontend/index.html#L535) |
| `#tx-depth-table` | `<table>` | [`frontend/index.html#L548`](/frontend/index.html#L548) |
| `#tx-depth-body` | `<tbody>` | [`frontend/index.html#L557`](/frontend/index.html#L557) |
| `#tx-order-submit-btn` | `<button>` | [`frontend/index.html#L567`](/frontend/index.html#L567) |
| `#tx-order-reset-btn` | `<button>` | [`frontend/index.html#L568`](/frontend/index.html#L568) |
| `#tx-ticket-order-val` | `<strong>` | [`frontend/index.html#L571`](/frontend/index.html#L571) |
| `#tx-ticket-fee` | `<strong>` | [`frontend/index.html#L572`](/frontend/index.html#L572) |
| `#tx-ticket-net-val` | `<strong>` | [`frontend/index.html#L573`](/frontend/index.html#L573) |
| `#tx-horizontal-splitter` | `<div>` | [`frontend/index.html#L578`](/frontend/index.html#L578) |
| `#tx-monitor-panel` | `<section>` | [`frontend/index.html#L581`](/frontend/index.html#L581) |
| `#tx-tab-order-list` | `<button>` | [`frontend/index.html#L584`](/frontend/index.html#L584) |
| `#tx-order-count` | `<span>` | [`frontend/index.html#L584`](/frontend/index.html#L584) |
| `#tx-tab-portfolio` | `<button>` | [`frontend/index.html#L585`](/frontend/index.html#L585) |
| `#tx-tab-account-summary` | `<button>` | [`frontend/index.html#L586`](/frontend/index.html#L586) |
| `#tx-tab-order-search` | `<button>` | [`frontend/index.html#L587`](/frontend/index.html#L587) |
| `#tx-monitor-min-btn` | `<button>` | [`frontend/index.html#L590`](/frontend/index.html#L590) |
| `#tx-monitor-max-btn` | `<button>` | [`frontend/index.html#L591`](/frontend/index.html#L591) |
| `#tx-pane-order-list` | `<div>` | [`frontend/index.html#L597`](/frontend/index.html#L597) |
| `#tx-orders-table` | `<table>` | [`frontend/index.html#L599`](/frontend/index.html#L599) |
| `#tx-orders-body` | `<tbody>` | [`frontend/index.html#L615`](/frontend/index.html#L615) |
| `#tx-pane-portfolio` | `<div>` | [`frontend/index.html#L623`](/frontend/index.html#L623) |
| `#tx-portfolio-table` | `<table>` | [`frontend/index.html#L625`](/frontend/index.html#L625) |
| `#active-holdings-body` | `<tbody>` | [`frontend/index.html#L640`](/frontend/index.html#L640) |
| `#active-holdings-foot` | `<tfoot>` | [`frontend/index.html#L643`](/frontend/index.html#L643) |
| `#tx-pane-account-summary` | `<div>` | [`frontend/index.html#L649`](/frontend/index.html#L649) |
| `#tx-acc-strip-bp` | `<strong>` | [`frontend/index.html#L655`](/frontend/index.html#L655) |
| `#tx-acc-customer-no` | `<strong>` | [`frontend/index.html#L661`](/frontend/index.html#L661) |
| `#tx-acc-settled-cash` | `<span>` | [`frontend/index.html#L662`](/frontend/index.html#L662) |
| `#tx-acc-buying-power` | `<strong>` | [`frontend/index.html#L663`](/frontend/index.html#L663) |
| `#tx-acc-blocked` | `<span>` | [`frontend/index.html#L664`](/frontend/index.html#L664) |
| `#tx-acc-unsettled-sales` | `<strong>` | [`frontend/index.html#L665`](/frontend/index.html#L665) |
| `#tx-acc-withdrawable` | `<span>` | [`frontend/index.html#L666`](/frontend/index.html#L666) |
| `#tx-acc-realized-pnl` | `<span>` | [`frontend/index.html#L667`](/frontend/index.html#L667) |
| `#tx-acc-unrealized-pnl` | `<span>` | [`frontend/index.html#L668`](/frontend/index.html#L668) |
| `#tx-account-donut` | `<div>` | [`frontend/index.html#L672`](/frontend/index.html#L672) |
| `#tx-pane-order-search` | `<div>` | [`frontend/index.html#L679`](/frontend/index.html#L679) |
| `#tx-search-sym` | `<input>` | [`frontend/index.html#L681`](/frontend/index.html#L681) |
| `#tx-search-side` | `<select>` | [`frontend/index.html#L682`](/frontend/index.html#L682) |
| `#tx-search-status` | `<select>` | [`frontend/index.html#L687`](/frontend/index.html#L687) |
| `#tx-search-orders-body` | `<tbody>` | [`frontend/index.html#L704`](/frontend/index.html#L704) |
| `#tx-floating-dock-tray` | `<div>` | [`frontend/index.html#L715`](/frontend/index.html#L715) |
| `#tx-floating-bottom-restore` | `<button>` | [`frontend/index.html#L716`](/frontend/index.html#L716) |
| `#tx-floating-ticket-restore` | `<button>` | [`frontend/index.html#L717`](/frontend/index.html#L717) |
| `#tx-floating-monitor-restore` | `<button>` | [`frontend/index.html#L718`](/frontend/index.html#L718) |
| `#tx-decisions-view` | `<section>` | [`frontend/index.html#L724`](/frontend/index.html#L724) |
| `#tx-decisions-sync-btn` | `<button>` | [`frontend/index.html#L731`](/frontend/index.html#L731) |
| `#tx-decisions-refresh-btn` | `<button>` | [`frontend/index.html#L732`](/frontend/index.html#L732) |
| `#tx-decisions-summary-bar` | `<div>` | [`frontend/index.html#L735`](/frontend/index.html#L735) |
| `#tx-dec-live-quotes` | `<strong>` | [`frontend/index.html#L736`](/frontend/index.html#L736) |
| `#tx-dec-verified-curves` | `<strong>` | [`frontend/index.html#L737`](/frontend/index.html#L737) |
| `#tx-dec-h9210-bp` | `<strong>` | [`frontend/index.html#L738`](/frontend/index.html#L738) |
| `#tx-dec-buy-count` | `<strong>` | [`frontend/index.html#L739`](/frontend/index.html#L739) |
| `#tx-dec-sell-count` | `<strong>` | [`frontend/index.html#L740`](/frontend/index.html#L740) |
| `#tx-decisions-table` | `<table>` | [`frontend/index.html#L743`](/frontend/index.html#L743) |
| `#tx-decisions-tbody` | `<tbody>` | [`frontend/index.html#L759`](/frontend/index.html#L759) |
| `#tx-topstocks-view` | `<section>` | [`frontend/index.html#L767`](/frontend/index.html#L767) |
| `#tx-gainer-pct-btn` | `<button>` | [`frontend/index.html#L774`](/frontend/index.html#L774) |
| `#tx-gainer-chg-btn` | `<button>` | [`frontend/index.html#L775`](/frontend/index.html#L775) |
| `#tx-top-gainers-table` | `<table>` | [`frontend/index.html#L784`](/frontend/index.html#L784) |
| `#tx-top-gainers-body` | `<tbody>` | [`frontend/index.html#L788`](/frontend/index.html#L788) |
| `#tx-loser-pct-btn` | `<button>` | [`frontend/index.html#L798`](/frontend/index.html#L798) |
| `#tx-loser-chg-btn` | `<button>` | [`frontend/index.html#L799`](/frontend/index.html#L799) |
| `#tx-top-losers-table` | `<table>` | [`frontend/index.html#L808`](/frontend/index.html#L808) |
| `#tx-top-losers-body` | `<tbody>` | [`frontend/index.html#L812`](/frontend/index.html#L812) |
| `#tx-active-vol-table` | `<table>` | [`frontend/index.html#L825`](/frontend/index.html#L825) |
| `#tx-active-vol-body` | `<tbody>` | [`frontend/index.html#L829`](/frontend/index.html#L829) |
| `#tx-active-trades-table` | `<table>` | [`frontend/index.html#L840`](/frontend/index.html#L840) |
| `#tx-active-trades-body` | `<tbody>` | [`frontend/index.html#L844`](/frontend/index.html#L844) |
| `#tx-active-turnover-table` | `<table>` | [`frontend/index.html#L855`](/frontend/index.html#L855) |
| `#tx-active-turnover-body` | `<tbody>` | [`frontend/index.html#L859`](/frontend/index.html#L859) |
| `#view-heatmap-wrap` | `<div>` | [`frontend/index.html#L867`](/frontend/index.html#L867) |
| `#market-map` | `<section>` | [`frontend/index.html#L868`](/frontend/index.html#L868) |
| `#treemap-sector-select` | `<select>` | [`frontend/index.html#L875`](/frontend/index.html#L875) |
| `#treemap-back-btn` | `<button>` | [`frontend/index.html#L885`](/frontend/index.html#L885) |
| `#treemap-active-view` | `<span>` | [`frontend/index.html#L888`](/frontend/index.html#L888) |
| `#treemap-turnover-badge` | `<span>` | [`frontend/index.html#L889`](/frontend/index.html#L889) |
| `#treemap-container` | `<div>` | [`frontend/index.html#L894`](/frontend/index.html#L894) |
| `#treemap-tooltip` | `<div>` | [`frontend/index.html#L897`](/frontend/index.html#L897) |
| `#sector-gainer-chart-wrap` | `<div>` | [`frontend/index.html#L916`](/frontend/index.html#L916) |
| `#sector-gainer-chart` | `<svg>` | [`frontend/index.html#L917`](/frontend/index.html#L917) |
| `#tx-chart-view` | `<section>` | [`frontend/index.html#L925`](/frontend/index.html#L925) |
| `#tx-chart-symbol-select` | `<select>` | [`frontend/index.html#L929`](/frontend/index.html#L929) |
| `#tx-chart-ltp` | `<span>` | [`frontend/index.html#L930`](/frontend/index.html#L930) |
| `#tx-chart-chg` | `<span>` | [`frontend/index.html#L931`](/frontend/index.html#L931) |
| `#tx-chart-signal-slot` | `<span>` | [`frontend/index.html#L932`](/frontend/index.html#L932) |
| `#tx-chart-curve-meta` | `<span>` | [`frontend/index.html#L935`](/frontend/index.html#L935) |
| `#tx-chart-trade-btn` | `<button>` | [`frontend/index.html#L936`](/frontend/index.html#L936) |
| `#tx-chart-svg-host` | `<div>` | [`frontend/index.html#L947`](/frontend/index.html#L947) |
| `#tx-chart-stats-card` | `<aside>` | [`frontend/index.html#L951`](/frontend/index.html#L951) |
| `#tx-chart-kv-list` | `<div>` | [`frontend/index.html#L953`](/frontend/index.html#L953) |
| `#tx-cs-ltp` | `<strong>` | [`frontend/index.html#L954`](/frontend/index.html#L954) |
| `#tx-cs-range` | `<strong>` | [`frontend/index.html#L955`](/frontend/index.html#L955) |
| `#tx-cs-buy` | `<strong>` | [`frontend/index.html#L956`](/frontend/index.html#L956) |
| `#tx-cs-sell` | `<strong>` | [`frontend/index.html#L957`](/frontend/index.html#L957) |
| `#tx-cs-room` | `<strong>` | [`frontend/index.html#L958`](/frontend/index.html#L958) |
| `#tx-cs-tier` | `<strong>` | [`frontend/index.html#L959`](/frontend/index.html#L959) |
| `#tx-cs-cat` | `<strong>` | [`frontend/index.html#L960`](/frontend/index.html#L960) |
| `#view-rules-wrap` | `<div>` | [`frontend/index.html#L967`](/frontend/index.html#L967) |
| `#rules` | `<section>` | [`frontend/index.html#L968`](/frontend/index.html#L968) |
| `#what-if-card` | `<article>` | [`frontend/index.html#L977`](/frontend/index.html#L977) |
| `#sim-symbol-badge` | `<span>` | [`frontend/index.html#L983`](/frontend/index.html#L983) |
| `#what-if-target-price` | `<strong>` | [`frontend/index.html#L987`](/frontend/index.html#L987) |
| `#what-if-target-pct` | `<span>` | [`frontend/index.html#L988`](/frontend/index.html#L988) |
| `#what-if-slider` | `<input>` | [`frontend/index.html#L991`](/frontend/index.html#L991) |
| `#what-if-gross` | `<strong>` | [`frontend/index.html#L1000`](/frontend/index.html#L1000) |
| `#what-if-fee` | `<strong>` | [`frontend/index.html#L1001`](/frontend/index.html#L1001) |
| `#what-if-net-pnl` | `<strong>` | [`frontend/index.html#L1002`](/frontend/index.html#L1002) |
| `#what-if-return-pct` | `<strong>` | [`frontend/index.html#L1003`](/frontend/index.html#L1003) |
| `#profit-tiers` | `<div>` | [`frontend/index.html#L1015`](/frontend/index.html#L1015) |
| `#pullback-setting` | `<span>` | [`frontend/index.html#L1015`](/frontend/index.html#L1015) |
| `#allocation-form` | `<form>` | [`frontend/index.html#L1016`](/frontend/index.html#L1016) |
| `#buy-allocation` | `<input>` | [`frontend/index.html#L1020`](/frontend/index.html#L1020) |
| `#company-enabled` | `<input>` | [`frontend/index.html#L1026`](/frontend/index.html#L1026) |
| `#save-allocation` | `<button>` | [`frontend/index.html#L1031`](/frontend/index.html#L1031) |
| `#canary-section` | `<section>` | [`frontend/index.html#L1037`](/frontend/index.html#L1037) |
| `#canary-count` | `<span>` | [`frontend/index.html#L1038`](/frontend/index.html#L1038) |
| `#canary-feed` | `<div>` | [`frontend/index.html#L1039`](/frontend/index.html#L1039) |
| `#decision-panel` | `<section>` | [`frontend/index.html#L1043`](/frontend/index.html#L1043) |
| `#decision-count` | `<span>` | [`frontend/index.html#L1045`](/frontend/index.html#L1045) |
| `#cycle-badge` | `<span>` | [`frontend/index.html#L1053`](/frontend/index.html#L1053) |
| `#decision-feed` | `<div>` | [`frontend/index.html#L1055`](/frontend/index.html#L1055) |
| `#view-ledger-wrap` | `<div>` | [`frontend/index.html#L1069`](/frontend/index.html#L1069) |
| `#ledger` | `<section>` | [`frontend/index.html#L1070`](/frontend/index.html#L1070) |
| `#period-pnl` | `<strong>` | [`frontend/index.html#L1079`](/frontend/index.html#L1079) |
| `#period-buy` | `<strong>` | [`frontend/index.html#L1079`](/frontend/index.html#L1079) |
| `#period-sell` | `<strong>` | [`frontend/index.html#L1079`](/frontend/index.html#L1079) |
| `#period-trades` | `<strong>` | [`frontend/index.html#L1079`](/frontend/index.html#L1079) |
| `#trades-body` | `<tbody>` | [`frontend/index.html#L1080`](/frontend/index.html#L1080) |
| `#ledger-range` | `<span>` | [`frontend/index.html#L1081`](/frontend/index.html#L1081) |
| `#tx-learning-view` | `<div>` | [`frontend/index.html#L1087`](/frontend/index.html#L1087) |
| `#tx-learn-total` | `<div>` | [`frontend/index.html#L1094`](/frontend/index.html#L1094) |
| `#tx-learn-win-rate` | `<div>` | [`frontend/index.html#L1099`](/frontend/index.html#L1099) |
| `#tx-learn-buys` | `<div>` | [`frontend/index.html#L1104`](/frontend/index.html#L1104) |
| `#tx-learn-sells` | `<div>` | [`frontend/index.html#L1109`](/frontend/index.html#L1109) |
| `#tx-learn-avg-pnl` | `<div>` | [`frontend/index.html#L1114`](/frontend/index.html#L1114) |
| `#tx-learn-table` | `<table>` | [`frontend/index.html#L1124`](/frontend/index.html#L1124) |
| `#tx-learn-body` | `<tbody>` | [`frontend/index.html#L1139`](/frontend/index.html#L1139) |
| `#view-settings` | `<div>` | [`frontend/index.html#L1147`](/frontend/index.html#L1147) |
| `#system-control` | `<div>` | [`frontend/index.html#L1152`](/frontend/index.html#L1152) |
| `#automation-settings-card` | `<article>` | [`frontend/index.html#L1154`](/frontend/index.html#L1154) |
| `#circuit-state` | `<span>` | [`frontend/index.html#L1167`](/frontend/index.html#L1167) |
| `#master-automation-toggle-input` | `<input>` | [`frontend/index.html#L1171`](/frontend/index.html#L1171) |
| `#master-automation-status-text` | `<span>` | [`frontend/index.html#L1174`](/frontend/index.html#L1174) |
| `#master-automation-toggle` | `<button>` | [`frontend/index.html#L1177`](/frontend/index.html#L1177) |
| `#current-mode-pill` | `<span>` | [`frontend/index.html#L1186`](/frontend/index.html#L1186) |
| `#ingestion-mode-switch` | `<div>` | [`frontend/index.html#L1188`](/frontend/index.html#L1188) |
| `#mode-btn-polling` | `<button>` | [`frontend/index.html#L1189`](/frontend/index.html#L1189) |
| `#mode-btn-live` | `<button>` | [`frontend/index.html#L1199`](/frontend/index.html#L1199) |
| `#settings-runmode-status-line` | `<div>` | [`frontend/index.html#L1210`](/frontend/index.html#L1210) |
| `#settings-active-mode-text` | `<span>` | [`frontend/index.html#L1211`](/frontend/index.html#L1211) |
| `#settings-pending-handoff-state` | `<span>` | [`frontend/index.html#L1212`](/frontend/index.html#L1212) |
| `#settings-trading-mode-wrap` | `<div>` | [`frontend/index.html#L1216`](/frontend/index.html#L1216) |
| `#settings-trading-mode-pill` | `<span>` | [`frontend/index.html#L1222`](/frontend/index.html#L1222) |
| `#settings-trading-mode-toggle` | `<div>` | [`frontend/index.html#L1224`](/frontend/index.html#L1224) |
| `#settings-tmode-live` | `<button>` | [`frontend/index.html#L1225`](/frontend/index.html#L1225) |
| `#settings-tmode-test` | `<button>` | [`frontend/index.html#L1235`](/frontend/index.html#L1235) |
| `#polling-interval-wrap` | `<div>` | [`frontend/index.html#L1248`](/frontend/index.html#L1248) |
| `#polling-interval-display` | `<strong>` | [`frontend/index.html#L1254`](/frontend/index.html#L1254) |
| `#polling-range-slider` | `<input>` | [`frontend/index.html#L1257`](/frontend/index.html#L1257) |
| `#polling-interval-pills` | `<div>` | [`frontend/index.html#L1266`](/frontend/index.html#L1266) |
| `#polling-disabled-hint` | `<div>` | [`frontend/index.html#L1272`](/frontend/index.html#L1272) |
| `#tx-feed-status-card` | `<article>` | [`frontend/index.html#L1277`](/frontend/index.html#L1277) |
| `#tx-feed-cdp-badge` | `<span>` | [`frontend/index.html#L1279`](/frontend/index.html#L1279) |
| `#tx-feed-health-badge` | `<span>` | [`frontend/index.html#L1280`](/frontend/index.html#L1280) |
| `#tx-bridge-attach-btn` | `<button>` | [`frontend/index.html#L1286`](/frontend/index.html#L1286) |
| `#tx-bridge-detach-btn` | `<button>` | [`frontend/index.html#L1287`](/frontend/index.html#L1287) |
| `#tx-extension-setup-hint` | `<div>` | [`frontend/index.html#L1289`](/frontend/index.html#L1289) |
| `#tx-feed-bridge-stats` | `<div>` | [`frontend/index.html#L1297`](/frontend/index.html#L1297) |
| `#tx-feed-tabs-status` | `<div>` | [`frontend/index.html#L1299`](/frontend/index.html#L1299) |
| `#tx-feed-guidance-list` | `<ul>` | [`frontend/index.html#L1305`](/frontend/index.html#L1305) |
| `#risk-caps-card` | `<article>` | [`frontend/index.html#L1312`](/frontend/index.html#L1312) |
| `#risk-caps-form` | `<form>` | [`frontend/index.html#L1319`](/frontend/index.html#L1319) |
| `#caps-kill-switch` | `<input>` | [`frontend/index.html#L1327`](/frontend/index.html#L1327) |
| `#caps-kill-switch-status` | `<span>` | [`frontend/index.html#L1328`](/frontend/index.html#L1328) |
| `#caps-max-order` | `<input>` | [`frontend/index.html#L1336`](/frontend/index.html#L1336) |
| `#caps-max-symbol` | `<input>` | [`frontend/index.html#L1340`](/frontend/index.html#L1340) |
| `#caps-daily-budget` | `<input>` | [`frontend/index.html#L1344`](/frontend/index.html#L1344) |
| `#caps-max-orders` | `<input>` | [`frontend/index.html#L1348`](/frontend/index.html#L1348) |
| `#btn-save-caps` | `<button>` | [`frontend/index.html#L1353`](/frontend/index.html#L1353) |
| `#caps-save-status` | `<span>` | [`frontend/index.html#L1356`](/frontend/index.html#L1356) |
| `#hermes-brain-card` | `<article>` | [`frontend/index.html#L1362`](/frontend/index.html#L1362) |
| `#brain-primary-model` | `<strong>` | [`frontend/index.html#L1374`](/frontend/index.html#L1374) |
| `#brain-primary-provider` | `<span>` | [`frontend/index.html#L1375`](/frontend/index.html#L1375) |
| `#brain-profile-tag` | `<span>` | [`frontend/index.html#L1375`](/frontend/index.html#L1375) |
| `#brain-primary-status` | `<span>` | [`frontend/index.html#L1377`](/frontend/index.html#L1377) |
| `#brain-fallbacks-list` | `<div>` | [`frontend/index.html#L1384`](/frontend/index.html#L1384) |
| `#brain-fallbacks-empty` | `<div>` | [`frontend/index.html#L1385`](/frontend/index.html#L1385) |
| `#brain-last-turn-provider` | `<strong>` | [`frontend/index.html#L1396`](/frontend/index.html#L1396) |
| `#brain-last-turn-model` | `<span>` | [`frontend/index.html#L1397`](/frontend/index.html#L1397) |
| `#brain-last-turn-time` | `<span>` | [`frontend/index.html#L1399`](/frontend/index.html#L1399) |
| `#advanced-settings-card` | `<details>` | [`frontend/index.html#L1409`](/frontend/index.html#L1409) |
| `#api-keys-card` | `<div>` | [`frontend/index.html#L1420`](/frontend/index.html#L1420) |
| `#api-keys-form` | `<form>` | [`frontend/index.html#L1426`](/frontend/index.html#L1426) |
| `#key-telegram-token` | `<input>` | [`frontend/index.html#L1431`](/frontend/index.html#L1431) |
| `#key-telegram-chat` | `<input>` | [`frontend/index.html#L1438`](/frontend/index.html#L1438) |
| `#btn-save-api-keys` | `<button>` | [`frontend/index.html#L1442`](/frontend/index.html#L1442) |
| `#keys-save-status` | `<span>` | [`frontend/index.html#L1445`](/frontend/index.html#L1445) |
| `#fees-card` | `<div>` | [`frontend/index.html#L1451`](/frontend/index.html#L1451) |
| `#bridge-ctrl-card` | `<div>` | [`frontend/index.html#L1467`](/frontend/index.html#L1467) |
| `#adp-mode-text` | `<strong>` | [`frontend/index.html#L1474`](/frontend/index.html#L1474) |
| `#sse-status-badge` | `<span>` | [`frontend/index.html#L1480`](/frontend/index.html#L1480) |
| `#live-dot` | `<span>` | [`frontend/index.html#L1480`](/frontend/index.html#L1480) |
| `#source-badge` | `<span>` | [`frontend/index.html#L1481`](/frontend/index.html#L1481) |
| `#token-button` | `<button>` | [`frontend/index.html#L1482`](/frontend/index.html#L1482) |
| `#overview` | `<div>` | [`frontend/index.html#L1493`](/frontend/index.html#L1493) |
| `#demo-date` | `<div>` | [`frontend/index.html#L1494`](/frontend/index.html#L1494) |
| `#engine-state` | `<div>` | [`frontend/index.html#L1495`](/frontend/index.html#L1495) |
| `#snapshot-label` | `<div>` | [`frontend/index.html#L1496`](/frontend/index.html#L1496) |
| `#overview-sys-link` | `<a>` | [`frontend/index.html#L1497`](/frontend/index.html#L1497) |
| `#overview-sys-dot` | `<span>` | [`frontend/index.html#L1497`](/frontend/index.html#L1497) |
| `#overview-sys-text` | `<span>` | [`frontend/index.html#L1497`](/frontend/index.html#L1497) |
| `#scenario` | `<select>` | [`frontend/index.html#L1498`](/frontend/index.html#L1498) |
| `#next-session` | `<button>` | [`frontend/index.html#L1499`](/frontend/index.html#L1499) |
| `#metric-equity` | `<div>` | [`frontend/index.html#L1500`](/frontend/index.html#L1500) |
| `#metric-total-gain` | `<div>` | [`frontend/index.html#L1500`](/frontend/index.html#L1500) |
| `#metric-cash` | `<div>` | [`frontend/index.html#L1501`](/frontend/index.html#L1501) |
| `#metric-unsettled` | `<div>` | [`frontend/index.html#L1501`](/frontend/index.html#L1501) |
| `#metric-realized` | `<div>` | [`frontend/index.html#L1502`](/frontend/index.html#L1502) |
| `#metric-unrealized` | `<div>` | [`frontend/index.html#L1502`](/frontend/index.html#L1502) |
| `#equity-sparkline` | `<div>` | [`frontend/index.html#L1503`](/frontend/index.html#L1503) |
| `#mature-shares` | `<span>` | [`frontend/index.html#L1504`](/frontend/index.html#L1504) |
| `#locked-shares` | `<span>` | [`frontend/index.html#L1504`](/frontend/index.html#L1504) |
| `#quarantined-count` | `<span>` | [`frontend/index.html#L1504`](/frontend/index.html#L1504) |
| `#fees-paid` | `<span>` | [`frontend/index.html#L1504`](/frontend/index.html#L1504) |
| `#ledger-status` | `<span>` | [`frontend/index.html#L1504`](/frontend/index.html#L1504) |
| `#index-value` | `<div>` | [`frontend/index.html#L1505`](/frontend/index.html#L1505) |
| `#index-change` | `<div>` | [`frontend/index.html#L1505`](/frontend/index.html#L1505) |
| `#pulse-support-val` | `<div>` | [`frontend/index.html#L1506`](/frontend/index.html#L1506) |
| `#pulse-resistance-val` | `<div>` | [`frontend/index.html#L1506`](/frontend/index.html#L1506) |
| `#curve-sessions` | `<div>` | [`frontend/index.html#L1507`](/frontend/index.html#L1507) |
| `#main-chart` | `<div>` | [`frontend/index.html#L1508`](/frontend/index.html#L1508) |
| `#main-chart-tooltip` | `<div>` | [`frontend/index.html#L1508`](/frontend/index.html#L1508) |
| `#execution` | `<div>` | [`frontend/index.html#L1510`](/frontend/index.html#L1510) |
| `#inspector-symbol` | `<h2>` | [`frontend/index.html#L1511`](/frontend/index.html#L1511) |
| `#open-deep-trend` | `<button>` | [`frontend/index.html#L1511`](/frontend/index.html#L1511) |
| `#inspector-sector` | `<span>` | [`frontend/index.html#L1512`](/frontend/index.html#L1512) |
| `#inspector-basis` | `<strong>` | [`frontend/index.html#L1512`](/frontend/index.html#L1512) |
| `#inspector-pnl` | `<strong>` | [`frontend/index.html#L1512`](/frontend/index.html#L1512) |
| `#inspector-return` | `<strong>` | [`frontend/index.html#L1512`](/frontend/index.html#L1512) |
| `#inspector-reason` | `<p>` | [`frontend/index.html#L1513`](/frontend/index.html#L1513) |
| `#lots-body` | `<tbody>` | [`frontend/index.html#L1513`](/frontend/index.html#L1513) |
| `#hermes-sidebar` | `<aside>` | [`frontend/index.html#L1517`](/frontend/index.html#L1517) |
| `#hermes-resizer` | `<div>` | [`frontend/index.html#L1518`](/frontend/index.html#L1518) |
| `#hermes-collapse-btn` | `<button>` | [`frontend/index.html#L1527`](/frontend/index.html#L1527) |
| `#active-conv-title` | `<span>` | [`frontend/index.html#L1533`](/frontend/index.html#L1533) |
| `#tab-hermes-chat` | `<button>` | [`frontend/index.html#L1536`](/frontend/index.html#L1536) |
| `#tab-hermes-conversations` | `<button>` | [`frontend/index.html#L1537`](/frontend/index.html#L1537) |
| `#conversations-badge` | `<span>` | [`frontend/index.html#L1537`](/frontend/index.html#L1537) |
| `#tab-hermes-changes` | `<button>` | [`frontend/index.html#L1538`](/frontend/index.html#L1538) |
| `#changes-badge` | `<span>` | [`frontend/index.html#L1538`](/frontend/index.html#L1538) |
| `#tab-hermes-skills` | `<button>` | [`frontend/index.html#L1539`](/frontend/index.html#L1539) |
| `#skills-badge` | `<span>` | [`frontend/index.html#L1539`](/frontend/index.html#L1539) |
| `#pane-hermes-chat` | `<div>` | [`frontend/index.html#L1543`](/frontend/index.html#L1543) |
| `#chat-messages` | `<div>` | [`frontend/index.html#L1544`](/frontend/index.html#L1544) |
| `#hermes-welcome-message` | `<article>` | [`frontend/index.html#L1545`](/frontend/index.html#L1545) |
| `#chat-safety-note` | `<div>` | [`frontend/index.html#L1550`](/frontend/index.html#L1550) |
| `#hermes-shortcuts-popover` | `<div>` | [`frontend/index.html#L1556`](/frontend/index.html#L1556) |
| `#hermes-shortcuts-close-btn` | `<button>` | [`frontend/index.html#L1559`](/frontend/index.html#L1559) |
| `#chat-quick-prompts` | `<div>` | [`frontend/index.html#L1561`](/frontend/index.html#L1561) |
| `#chip-preview-daily-status` | `<button>` | [`frontend/index.html#L1562`](/frontend/index.html#L1562) |
| `#chip-passive-sync-guide` | `<button>` | [`frontend/index.html#L1563`](/frontend/index.html#L1563) |
| `#hermes-custom-shortcuts-slot` | `<div>` | [`frontend/index.html#L1569`](/frontend/index.html#L1569) |
| `#hermes-add-shortcut-popover` | `<div>` | [`frontend/index.html#L1573`](/frontend/index.html#L1573) |
| `#hermes-add-shortcut-cancel-btn` | `<button>` | [`frontend/index.html#L1576`](/frontend/index.html#L1576) |
| `#hermes-shortcut-label-input` | `<input>` | [`frontend/index.html#L1579`](/frontend/index.html#L1579) |
| `#hermes-shortcut-prompt-input` | `<input>` | [`frontend/index.html#L1580`](/frontend/index.html#L1580) |
| `#hermes-shortcut-save-btn` | `<button>` | [`frontend/index.html#L1582`](/frontend/index.html#L1582) |
| `#hermes-daily-status-btn` | `<button>` | [`frontend/index.html#L1589`](/frontend/index.html#L1589) |
| `#hermes-add-shortcut-btn` | `<button>` | [`frontend/index.html#L1593`](/frontend/index.html#L1593) |
| `#chat-form` | `<form>` | [`frontend/index.html#L1599`](/frontend/index.html#L1599) |
| `#chat-input` | `<textarea>` | [`frontend/index.html#L1601`](/frontend/index.html#L1601) |
| `#hermes-compose-plus-btn` | `<button>` | [`frontend/index.html#L1604`](/frontend/index.html#L1604) |
| `#hermes-model-trigger` | `<button>` | [`frontend/index.html#L1608`](/frontend/index.html#L1608) |
| `#hermes-provider-glyph` | `<span>` | [`frontend/index.html#L1610`](/frontend/index.html#L1610) |
| `#provider-prefix-label` | `<span>` | [`frontend/index.html#L1613`](/frontend/index.html#L1613) |
| `#hermes-active-model-name` | `<strong>` | [`frontend/index.html#L1614`](/frontend/index.html#L1614) |
| `#model-dropup-menu` | `<div>` | [`frontend/index.html#L1616`](/frontend/index.html#L1616) |
| `#model-dropdown-list` | `<div>` | [`frontend/index.html#L1618`](/frontend/index.html#L1618) |
| `#hermes-voice-btn` | `<button>` | [`frontend/index.html#L1625`](/frontend/index.html#L1625) |
| `#chat-send` | `<button>` | [`frontend/index.html#L1628`](/frontend/index.html#L1628) |
| `#pane-hermes-conversations` | `<div>` | [`frontend/index.html#L1638`](/frontend/index.html#L1638) |
| `#new-conversation-btn` | `<button>` | [`frontend/index.html#L1640`](/frontend/index.html#L1640) |
| `#conversations-list` | `<div>` | [`frontend/index.html#L1645`](/frontend/index.html#L1645) |
| `#pane-hermes-changes` | `<div>` | [`frontend/index.html#L1651`](/frontend/index.html#L1651) |
| `#changes-badge-count` | `<span>` | [`frontend/index.html#L1655`](/frontend/index.html#L1655) |
| `#rollback-pane-btn` | `<button>` | [`frontend/index.html#L1658`](/frontend/index.html#L1658) |
| `#refresh-changes-btn` | `<button>` | [`frontend/index.html#L1661`](/frontend/index.html#L1661) |
| `#changes-diff-list` | `<div>` | [`frontend/index.html#L1665`](/frontend/index.html#L1665) |
| `#files-changed-list` | `<div>` | [`frontend/index.html#L1669`](/frontend/index.html#L1669) |
| `#changes-checkpoints-list` | `<div>` | [`frontend/index.html#L1670`](/frontend/index.html#L1670) |
| `#pane-hermes-skills` | `<div>` | [`frontend/index.html#L1674`](/frontend/index.html#L1674) |
| `#rollback-skills-btn` | `<button>` | [`frontend/index.html#L1677`](/frontend/index.html#L1677) |
| `#skills-list` | `<div>` | [`frontend/index.html#L1684`](/frontend/index.html#L1684) |
| `#btn-add-cron` | `<button>` | [`frontend/index.html#L1689`](/frontend/index.html#L1689) |
| `#crons-list` | `<div>` | [`frontend/index.html#L1691`](/frontend/index.html#L1691) |
| `#hermes-memory-preview` | `<div>` | [`frontend/index.html#L1697`](/frontend/index.html#L1697) |
| `#user-md-preview` | `<div>` | [`frontend/index.html#L1702`](/frontend/index.html#L1702) |
| `#memory-md-preview` | `<div>` | [`frontend/index.html#L1708`](/frontend/index.html#L1708) |
| `#durable-facts-list` | `<div>` | [`frontend/index.html#L1714`](/frontend/index.html#L1714) |
| `#checkpoints-list` | `<div>` | [`frontend/index.html#L1718`](/frontend/index.html#L1718) |
| `#floating-hermes-open` | `<button>` | [`frontend/index.html#L1725`](/frontend/index.html#L1725) |
| `#tx-confirm-order-modal` | `<dialog>` | [`frontend/index.html#L1732`](/frontend/index.html#L1732) |
| `#tx-confirm-banner` | `<div>` | [`frontend/index.html#L1734`](/frontend/index.html#L1734) |
| `#tx-confirm-banner-title` | `<h3>` | [`frontend/index.html#L1735`](/frontend/index.html#L1735) |
| `#tx-confirm-subtitle` | `<div>` | [`frontend/index.html#L1737`](/frontend/index.html#L1737) |
| `#tx-confirm-side` | `<strong>` | [`frontend/index.html#L1742`](/frontend/index.html#L1742) |
| `#tx-confirm-price` | `<strong>` | [`frontend/index.html#L1746`](/frontend/index.html#L1746) |
| `#tx-confirm-qty` | `<strong>` | [`frontend/index.html#L1747`](/frontend/index.html#L1747) |
| `#tx-confirm-fee` | `<strong>` | [`frontend/index.html#L1748`](/frontend/index.html#L1748) |
| `#tx-confirm-order-val` | `<strong>` | [`frontend/index.html#L1751`](/frontend/index.html#L1751) |
| `#tx-confirm-net-val` | `<strong>` | [`frontend/index.html#L1752`](/frontend/index.html#L1752) |
| `#tx-confirm-submit-btn` | `<button>` | [`frontend/index.html#L1756`](/frontend/index.html#L1756) |
| `#tx-confirm-cancel-btn` | `<button>` | [`frontend/index.html#L1757`](/frontend/index.html#L1757) |
| `#deep-trend-modal` | `<dialog>` | [`frontend/index.html#L1762`](/frontend/index.html#L1762) |
| `#modal-backdrop` | `<div>` | [`frontend/index.html#L1763`](/frontend/index.html#L1763) |
| `#modal-company-sector` | `<span>` | [`frontend/index.html#L1767`](/frontend/index.html#L1767) |
| `#modal-company-category` | `<span>` | [`frontend/index.html#L1767`](/frontend/index.html#L1767) |
| `#modal-company-title` | `<h2>` | [`frontend/index.html#L1768`](/frontend/index.html#L1768) |
| `#modal-company-sub` | `<span>` | [`frontend/index.html#L1768`](/frontend/index.html#L1768) |
| `#modal-price` | `<span>` | [`frontend/index.html#L1770`](/frontend/index.html#L1770) |
| `#modal-change` | `<span>` | [`frontend/index.html#L1771`](/frontend/index.html#L1771) |
| `#modal-signal-tag` | `<span>` | [`frontend/index.html#L1772`](/frontend/index.html#L1772) |
| `#deep-timeframe-tabs` | `<div>` | [`frontend/index.html#L1776`](/frontend/index.html#L1776) |
| `#modal-close-btn` | `<button>` | [`frontend/index.html#L1782`](/frontend/index.html#L1782) |
| `#deep-support-val` | `<strong>` | [`frontend/index.html#L1798`](/frontend/index.html#L1798) |
| `#deep-resistance-val` | `<strong>` | [`frontend/index.html#L1799`](/frontend/index.html#L1799) |
| `#deep-chart-container` | `<div>` | [`frontend/index.html#L1802`](/frontend/index.html#L1802) |
| `#deep-trend-chart-mount` | `<div>` | [`frontend/index.html#L1803`](/frontend/index.html#L1803) |
| `#deep-chart-tooltip` | `<div>` | [`frontend/index.html#L1804`](/frontend/index.html#L1804) |
| `#fundamentals-grid` | `<div>` | [`frontend/index.html#L1817`](/frontend/index.html#L1817) |
| `#fund-pe` | `<strong>` | [`frontend/index.html#L1818`](/frontend/index.html#L1818) |
| `#fund-eps` | `<strong>` | [`frontend/index.html#L1819`](/frontend/index.html#L1819) |
| `#fund-nav` | `<strong>` | [`frontend/index.html#L1820`](/frontend/index.html#L1820) |
| `#fund-mcap` | `<strong>` | [`frontend/index.html#L1821`](/frontend/index.html#L1821) |
| `#fund-div` | `<strong>` | [`frontend/index.html#L1822`](/frontend/index.html#L1822) |
| `#fund-paidup` | `<strong>` | [`frontend/index.html#L1823`](/frontend/index.html#L1823) |
| `#fund-52w` | `<strong>` | [`frontend/index.html#L1824`](/frontend/index.html#L1824) |
| `#fund-cat` | `<strong>` | [`frontend/index.html#L1825`](/frontend/index.html#L1825) |
| `#modal-sim-name` | `<span>` | [`frontend/index.html#L1835`](/frontend/index.html#L1835) |
| `#modal-sim-target-price` | `<strong>` | [`frontend/index.html#L1840`](/frontend/index.html#L1840) |
| `#modal-sim-target-pct` | `<span>` | [`frontend/index.html#L1841`](/frontend/index.html#L1841) |
| `#modal-sim-slider` | `<input>` | [`frontend/index.html#L1844`](/frontend/index.html#L1844) |
| `#modal-sim-gross` | `<strong>` | [`frontend/index.html#L1853`](/frontend/index.html#L1853) |
| `#modal-sim-fee` | `<strong>` | [`frontend/index.html#L1854`](/frontend/index.html#L1854) |
| `#modal-sim-net-pnl` | `<strong>` | [`frontend/index.html#L1855`](/frontend/index.html#L1855) |
| `#modal-sim-return-pct` | `<strong>` | [`frontend/index.html#L1856`](/frontend/index.html#L1856) |
| `#operator-modal` | `<dialog>` | [`frontend/index.html#L1865`](/frontend/index.html#L1865) |
| `#op-title` | `<h2>` | [`frontend/index.html#L1868`](/frontend/index.html#L1868) |
| `#op-close-btn` | `<button>` | [`frontend/index.html#L1869`](/frontend/index.html#L1869) |
| `#login-gate-overlay` | `<dialog>` | [`frontend/index.html#L1878`](/frontend/index.html#L1878) |
| `#login-title` | `<h2>` | [`frontend/index.html#L1882`](/frontend/index.html#L1882) |
| `#toast` | `<div>` | [`frontend/index.html#L1888`](/frontend/index.html#L1888) |


### 6.4 JavaScript Controllers & UI Functions (`frontend/app.js`, `charts.js`, `hermes_ui.js`)

Complete index of all **202** JavaScript controller and rendering functions:

| Function | Module File | Line | Role / Category |
| :--- | :--- | :--- | :--- |
| `$()` | [`frontend/app.js`](/frontend/app.js#L11) | `L11` | UI Controller |
| `plainInt()` | [`frontend/app.js`](/frontend/app.js#L14) | `L14` | UI Controller |
| `formatTimestamp()` | [`frontend/app.js`](/frontend/app.js#L19) | `L19` | Formatter / Utility |
| `element()` | [`frontend/app.js`](/frontend/app.js#L61) | `L61` | UI Controller |
| `svgElement()` | [`frontend/app.js`](/frontend/app.js#L68) | `L68` | UI Controller |
| `currency()` | [`frontend/app.js`](/frontend/app.js#L74) | `L74` | UI Controller |
| `percentage()` | [`frontend/app.js`](/frontend/app.js#L81) | `L81` | UI Controller |
| `sessionDate()` | [`frontend/app.js`](/frontend/app.js#L86) | `L86` | UI Controller |
| `setText()` | [`frontend/app.js`](/frontend/app.js#L90) | `L90` | DOM Updater / State Sync |
| `setPnl()` | [`frontend/app.js`](/frontend/app.js#L95) | `L95` | DOM Updater / State Sync |
| `tone()` | [`frontend/app.js`](/frontend/app.js#L103) | `L103` | UI Controller |
| `badge()` | [`frontend/app.js`](/frontend/app.js#L114) | `L114` | UI Controller |
| `notify()` | [`frontend/app.js`](/frontend/app.js#L142) | `L142` | UI Controller |
| `showError()` | [`frontend/app.js`](/frontend/app.js#L163) | `L163` | UI Controller |
| `api()` | [`frontend/app.js`](/frontend/app.js#L178) | `L178` | API Client / Ingestion |
| `updateControls()` | [`frontend/app.js`](/frontend/app.js#L215) | `L215` | DOM Updater / State Sync |
| `refresh()` | [`frontend/app.js`](/frontend/app.js#L261) | `L261` | UI Controller |
| `mutate()` | [`frontend/app.js`](/frontend/app.js#L277) | `L277` | UI Controller |
| `isLiveSource()` | [`frontend/app.js`](/frontend/app.js#L286) | `L286` | UI Controller |
| `renderPortfolioHeaderBadge()` | [`frontend/app.js`](/frontend/app.js#L298) | `L298` | DOM Renderer |
| `renderSnapshot()` | [`frontend/app.js`](/frontend/app.js#L365) | `L365` | DOM Renderer |
| `renderEquitySparkline()` | [`frontend/app.js`](/frontend/app.js#L441) | `L441` | DOM Renderer |
| `renderActiveHoldings()` | [`frontend/app.js`](/frontend/app.js#L455) | `L455` | DOM Renderer |
| `renderBuckets()` | [`frontend/app.js`](/frontend/app.js#L606) | `L606` | DOM Renderer |
| `cell()` | [`frontend/app.js`](/frontend/app.js#L639) | `L639` | UI Controller |
| `selectCompany()` | [`frontend/app.js`](/frontend/app.js#L641) | `L641` | Event Handler / State Transition |
| `formatCompactNumber()` | [`frontend/app.js`](/frontend/app.js#L648) | `L648` | Formatter / Utility |
| `renderWatchlist()` | [`frontend/app.js`](/frontend/app.js#L656) | `L656` | DOM Renderer |
| `buildSymbolCell()` | [`frontend/app.js`](/frontend/app.js#L790) | `L790` | UI Controller |
| `buildCurveCell()` | [`frontend/app.js`](/frontend/app.js#L829) | `L829` | Canvas / Chart Geometry |
| `buildSignalCell()` | [`frontend/app.js`](/frontend/app.js#L845) | `L845` | UI Controller |
| `renderCanaryTheses()` | [`frontend/app.js`](/frontend/app.js#L995) | `L995` | DOM Renderer |
| `renderInspector()` | [`frontend/app.js`](/frontend/app.js#L1029) | `L1029` | DOM Renderer |
| `isBuyDecision()` | [`frontend/app.js`](/frontend/app.js#L1068) | `L1068` | UI Controller |
| `isSellDecision()` | [`frontend/app.js`](/frontend/app.js#L1074) | `L1074` | UI Controller |
| `isLockDecision()` | [`frontend/app.js`](/frontend/app.js#L1080) | `L1080` | UI Controller |
| `isBlockedDecision()` | [`frontend/app.js`](/frontend/app.js#L1097) | `L1097` | UI Controller |
| `renderDecisions()` | [`frontend/app.js`](/frontend/app.js#L1120) | `L1120` | DOM Renderer |
| `renderLedger()` | [`frontend/app.js`](/frontend/app.js#L1208) | `L1208` | DOM Renderer |
| `initMarketMapResizeObserver()` | [`frontend/app.js`](/frontend/app.js#L1412) | `L1412` | UI Controller |
| `initTheme()` | [`frontend/app.js`](/frontend/app.js#L1438) | `L1438` | UI Controller |
| `setTheme()` | [`frontend/app.js`](/frontend/app.js#L1442) | `L1442` | DOM Updater / State Sync |
| `toggleTheme()` | [`frontend/app.js`](/frontend/app.js#L1453) | `L1453` | Event Handler / State Transition |
| `tickMarketClock()` | [`frontend/app.js`](/frontend/app.js#L1458) | `L1458` | UI Controller |
| `tickClock()` | [`frontend/app.js`](/frontend/app.js#L1569) | `L1569` | UI Controller |
| `renderAutomationControlBar()` | [`frontend/app.js`](/frontend/app.js#L1578) | `L1578` | DOM Renderer |
| `setAutomationConfig()` | [`frontend/app.js`](/frontend/app.js#L1919) | `L1919` | DOM Updater / State Sync |
| `setHandoffPendingState()` | [`frontend/app.js`](/frontend/app.js#L2042) | `L2042` | DOM Updater / State Sync |
| `executeRunModeHandoff()` | [`frontend/app.js`](/frontend/app.js#L2060) | `L2060` | UI Controller |
| `executeHandoff()` | [`frontend/app.js`](/frontend/app.js#L2085) | `L2085` | UI Controller |
| `switchToLiveHours()` | [`frontend/app.js`](/frontend/app.js#L2186) | `L2186` | Event Handler / State Transition |
| `switchToTestMode()` | [`frontend/app.js`](/frontend/app.js#L2195) | `L2195` | Event Handler / State Transition |
| `initRealtimeStream()` | [`frontend/app.js`](/frontend/app.js#L2247) | `L2247` | UI Controller |
| `switchView()` | [`frontend/app.js`](/frontend/app.js#L2273) | `L2273` | Event Handler / State Transition |
| `initViewRouter()` | [`frontend/app.js`](/frontend/app.js#L2346) | `L2346` | UI Controller |
| `initScrollSpy()` | [`frontend/app.js`](/frontend/app.js#L2378) | `L2378` | UI Controller |
| `updateActiveNav()` | [`frontend/app.js`](/frontend/app.js#L2391) | `L2391` | DOM Updater / State Sync |
| `smoothCurvePath()` | [`frontend/charts.js`](/frontend/charts.js#L8) | `L8` | Canvas / Chart Geometry |
| `getBezierPointAtContinuousIndex()` | [`frontend/charts.js`](/frontend/charts.js#L31) | `L31` | Canvas / Chart Geometry |
| `renderMainChart()` | [`frontend/charts.js`](/frontend/charts.js#L63) | `L63` | DOM Renderer |
| `x()` | [`frontend/charts.js`](/frontend/charts.js#L95) | `L95` | UI Controller |
| `y()` | [`frontend/charts.js`](/frontend/charts.js#L96) | `L96` | UI Controller |
| `sparkline()` | [`frontend/charts.js`](/frontend/charts.js#L352) | `L352` | Canvas / Chart Geometry |
| `squarify()` | [`frontend/charts.js`](/frontend/charts.js#L369) | `L369` | Canvas / Chart Geometry |
| `layoutRow()` | [`frontend/charts.js`](/frontend/charts.js#L379) | `L379` | UI Controller |
| `worst()` | [`frontend/charts.js`](/frontend/charts.js#L426) | `L426` | UI Controller |
| `showTreemapTooltip()` | [`frontend/charts.js`](/frontend/charts.js#L463) | `L463` | Canvas / Chart Geometry |
| `hideTreemapTooltip()` | [`frontend/charts.js`](/frontend/charts.js#L476) | `L476` | Canvas / Chart Geometry |
| `renderMarketMap()` | [`frontend/charts.js`](/frontend/charts.js#L481) | `L481` | DOM Renderer |
| `renderTopSectorsChart()` | [`frontend/charts.js`](/frontend/charts.js#L660) | `L660` | DOM Renderer |
| `renderGainerChart()` | [`frontend/charts.js`](/frontend/charts.js#L820) | `L820` | DOM Renderer |
| `updateWhatIfSimulator()` | [`frontend/charts.js`](/frontend/charts.js#L825) | `L825` | DOM Updater / State Sync |
| `updateModalSimulator()` | [`frontend/charts.js`](/frontend/charts.js#L869) | `L869` | DOM Updater / State Sync |
| `openDeepTrendModal()` | [`frontend/charts.js`](/frontend/charts.js#L908) | `L908` | UI Controller |
| `closeDeepTrendModal()` | [`frontend/charts.js`](/frontend/charts.js#L1017) | `L1017` | UI Controller |
| `renderDeepTrendChart()` | [`frontend/charts.js`](/frontend/charts.js#L1027) | `L1027` | DOM Renderer |
| `x()` | [`frontend/charts.js`](/frontend/charts.js#L1055) | `L1055` | UI Controller |
| `y()` | [`frontend/charts.js`](/frontend/charts.js#L1056) | `L1056` | UI Controller |
| `initCharts()` | [`frontend/charts.js`](/frontend/charts.js#L1311) | `L1311` | Canvas / Chart Geometry |
| `renderHermesSkills()` | [`frontend/hermes_ui.js`](/frontend/hermes_ui.js#L8) | `L8` | DOM Renderer |
| `createCard()` | [`frontend/hermes_ui.js`](/frontend/hermes_ui.js#L23) | `L23` | UI Controller |
| `loadHermesOSState()` | [`frontend/hermes_ui.js`](/frontend/hermes_ui.js#L83) | `L83` | API Client / Ingestion |
| `renderSkillCardHtml()` | [`frontend/hermes_ui.js`](/frontend/hermes_ui.js#L122) | `L122` | DOM Renderer |
| `renderHermesBrainCard()` | [`frontend/hermes_ui.js`](/frontend/hermes_ui.js#L185) | `L185` | DOM Renderer |
| `renderHermesCronJobs()` | [`frontend/hermes_ui.js`](/frontend/hermes_ui.js#L235) | `L235` | DOM Renderer |
| `formatChatMarkdown()` | [`frontend/hermes_ui.js`](/frontend/hermes_ui.js#L303) | `L303` | Formatter / Utility |
| `syncQuickPromptsPlacement()` | [`frontend/hermes_ui.js`](/frontend/hermes_ui.js#L344) | `L344` | Event Handler / State Transition |
| `addMessage()` | [`frontend/hermes_ui.js`](/frontend/hermes_ui.js#L349) | `L349` | Hermes Copilot / Chat UI |
| `isOrderPreview()` | [`frontend/hermes_ui.js`](/frontend/hermes_ui.js#L370) | `L370` | Hermes Copilot / Chat UI |
| `renderOrderPreviewCard()` | [`frontend/hermes_ui.js`](/frontend/hermes_ui.js#L380) | `L380` | DOM Renderer |
| `sendChat()` | [`frontend/hermes_ui.js`](/frontend/hermes_ui.js#L599) | `L599` | Hermes Copilot / Chat UI |
| `initHermesSidebar()` | [`frontend/hermes_ui.js`](/frontend/hermes_ui.js#L834) | `L834` | Hermes Copilot / Chat UI |
| `applyWidth()` | [`frontend/hermes_ui.js`](/frontend/hermes_ui.js#L842) | `L842` | UI Controller |
| `onMouseMove()` | [`frontend/hermes_ui.js`](/frontend/hermes_ui.js#L876) | `L876` | UI Controller |
| `onMouseUp()` | [`frontend/hermes_ui.js`](/frontend/hermes_ui.js#L882) | `L882` | UI Controller |
| `loadConversations()` | [`frontend/hermes_ui.js`](/frontend/hermes_ui.js#L979) | `L979` | API Client / Ingestion |
| `switchConversation()` | [`frontend/hermes_ui.js`](/frontend/hermes_ui.js#L1013) | `L1013` | Event Handler / State Transition |
| `createNewConversation()` | [`frontend/hermes_ui.js`](/frontend/hermes_ui.js#L1042) | `L1042` | UI Controller |
| `formatRelativeTime()` | [`frontend/hermes_ui.js`](/frontend/hermes_ui.js#L1069) | `L1069` | Formatter / Utility |
| `escapeHtml()` | [`frontend/hermes_ui.js`](/frontend/hermes_ui.js#L1083) | `L1083` | UI Controller |
| `executeRollback()` | [`frontend/hermes_ui.js`](/frontend/hermes_ui.js#L1093) | `L1093` | UI Controller |
| `updateProviderGlyph()` | [`frontend/hermes_ui.js`](/frontend/hermes_ui.js#L1148) | `L1148` | DOM Updater / State Sync |
| `_hermesProviderMeta()` | [`frontend/hermes_ui.js`](/frontend/hermes_ui.js#L1161) | `L1161` | Hermes Copilot / Chat UI |
| `loadHermesModels()` | [`frontend/hermes_ui.js`](/frontend/hermes_ui.js#L1184) | `L1184` | API Client / Ingestion |
| `switchHermesModel()` | [`frontend/hermes_ui.js`](/frontend/hermes_ui.js#L1243) | `L1243` | Hermes Copilot / Chat UI |
| `loadRiskCapsSettings()` | [`frontend/hermes_ui.js`](/frontend/hermes_ui.js#L1268) | `L1268` | API Client / Ingestion |
| `saveRiskCapsSettings()` | [`frontend/hermes_ui.js`](/frontend/hermes_ui.js#L1302) | `L1302` | DOM Updater / State Sync |
| `loadApiKeysSettings()` | [`frontend/hermes_ui.js`](/frontend/hermes_ui.js#L1369) | `L1369` | API Client / Ingestion |
| `saveApiKeysSettings()` | [`frontend/hermes_ui.js`](/frontend/hermes_ui.js#L1394) | `L1394` | API Client / Ingestion |
| `checkAuthSession()` | [`frontend/hermes_ui.js`](/frontend/hermes_ui.js#L1433) | `L1433` | UI Controller |
| `openOperatorProfile()` | [`frontend/hermes_ui.js`](/frontend/hermes_ui.js#L1451) | `L1451` | UI Controller |
| `closeOperatorProfile()` | [`frontend/hermes_ui.js`](/frontend/hermes_ui.js#L1456) | `L1456` | UI Controller |
| `handleOperatorLogin()` | [`frontend/hermes_ui.js`](/frontend/hermes_ui.js#L1461) | `L1461` | Event Handler / State Transition |
| `handleOperatorLogout()` | [`frontend/hermes_ui.js`](/frontend/hermes_ui.js#L1490) | `L1490` | Event Handler / State Transition |
| `markKeysDirty()` | [`frontend/hermes_ui.js`](/frontend/hermes_ui.js#L1500) | `L1500` | UI Controller |
| `initAuthAndSettings()` | [`frontend/hermes_ui.js`](/frontend/hermes_ui.js#L1510) | `L1510` | DOM Updater / State Sync |
| `loadSystemChanges()` | [`frontend/hermes_ui.js`](/frontend/hermes_ui.js#L1608) | `L1608` | API Client / Ingestion |
| `loadCustomShortcuts()` | [`frontend/hermes_ui.js`](/frontend/hermes_ui.js#L1698) | `L1698` | API Client / Ingestion |
| `saveCustomShortcuts()` | [`frontend/hermes_ui.js`](/frontend/hermes_ui.js#L1708) | `L1708` | UI Controller |
| `renderCustomShortcuts()` | [`frontend/hermes_ui.js`](/frontend/hermes_ui.js#L1716) | `L1716` | DOM Renderer |
| `initHermesChatListeners()` | [`frontend/hermes_ui.js`](/frontend/hermes_ui.js#L1747) | `L1747` | Hermes Copilot / Chat UI |
| `closeAllShortcutPopovers()` | [`frontend/hermes_ui.js`](/frontend/hermes_ui.js#L1759) | `L1759` | UI Controller |
| `runPromptAndClose()` | [`frontend/hermes_ui.js`](/frontend/hermes_ui.js#L1765) | `L1765` | UI Controller |
| `toggleShortcutsPopover()` | [`frontend/hermes_ui.js`](/frontend/hermes_ui.js#L1775) | `L1775` | Event Handler / State Transition |
| `syncSendReady()` | [`frontend/hermes_ui.js`](/frontend/hermes_ui.js#L1848) | `L1848` | Event Handler / State Transition |
| `setStockNowBusy()` | [`frontend/hermes_ui.js`](/frontend/hermes_ui.js#L1927) | `L1927` | DOM Updater / State Sync |
| `updateSourceBadgeToLive()` | [`frontend/hermes_ui.js`](/frontend/hermes_ui.js#L1932) | `L1932` | DOM Updater / State Sync |
| `runBridgeAction()` | [`frontend/hermes_ui.js`](/frontend/hermes_ui.js#L1940) | `L1940` | UI Controller |
| `toTradeXpressSymbol()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L37) | `L37` | UI Controller |
| `cleanSymbol()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L43) | `L43` | UI Controller |
| `calcBrokerFee()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L48) | `L48` | UI Controller |
| `formatMoney()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L54) | `L54` | Formatter / Utility |
| `formatPlainInt()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L59) | `L59` | Formatter / Utility |
| `formatPct()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L63) | `L63` | Formatter / Utility |
| `switchNavView()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L70) | `L70` | Event Handler / State Transition |
| `switchMonPane()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L143) | `L143` | Event Handler / State Transition |
| `updateOrderTicketCalculations()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L167) | `L167` | DOM Updater / State Sync |
| `selectSymbolForTicket()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L196) | `L196` | Event Handler / State Transition |
| `setOrderSide()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L282) | `L282` | DOM Updater / State Sync |
| `quickSell()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L297) | `L297` | UI Controller |
| `renderMarketDepthTable()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L313) | `L313` | DOM Renderer |
| `_attachDepthClickToFill()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L379) | `L379` | UI Controller |
| `_isLiveStage2()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L393) | `L393` | UI Controller |
| `submitOrderPreview()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L397) | `L397` | Hermes Copilot / Chat UI |
| `openConfirmModal()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L439) | `L439` | UI Controller |
| `executeConfirmedOrder()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L483) | `L483` | UI Controller |
| `loadOrders()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L541) | `L541` | API Client / Ingestion |
| `renderOrdersTable()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L553) | `L553` | DOM Renderer |
| `cancelOrder()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L599) | `L599` | UI Controller |
| `loadLearningSummary()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L618) | `L618` | API Client / Ingestion |
| `renderLearningView()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L630) | `L630` | DOM Renderer |
| `loadFeedStatus()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L668) | `L668` | API Client / Ingestion |
| `controlBridge()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L680) | `L680` | UI Controller |
| `renderFeedStatusCard()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L699) | `L699` | DOM Renderer |
| `renderAccountDonut()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L803) | `L803` | DOM Renderer |
| `renderDseMarketBanner()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L883) | `L883` | DOM Renderer |
| `getCompanyPct()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L966) | `L966` | UI Controller |
| `getCompanyChg()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L967) | `L967` | UI Controller |
| `buildPass()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L988) | `L988` | UI Controller |
| `updateBottomDockSummary()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L1094) | `L1094` | DOM Updater / State Sync |
| `updateFromSnapshot()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L1104) | `L1104` | DOM Updater / State Sync |
| `setText()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L1260) | `L1260` | DOM Updater / State Sync |
| `showToast()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L1265) | `L1265` | UI Controller |
| `saveDockLayout()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L1282) | `L1282` | UI Controller |
| `applyDockLayout()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L1290) | `L1290` | UI Controller |
| `initAccountDropdown()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L1358) | `L1358` | UI Controller |
| `initDockResizersAndMinimize()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L1385) | `L1385` | UI Controller |
| `onMove()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L1492) | `L1492` | UI Controller |
| `onUp()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L1503) | `L1503` | UI Controller |
| `onMove()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L1523) | `L1523` | UI Controller |
| `onUp()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L1542) | `L1542` | UI Controller |
| `readGridPrefs()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L1597) | `L1597` | UI Controller |
| `saveGridPrefs()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L1613) | `L1613` | UI Controller |
| `getWatchlistColumns()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L1621) | `L1621` | UI Controller |
| `reorderKeysInPrefs()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L1637) | `L1637` | UI Controller |
| `attachSpreadsheetHandlers()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L1660) | `L1660` | Event Handler / State Transition |
| `onMove()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L1691) | `L1691` | UI Controller |
| `onUp()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L1699) | `L1699` | UI Controller |
| `bindWatchlistHeaderSpreadsheet()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L1766) | `L1766` | UI Controller |
| `syncTableSpreadsheet()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L1774) | `L1774` | Event Handler / State Transition |
| `reorderRowCells()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L1794) | `L1794` | UI Controller |
| `renderColumnsMenu()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L1812) | `L1812` | DOM Renderer |
| `initWatchlistToolbar()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L1860) | `L1860` | UI Controller |
| `getWatchlistToolbarState()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L1899) | `L1899` | UI Controller |
| `init()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L1910) | `L1910` | UI Controller |
| `updateCurveButtonLabel()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L2075) | `L2075` | Canvas / Chart Geometry |
| `sync30dCurves()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L2086) | `L2086` | Canvas / Chart Geometry |
| `runDecisionRecalculation()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L2129) | `L2129` | UI Controller |
| `loadDecisions()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L2172) | `L2172` | API Client / Ingestion |
| `bindTopStocksAndChart()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L2271) | `L2271` | Canvas / Chart Geometry |
| `renderTopStocksView()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L2334) | `L2334` | DOM Renderer |
| `fmtNum()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L2339) | `L2339` | UI Controller |
| `fmtInt()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L2340) | `L2340` | UI Controller |
| `getChgPct()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L2341) | `L2341` | UI Controller |
| `getChgAbs()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L2342) | `L2342` | UI Controller |
| `renderBoardRows()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L2344) | `L2344` | DOM Renderer |
| `fullCols()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L2408) | `L2408` | UI Controller |
| `renderChartView()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L2454) | `L2454` | DOM Renderer |
| `extractCurvePts()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L2466) | `L2466` | Canvas / Chart Geometry |
| `q()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L2530) | `L2530` | UI Controller |
| `xOf()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L2566) | `L2566` | UI Controller |
| `yOf()` | [`frontend/tradexpress_ui.js`](/frontend/tradexpress_ui.js#L2567) | `L2567` | UI Controller |


### 6.5 Hermes Agent Plugin Tool Registry (`plugins/humming_bird/tools.py`)

Complete catalog of all **25** registered Hermes tools powering chat commands and UI interactions:

| Tool Name | Category | Line Range | Purpose / Description |
| :--- | :--- | :--- | :--- |
| `hb_portfolio` | Read Tool | [`plugins/humming_bird/tools.py#L90`](/plugins/humming_bird/tools.py#L90-L155) | Fetch current portfolio state from kernel API. |
| `hb_watchlist` | Read Tool | [`plugins/humming_bird/tools.py#L158`](/plugins/humming_bird/tools.py#L158-L164) | Fetch watchlist filtered optionally by tier from kernel API. |
| `hb_inspect_curve` | Read Tool | [`plugins/humming_bird/tools.py#L167`](/plugins/humming_bird/tools.py#L167-L175) | Inspect price curve and support/resistance analysis for a symbol. |
| `hb_market_open` | Read Tool | [`plugins/humming_bird/tools.py#L178`](/plugins/humming_bird/tools.py#L178-L180) | Check if DSE market is currently open. |
| `hb_canaries` | Read Tool | [`plugins/humming_bird/tools.py#L183`](/plugins/humming_bird/tools.py#L183-L185) | Retrieve active canary theses from kernel API. |
| `hb_lots` | Read Tool | [`plugins/humming_bird/tools.py#L188`](/plugins/humming_bird/tools.py#L188-L194) | Fetch tax lots and T+2 maturity status. |
| `hb_set_tier` | Write / Order Tool | [`plugins/humming_bird/tools.py#L199`](/plugins/humming_bird/tools.py#L199-L210) | Set watchlist tier for a company. |
| `hb_set_allocation` | Write / Order Tool | [`plugins/humming_bird/tools.py#L213`](/plugins/humming_bird/tools.py#L213-L236) | Set buy allocation percentage for a symbol. |
| `hb_quarantine_canary` | Write / Order Tool | [`plugins/humming_bird/tools.py#L239`](/plugins/humming_bird/tools.py#L239-L252) | Trigger emergency crash quarantine (90% liquidation, 10% canary probe). |
| `hb_restore_quarantine` | Write / Order Tool | [`plugins/humming_bird/tools.py#L255`](/plugins/humming_bird/tools.py#L255-L268) | Restore a company from crash quarantine back into active status. |
| `hb_sync` | Broker Session & Sync Tool | [`plugins/humming_bird/tools.py#L271`](/plugins/humming_bird/tools.py#L271-L279) | Trigger sync with StockNow market data. |
| `hb_place_order` | Write / Order Tool | [`plugins/humming_bird/tools.py#L294`](/plugins/humming_bird/tools.py#L294-L373) | Submit virtual BUY or SELL order enforcing constraints and authorization. |
| `hb_rollback_last` | Write / Order Tool | [`plugins/humming_bird/tools.py#L376`](/plugins/humming_bird/tools.py#L376-L378) | Roll back the last state checkpoint atomically. |
| `hb_automation_get` | Engine / Automation Tool | [`plugins/humming_bird/tools.py#L381`](/plugins/humming_bird/tools.py#L381-L383) | Fetch current automation settings from the trading kernel. |
| `hb_automation_set` | Engine / Automation Tool | [`plugins/humming_bird/tools.py#L386`](/plugins/humming_bird/tools.py#L386-L415) | Configure trading automation switches, ingestion mode, or polling cadence. |
| `hb_scheduler` | Engine / Automation Tool | [`plugins/humming_bird/tools.py#L418`](/plugins/humming_bird/tools.py#L418-L427) | Control or inspect the market scheduler background loop. |
| `hb_run_cycle` | Engine / Automation Tool | [`plugins/humming_bird/tools.py#L430`](/plugins/humming_bird/tools.py#L430-L443) | Trigger an immediate AutoTrader cycle. |
| `hb_stocknow_session` | Broker Session & Sync Tool | [`plugins/humming_bird/tools.py#L446`](/plugins/humming_bird/tools.py#L446-L459) | Manage live Playwright session for StockNow integration. |
| `hb_mode_get` | Mode & Risk Caps Tool | [`plugins/humming_bird/tools.py#L462`](/plugins/humming_bird/tools.py#L462-L464) | Get active trading mode from kernel. |
| `hb_mode_set` | Mode & Risk Caps Tool | [`plugins/humming_bird/tools.py#L467`](/plugins/humming_bird/tools.py#L467-L483) | Set trading mode in kernel (TEST_OFFHOURS or LIVE_HOURS). |
| `hb_caps_get` | Mode & Risk Caps Tool | [`plugins/humming_bird/tools.py#L486`](/plugins/humming_bird/tools.py#L486-L488) | Get active risk caps and daily limits from kernel. |
| `hb_caps_set` | Mode & Risk Caps Tool | [`plugins/humming_bird/tools.py#L491`](/plugins/humming_bird/tools.py#L491-L528) | Set or lower risk limits in kernel. Raising a limit requires confirm=true. |
| `hb_feed_status` | Read Tool | [`plugins/humming_bird/tools.py#L531`](/plugins/humming_bird/tools.py#L531-L533) | Check TradeXpress passive feed freshness and get step-by-step operator tab guidance. |
| `hb_learning_review` | Read Tool | [`plugins/humming_bird/tools.py#L536`](/plugins/humming_bird/tools.py#L536-L548) | Review trade learning logs, win rates by tier (L1 vs L2), slippage, and post-market reflection metrics. |
| `hb_analyze_market` | Read Tool | [`plugins/humming_bird/tools.py#L551`](/plugins/humming_bird/tools.py#L551-L553) | Fetch deterministic BUY/SELL/WAIT/BLOCKED decision table from real quotes and 30d DSE curves. |


### 6.6 Frontend Stylesheets (`frontend/*.css`)

| Stylesheet File | Lines | Purpose |
| :--- | :--- | :--- |
| `styles.css` | 9092 | Core design tokens, layout & widgets |
| `theme_light_hermes.css` | 6979 | Daylight overrides & Hermes IDE sidebar |


### 6.7 Frontend API Contract Invocations (`frontend/*.js`)

| Endpoint Invocated | Direction | Purpose |
| :--- | :--- | :--- |
| `/api/auth/login` | Cockpit UI -> Kernel | Synchronous state mutation or telemetry poll |
| `/api/auth/logout` | Cockpit UI -> Kernel | Synchronous state mutation or telemetry poll |
| `/api/auth/session` | Cockpit UI -> Kernel | Synchronous state mutation or telemetry poll |
| `/api/automation/circuit-breaker/reset` | Cockpit UI -> Kernel | Synchronous state mutation or telemetry poll |
| `/api/automation/config` | Cockpit UI -> Kernel | Synchronous state mutation or telemetry poll |
| `/api/automation/cycle` | Cockpit UI -> Kernel | Synchronous state mutation or telemetry poll |
| `/api/automation/handoff` | Cockpit UI -> Kernel | Synchronous state mutation or telemetry poll |
| `/api/automation/kill` | Cockpit UI -> Kernel | Synchronous state mutation or telemetry poll |
| `/api/automation/pause` | Cockpit UI -> Kernel | Synchronous state mutation or telemetry poll |
| `/api/caps` | Cockpit UI -> Kernel | Synchronous state mutation or telemetry poll |
| `/api/demo/advance` | Cockpit UI -> Kernel | Synchronous state mutation or telemetry poll |
| `/api/hermes/bridge/state` | Cockpit UI -> Kernel | Synchronous state mutation or telemetry poll |
| `/api/hermes/conversations` | Cockpit UI -> Kernel | Synchronous state mutation or telemetry poll |
| `/api/hermes/model` | Cockpit UI -> Kernel | Synchronous state mutation or telemetry poll |
| `/api/hermes/models` | Cockpit UI -> Kernel | Synchronous state mutation or telemetry poll |
| `/api/hermes/rollback` | Cockpit UI -> Kernel | Synchronous state mutation or telemetry poll |
| `/api/portfolio` | Cockpit UI -> Kernel | Synchronous state mutation or telemetry poll |
| `/api/settings/keys` | Cockpit UI -> Kernel | Synchronous state mutation or telemetry poll |
| `/api/stocknow/all-shares` | Cockpit UI -> Kernel | Synchronous state mutation or telemetry poll |
| `/api/stocknow/session` | Cockpit UI -> Kernel | Synchronous state mutation or telemetry poll |
| `/api/stocknow/sync-market` | Cockpit UI -> Kernel | Synchronous state mutation or telemetry poll |
| `/api/stocknow/sync-portfolio` | Cockpit UI -> Kernel | Synchronous state mutation or telemetry poll |
| `/api/system/changes` | Cockpit UI -> Kernel | Synchronous state mutation or telemetry poll |
| `/k/order` | Cockpit UI -> Kernel | Synchronous state mutation or telemetry poll |


### 6.8 Frontend DOM ↔ JS Binding & Orphan ID Health Audit

Automated verification of dynamic DOM queries (`$(...)` and `getElementById(...)`) against `frontend/index.html`:


- **Total JS Element Queries:** 354

- **Total HTML Declared IDs:** 567

- **Matched Dynamic Bindings:** 354 (100% resolution)

- **Orphan Critical IDs:** 0


| Status | Query ID | Queried In | Resolution |
| :--- | :--- | :--- | :--- |
| :white_check_mark: Clean | *All queried DOM elements exist in `index.html`* | `frontend/*.js` | Cleanly bound without null references |

---

## 7. Hermes Tool ↔ Kernel Route ↔ Skills Graph & Environment Variable Registry

### 7.1 Hermes Plugin Tool ↔ Kernel Endpoint ↔ Skills Matrix (`plugins/humming_bird/tools.py`)

Mapping all **25** Hermes agent tools to their deterministic kernel API endpoints and procedural skill references:


| Tool Name | Kernel Endpoint | Associated Skill | Skill Purpose | Tool Description |
| :--- | :--- | :--- | :--- | :--- |
| `hb_analyze_market` | `/k/decisions/analyze` | `tradexpress_passive_safety` | Trading Operations | Fetch deterministic BUY/SELL/WAIT/BLOCKED decision table from real quotes and 30d DSE curves. |
| `hb_automation_get` | `/k/automation` | `tradexpress_passive_safety` | Automation & Polling Cadence | Fetch current automation settings from the trading kernel. |
| `hb_automation_set` | `/k/automation` | `tradexpress_passive_safety` | Master Automation Switch | Configure trading automation switches, ingestion mode, or polling cadence. |
| `hb_canaries` | `/k/canaries` | `canary_90_10` | Canary Theses & Solvency Monitoring | Retrieve active canary theses from kernel API. |
| `hb_caps_get` | `/k/caps` | `tradexpress_passive_safety` | Risk Caps & Daily Budget Inspection | Get active risk caps and daily limits from kernel. |
| `hb_caps_set` | `/k/caps` | `tradexpress_passive_safety` | Autonomous Lowering / Operator Raising | Set or lower risk limits in kernel. Raising a limit requires confirm=true. |
| `hb_feed_status` | `/k/feed-status` | `tradexpress_passive_safety` | Trading Operations | Check TradeXpress passive feed freshness and get step-by-step operator tab guidance. |
| `hb_inspect_curve` | *Internal / Engine* | `gsc_tiers` | 7-30 Session Curve Trend & Zones | Inspect price curve and support/resistance analysis for a symbol. |
| `hb_learning_review` | `/k/learning/summary` | `tradexpress_passive_safety` | Trading Operations | Review trade learning logs, win rates by tier (L1 vs L2), slippage, and post-market reflection metrics. |
| `hb_lots` | `/k/lots` | `sequential_no_regret` | 3-Bucket Rolling Lots & Runner Scaling | Fetch tax lots and T+2 maturity status. |
| `hb_market_open` | `/k/market-open` | `stocknow_dse_quirks` | DSE Schedule Gate (10:00–14:10) | Check if DSE market is currently open. |
| `hb_mode_get` | `/k/mode` | `tradexpress_passive_safety` | Trading Mode Inspection | Get active trading mode from kernel. |
| `hb_mode_set` | `/k/mode` | `tradexpress_passive_safety` | LIVE_HOURS vs TEST_OFFHOURS Toggle | Set trading mode in kernel (TEST_OFFHOURS or LIVE_HOURS). |
| `hb_place_order` | `/k/order` | `sequential_no_regret` | 2-Step Order Confirmation & Strict No-Loss | Submit virtual BUY or SELL order enforcing constraints and authorization. |
| `hb_portfolio` | `/k/portfolio` | `sequential_no_regret` | Portfolio Valuation & T+2 State | Fetch current portfolio state from kernel API. |
| `hb_quarantine_canary` | `/k/quarantine` | `canary_90_10` | 90/10 Emergency Split & Crash Quarantine | Trigger emergency crash quarantine (90% liquidation, 10% canary probe). |
| `hb_restore_quarantine` | `/k/quarantine` | `canary_90_10` | Quarantine Recovery & Re-listing | Restore a company from crash quarantine back into active status. |
| `hb_rollback_last` | `/k/rollback` | `sequential_no_regret` | Atomic State Rollback Checkpoint | Roll back the last state checkpoint atomically. |
| `hb_run_cycle` | `/k/cycle` | `stocknow_dse_quirks` | Deterministic AutoTrader Cycle | Trigger an immediate AutoTrader cycle. |
| `hb_scheduler` | `/k/scheduler` | `tradexpress_passive_safety` | Trading Operations | Control or inspect the market scheduler background loop. |
| `hb_set_allocation` | `/k/allocation` | `gsc_tiers` | Per-Symbol Capital Allocation % | Set buy allocation percentage for a symbol. |
| `hb_set_tier` | `/k/tier` | `gsc_tiers` | Watchlist Tier Allocation & Promotion | Set watchlist tier for a company. |
| `hb_stocknow_session` | `/k/stocknow/session` | `stocknow_dse_quirks` | Broker Session & Auth Status | Manage live Playwright session for StockNow integration. |
| `hb_sync` | `/k/sync` | `stocknow_dse_quirks` | Portfolio, Favorites & Market Sync | Trigger sync with StockNow market data. |
| `hb_watchlist` | `/k/watchlist` | `gsc_tiers` | GSC Master, L1 Turnaround, L2 Scalp Tiers | Fetch watchlist filtered optionally by tier from kernel API. |


### 7.2 Repository Environment Variables & Configuration Registry

Complete catalog of environment variables, default settings, and operational scopes across the system:


| Environment Variable | Default Value | Required | Operational Scope | Architectural Purpose |
| :--- | :--- | :--- | :--- | :--- |
| `KERNEL_TOKEN` | `(random uuid)` | Yes | Kernel API Auth | X-Kernel-Token secret protecting standalone trading kernel |
| `DATABASE_URL` | `sqlite:///backend/data/hummingbird.db` | No | Persistence | SQLite database path (WAL mode enforced) |
| `OPERATOR_USERNAME` | `hasib` | No | Cockpit Auth | Cockpit web dashboard operator username |
| `OPERATOR_PASSWORD` | `admin123` | No | Cockpit Auth | Cockpit web dashboard operator password |
| `COCKPIT_API_TOKEN` | `` | No | Cockpit Auth | Optional bearer token for external API invocations |
| `HERMES_GATEWAY_URL` | `http://127.0.0.1:8642` | No | Hermes Bridge | Nous Research Hermes Agent Gateway HTTP/SSE endpoint |
| `HERMES_PROFILE` | `hummingbird` | No | Hermes Bridge | Hermes profile name enforcing zero-secret tool isolation |
| `STOCKNOW_LIVE_PORTFOLIO_ID` | `164580` | No | StockNow Broker | LankaBangla Securities target portfolio identifier |
| `STOCKNOW_TEST_PORTFOLIO_ID` | `164580` | No | StockNow Broker | Test portfolio identifier for write safety validation |
| `STOCKNOW_USERNAME` | `` | Conditional | StockNow Broker | Operator phone/login for StockNow API re-auth |
| `STOCKNOW_PASSWORD` | `` | Conditional | StockNow Broker | Operator password for StockNow API re-auth |
| `TRADEXPRESS_CDP_URL` | `http://127.0.0.1:9222` | No | TradeXpress CDP | Chrome DevTools Protocol port for passive sniffing |
| `PRICE_MAX_DEVIATION_PCT` | `1.5` | No | Risk Caps | Maximum allowed price deviation % from LTP for sanity guard |
| `TELEGRAM_BOT_TOKEN` | `` | No | Alerts & Notifications | Telegram bot API token for push trade alerts and dead-man switch |
| `TELEGRAM_CHAT_ID` | `` | No | Alerts & Notifications | Telegram chat ID for trade notifications and daily summaries |


### 7.3 Code Health & Complexity Radar

Functions requiring architectural attention (> 70 lines or nesting depth >= 4):


| File | Function / Method | Length (Lines) | Max Nesting Depth | Recommendation |
| :--- | :--- | :--- | :--- | :--- |
| `backend/adapters/base.py` | `validate_tradexpress_order_safety` | 93 | 4 | Acceptable; well-scoped logic |
| `backend/adapters/stocknow_adapter.py` | `quote` | 18 | 4 | Acceptable; well-scoped logic |
| `backend/adapters/stocknow_api.py` | `login` | 62 | 4 | Acceptable; well-scoped logic |
| `backend/adapters/stocknow_api.py` | `_request` | 113 | 5 | Decompose into sub-functions |
| `backend/adapters/stocknow_api.py` | `_check_ledger_for_trade` | 40 | 4 | Acceptable; well-scoped logic |
| `backend/adapters/stocknow_client.py` | `_launch_internal` | 82 | 6 | Acceptable; well-scoped logic |
| `backend/adapters/stocknow_client.py` | `_ensure_authenticated_internal` | 189 | 7 | Decompose into sub-functions |
| `backend/adapters/stocknow_client.py` | `_discover_portfolio_internal` | 66 | 5 | Acceptable; well-scoped logic |
| `backend/adapters/stocknow_executor.py` | `match_ledger_entry` | 58 | 4 | Acceptable; well-scoped logic |
| `backend/adapters/stocknow_executor.py` | `notify_order_failure` | 88 | 4 | Acceptable; well-scoped logic |
| `backend/adapters/stocknow_executor.py` | `execute_order` | 116 | 3 | Decompose into sub-functions |
| `backend/adapters/stocknow_executor.py` | `_ensure_dialog_handler` | 28 | 5 | Acceptable; well-scoped logic |
| `backend/adapters/stocknow_executor.py` | `_on_dialog` | 19 | 4 | Acceptable; well-scoped logic |
| `backend/adapters/stocknow_executor.py` | `execute_order` | 153 | 3 | Decompose into sub-functions |
| `backend/adapters/stocknow_market_sync.py` | `_normalize_history_series` | 16 | 6 | Acceptable; well-scoped logic |
| `backend/adapters/stocknow_market_sync.py` | `extract_quotes_from_payload` | 88 | 6 | Acceptable; well-scoped logic |
| `backend/adapters/stocknow_market_sync.py` | `fetch_stocknow_live_market_data` | 278 | 6 | Decompose into sub-functions |
| `backend/adapters/stocknow_market_sync.py` | `fetch_sym_history` | 52 | 4 | Acceptable; well-scoped logic |
| `backend/adapters/stocknow_market_sync.py` | `_extract_quotes_from_stocknow_impl` | 163 | 5 | Decompose into sub-functions |
| `backend/adapters/stocknow_market_sync.py` | `_sync_in_session` | 103 | 5 | Decompose into sub-functions |
| `backend/adapters/stocknow_portfolio_sync.py` | `_find_portfolio_dict` | 17 | 5 | Acceptable; well-scoped logic |
| `backend/adapters/stocknow_portfolio_sync.py` | `extract_hummingbird_portfolio` | 69 | 6 | Acceptable; well-scoped logic |
| `backend/adapters/stocknow_portfolio_sync.py` | `_extract_hummingbird_portfolio_from_browser_impl` | 123 | 7 | Decompose into sub-functions |
| `backend/adapters/stocknow_portfolio_sync.py` | `_execute_reconciliation` | 170 | 3 | Decompose into sub-functions |
| `backend/adapters/stocknow_portfolio_sync.py` | `sync_stocknow_portfolio_via_api` | 77 | 5 | Acceptable; well-scoped logic |
| `backend/adapters/tradexpress/cdp_daemon.py` | `_run_loop` | 142 | 6 | Decompose into sub-functions |
| `backend/adapters/tradexpress/history_provider.py` | `sanitize_price_history` | 21 | 4 | Acceptable; well-scoped logic |
| `backend/adapters/tradexpress/history_provider.py` | `parse_daily_history_candles` | 110 | 6 | Decompose into sub-functions |
| `backend/adapters/tradexpress/history_provider.py` | `sync_watchlist_real_history` | 128 | 7 | Decompose into sub-functions |
| `backend/adapters/tradexpress/live_executor.py` | `validate_preflight` | 115 | 4 | Decompose into sub-functions |
| `backend/adapters/tradexpress/live_executor.py` | `_check_with_session` | 71 | 4 | Acceptable; well-scoped logic |
| `backend/adapters/tradexpress/live_executor.py` | `execute_live_order` | 269 | 5 | Decompose into sub-functions |
| `backend/adapters/tradexpress/passive_feed.py` | `parse_ember_market_watch_rows` | 125 | 4 | Decompose into sub-functions |
| `backend/adapters/tradexpress/passive_feed.py` | `get_feed_health_and_guidance` | 62 | 8 | Acceptable; well-scoped logic |
| `backend/adapters/tradexpress/passive_feed.py` | `ingest_passive_snapshot` | 306 | 8 | Decompose into sub-functions |
| `backend/adapters/tradexpress/passive_feed.py` | `_load_mirror_cache` | 21 | 4 | Acceptable; well-scoped logic |
| `backend/adapters/tradexpress/passive_feed.py` | `update_market_index` | 7 | 4 | Acceptable; well-scoped logic |
| `backend/adapters/tradexpress/passive_feed.py` | `claim_pending_extension_order` | 9 | 4 | Acceptable; well-scoped logic |
| `backend/adapters/tradexpress/passive_feed.py` | `record_net_tap_events` | 71 | 9 | Acceptable; well-scoped logic |
| `backend/adapters/tradexpress/passive_feed.py` | `_try_extract_oms_telemetry` | 185 | 6 | Decompose into sub-functions |
| `backend/adapters/tradexpress/passive_feed.py` | `update_quotes` | 29 | 8 | Acceptable; well-scoped logic |
| `backend/adapters/tradexpress/passive_feed.py` | `get_quote` | 34 | 4 | Acceptable; well-scoped logic |
| `backend/adapters/tradexpress/shadow_simulator.py` | `submit_shadow_order` | 85 | 2 | Acceptable; well-scoped logic |
| `backend/adapters/tradexpress/shadow_simulator.py` | `_execute_shadow_order_in_session` | 240 | 6 | Decompose into sub-functions |
| `backend/adapters/tradexpress/shadow_simulator.py` | `_process_fill` | 272 | 5 | Decompose into sub-functions |
| `backend/adapters/tradexpress/shadow_simulator.py` | `reconcile_queued_orders` | 76 | 5 | Acceptable; well-scoped logic |
| `backend/config.py` | `get_allowed_portfolios` | 18 | 4 | Acceptable; well-scoped logic |
| `backend/config.py` | `get_active_target_portfolio` | 17 | 4 | Acceptable; well-scoped logic |
| `backend/database.py` | `create_schema` | 137 | 4 | Decompose into sub-functions |
| `backend/engine/agent_actions.py` | `emergency_quarantine_and_canary` | 112 | 5 | Decompose into sub-functions |
| `backend/engine/agent_actions.py` | `check_canary_theses` | 31 | 4 | Acceptable; well-scoped logic |
| `backend/engine/agent_actions.py` | `execute_agentic_buy` | 93 | 3 | Acceptable; well-scoped logic |
| `backend/engine/agent_actions.py` | `execute_agentic_sell` | 111 | 3 | Decompose into sub-functions |
| `backend/engine/auto_trader.py` | `_dispatch_order` | 94 | 6 | Acceptable; well-scoped logic |
| `backend/engine/auto_trader.py` | `_run_cycle_internal` | 705 | 7 | Decompose into sub-functions |
| `backend/engine/auto_trader.py` | `advance_demo` | 38 | 5 | Acceptable; well-scoped logic |
| `backend/engine/checkpoint.py` | `rollback_last` | 110 | 3 | Decompose into sub-functions |
| `backend/engine/circuit_breaker.py` | `record_circuit_failure` | 94 | 4 | Acceptable; well-scoped logic |
| `backend/engine/curve_analyzer.py` | `analyze_curve` | 84 | 3 | Acceptable; well-scoped logic |
| `backend/engine/decision_advisor.py` | `analyze_market_decisions` | 251 | 9 | Decompose into sub-functions |
| `backend/engine/heartbeat.py` | `check_dead_man_switch` | 56 | 4 | Acceptable; well-scoped logic |
| `backend/engine/heartbeat.py` | `send_daily_summary_if_due` | 112 | 4 | Decompose into sub-functions |
| `backend/engine/price_guard.py` | `get_market_quote` | 28 | 4 | Acceptable; well-scoped logic |
| `backend/engine/price_guard.py` | `check_price_sanity` | 59 | 5 | Acceptable; well-scoped logic |
| `backend/engine/scheduler.py` | `is_dse_market_open` | 54 | 5 | Acceptable; well-scoped logic |
| `backend/engine/scheduler.py` | `run_scheduled_tick` | 101 | 7 | Decompose into sub-functions |
| `backend/engine/scheduler.py` | `_loop` | 21 | 4 | Acceptable; well-scoped logic |
| `backend/engine/sequential_seller.py` | `plan_sale` | 105 | 3 | Decompose into sub-functions |
| `backend/engine/t2_ledger.py` | `bucket_balances` | 51 | 5 | Acceptable; well-scoped logic |
| `backend/engine/t2_ledger.py` | `assert_ledger` | 26 | 5 | Acceptable; well-scoped logic |
| `backend/engine/telegram_bot.py` | `send_telegram_alert_sync` | 18 | 4 | Acceptable; well-scoped logic |
| `backend/engine/telegram_bot.py` | `handle_telegram_command` | 107 | 4 | Decompose into sub-functions |
| `backend/engine/telegram_bot.py` | `_poll_loop` | 35 | 6 | Acceptable; well-scoped logic |
| `backend/hermes_bridge.py` | `stream_hermes_chat` | 67 | 5 | Acceptable; well-scoped logic |
| `backend/hermes_bridge.py` | `read_hermes_state` | 166 | 6 | Decompose into sub-functions |
| `backend/hermes_bridge.py` | `_extract_skill_meta` | 18 | 5 | Acceptable; well-scoped logic |
| `backend/hermes_bridge.py` | `_get_bundled_skill_names` | 37 | 7 | Acceptable; well-scoped logic |
| `backend/kernel_api.py` | `get_curve` | 69 | 4 | Acceptable; well-scoped logic |
| `backend/kernel_api.py` | `post_quarantine` | 52 | 4 | Acceptable; well-scoped logic |
| `backend/kernel_api.py` | `post_sync` | 92 | 7 | Acceptable; well-scoped logic |
| `backend/kernel_api.py` | `_compute_order_reconcile_and_drift` | 61 | 4 | Acceptable; well-scoped logic |
| `backend/kernel_api.py` | `post_order` | 715 | 8 | Decompose into sub-functions |
| `backend/kernel_api.py` | `post_automation_config` | 81 | 4 | Acceptable; well-scoped logic |
| `backend/kernel_api.py` | `post_automation_handoff` | 53 | 6 | Acceptable; well-scoped logic |
| `backend/kernel_api.py` | `post_scheduler_control` | 51 | 5 | Acceptable; well-scoped logic |
| `backend/kernel_api.py` | `post_stocknow_session` | 76 | 6 | Acceptable; well-scoped logic |
| `backend/kernel_api.py` | `set_caps` | 88 | 4 | Acceptable; well-scoped logic |
| `backend/kernel_api.py` | `get_learning_summary` | 50 | 5 | Acceptable; well-scoped logic |
| `backend/logging_config.py` | `setup_logging` | 50 | 4 | Acceptable; well-scoped logic |
| `backend/logging_config.py` | `filter` | 12 | 4 | Acceptable; well-scoped logic |
| `backend/main.py` | `create_app` | 721 | 7 | Decompose into sub-functions |
| `backend/main.py` | `local_security` | 65 | 4 | Acceptable; well-scoped logic |
| `backend/main.py` | `cycle` | 39 | 7 | Acceptable; well-scoped logic |
| `backend/main.py` | `automation_handoff` | 58 | 7 | Acceptable; well-scoped logic |
| `backend/main.py` | `automation_config` | 92 | 5 | Acceptable; well-scoped logic |
| `backend/main.py` | `set_caps_public` | 86 | 4 | Acceptable; well-scoped logic |
| `backend/main.py` | `event_stream` | 26 | 4 | Acceptable; well-scoped logic |
| `backend/main.py` | `generator` | 13 | 4 | Acceptable; well-scoped logic |
| `backend/market_map.py` | `build_market_map_payload` | 72 | 5 | Acceptable; well-scoped logic |
| `backend/portfolio.py` | `snapshot_from_session` | 554 | 7 | Decompose into sub-functions |
| `backend/portfolio.py` | `normalized_watchlist` | 20 | 4 | Acceptable; well-scoped logic |
| `backend/routes_auth_settings.py` | `build_auth_settings_router` | 146 | 3 | Decompose into sub-functions |
| `backend/routes_hermes.py` | `_read_env_key_values` | 41 | 5 | Acceptable; well-scoped logic |
| `backend/routes_hermes.py` | `_probe_provider_live` | 59 | 7 | Acceptable; well-scoped logic |
| `backend/routes_hermes.py` | `_load_static_models` | 11 | 4 | Acceptable; well-scoped logic |
| `backend/routes_hermes.py` | `build_hermes_router` | 235 | 5 | Decompose into sub-functions |
| `backend/routes_hermes.py` | `system_changes` | 73 | 5 | Acceptable; well-scoped logic |
| `backend/routes_hermes.py` | `switch_hermes_model` | 71 | 4 | Acceptable; well-scoped logic |
| `backend/routes_stocknow.py` | `build_stocknow_router` | 223 | 6 | Decompose into sub-functions |
| `backend/routes_stocknow.py` | `post_stocknow_session` | 57 | 6 | Acceptable; well-scoped logic |
| `backend/routes_stocknow.py` | `post_stocknow_scheduler` | 9 | 4 | Acceptable; well-scoped logic |
| `backend/routes_tradexpress.py` | `build_tradexpress_router` | 469 | 5 | Decompose into sub-functions |
| `backend/routes_tradexpress.py` | `post_bridge_control` | 18 | 4 | Acceptable; well-scoped logic |
| `backend/routes_tradexpress.py` | `post_shadow_reset` | 92 | 5 | Acceptable; well-scoped logic |
| `backend/routes_tradexpress.py` | `get_learning_logs` | 46 | 5 | Acceptable; well-scoped logic |
| `backend/secret_guard.py` | `redact_secrets` | 11 | 4 | Acceptable; well-scoped logic |
| `backend/seed.py` | `seed_demo` | 106 | 3 | Decompose into sub-functions |
| `backend/seed.py` | `migrate_real_stocknow_market` | 148 | 7 | Decompose into sub-functions |
| `plugins/humming_bird/__init__.py` | `register` | 39 | 9 | Acceptable; well-scoped logic |
| `plugins/humming_bird/tools.py` | `hb_portfolio` | 66 | 5 | Acceptable; well-scoped logic |
| `plugins/humming_bird/tools.py` | `hb_place_order` | 80 | 3 | Acceptable; well-scoped logic |
| `scripts/backup_db.py` | `backup_database` | 53 | 4 | Acceptable; well-scoped logic |
| `scripts/backup_db.py` | `prune_backups` | 32 | 5 | Acceptable; well-scoped logic |
| `scripts/check_dse_market_open.py` | `check_kernel_market_open` | 19 | 4 | Acceptable; well-scoped logic |
| `scripts/clean_live_db.py` | `clean_live_database` | 79 | 7 | Acceptable; well-scoped logic |
| `scripts/generate_code_map.py` | `discover_files` | 37 | 5 | Acceptable; well-scoped logic |
| `scripts/generate_code_map.py` | `parse_fastapi_routes` | 39 | 10 | Acceptable; well-scoped logic |
| `scripts/generate_code_map.py` | `parse_css_design` | 111 | 8 | Decompose into sub-functions |
| `scripts/generate_code_map.py` | `scan_file` | 50 | 8 | Acceptable; well-scoped logic |
| `scripts/generate_code_map.py` | `parse_frontend` | 92 | 11 | Acceptable; well-scoped logic |
| `scripts/generate_code_map.py` | `parse_plugin_tools` | 36 | 7 | Acceptable; well-scoped logic |
| `scripts/generate_code_map.py` | `compute_blast_radius` | 30 | 6 | Acceptable; well-scoped logic |
| `scripts/generate_code_map.py` | `parse_sqlalchemy_schema` | 44 | 9 | Acceptable; well-scoped logic |
| `scripts/generate_code_map.py` | `parse_pydantic_contracts` | 35 | 8 | Acceptable; well-scoped logic |
| `scripts/generate_code_map.py` | `parse_hermes_skills_graph` | 55 | 7 | Acceptable; well-scoped logic |
| `scripts/generate_code_map.py` | `generate_markdown` | 296 | 6 | Decompose into sub-functions |
| `scripts/generate_code_map.py` | `visit_Call` | 10 | 4 | Acceptable; well-scoped logic |
| `scripts/generate_code_map.py` | `_compute_depth` | 12 | 4 | Acceptable; well-scoped logic |
| `scripts/generate_frontend_map.py` | `audit_css_dark_light_parity` | 85 | 6 | Acceptable; well-scoped logic |
| `scripts/generate_frontend_map.py` | `audit_backend_frontend_contracts` | 65 | 7 | Acceptable; well-scoped logic |
| `scripts/generate_frontend_map.py` | `map_js_functions_and_endpoints` | 39 | 4 | Acceptable; well-scoped logic |
| `scripts/generate_frontend_map.py` | `generate_frontend_map` | 97 | 2 | Acceptable; well-scoped logic |
| `scripts/inspect_tradexpress_passive.py` | `run_passive_probe` | 264 | 4 | Decompose into sub-functions |
| `scripts/preflight.py` | `check_gateway` | 18 | 5 | Acceptable; well-scoped logic |
| `scripts/preflight.py` | `check_kernel_token` | 20 | 5 | Acceptable; well-scoped logic |
| `scripts/preflight.py` | `check_stocknow_session` | 69 | 5 | Acceptable; well-scoped logic |
| `scripts/preflight.py` | `check_portfolio_drift` | 41 | 4 | Acceptable; well-scoped logic |
| `scripts/preflight.py` | `check_trading_mode` | 23 | 4 | Acceptable; well-scoped logic |
| `scripts/restore_db.py` | `restore_database` | 88 | 4 | Acceptable; well-scoped logic |
| `scripts/test_google_models.py` | `get_google_api_key` | 25 | 7 | Acceptable; well-scoped logic |
| `scripts/test_google_models.py` | `list_gemini_models` | 23 | 5 | Acceptable; well-scoped logic |
| `scripts/test_google_models.py` | `test_basic_generate` | 24 | 6 | Acceptable; well-scoped logic |
| `scripts/test_google_models.py` | `test_tool_calling` | 51 | 7 | Acceptable; well-scoped logic |
| `scripts/test_google_models.py` | `main` | 81 | 3 | Acceptable; well-scoped logic |
| `scripts/verify_chat_card.py` | `main` | 121 | 3 | Decompose into sub-functions |


> **Knowledge Graph Summary:** 63 Python modules inspected, 68 FastAPI endpoints registered, 19 SQLAlchemy tables mapped, 32 Pydantic contracts indexed, 25 Hermes tools bound to skills, 202 JS functions mapped, 567 DOM IDs indexed, 413,141 total LOC indexed across 175 repository files.