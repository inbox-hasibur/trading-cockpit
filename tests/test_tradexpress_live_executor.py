"""Offline tests for Stage 2 TradeXpress Live Executor, OMS Network Tap Decoding, and Hermes H9210 Mirror."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from pathlib import Path
from unittest.mock import AsyncMock, patch

import pytest
from fastapi.testclient import TestClient

from backend.adapters.base import PortfolioHolding
from backend.adapters.tradexpress.live_executor import (
    TradeXpressLiveExecutor,
    verify_confirmation_modal_text,
)
from backend.adapters.tradexpress.passive_feed import AccountSummary, TradeXpressPassiveFeed
from backend.config import Settings
from backend.database import CompanyProfile, Database, PortfolioState
from backend.main import create_app
from backend.seed import seed_demo


@pytest.fixture
def live_test_env(tmp_path: Path, monkeypatch):
    monkeypatch.setenv("KERNEL_TOKEN", "test-live-kernel-token")
    db_path = tmp_path / "test_live_exec.db"
    settings = Settings(
        database_url=f"sqlite:///{db_path.as_posix()}",
        cockpit_api_token="",
        gemini_api_key="",
        openrouter_api_key="",
        telegram_bot_token="",
        telegram_chat_id="",
    )
    db = Database(settings.database_url)
    db.create_schema()
    with db.write() as session:
        seed_demo(session, settings)
        st = session.query(PortfolioState).first()
        st.execution_venue = "TRADEXPRESS_LIVE"
        st.clock_date = date(2026, 12, 1)
        st.max_order_bdt = Decimal("20000.00")
        exim = session.get(CompanyProfile, "EXIM1STMF")
        if exim is None:
            exim = CompanyProfile(
                symbol="EXIM1STMF",
                name="EXIM Bank 1st Mutual Fund",
                sector="Mutual Funds",
                favorite=True,
                settlement_days=2,
                last_price=Decimal("5.80"),
                price_history=[],
                quote_on=date(2026, 12, 1),
                source="TRADEXPRESS_PASSIVE",
                watchlist_category="GSC_L1",
                settlement_type="PUBLIC",
                symbol_category="A",
            )
            session.add(exim)
        else:
            exim.last_price = Decimal("5.80")
            exim.settlement_type = "PUBLIC"
            exim.symbol_category = "A"
        if session.get(CompanyProfile, "ZSTOCK") is None:
            session.add(
                CompanyProfile(
                    symbol="ZSTOCK",
                    name="Z Category Stock",
                    sector="Misc",
                    favorite=False,
                    settlement_days=2,
                    last_price=Decimal("10.00"),
                    price_history=[],
                    quote_on=date(2026, 12, 1),
                    source="TRADEXPRESS_PASSIVE",
                    watchlist_category="ALL_DSE",
                    settlement_type="PUBLIC",
                    symbol_category="Z",
                )
            )
        session.flush()
    app = create_app(settings=settings, database=db)
    with TestClient(app, base_url="http://127.0.0.1") as client:
        yield client, db, settings


def test_readback_confirmation_modal_verification():
    modal_ok = (
        "EXIM1STMF`PB | DSE | Main\n"
        "SELL | LIMIT | DAY\n"
        "Price: 5.80 | Quantity: 2\n"
        "Order Value: 11.60 | Net Value: 11.60"
    )
    ok, msg = verify_confirmation_modal_text(modal_ok, "EXIM1STMF", "SELL", 2, Decimal("5.80"))
    assert ok is True, msg

    # Quantity mismatch must fail loudly
    bad_qty, msg_qty = verify_confirmation_modal_text(modal_ok, "EXIM1STMF", "SELL", 20, Decimal("5.80"))
    assert bad_qty is False
    assert "quantity mismatch" in msg_qty.lower()

    # Side mismatch must fail loudly
    bad_side, msg_side = verify_confirmation_modal_text(modal_ok, "EXIM1STMF", "BUY", 2, Decimal("5.80"))
    assert bad_side is False
    assert "side mismatch" in msg_side.lower()


def test_live_preflight_checks_cat_z_and_strict_no_loss(live_test_env):
    _client, db, settings = live_test_env
    feed = TradeXpressPassiveFeed(db)
    feed.update_account_summary(AccountSummary(buying_power=Decimal("185.00"), cash_balance=Decimal("185.00")))
    feed.update_holdings([
        PortfolioHolding(
            symbol="EXIM1STMF",
            total_qty=30,
            available_dse_qty=30,
            pending_holding_qty=0,
            buy_pending_qty=0,
            sell_pending_qty=0,
            avg_cost=Decimal("5.60"),
            market_price=Decimal("5.80"),
        )
    ])
    executor = TradeXpressLiveExecutor(db, settings, feed=feed)

    # Cat Z blocked
    z_res = executor.validate_preflight("ZSTOCK", "BUY", 5, Decimal("10.00"))
    assert z_res["ok"] is False
    assert any("Category Z" in e for e in z_res["errors"])

    # Sell at loss blocked (avg_cost 5.60 -> sell 5.50 fails Strict No-Loss)
    loss_res = executor.validate_preflight("EXIM1STMF", "SELL", 2, Decimal("5.50"))
    assert loss_res["ok"] is False
    assert any("Strict No-Loss" in e for e in loss_res["errors"])

    # Profitable sell of 2 shares at 5.80 passes!
    win_res = executor.validate_preflight("EXIM1STMF", "SELL", 2, Decimal("5.80"))
    assert win_res["ok"] is True
    assert win_res["available_qty_h9210"] == 30


def test_passive_net_tap_decodes_streaming_api_holdings_and_cash(tmp_path: Path):
    db_path = tmp_path / "test_oms_tap.db"
    db = Database(f"sqlite:///{db_path.as_posix()}")
    feed = TradeXpressPassiveFeed(db)
    feed.record_net_tap_events([
        {
            "type": "ws_in",
            "endpoint": "wss://itrade.lbsbd.com/streaming-api",
            "payload": {
                "HED": {"msgTyp": 6, "channel": 30},
                "DAT": {
                    "cshAccNo": "H9210",
                    "buyPow": 185.00,
                    "cshBal": 185.00,
                    "hldg": [
                        {
                            "symbol": "EXIM1STMF`PB",
                            "profLossQty": 30,
                            "avaiQtyDSE": 30,
                            "penHolding": 0,
                            "avgCst": 5.60,
                            "mktPrice": 5.80,
                        }
                    ],
                },
            },
        }
    ])
    acct = feed.get_account_summary()
    assert float(acct.buying_power) == 185.0
    holdings = feed.get_all_holdings()
    assert "EXIM1STMF" in holdings
    assert holdings["EXIM1STMF"].total_qty == 30
    assert holdings["EXIM1STMF"].available_dse_qty == 30


def test_live_order_endpoint_and_hermes_k_order_routing(live_test_env):
    client, db, _settings = live_test_env
    from backend.adapters.tradexpress.passive_feed import get_global_passive_feed

    feed = get_global_passive_feed(db)
    try:
        feed.update_account_summary(AccountSummary(buying_power=Decimal("185.00"), cash_balance=Decimal("185.00")))
        feed.update_holdings([
            PortfolioHolding(
                symbol="EXIM1STMF",
                total_qty=30,
                available_dse_qty=30,
                pending_holding_qty=0,
                buy_pending_qty=0,
                sell_pending_qty=0,
                avg_cost=Decimal("5.60"),
                market_price=Decimal("5.80"),
            )
        ])

        # 1. Preview over /api/tradexpress/live-order never clicks CDP
        with patch(
            "backend.adapters.tradexpress.live_executor.probe_cdp_tradexpress_session",
            new=AsyncMock(return_value={"connected": True, "has_tradexpress_tab": True, "reason": ""}),
        ):
            prev = client.post(
                "/api/tradexpress/live-order",
                json={"symbol": "EXIM1STMF", "side": "SELL", "quantity": 2, "price": 5.80, "confirm": False},
            )
        assert prev.status_code == 200, prev.text
        pdata = prev.json()
        assert pdata["status"] == "PREVIEW"
        assert pdata["execution_venue"] == "TRADEXPRESS_LIVE"
        assert pdata["confirm_required"] is True

        # 2. Hermes /k/order routes to TRADEXPRESS_LIVE when execution_venue == TRADEXPRESS_LIVE
        auth = {"X-Kernel-Token": "test-live-kernel-token"}
        with patch(
            "backend.adapters.tradexpress.live_executor.probe_cdp_tradexpress_session",
            new=AsyncMock(return_value={"connected": True, "has_tradexpress_tab": True, "reason": ""}),
        ):
            k_prev = client.post(
                "/k/order",
                headers=auth,
                json={"idempotency_key": "live_k_1", "symbol": "EXIM1STMF", "side": "SELL", "quantity": 2, "price": 5.80, "dry_run": True},
            )
        assert k_prev.status_code == 200, k_prev.text
        k_data = k_prev.json()
        assert k_data["execution_venue"] == "TRADEXPRESS_LIVE"
        assert k_data["cdp_ready"] is True
        assert k_data["dry_run"] is True
    finally:
        with feed._lock:
            feed._holdings.clear()
            feed._broker_order_list.clear()
            feed._account_summary = AccountSummary()
