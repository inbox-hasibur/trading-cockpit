"""TradeXpress and Self-Learning Local API Routes.

Exposes endpoints for passive data ingestion, tab freshness inspection,
shadow order book operations (Step 1 preview -> Step 2 dispatch), and learning logs.
"""

from __future__ import annotations

from decimal import Decimal
import logging
from typing import Any

from fastapi import APIRouter, HTTPException, Query, Request
from pydantic import BaseModel, Field
from sqlalchemy import select

from backend.adapters.tradexpress.passive_feed import (
    get_feed_health_and_guidance,
    get_global_passive_feed,
    ingest_passive_snapshot,
)
from backend.adapters.tradexpress.shadow_simulator import TradeXpressShadowSimulator
from backend.config import Settings
from backend.database import Database, PortfolioState, TradeLearningLog, portfolio_state
from backend.engine.money import ZERO, decimal

logger = logging.getLogger("hummingbird.tradexpress.routes")


class BridgeControlRequest(BaseModel):
    action: str = Field("status", description="attach, detach, or status")
    cdp_url: str = Field("http://127.0.0.1:9222", description="Chrome DevTools Protocol endpoint")


class ShadowOrderRequest(BaseModel):
    symbol: str = Field(..., description="DSE stock symbol (e.g. BANKASIA or BANKASIA`PB)")
    side: str = Field(..., description="BUY or SELL")
    quantity: int = Field(..., gt=0, description="Number of shares")
    price: float = Field(..., gt=0, description="Limit price")
    order_type: str = Field("LIMIT", description="Must be LIMIT")
    tif: str = Field("DAY", description="Must be DAY")
    confirm: bool = Field(False, description="False for Step 1 preview, True for Step 2 execution")
    actor: str = Field("OPERATOR_MANUAL", description="Order initiator: OPERATOR_MANUAL, HERMES, or AUTOTRADER")
    reason: str = Field("", description="Optional justification or strategy tag")
    portfolio_id: str = Field("H9210_SHADOW", description="Target portfolio identifier")
    allow_offhours_ltp_fill: bool = Field(True, description="Permit test fills using LTP during off-hours")


class LiveOrderRequest(BaseModel):
    symbol: str = Field(..., description="DSE stock symbol (e.g. EXIM1STMF or EXIMBANK)")
    side: str = Field(..., description="BUY or SELL")
    quantity: int = Field(..., gt=0, description="Number of shares")
    price: float = Field(..., gt=0, description="Limit price")
    confirm: bool = Field(False, description="False for Step 1 preview, True for Step 2 CDP execution")
    actor: str = Field("OPERATOR_MANUAL", description="Order initiator: OPERATOR_MANUAL or HERMES")
    reason: str = Field("", description="Optional justification")
    idempotency_key: str | None = Field(None, description="Optional idempotency key")


class VenueSwitchRequest(BaseModel):
    execution_venue: str = Field(..., description="TRADEXPRESS_LIVE or SHADOW_DUMMY")


def build_tradexpress_router(
    database: Database,
    settings: Settings,
    broadcaster: Any = None,
) -> APIRouter:
    router = APIRouter(prefix="/api/tradexpress", tags=["TradeXpress"])

    @router.get("/status")
    async def get_tradexpress_status():
        """Returns passive feed connection status, tab freshness, Stage 2 CDP readiness, and operator guidance."""
        from backend.adapters.tradexpress.cdp_daemon import get_global_passive_daemon
        from backend.adapters.tradexpress.live_executor import probe_cdp_tradexpress_session

        feed = get_global_passive_feed(database)
        guidance = feed.get_health_and_guidance()
        with database.read() as session:
            state = portfolio_state(session)
            venue = getattr(state, "execution_venue", "SHADOW_DUMMY")
            unsettled = float(getattr(state, "unsettled_sales_bdt", ZERO) or ZERO)

        acct = feed.get_account_summary()
        daemon = get_global_passive_daemon(database, settings, broadcaster=broadcaster)
        daemon_status = daemon.get_status()
        cdp_probe = await probe_cdp_tradexpress_session()
        telem = feed.get_telemetry()
        ext_ready = feed.is_extension_execution_ready()
        is_connected = bool(guidance.get("bridge_connected") or telem.get("bridge_connected") or daemon_status.get("cdp_connected"))

        return {
            "status": "ONLINE" if (guidance.get("is_healthy") or is_connected) else "ATTENTION_REQUIRED",
            "cdp_connected": guidance.get("cdp_connected") or daemon_status.get("cdp_connected") or cdp_probe.get("has_tradexpress_tab"),
            "live_executor_ready": bool(cdp_probe.get("has_tradexpress_tab") or ext_ready),
            "extension_executor_ready": ext_ready,
            "live_cdp_status": cdp_probe,
            "bridge_connected": is_connected,
            "bridge_source": telem.get("bridge_source", "OFFLINE"),
            "dse_status": telem.get("dse_status", "UNKNOWN"),
            "active_tab": telem.get("active_tab", "none"),
            "last_ingest_utc": telem.get("last_ingest_utc", ""),
            "total_ingests_count": telem.get("total_ingests_count", 0),
            "execution_venue": venue,
            "buying_power": float(acct.buying_power),
            "unsettled_sales_bdt": unsettled,
            "guidance": guidance,
            "account_summary": acct.to_dict(),
            "daemon": daemon_status,
            "net_tap": feed.get_net_tap_summary(),
        }

    @router.post("/bridge")
    async def post_bridge_control(req: BridgeControlRequest):
        """Controls passive CDP spy daemon: attach, detach, or status."""
        from backend.adapters.tradexpress.cdp_daemon import get_global_passive_daemon

        daemon = get_global_passive_daemon(database, settings, broadcaster=broadcaster)
        action = (req.action or "status").strip().lower()
        if action == "attach":
            status_data = await daemon.start(cdp_url=req.cdp_url)
        elif action == "detach":
            status_data = await daemon.stop()
        elif action == "status":
            status_data = daemon.get_status()
        else:
            raise HTTPException(
                status_code=400,
                detail=f"Unknown bridge action: {action}. Expected attach, detach, or status.",
            )
        return {"status": "SUCCESS", "action": action, "daemon": status_data}

    @router.post("/passive-ingest")
    def post_passive_ingest(payload: dict[str, Any], request: Request):
        """Ingests passively sniffed WebSocket / DOM snapshot and reconciles order queue."""
        x_source = request.headers.get("X-Hummingbird-Source") or payload.get("source") or "MANUAL_INGEST"
        feed = get_global_passive_feed(database)
        result = ingest_passive_snapshot(
            database,
            payload,
            feed=feed,
            broadcaster=broadcaster,
            bridge_source=x_source,
        )

        # Run shadow queue order reconciliation
        phase = payload.get("session_phase", "CONTINUOUS")
        with database.write() as session:
            simulator = TradeXpressShadowSimulator(database, settings, feed=feed)
            reconciled = simulator.reconcile_queued_orders(session, feed.get_all_quotes(), session_phase=phase)
            result["reconciled_orders"] = reconciled

        # Immediately publish live SSE "portfolio" update so http://127.0.0.1:8000 updates in real time with zero reload!
        if broadcaster:
            try:
                from backend.portfolio import build_snapshot
                snap = build_snapshot(database, settings)
                broadcaster.publish("portfolio", snap)
            except Exception as b_err:
                logger.debug("Failed publishing live SSE portfolio update after passive ingest: %s", b_err)

        result["has_pending_order"] = feed.has_pending_extension_order()
        return result

    @router.post("/passive-net-tap")
    def post_passive_net_tap(payload: dict[str, Any], request: Request):
        """Ingests a batch of passive WebSocket / XHR / Fetch network tap events."""
        events = payload.get("events") if isinstance(payload.get("events"), list) else (
            [payload] if payload.get("type") else []
        )
        feed = get_global_passive_feed(database)
        prev_holdings = len(feed.get_all_holdings())
        prev_orders = len(feed.get_broker_order_list())
        prev_bp = feed.get_account_summary().buying_power
        summary = feed.record_net_tap_events(events)
        changed = (
            len(feed.get_all_holdings()) != prev_holdings
            or len(feed.get_broker_order_list()) != prev_orders
            or feed.get_account_summary().buying_power != prev_bp
        )
        if changed and broadcaster:
            try:
                from backend.portfolio import build_snapshot
                broadcaster.publish("portfolio", build_snapshot(database, settings))
            except Exception:
                pass
        return {
            "status": "INGESTED",
            "count": len(events),
            "portfolio_updated": changed,
            "summary": summary,
        }

    @router.post("/venue")
    def switch_execution_venue(req: VenueSwitchRequest):
        """Switches active execution venue between TRADEXPRESS_LIVE (Stage 2) and SHADOW_DUMMY."""
        from backend.engine.checkpoint import CheckpointManager

        venue = req.execution_venue.strip().upper()
        if venue not in ("TRADEXPRESS_LIVE", "SHADOW_DUMMY"):
            raise HTTPException(status_code=400, detail="execution_venue must be TRADEXPRESS_LIVE or SHADOW_DUMMY")
        with database.write() as session:
            state = portfolio_state(session)
            state.execution_venue = venue
            CheckpointManager.create_checkpoint(
                session=session,
                state=state,
                action="SWITCH_VENUE",
                actor="Operator",
                description=f"Switched execution venue to {venue}",
            )
            session.flush()
        if broadcaster:
            try:
                from backend.portfolio import build_snapshot
                broadcaster.publish("portfolio", build_snapshot(database, settings))
            except Exception:
                pass
        return {"ok": True, "execution_venue": venue}

    @router.post("/live-order")
    async def submit_live_order(req: LiveOrderRequest):
        """Stage 2 (TRADEXPRESS_LIVE) 2-Step Order Preview (confirm=False) and CDP Execution (confirm=True)."""
        from backend.adapters.tradexpress.live_executor import TradeXpressLiveExecutor

        feed = get_global_passive_feed(database)
        executor = TradeXpressLiveExecutor(database, settings, feed=feed)
        with database.read() as session:
            state = portfolio_state(session)
            venue = getattr(state, "execution_venue", "SHADOW_DUMMY")
        if venue != "TRADEXPRESS_LIVE" and req.confirm:
            raise HTTPException(
                status_code=400,
                detail=f"Cannot execute live order while venue is {venue}. Switch to TRADEXPRESS_LIVE first.",
            )
        res = await executor.execute_live_order(
            symbol=req.symbol,
            side=req.side,
            quantity=req.quantity,
            limit_price=decimal(req.price),
            confirm=req.confirm,
            actor=req.actor,
            reason=req.reason,
            idempotency_key=req.idempotency_key,
        )
        if broadcaster and res.get("status") == "SUBMITTED_LIVE":
            try:
                from backend.portfolio import build_snapshot
                broadcaster.publish("portfolio", build_snapshot(database, settings))
            except Exception:
                pass
        return res

    @router.get("/live-order/pending")
    def get_pending_live_order_command():
        """Extension-only localhost poll claiming at most one confirmed live order command."""
        feed = get_global_passive_feed(database)
        cmd = feed.claim_pending_extension_order()
        return {"ok": True, "command": cmd}

    @router.post("/live-order/result")
    def post_live_order_result(req: dict[str, Any]):
        """Extension callback delivering humanized 2-step execution & read-back verification result."""
        cmd_id = str(req.get("command_id") or "").strip()
        if not cmd_id:
            raise HTTPException(status_code=400, detail="command_id is required")
        feed = get_global_passive_feed(database)
        ok = feed.complete_extension_order(cmd_id, req)
        return {"ok": ok, "command_id": cmd_id}

    @router.get("/net-tap/summary")
    def get_net_tap_summary():
        """Returns in-memory network tap telemetry, seen channels, endpoints, and recent events."""
        feed = get_global_passive_feed(database)
        return feed.get_net_tap_summary()

    @router.get("/orders")
    def list_orders(
        status: str | None = None,
        portfolio_id: str = "H9210_SHADOW",
        limit: int = 50,
    ):
        """Lists passive BROKER H9210 Order List alongside simulated shadow orders."""
        simulator = TradeXpressShadowSimulator(database, settings)
        sim_orders = simulator.get_orders(portfolio_id=portfolio_id, status=status, limit=limit)
        feed = get_global_passive_feed(database)
        broker_orders = feed.get_broker_order_list() if feed else []
        if status and broker_orders:
            st_upper = status.strip().upper()
            broker_orders = [o for o in broker_orders if st_upper in str(o.get("status") or "").upper()]
        return broker_orders + sim_orders

    @router.post("/shadow-order")
    def submit_shadow_order(req: ShadowOrderRequest):
        """Submits 2-step limit order into shadow simulator (confirm=False preview, True commit)."""
        simulator = TradeXpressShadowSimulator(database, settings)
        return simulator.submit_shadow_order(
            symbol=req.symbol,
            side=req.side,
            quantity=req.quantity,
            limit_price=decimal(req.price),
            order_type=req.order_type,
            tif=req.tif,
            confirm=req.confirm,
            actor=req.actor,
            reason=req.reason,
            portfolio_id=req.portfolio_id,
            allow_offhours_ltp_fill=req.allow_offhours_ltp_fill,
        )

    @router.post("/shadow-order/{order_ref}/cancel")
    def cancel_shadow_order(order_ref: str):
        """Cancels a resting QUEUED shadow order."""
        simulator = TradeXpressShadowSimulator(database, settings)
        res = simulator.cancel_order(order_ref)
        if res.get("status") == "ERROR":
            raise HTTPException(status_code=400, detail=res.get("message"))
        return res

    @router.post("/shadow/reset")
    def post_shadow_reset(req: dict[str, Any] | None = None):
        """Resets H9210_SHADOW tax lots, orders, trades, and restores initial capital with checkpoint."""
        from sqlalchemy import update
        from backend.database import (
            CycleRequestKey,
            DecisionLog,
            KernelStateCheckpoint,
            OrderIdempotencyKey,
            ShadowOrder,
            TaxLot,
            TradeLog,
        )
        from backend.engine.checkpoint import CheckpointManager
        from backend.engine.t2_ledger import assert_ledger

        req_data = req or {}
        mode = str(req_data.get("mode") or "").strip().upper()
        capital_input = req_data.get("capital") or req_data.get("initial_cash") or req_data.get("initial_capital")

        feed = get_global_passive_feed(database)
        if mode == "MIRROR_H9210":
            acct = feed.get_account_summary() if feed else None
            if acct and acct.buying_power > ZERO:
                new_capital = acct.buying_power
            elif acct and acct.cash_balance > ZERO:
                new_capital = acct.cash_balance
            elif capital_input:
                new_capital = decimal(capital_input)
            else:
                new_capital = Decimal("353.00")
        else:
            # CLEAN_DUMMY or default
            new_capital = decimal(capital_input or Decimal("50000.00"))

        target_pid = "H9210_SHADOW"

        with database.write() as session:
            state = portfolio_state(session)
            cp = CheckpointManager.create_checkpoint(
                session,
                state,
                "SHADOW_RESET",
                f"Resetting {target_pid} ({mode or 'CLEAN_DUMMY'}) to initial capital ৳{new_capital}",
            )

            # 1. Clear FK references safely in exact order:
            # - Update decision_logs referencing tax_lots
            session.execute(update(DecisionLog).values(lot_id=None))

            # - Delete ALL OrderIdempotencyKey, CycleRequestKey, ShadowOrder, TradeLog, TaxLot rows
            session.query(OrderIdempotencyKey).delete()
            session.query(CycleRequestKey).delete()
            session.query(ShadowOrder).delete()
            session.query(TradeLog).delete()
            session.query(TaxLot).delete()

            # 2. Update PortfolioState:
            state.mode = "SHADOW"
            state.execution_venue = "SHADOW_DUMMY"
            state.initial_capital = new_capital
            state.unsettled_sales_bdt = Decimal("0.00")
            state.paused = False
            state.kill_switch_active = False
            state.circuit_breaker_tripped = False
            state.consecutive_failure_count = 0
            state.circuit_breaker_reason = None
            state.startup_health_passed = True
            state.startup_health_status = "READY"

            # 3. Reconcile ledger
            assert_ledger(session, state, portfolio_id=target_pid)
            session.flush()

        # 4. Broadcast fresh SSE snapshot
        if broadcaster:
            try:
                from backend.portfolio import build_snapshot

                snap = build_snapshot(database, settings)
                broadcaster.publish("portfolio", snap)
            except Exception as b_err:
                logger.debug("Failed publishing live SSE portfolio update after shadow reset: %s", b_err)

        return {
            "ok": True,
            "status": "RESET_SUCCESS",
            "portfolio_id": target_pid,
            "initial_capital": float(new_capital),
            "holdings_count": 0,
            "circuit_breaker_reset": True,
            "checkpoint_id": cp.id if cp else None,
        }

    @router.get("/learning")
    def get_learning_logs(tier: str | None = None, limit: int = 50):
        """Returns recent TradeLearningLog records and aggregated win-rate telemetry."""
        with database.read() as session:
            q = select(TradeLearningLog)
            if tier:
                clean_tier = tier.strip().upper()
                if clean_tier in ("L1", "GSC_L1"):
                    q = q.where(TradeLearningLog.tier.in_(["L1", "GSC_L1"]))
                elif clean_tier in ("L2", "GSC_L2"):
                    q = q.where(TradeLearningLog.tier.in_(["L2", "GSC_L2"]))
                else:
                    q = q.where(TradeLearningLog.tier == clean_tier)

            q = q.order_by(TradeLearningLog.id.desc()).limit(limit)
            logs = list(session.scalars(q))

            buys = [l for l in logs if l.side == "BUY" and l.outcome_type == "BUY_FILL"]
            sells = [l for l in logs if l.side == "SELL"]
            profitable_sells = [s for s in sells if (s.net_pnl_pct or ZERO) > ZERO]
            win_rate = (len(profitable_sells) / len(sells) * 100) if sells else 100.0
            avg_pnl = (float(sum((s.net_pnl_pct or ZERO for s in sells), ZERO)) / len(sells)) if sells else 0.0

            return {
                "total_records": len(logs),
                "buys_count": len(buys),
                "sells_count": len(sells),
                "win_rate_pct": round(win_rate, 2),
                "avg_net_pnl_pct": round(avg_pnl, 2),
                "recent_logs": [
                    {
                        "id": l.id,
                        "symbol": l.symbol,
                        "tier": l.tier,
                        "side": l.side,
                        "outcome_type": l.outcome_type,
                        "entry_price": float(l.entry_price),
                        "exit_price": float(l.exit_price) if l.exit_price is not None else None,
                        "net_pnl_pct": float(l.net_pnl_pct) if l.net_pnl_pct is not None else None,
                        "actor": l.actor,
                        "lesson_summary": l.lesson_summary,
                        "session_on": l.session_on.isoformat() if l.session_on else "",
                        "created_at": l.created_at,
                    }
                    for l in logs
                ],
            }

    @router.post("/sync-history")
    async def post_sync_history(req: dict[str, Any] | None = None):
        """Syncs real 30-day DSE daily candles for watchlist symbols."""
        from backend.adapters.tradexpress.history_provider import sync_watchlist_real_history

        req_data = req or {}
        symbols = req_data.get("symbols")
        if symbols is not None and not isinstance(symbols, list):
            raise HTTPException(status_code=400, detail="symbols must be a list of strings")
        try:
            sessions = int(req_data.get("sessions") or 30)
        except (TypeError, ValueError):
            sessions = 30
        sessions = max(7, min(sessions, 90))

        feed = get_global_passive_feed(database)
        res = await sync_watchlist_real_history(
            database,
            symbols=symbols,
            sessions=sessions,
            feed=feed,
            pace_seconds=0.0,
            force=bool(req_data.get("force", False)),
        )

        if broadcaster:
            try:
                from backend.portfolio import build_snapshot

                snap = build_snapshot(database, settings)
                broadcaster.publish("portfolio", snap)
            except Exception as b_err:
                logger.debug("Failed publishing SSE after history sync: %s", b_err)

        return res

    @router.get("/decisions")
    def get_decisions():
        """Returns deterministic BUY/SELL/WAIT/BLOCKED decision table from real quotes & curves."""
        from backend.engine.decision_advisor import analyze_market_decisions

        feed = get_global_passive_feed(database)
        with database.read() as session:
            return analyze_market_decisions(session, settings, passive_feed=feed)

    @router.post("/decisions/analyze")
    async def post_decisions_analyze(req: dict[str, Any] | None = None):
        """Optionally syncs real 30d curves first, then returns full decision table."""
        from backend.adapters.tradexpress.history_provider import sync_watchlist_real_history
        from backend.engine.decision_advisor import analyze_market_decisions

        req_data = req or {}
        feed = get_global_passive_feed(database)
        sync_res = None
        if req_data.get("sync_history"):
            sync_res = await sync_watchlist_real_history(database, feed=feed, pace_seconds=0.0)

        with database.read() as session:
            out = analyze_market_decisions(session, settings, passive_feed=feed)
        if broadcaster:
            try:
                from backend.portfolio import build_snapshot

                broadcaster.publish("portfolio", build_snapshot(database, settings))
            except Exception as b_err:
                logger.debug("Failed publishing SSE after decision analysis: %s", b_err)
        if sync_res is not None:
            out["history_sync"] = sync_res
        return out

    return router
