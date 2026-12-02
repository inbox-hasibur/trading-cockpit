"""Passive Data Ingestion and Telemetry Parser for LankaBangla TradeXpress 2.0.

ZERO-BAN & PASSIVE-ONLY MANDATE:
This module NEVER issues automated logins, HTTP scraping requests, or page reloads.
It strictly ingests passively received WebSocket frames and read-only DOM snapshots
from the operator's manually authenticated browser session via Chrome DevTools Protocol.
"""

from __future__ import annotations

import json
import logging
import os
import re
import threading
import time
import uuid
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from threading import RLock
from typing import Any

from sqlalchemy import select

from backend.adapters.base import (
    MarketFeedAdapter,
    MarketQuote,
    PortfolioHolding,
    from_tradexpress_symbol,
    to_tradexpress_symbol,
)
from backend.config import Settings, utc_now_iso
from backend.database import (
    CompanyProfile,
    CustomRule,
    Database,
    PortfolioState,
    portfolio_state,
)
from backend.engine.money import ZERO, decimal, money, price

logger = logging.getLogger("hummingbird.tradexpress.passive_feed")


@dataclass
class AccountSummary:
    """Live account balance telemetry from TradeXpress Account Summary tab."""

    customer_number: str = "H9210"
    cash_balance: Decimal = Decimal("0.00")
    available_cash_balance: Decimal = Decimal("0.00")
    blocked_amount: Decimal = Decimal("0.00")
    cash_available_for_withdrawal: Decimal = Decimal("0.00")
    unsettled_sales: Decimal = Decimal("0.00")
    payable_amount: Decimal = Decimal("0.00")
    buying_power: Decimal = Decimal("0.00")
    pie_cash_pct: float | None = None
    pie_holdings_pct: float | None = None
    last_updated: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "customer_number": self.customer_number,
            "cash_balance": float(self.cash_balance),
            "available_cash_balance": float(self.available_cash_balance),
            "blocked_amount": float(self.blocked_amount),
            "cash_available_for_withdrawal": float(self.cash_available_for_withdrawal),
            "unsettled_sales": float(self.unsettled_sales),
            "payable_amount": float(self.payable_amount),
            "buying_power": float(self.buying_power),
            "pie_cash_pct": self.pie_cash_pct,
            "pie_holdings_pct": self.pie_holdings_pct,
            "last_updated": self.last_updated,
        }


def parse_ember_market_watch_rows(
    rows: list[dict[str, Any]],
    existing_profiles: dict[str, Any] | None = None,
) -> list[MarketQuote]:
    """Pure parser mapping Ember.js dataObj rows to MarketQuote instances.

    Maps verified dataObj fields:
    - sDes: raw symbol (e.g. 'BANKASIA`PB' or 'BANKASIA\'PB')
    - ltp: Last Traded Price
    - chg: Price Change
    - pctChg: Percentage Change
    - vol: Total Traded Volume
    - bbp / bbq: Best Bid Price / Best Bid Quantity
    - bap / baq: Best Ask (Offer) Price / Best Ask Quantity
    - open / high / low: Session Open, High, Low
    - dispSettType: Settlement Type ('PUBLIC', 'SPOT', etc.)
    - dispSymCat: Symbol Category ('A', 'B', 'N', 'Z')
    - dltt: Last Trade Time string (e.g. '14:01:35')
    - wk52: 52-week high flag
    - jumpUp: Upper circuit hit flag
    """
    quotes: list[MarketQuote] = []
    for row in rows:
        d = row.get("dataObj") if isinstance(row.get("dataObj"), dict) else row
        raw_sym = str(d.get("sDes") or d.get("symbol") or d.get("sym") or "").strip()
        if not raw_sym:
            continue
        symbol = from_tradexpress_symbol(raw_sym)
        ltp = decimal(d.get("ltp") or d.get("lastTradedPrice") or d.get("lastPrice") or 0)
        chg = decimal(d.get("chg") or d.get("change") or d.get("net_change") or 0)
        pct_chg = decimal(d.get("pctChg") or d.get("pctChange") or d.get("pct_chg") or d.get("pct_change") or 0)
        vol = int(d.get("vol") or d.get("volume") or 0)
        open_price = decimal(d.get("open") or d.get("openPrice") or ltp)
        high = decimal(d.get("high") or ltp)
        low = decimal(d.get("low") or ltp)
        bid = decimal(d.get("bbp") or d.get("bid") or 0)
        bid_qty = int(d.get("bbq") or d.get("bidQty") or 0)
        offer = decimal(d.get("bap") or d.get("offer") or 0)
        offer_qty = int(d.get("baq") or d.get("offerQty") or 0)
        min_limit = decimal(d["minLimit"]) if d.get("minLimit") is not None else None
        max_limit = decimal(d["maxLimit"]) if d.get("maxLimit") is not None else None

        sett_type = str(d.get("dispSettType") or d.get("settlement_type") or "").strip()
        sym_cat = str(d.get("dispSymCat") or d.get("symbol_category") or "").strip()

        # Preserve last-known settlement_type and symbol_category when off-hours feed sends "N/A"
        if sett_type.upper() in ("N/A", "") and existing_profiles and symbol in existing_profiles:
            cached_sett = getattr(existing_profiles[symbol], "settlement_type", None) or (
                existing_profiles[symbol].get("settlement_type")
                if isinstance(existing_profiles[symbol], dict)
                else None
            )
            if cached_sett and cached_sett.upper() != "N/A":
                sett_type = cached_sett
        if sett_type.upper() in ("N/A", ""):
            sett_type = "PUBLIC"

        if sym_cat.upper() in ("N/A", "") and existing_profiles and symbol in existing_profiles:
            cached_cat = getattr(existing_profiles[symbol], "symbol_category", None) or (
                existing_profiles[symbol].get("symbol_category")
                if isinstance(existing_profiles[symbol], dict)
                else None
            )
            if cached_cat and cached_cat.upper() != "N/A":
                sym_cat = cached_cat
        if sym_cat.upper() in ("N/A", ""):
            sym_cat = "A"

        dltt = str(d.get("dltt") or d.get("last_trade_time") or "")
        wk52 = bool(d.get("wk52") or d.get("hit_52w_high") or False)
        jump_up = bool(d.get("jumpUp") or d.get("hit_upper_circuit") or False)

        def _opt_dec(val: Any) -> Decimal | None:
            if val is None or str(val).strip() == "":
                return None
            try:
                return decimal(str(val).replace("%", "").replace(",", "").strip())
            except Exception:
                return None

        def _opt_int(val: Any) -> int:
            if val is None or str(val).strip() == "":
                return 0
            try:
                return int(float(str(val).replace(",", "").strip()))
            except Exception:
                return 0

        quotes.append(
            MarketQuote(
                symbol=symbol,
                ltp=ltp,
                change=chg,
                pct_change=pct_chg,
                volume=vol,
                open_price=open_price,
                high=high,
                low=low,
                bid=bid,
                bid_qty=bid_qty,
                offer=offer,
                offer_qty=offer_qty,
                min_limit=min_limit,
                max_limit=max_limit,
                settlement_type=sett_type,
                symbol_category=sym_cat,
                hit_52w_high=wk52,
                hit_upper_circuit=jump_up,
                last_trade_time=dltt,
                source="TRADEXPRESS_PASSIVE",
                last_qty=_opt_int(d.get("lastQty") or d.get("last_qty") or d.get("lQty")),
                pct_open=_opt_dec(d.get("pctOpen") or d.get("pct_open")),
                vwap=_opt_dec(d.get("vwap")),
                turnover=_opt_dec(d.get("turnover") or d.get("turnOver")),
                trades=_opt_int(d.get("trades") or d.get("noOfTrades")),
                cash_map_pct=_opt_dec(d.get("cashMap") or d.get("cash_map_pct")),
                tbq=_opt_int(d.get("tbq")),
                pct_bid=_opt_dec(d.get("pctBid") or d.get("pct_bid")),
                taq=_opt_int(d.get("taq")),
                pct_offer=_opt_dec(d.get("pctOffer") or d.get("pct_offer")),
                high_52w=_opt_dec(d.get("high52") or d.get("high_52w") or d.get("wk52H")),
                low_52w=_opt_dec(d.get("low52") or d.get("low_52w") or d.get("wk52L")),
            )
        )
    return quotes


def parse_ember_portfolio_rows(rows: list[dict[str, Any]]) -> list[PortfolioHolding]:
    """Pure parser mapping Ember.js portfolio rows to PortfolioHolding instances."""
    holdings: list[PortfolioHolding] = []
    for row in rows:
        d = row.get("dataObj") if isinstance(row.get("dataObj"), dict) else row
        sym_info = d.get("symbolInfo") if isinstance(d.get("symbolInfo"), dict) else {}
        raw_sym = str(sym_info.get("dSym") or d.get("symbol") or d.get("sDes") or "").strip()
        if not raw_sym:
            continue
        symbol = from_tradexpress_symbol(raw_sym)
        total_qty = int(d.get("profLossQty") or d.get("total_qty") or d.get("holding") or 0)
        avai_qty = int(d.get("avaiQtyDSE") or d.get("available_dse_qty") or d.get("saleable_qty") or 0)
        pen_holding = int(d.get("penHolding") or d.get("pending_holding_qty") or 0)
        pend_buy = int(d.get("pendBuy") or d.get("buy_pending_qty") or 0)
        pend_sell = int(d.get("pendSell") or d.get("sell_pending_qty") or 0)
        avg_cost = decimal(d.get("avgCst") or d.get("avg_cost") or 0)
        mkt_price = decimal(d.get("mktPrice") or d.get("market_price") or 0)

        def _dec_opt(v: Any) -> Decimal | None:
            if v is None or str(v).strip() == "":
                return None
            try:
                return decimal(str(v).replace(",", "").replace("%", "").strip())
            except Exception:
                return None

        holdings.append(
            PortfolioHolding(
                symbol=symbol,
                total_qty=total_qty,
                available_dse_qty=avai_qty,
                pending_holding_qty=pen_holding,
                buy_pending_qty=pend_buy,
                sell_pending_qty=pend_sell,
                avg_cost=avg_cost,
                market_price=mkt_price,
                cost_value=_dec_opt(d.get("costVal") or d.get("cost_value")),
                market_value=_dec_opt(d.get("mktVal") or d.get("market_value")),
                gain_loss=_dec_opt(d.get("gainLoss") or d.get("gain_loss")),
                gain_loss_pct=_dec_opt(d.get("gainLossPer") or d.get("gain_loss_pct")),
                portfolio_pct=_dec_opt(d.get("portPer") or d.get("portfolio_pct")),
            )
        )
    return holdings


def parse_account_summary_dict(data: dict[str, Any]) -> AccountSummary:
    """Parses raw Account Summary payload into an AccountSummary dataclass."""
    cash = decimal(data.get("cash_balance") or data.get("cashBalance") or 0)
    avail_cash = decimal(data.get("available_cash_balance") or data.get("availableCashBalance") or cash)
    blocked = decimal(data.get("blocked_amount") or data.get("blockedAmount") or 0)
    avail_with = decimal(data.get("cash_available_for_withdrawal") or data.get("cashAvailableForWithdrawal") or cash)
    unsettled = decimal(data.get("unsettled_sales") or data.get("unsettledSales") or 0)
    payable = decimal(data.get("payable_amount") or data.get("payableAmount") or 0)
    buying_power = decimal(data.get("buying_power") or data.get("buyingPower") or avail_cash)
    raw_pie_cash = data.get("pie_cash_pct")
    raw_pie_hold = data.get("pie_holdings_pct")
    pie_cash = float(raw_pie_cash) if raw_pie_cash is not None else None
    pie_hold = float(raw_pie_hold) if raw_pie_hold is not None else None

    return AccountSummary(
        customer_number=str(data.get("customer_number") or data.get("customerNumber") or "H9210"),
        cash_balance=cash,
        available_cash_balance=avail_cash,
        blocked_amount=blocked,
        cash_available_for_withdrawal=avail_with,
        unsettled_sales=unsettled,
        payable_amount=payable,
        buying_power=buying_power,
        pie_cash_pct=pie_cash,
        pie_holdings_pct=pie_hold,
        last_updated=utc_now_iso(),
    )


def get_feed_health_and_guidance(
    tab_timestamps: dict[str, float],
    cdp_connected: bool,
    now_utc: float | None = None,
    stale_threshold_sec: float = 120.0,
    bridge_connected: bool = False,
    bridge_source: str = "",
) -> dict[str, Any]:
    """Evaluates freshness of CDP/extension connection & each tab, generating operator guidance."""
    now = now_utc if now_utc is not None else time.time()
    tabs_to_check = [
        ("market_watch", "Market Watch"),
        ("gsc", "GSC Tab"),
        ("l1", "L1 Tab"),
        ("portfolio", "Portfolio Tab"),
        ("account_summary", "Account Summary Tab"),
    ]
    freshness: dict[str, dict[str, Any]] = {}
    instructions: list[str] = []

    is_connected = cdp_connected or bridge_connected

    if not is_connected:
        instructions.append(
            "CDP connection offline / Passive feed offline. Launch Edge/Chrome with extension or CDP port 9222 and log in to https://itrade.lbsbd.com."
        )

    for tab_key, tab_label in tabs_to_check:
        ts = tab_timestamps.get(tab_key)
        age = (now - ts) if ts is not None else None
        is_fresh = age is not None and age <= stale_threshold_sec
        freshness[tab_key] = {
            "label": tab_label,
            "last_updated_epoch": ts,
            "age_seconds": round(age, 1) if age is not None else None,
            "is_fresh": is_fresh,
        }
        if not is_fresh:
            if tab_key == "market_watch":
                instructions.append("Click 'Market Watch' in TradeXpress top navigation to stream market overview.")
            elif tab_key == "gsc":
                instructions.append("Click 'GSC' tab in Market Watch to stream Giant Stable Companies quotes.")
            elif tab_key == "l1":
                instructions.append("Click 'L1' tab in Market Watch to stream Trend Recovery candidate quotes.")
            elif tab_key == "portfolio":
                instructions.append("Click 'Portfolio' tab in bottom container to refresh holdings and saleable quantities.")
            elif tab_key == "account_summary":
                instructions.append("Click 'Account Summary' sub-tab inside Portfolio container to update Buying Power and Unsettled Sales.")

    if is_connected and not instructions:
        instructions.append("All TradeXpress passive data feeds are fresh and active. No action needed.")

    is_healthy = is_connected and all(f["is_fresh"] for f in freshness.values())

    return {
        "cdp_connected": cdp_connected,
        "bridge_connected": is_connected,
        "bridge_source": bridge_source,
        "is_healthy": is_healthy,
        "freshness": freshness,
        "operator_instructions": instructions,
    }


class TradeXpressPassiveFeed(MarketFeedAdapter):
    """Thread-safe in-memory cache and feed adapter for TradeXpress passive market data."""

    def __init__(self, database: Database | None = None) -> None:
        self.database = database
        self._quotes: dict[str, MarketQuote] = {}
        self._holdings: dict[str, PortfolioHolding] = {}
        self._account_summary = AccountSummary()
        self._tab_timestamps: dict[str, float] = {}
        self._cdp_connected: bool = False
        self._bridge_source: str = "OFFLINE"
        self._last_ingest_utc: str = ""
        self._last_ingest_epoch: float = 0.0
        self._dse_status: str = "UNKNOWN"
        self._active_tab: str = "none"
        self._total_ingests_count: int = 0
        self._lock = RLock()
        # Network Tap Ring Buffer & Telemetry
        self._net_tap_events: deque[dict[str, Any]] = deque(maxlen=500)
        self._net_tap_ws_in: int = 0
        self._net_tap_ws_out: int = 0
        self._net_tap_xhr: int = 0
        self._net_tap_channels: set[str] = set()
        self._net_tap_endpoints: set[str] = set()
        self._net_tap_file_path = (
            Path(__file__).resolve().parent.parent.parent / "data" / "tradexpress_net_tap.jsonl"
        )
        self._order_ticket_depth: dict[str, dict[str, Any]] = {}
        self._market_index: dict[str, Any] = {}
        self._intraday_series: dict[str, list[dict[str, Any]]] = {}
        self._broker_order_list: list[dict[str, Any]] = []
        self._order_commands: dict[str, dict[str, Any]] = {}
        self._order_command_events: dict[str, threading.Event] = {}
        self._order_command_results: dict[str, dict[str, Any]] = {}
        self._mirror_cache_path = (
            Path(__file__).resolve().parent.parent.parent / "data" / "broker_mirror_cache.json"
        )
        self._load_mirror_cache()

    def _can_persist_mirror_cache(self) -> bool:
        if os.getenv("PYTEST_CURRENT_TEST") or self.database is None:
            return False
        db_url = str(getattr(self.database, "database_url", "") or "").replace("\\", "/")
        return db_url.endswith("/backend/data/hummingbird.db") or db_url.endswith("data/hummingbird.db")

    def _save_mirror_cache(self) -> None:
        if not self._can_persist_mirror_cache():
            return
        try:
            self._mirror_cache_path.parent.mkdir(parents=True, exist_ok=True)
            payload = {
                "updated_at": utc_now_iso(),
                "account_summary": self._account_summary.to_dict(),
                "holdings": [
                    h.to_dict() if hasattr(h, "to_dict") else dict(vars(h))
                    for h in self._holdings.values()
                ],
                "broker_order_list": list(self._broker_order_list),
            }
            self._mirror_cache_path.write_text(
                json.dumps(payload, default=str, indent=2),
                encoding="utf-8",
            )
        except Exception as exc:
            logger.debug("Mirror cache save skipped: %s", exc)

    def _load_mirror_cache(self) -> None:
        if not self._can_persist_mirror_cache() or not self._mirror_cache_path.exists():
            return
        try:
            raw = json.loads(self._mirror_cache_path.read_text(encoding="utf-8"))
            if not isinstance(raw, dict):
                return
            acct = raw.get("account_summary")
            if isinstance(acct, dict):
                parsed_acct = parse_account_summary_dict(acct)
                parsed_acct.last_updated = str(acct.get("last_updated") or "")
                self._account_summary = parsed_acct
            h_list = raw.get("holdings")
            if isinstance(h_list, list):
                for h in parse_ember_portfolio_rows(h_list):
                    self._holdings[h.symbol] = h
            o_list = raw.get("broker_order_list")
            if isinstance(o_list, list):
                self._broker_order_list = [x for x in o_list if isinstance(x, dict)]
        except Exception as exc:
            logger.debug("Mirror cache load skipped: %s", exc)

    def update_broker_order_list(self, orders: list[dict[str, Any]]) -> None:
        cleaned: list[dict[str, Any]] = []
        for item in orders:
            if not isinstance(item, dict):
                continue
            raw_sym = str(item.get("symbol") or "").strip()
            if not raw_sym:
                continue
            cleaned.append({
                "symbol": from_tradexpress_symbol(raw_sym),
                "tradexpress_symbol": raw_sym,
                "order_ref": str(item.get("orderId") or item.get("order_ref") or ""),
                "cash_account": str(item.get("cashAccount") or "H9210"),
                "status": str(item.get("status") or ""),
                "side": str(item.get("side") or "").upper(),
                "quantity": int(float(item.get("quantity") or 0)),
                "price": float(item.get("price") or 0),
                "filled_qty": int(float(item.get("filledQty") or 0)),
                "pending_qty": int(float(item.get("pendingQty") or 0)),
                "avg_price": float(item.get("avgPrice") or 0),
                "order_value": float(item.get("orderValue") or 0),
                "source": "BROKER H9210",
            })
        with self._lock:
            self._broker_order_list = cleaned
            self._save_mirror_cache()

    def get_broker_order_list(self) -> list[dict[str, Any]]:
        with self._lock:
            return list(self._broker_order_list)

    def update_order_ticket_depth(self, symbol: str, depth_data: dict[str, Any]) -> None:
        clean = from_tradexpress_symbol(symbol)
        with self._lock:
            self._order_ticket_depth[clean] = depth_data

    def get_order_ticket_depth(self, symbol: str) -> dict[str, Any] | None:
        clean = from_tradexpress_symbol(symbol)
        with self._lock:
            return self._order_ticket_depth.get(clean)

    def update_market_index(self, index_data: dict[str, Any]) -> None:
        with self._lock:
            merged = dict(self._market_index)
            for k, v in (index_data or {}).items():
                if v is not None and v != "":
                    merged[k] = v
            self._market_index = merged

    def get_market_index(self) -> dict[str, Any]:
        with self._lock:
            return dict(self._market_index)

    def set_cdp_connected(self, connected: bool) -> None:
        with self._lock:
            self._cdp_connected = connected

    def update_ingest_telemetry(
        self,
        source: str,
        dse_status: str = "",
        active_tab: str = "",
        ingest_epoch: float | None = None,
    ) -> None:
        with self._lock:
            if source:
                self._bridge_source = source
            self._total_ingests_count += 1
            self._last_ingest_epoch = ingest_epoch if ingest_epoch is not None else time.time()
            self._last_ingest_utc = utc_now_iso()
            if dse_status:
                self._dse_status = dse_status
            if active_tab:
                self._active_tab = active_tab

    def is_bridge_connected(self, now_utc: float | None = None) -> bool:
        with self._lock:
            if self._cdp_connected:
                return True
            now = now_utc if now_utc is not None else time.time()
            return self._last_ingest_epoch > 0.0 and (now - self._last_ingest_epoch <= 90.0)

    def is_extension_execution_ready(self, now_utc: float | None = None) -> bool:
        """True when the Edge Passive Mirror Extension is actively heartbeating to localhost."""
        with self._lock:
            now = now_utc if now_utc is not None else time.time()
            return (
                self._last_ingest_epoch > 0.0
                and (now - self._last_ingest_epoch <= 90.0)
                and "EXTENSION" in str(self._bridge_source or "").upper()
            )

    def enqueue_extension_order(
        self,
        symbol: str,
        tradexpress_symbol: str,
        side: str,
        quantity: int,
        limit_price: float,
        actor: str = "OPERATOR_MANUAL",
    ) -> tuple[str, threading.Event]:
        """Queues a confirmed 2-step order command for the connected Edge Extension."""
        cmd_id = f"CMD-{uuid.uuid4().hex[:10]}"
        ev = threading.Event()
        with self._lock:
            # Prune stale commands older than 120s
            cutoff = time.time() - 120.0
            stale = [k for k, v in self._order_commands.items() if float(v.get("created_epoch") or 0.0) < cutoff]
            for k in stale:
                self._order_commands.pop(k, None)
                self._order_command_events.pop(k, None)
                self._order_command_results.pop(k, None)

            self._order_commands[cmd_id] = {
                "command_id": cmd_id,
                "symbol": symbol,
                "tradexpress_symbol": tradexpress_symbol,
                "side": side.upper(),
                "quantity": int(quantity),
                "limit_price": float(limit_price),
                "actor": actor,
                "created_epoch": time.time(),
                "claimed": False,
            }
            self._order_command_events[cmd_id] = ev
        return cmd_id, ev

    def has_pending_extension_order(self) -> bool:
        with self._lock:
            now = time.time()
            return any(
                not c.get("claimed") and (now - float(c.get("created_epoch") or 0.0) <= 30.0)
                for c in self._order_commands.values()
            )

    def claim_pending_extension_order(self) -> dict[str, Any] | None:
        with self._lock:
            now = time.time()
            for cmd in sorted(self._order_commands.values(), key=lambda x: float(x.get("created_epoch") or 0.0)):
                if not cmd.get("claimed") and (now - float(cmd.get("created_epoch") or 0.0) <= 30.0):
                    cmd["claimed"] = True
                    cmd["claimed_epoch"] = now
                    return dict(cmd)
            return None

    def complete_extension_order(self, command_id: str, result: dict[str, Any]) -> bool:
        with self._lock:
            if command_id not in self._order_commands:
                return False
            self._order_command_results[command_id] = dict(result)
            ev = self._order_command_events.get(command_id)
            if ev is not None:
                ev.set()
            return True

    def get_extension_order_result(self, command_id: str) -> dict[str, Any] | None:
        with self._lock:
            res = self._order_command_results.pop(command_id, None)
            self._order_commands.pop(command_id, None)
            self._order_command_events.pop(command_id, None)
            return res

    def get_telemetry(self) -> dict[str, Any]:
        with self._lock:
            return {
                "bridge_source": self._bridge_source,
                "bridge_connected": self.is_bridge_connected(),
                "dse_status": self._dse_status,
                "active_tab": self._active_tab,
                "last_ingest_utc": self._last_ingest_utc,
                "total_ingests_count": self._total_ingests_count,
                "net_tap": {
                    "total_events": self._net_tap_ws_in + self._net_tap_ws_out + self._net_tap_xhr,
                    "ws_in_count": self._net_tap_ws_in,
                    "ws_out_count": self._net_tap_ws_out,
                    "xhr_count": self._net_tap_xhr,
                    "channels_count": len(self._net_tap_channels),
                    "endpoints_count": len(self._net_tap_endpoints),
                },
            }

    def record_net_tap_events(self, events: list[dict[str, Any]]) -> dict[str, Any]:
        """Ingests a batch of passive network tap events, updates stats, and logs to JSONL."""
        with self._lock:
            lines_to_write: list[str] = []
            for ev in events:
                if not isinstance(ev, dict):
                    continue
                ev_type = str(ev.get("type") or "unknown").lower()
                if "ws_in" in ev_type:
                    self._net_tap_ws_in += 1
                elif "ws_out" in ev_type:
                    self._net_tap_ws_out += 1
                elif "xhr" in ev_type or "fetch" in ev_type:
                    self._net_tap_xhr += 1

                channel = ev.get("channel")
                if channel:
                    self._net_tap_channels.add(str(channel))
                endpoint = ev.get("endpoint") or ev.get("url")
                if endpoint:
                    clean_ep = str(endpoint).split("?")[0]
                    self._net_tap_endpoints.add(clean_ep)

                self._net_tap_events.append(ev)
                self._try_extract_oms_telemetry(ev, endpoint)
                if endpoint and "/web/chart" in str(endpoint).lower():
                    chart_payload = ev.get("payload") or ev.get("body") or ev.get("response") or ev.get("data")
                    if isinstance(chart_payload, str):
                        try:
                            chart_payload = json.loads(chart_payload)
                        except Exception:
                            chart_payload = None
                    if isinstance(chart_payload, dict) and self.database is not None:
                        try:
                            from sqlalchemy.orm.attributes import flag_modified
                            from backend.adapters.tradexpress.history_provider import parse_tradexpress_chart_payload

                            chart_sym, chart_bars = parse_tradexpress_chart_payload(chart_payload)
                            if chart_sym and chart_bars:
                                with self.database.write() as session:
                                    cp = session.get(CompanyProfile, chart_sym)
                                    if cp is not None:
                                        cp.price_history = chart_bars[-30:]
                                        flag_modified(cp, "price_history")
                                        cp.source = "TRADEXPRESS_LIVE_CURVE"
                                        session.flush()
                        except Exception as chart_err:
                            logger.debug("Passive /web/chart parse skipped: %s", chart_err)
                try:
                    lines_to_write.append(json.dumps(ev, default=str))
                except Exception:
                    pass

            if lines_to_write:
                try:
                    self._net_tap_file_path.parent.mkdir(parents=True, exist_ok=True)
                    if self._net_tap_file_path.exists() and self._net_tap_file_path.stat().st_size > 5 * 1024 * 1024:
                        try:
                            with open(self._net_tap_file_path, "r", encoding="utf-8") as f:
                                keep_lines = f.readlines()[-2000:]
                            with open(self._net_tap_file_path, "w", encoding="utf-8") as f:
                                f.writelines(keep_lines)
                        except Exception:
                            pass
                    with open(self._net_tap_file_path, "a", encoding="utf-8") as f:
                        for l in lines_to_write:
                            f.write(l + "\n")
                except Exception as file_err:
                    logger.debug("Failed writing net tap events to file: %s", file_err)

            return self.get_net_tap_summary()

    def _format_dhaka_ltt(self, raw_hhmmss: Any) -> str:
        """Converts DirectFN UTC HHMMSS (e.g. '070544') to Dhaka BST HH:MM:SS."""
        s = re.sub(r"\D", "", str(raw_hhmmss or ""))
        if len(s) != 6:
            return str(raw_hhmmss or "")
        try:
            hh = (int(s[0:2]) + 6) % 24
            mm = int(s[2:4])
            ss = int(s[4:6])
            return f"{hh:02d}:{mm:02d}:{ss:02d}"
        except Exception:
            return str(raw_hhmmss or "")

    def _merge_quote(self, existing: MarketQuote | None, incoming: MarketQuote) -> MarketQuote:
        """Non-destructively merges a newer MarketQuote onto existing cached telemetry."""
        if existing is None:
            return incoming
        return MarketQuote(
            symbol=incoming.symbol,
            ltp=incoming.ltp if incoming.ltp > ZERO else existing.ltp,
            change=incoming.change if incoming.change != ZERO or incoming.ltp > ZERO else existing.change,
            pct_change=incoming.pct_change if incoming.pct_change != ZERO or incoming.ltp > ZERO else existing.pct_change,
            volume=incoming.volume if incoming.volume > 0 else existing.volume,
            open_price=incoming.open_price if incoming.open_price > ZERO else existing.open_price,
            high=incoming.high if incoming.high > ZERO else existing.high,
            low=incoming.low if incoming.low > ZERO else existing.low,
            bid=incoming.bid if incoming.bid > ZERO else existing.bid,
            bid_qty=incoming.bid_qty if incoming.bid_qty > 0 else existing.bid_qty,
            offer=incoming.offer if incoming.offer > ZERO else existing.offer,
            offer_qty=incoming.offer_qty if incoming.offer_qty > 0 else existing.offer_qty,
            min_limit=incoming.min_limit if incoming.min_limit is not None else existing.min_limit,
            max_limit=incoming.max_limit if incoming.max_limit is not None else existing.max_limit,
            settlement_type=incoming.settlement_type if (incoming.settlement_type and incoming.settlement_type != "N/A") else existing.settlement_type,
            symbol_category=incoming.symbol_category if (incoming.symbol_category and incoming.symbol_category != "N/A") else existing.symbol_category,
            hit_52w_high=incoming.hit_52w_high or existing.hit_52w_high,
            hit_upper_circuit=incoming.hit_upper_circuit or existing.hit_upper_circuit,
            last_trade_time=incoming.last_trade_time or existing.last_trade_time,
            source=incoming.source or existing.source,
            last_qty=incoming.last_qty if incoming.last_qty > 0 else existing.last_qty,
            pct_open=incoming.pct_open if incoming.pct_open is not None else existing.pct_open,
            vwap=incoming.vwap if incoming.vwap is not None else existing.vwap,
            turnover=incoming.turnover if incoming.turnover is not None else existing.turnover,
            trades=incoming.trades if incoming.trades > 0 else existing.trades,
            cash_map_pct=incoming.cash_map_pct if incoming.cash_map_pct is not None else existing.cash_map_pct,
            tbq=incoming.tbq if incoming.tbq > 0 else existing.tbq,
            pct_bid=incoming.pct_bid if incoming.pct_bid is not None else existing.pct_bid,
            taq=incoming.taq if incoming.taq > 0 else existing.taq,
            pct_offer=incoming.pct_offer if incoming.pct_offer is not None else existing.pct_offer,
            high_52w=incoming.high_52w if incoming.high_52w is not None else existing.high_52w,
            low_52w=incoming.low_52w if incoming.low_52w is not None else existing.low_52w,
        )

    def _try_extract_oms_telemetry(self, ev: dict[str, Any], endpoint: str | None) -> None:
        """Passively decodes DSE quotes, index breadth, holdings, balances, and orders from WS/XHR frames."""
        raw_payload = ev.get("payload") or ev.get("body") or ev.get("response") or ev.get("data")
        ep_lower = str(endpoint or "").lower()
        if isinstance(raw_payload, str):
            trimmed = raw_payload.strip()
            wsqs_match = re.match(r"^\d*(\{.*\})$", trimmed, re.S)
            if wsqs_match:
                try:
                    raw_payload = json.loads(wsqs_match.group(1))
                except Exception:
                    return
            else:
                return
        if not isinstance(raw_payload, dict):
            return

        # 1. Decode DirectFN WebSocket Quote Stream (/wsqs) real-time frames
        msg_type = raw_payload.get("1")
        if "wsqs" in ep_lower or msg_type in (3, 4, 5):
            if msg_type == 4 and str(raw_payload.get("sym") or "").upper() == "DSEX":
                idx_patch: dict[str, Any] = {}
                if raw_payload.get("ltp") is not None:
                    idx_patch["dsex_value"] = round(float(raw_payload["ltp"]), 2)
                if raw_payload.get("chg") is not None:
                    idx_patch["dsex_chg"] = round(float(raw_payload["chg"]), 2)
                if raw_payload.get("pctChg") is not None:
                    idx_patch["dsex_pct_chg"] = round(float(raw_payload["pctChg"]), 2)
                if raw_payload.get("pctYtd") is not None:
                    idx_patch["ytd_pct"] = f"{float(raw_payload['pctYtd']):.2f}%"
                cit = float(raw_payload.get("cit") or 0.0)
                cot = float(raw_payload.get("cot") or 0.0)
                if cit > 0 and (cit + cot) > 0:
                    idx_patch["cash_map_pct"] = round((cit / (cit + cot)) * 100.0, 2)
                    tovr = float(self._market_index.get("total_turnover") or (cit + cot))
                    if tovr > 0:
                        idx_patch["net_cash_pct"] = round(((cit - cot) / tovr) * 100.0, 2)
                if idx_patch:
                    self.update_market_index(idx_patch)
                return

            if msg_type == 5 and str(raw_payload.get("exg") or "").upper() in ("DSE", "XDSE"):
                mkt_patch: dict[str, Any] = {}
                if raw_payload.get("vol") is not None:
                    mkt_patch["total_volume"] = int(float(raw_payload["vol"]))
                if raw_payload.get("tovr") is not None:
                    mkt_patch["total_turnover"] = round(float(raw_payload["tovr"]), 2)
                if raw_payload.get("trades") is not None:
                    mkt_patch["total_trades"] = int(float(raw_payload["trades"]))
                if raw_payload.get("symt") is not None:
                    mkt_patch["symbols_traded"] = int(float(raw_payload["symt"]))
                if raw_payload.get("ups") is not None:
                    mkt_patch["advancers"] = mkt_patch["up_count"] = int(float(raw_payload["ups"]))
                if raw_payload.get("dwns") is not None:
                    mkt_patch["decliners"] = mkt_patch["down_count"] = int(float(raw_payload["dwns"]))
                if raw_payload.get("nChg") is not None:
                    mkt_patch["unchanged"] = mkt_patch["unchanged_count"] = int(float(raw_payload["nChg"]))
                cit = float(raw_payload.get("cit") or 0.0)
                cot = float(raw_payload.get("cot") or 0.0)
                tovr = float(raw_payload.get("tovr") or 0.0)
                if cit > 0 and (cit + cot) > 0:
                    mkt_patch["cash_map_pct"] = round((cit / (cit + cot)) * 100.0, 2)
                if tovr > 0 and (cit > 0 or cot > 0):
                    mkt_patch["net_cash_pct"] = round(((cit - cot) / tovr) * 100.0, 2)
                if mkt_patch:
                    self.update_market_index(mkt_patch)
                return

            if msg_type == 3 and raw_payload.get("sym"):
                raw_sym = str(raw_payload.get("sym") or "").strip()
                clean_sym = from_tradexpress_symbol(raw_sym)
                if not clean_sym:
                    return
                sett_hint = "SPOT" if "`SP" in raw_sym.upper() else "N/A"
                ltp_v = decimal(raw_payload.get("ltp") or 0)
                chg_v = decimal(raw_payload.get("chg") or 0)
                pct_v = decimal(raw_payload.get("pctChg") or 0)
                open_v = decimal(raw_payload.get("open") or 0)
                tovr_f = float(raw_payload.get("tovr") or 0.0)
                cit_f = float(raw_payload.get("cit") or 0.0)
                cot_f = float(raw_payload.get("cot") or 0.0)
                cm_pct: Decimal | None = None
                if tovr_f > 0 and cit_f >= 0 and ("cit" in raw_payload):
                    cm_pct = Decimal(str(round(max(0.0, min(100.0, (cit_f / tovr_f) * 100.0)), 2)))
                elif (cit_f + cot_f) > 0:
                    cm_pct = Decimal(str(round(max(0.0, min(100.0, (cit_f / (cit_f + cot_f)) * 100.0)), 2)))

                inc_q = MarketQuote(
                    symbol=clean_sym,
                    ltp=ltp_v,
                    change=chg_v,
                    pct_change=pct_v,
                    volume=int(float(raw_payload.get("vol") or 0)),
                    open_price=open_v,
                    high=decimal(raw_payload.get("high") or 0),
                    low=decimal(raw_payload.get("low") or 0),
                    bid=decimal(raw_payload.get("bbp") or 0),
                    bid_qty=int(float(raw_payload.get("bbq") or 0)),
                    offer=decimal(raw_payload.get("bap") or 0),
                    offer_qty=int(float(raw_payload.get("baq") or 0)),
                    min_limit=None,
                    max_limit=None,
                    settlement_type=sett_hint,
                    symbol_category="N/A",
                    last_trade_time=self._format_dhaka_ltt(raw_payload.get("ltt")) if raw_payload.get("ltt") else "",
                    source="TRADEXPRESS_WSQS",
                    last_qty=int(float(raw_payload.get("ltq") or 0)),
                    pct_open=decimal(open_v) if open_v > ZERO else None,
                    vwap=decimal(raw_payload["vwap"]) if raw_payload.get("vwap") is not None else None,
                    turnover=decimal(tovr_f) if raw_payload.get("tovr") is not None else None,
                    trades=int(float(raw_payload.get("trades") or 0)),
                    cash_map_pct=cm_pct,
                    tbq=int(float(raw_payload.get("tbq") or 0)),
                    taq=int(float(raw_payload.get("taq") or 0)),
                    low_52w=decimal(raw_payload["l52"]) if raw_payload.get("l52") is not None else None,
                )
                self._quotes[clean_sym] = self._merge_quote(self._quotes.get(clean_sym), inc_q)
                return

        dat = raw_payload.get("DAT") if isinstance(raw_payload.get("DAT"), (dict, list)) else raw_payload
        is_oms = "streaming-api" in ep_lower or "HED" in raw_payload

        if isinstance(dat, dict):
            # Cash / Buying Power inside DAT (e.g. DirectFN buyPow, cshBal, availCash)
            bp_val = dat.get("buyPow") or dat.get("buyingPower") or dat.get("buying_power") or dat.get("availCash")
            cash_val = dat.get("cshBal") or dat.get("cashBalance") or dat.get("cash_balance")
            unsettled_val = dat.get("unsettledSales") or dat.get("unSetlSales") or dat.get("unsettled_sales")
            if bp_val is not None or cash_val is not None:
                try:
                    bp_dec = decimal(bp_val or cash_val or 0)
                    cash_dec = decimal(cash_val or bp_val or 0)
                    if bp_dec > ZERO or cash_dec > ZERO:
                        prev = self._account_summary
                        acct = AccountSummary(
                            customer_number=str(dat.get("cshAccNo") or dat.get("customerNumber") or prev.customer_number or "H9210"),
                            cash_balance=cash_dec if cash_dec > ZERO else prev.cash_balance,
                            available_cash_balance=bp_dec if bp_dec > ZERO else prev.available_cash_balance,
                            blocked_amount=decimal(dat.get("blkAmt") or prev.blocked_amount),
                            cash_available_for_withdrawal=decimal(dat.get("cshAvailWth") or prev.cash_available_for_withdrawal or cash_dec),
                            unsettled_sales=decimal(unsettled_val) if unsettled_val is not None else prev.unsettled_sales,
                            payable_amount=decimal(dat.get("payAmt") or prev.payable_amount),
                            buying_power=bp_dec if bp_dec > ZERO else prev.buying_power,
                            last_updated=utc_now_iso(),
                        )
                        self.update_account_summary(acct)
                except Exception:
                    pass

            # Look for nested holding / order lists inside DAT
            for list_key in ("hldg", "hldgs", "holdings", "portfolio", "rows", "data"):
                arr = dat.get(list_key)
                if isinstance(arr, list) and arr:
                    parsed_h = parse_ember_portfolio_rows([x for x in arr if isinstance(x, dict)])
                    if any(h.total_qty > 0 or h.available_dse_qty > 0 or h.pending_holding_qty > 0 for h in parsed_h):
                        self.update_holdings(parsed_h)

            for ord_key in ("ordList", "orders", "orderList"):
                arr = dat.get(ord_key)
                if isinstance(arr, list) and arr:
                    self.update_broker_order_list([x for x in arr if isinstance(x, dict)])

            # Single live holding or order item directly inside DAT on streaming-api
            if is_oms and (dat.get("sym") or dat.get("sDes") or dat.get("symbol")):
                if any(k in dat for k in ("profLossQty", "avaiQtyDSE", "penHolding", "hldgQty")):
                    parsed_single = parse_ember_portfolio_rows([dat])
                    if parsed_single:
                        self.update_holdings(parsed_single)
                elif any(k in dat for k in ("ordId", "orderId", "ordStatus", "execQty")):
                    raw_sym = str(dat.get("sym") or dat.get("symbol") or dat.get("sDes") or "")
                    new_item = {
                        "symbol": raw_sym,
                        "orderId": str(dat.get("ordId") or dat.get("orderId") or ""),
                        "cashAccount": str(dat.get("cshAccNo") or dat.get("cashAccount") or "H9210"),
                        "status": str(dat.get("ordStatus") or dat.get("status") or ""),
                        "side": str(dat.get("side") or dat.get("ordSide") or "").upper(),
                        "quantity": int(float(dat.get("ordQty") or dat.get("quantity") or 0)),
                        "price": float(dat.get("ordPrice") or dat.get("price") or 0),
                        "filledQty": int(float(dat.get("execQty") or dat.get("filledQty") or 0)),
                        "pendingQty": int(float(dat.get("leavesQty") or dat.get("pendingQty") or 0)),
                        "avgPrice": float(dat.get("avgPrice") or dat.get("ordPrice") or 0),
                        "orderValue": float(dat.get("ordVal") or dat.get("orderValue") or 0),
                    }
                    if new_item["orderId"]:
                        existing = [o for o in self._broker_order_list if o.get("order_ref") != new_item["orderId"]]
                        self.update_broker_order_list([new_item] + existing)

    def get_net_tap_summary(self) -> dict[str, Any]:
        with self._lock:
            return {
                "total_events": self._net_tap_ws_in + self._net_tap_ws_out + self._net_tap_xhr,
                "ws_in_count": self._net_tap_ws_in,
                "ws_out_count": self._net_tap_ws_out,
                "xhr_count": self._net_tap_xhr,
                "channels_seen": sorted(list(self._net_tap_channels)),
                "endpoints_seen": sorted(list(self._net_tap_endpoints)),
                "recent_events_count": len(self._net_tap_events),
                "recent_events": list(self._net_tap_events)[-50:],
            }

    def update_tab_timestamp(self, tab: str, timestamp: float | None = None) -> None:
        with self._lock:
            self._tab_timestamps[tab.lower()] = timestamp if timestamp is not None else time.time()

    def update_quotes(self, quotes: list[MarketQuote]) -> None:
        with self._lock:
            for q in quotes:
                merged = self._merge_quote(self._quotes.get(q.symbol), q)
                self._quotes[q.symbol] = merged
                if merged.ltp and merged.ltp > ZERO:
                    series = self._intraday_series.setdefault(merged.symbol, [])
                    ltp_f = float(merged.ltp)
                    if not series:
                        chg_val = merged.change or ZERO
                        open_val = merged.open_price if (merged.open_price and merged.open_price > ZERO) else merged.ltp
                        if chg_val != ZERO:
                            prev_close = round(float(q.ltp - chg_val), 2)
                            if prev_close > 0:
                                series.append({"time": "prev_close", "price": prev_close})
                            if open_val > ZERO and round(float(open_val), 2) != prev_close:
                                series.append({"time": "open", "price": round(float(open_val), 2)})
                            series.append({"time": q.last_trade_time or utc_now_iso(), "price": ltp_f})
                        elif open_val > ZERO and round(float(open_val), 2) != ltp_f:
                            series.append({"time": "open", "price": round(float(open_val), 2)})
                            series.append({"time": q.last_trade_time or utc_now_iso(), "price": ltp_f})
                        elif ltp_f > 0:
                            series.append({"time": "base", "price": ltp_f})
                            series.append({"time": q.last_trade_time or utc_now_iso(), "price": ltp_f})
                    else:
                        if series[-1]["price"] != ltp_f or len(series) < 2:
                            series.append({"time": q.last_trade_time or utc_now_iso(), "price": ltp_f})
                    if len(series) > 40:
                        self._intraday_series[q.symbol] = series[-40:]

    def get_intraday_series(self, symbol: str) -> list[dict[str, Any]]:
        clean = from_tradexpress_symbol(symbol)
        with self._lock:
            return list(self._intraday_series.get(clean, []))

    def update_holdings(self, holdings: list[PortfolioHolding]) -> None:
        with self._lock:
            for h in holdings:
                self._holdings[h.symbol] = h
            self._save_mirror_cache()

    def update_account_summary(self, summary: AccountSummary) -> None:
        with self._lock:
            prev = self._account_summary
            if summary.pie_cash_pct is None and prev.pie_cash_pct is not None:
                summary.pie_cash_pct = prev.pie_cash_pct
            if summary.pie_holdings_pct is None and prev.pie_holdings_pct is not None:
                summary.pie_holdings_pct = prev.pie_holdings_pct
            self._account_summary = summary
            self._save_mirror_cache()

    def get_account_summary(self) -> AccountSummary:
        with self._lock:
            return self._account_summary

    def get_all_holdings(self) -> dict[str, PortfolioHolding]:
        with self._lock:
            return dict(self._holdings)

    def get_all_quotes(self) -> dict[str, MarketQuote]:
        with self._lock:
            return dict(self._quotes)

    def get_cached_quote(self, symbol: str) -> MarketQuote | None:
        clean = from_tradexpress_symbol(symbol)
        with self._lock:
            return self._quotes.get(clean)

    async def get_quote(self, symbol: str) -> MarketQuote | None:
        clean = from_tradexpress_symbol(symbol)
        with self._lock:
            if clean in self._quotes:
                return self._quotes[clean]

        # Fallback to database if available
        if self.database:
            with self.database.read() as session:
                cp = session.get(CompanyProfile, clean)
                if cp:
                    return MarketQuote(
                        symbol=cp.symbol,
                        ltp=cp.last_price,
                        change=Decimal("0"),
                        pct_change=Decimal("0"),
                        volume=0,
                        open_price=cp.last_price,
                        high=cp.last_price,
                        low=cp.last_price,
                        bid=getattr(cp, "bid", Decimal("0")),
                        bid_qty=getattr(cp, "bid_qty", 0),
                        offer=getattr(cp, "offer", Decimal("0")),
                        offer_qty=getattr(cp, "offer_qty", 0),
                        min_limit=getattr(cp, "min_limit", None),
                        max_limit=getattr(cp, "max_limit", None),
                        settlement_type=getattr(cp, "settlement_type", "PUBLIC"),
                        symbol_category=getattr(cp, "symbol_category", "A"),
                        hit_52w_high=getattr(cp, "hit_52w_high", False),
                        hit_upper_circuit=getattr(cp, "hit_upper_circuit", False),
                        last_trade_time=getattr(cp, "last_trade_time", ""),
                        source="DATABASE_FALLBACK",
                    )
        return None

    async def get_quotes(self, symbols: list[str]) -> dict[str, MarketQuote]:
        result: dict[str, MarketQuote] = {}
        for s in symbols:
            q = await self.get_quote(s)
            if q:
                result[q.symbol] = q
        return result

    def get_health_and_guidance(self, now_utc: float | None = None) -> dict[str, Any]:
        with self._lock:
            return get_feed_health_and_guidance(
                self._tab_timestamps,
                self._cdp_connected,
                now_utc=now_utc,
                bridge_connected=self.is_bridge_connected(now_utc=now_utc),
                bridge_source=self._bridge_source,
            )


_GLOBAL_PASSIVE_FEED: TradeXpressPassiveFeed | None = None

FOUNDATIONAL_GSC_SYMBOLS: set[str] = {
    "GP",
    "SQURPHARMA",
    "BANKASIA",
    "MATINSPINN",
    "DHAKABANK",
    "ACI",
    "IBNSINA",
    "BXPHARMA",
    "EXIM1STMF",
    "FUWANGCER",
    "IFIC",
    "NPOLYMER",
    "PRIMEBANK",
    "PUBALIBANK",
    "SPCERAMICS",
    "BRACBANK",
    "BATBC",
    "RENATA",
    "BEXIMCO",
    "ISLAMIBANK",
    "WALTONHIL",
}


def cleanup_polluted_gsc_symbols(session: Session) -> int:
    """Resets accidental non-GSC symbols to watchlist_category='ALL_DSE' and favorite=False.

    Symbols are cleaned up ONLY if:
    1. Their watchlist_category is 'GSC'
    2. They are NOT in FOUNDATIONAL_GSC_SYMBOLS
    3. They have zero open tax lots and zero trade logs
    4. Their CustomRule has enabled=False and buy_allocation_pct=0 (or no rule)
    """
    from backend.database import TaxLot, TradeLog

    cleaned_count = 0
    profiles = list(
        session.scalars(
            select(CompanyProfile).where(CompanyProfile.watchlist_category == "GSC")
        )
    )
    for cp in profiles:
        if cp.symbol in FOUNDATIONAL_GSC_SYMBOLS:
            continue

        # Check if held in lots
        has_lots = session.scalar(
            select(TaxLot.id).where(TaxLot.symbol == cp.symbol, TaxLot.remaining_qty > 0).limit(1)
        )
        if has_lots is not None:
            continue

        # Check if traded
        has_trades = session.scalar(
            select(TradeLog.id).where(TradeLog.symbol == cp.symbol).limit(1)
        )
        if has_trades is not None:
            continue

        # Check if rule enabled
        rule = session.get(CustomRule, cp.symbol)
        if rule and (rule.enabled or (rule.buy_allocation_pct or ZERO) > ZERO):
            continue

        # This symbol was passively ingested without explicit operator allocation to GSC
        cp.watchlist_category = "ALL_DSE"
        cp.favorite = False
        cleaned_count += 1

    return cleaned_count


def get_global_passive_feed(database: Database | None = None) -> TradeXpressPassiveFeed:
    """Singleton getter for the global passive market feed adapter."""
    global _GLOBAL_PASSIVE_FEED
    if _GLOBAL_PASSIVE_FEED is None:
        _GLOBAL_PASSIVE_FEED = TradeXpressPassiveFeed(database=database)
    elif database and not _GLOBAL_PASSIVE_FEED.database:
        _GLOBAL_PASSIVE_FEED.database = database
    return _GLOBAL_PASSIVE_FEED


def ingest_passive_snapshot(
    db: Database,
    snapshot_payload: dict[str, Any],
    feed: TradeXpressPassiveFeed | None = None,
    broadcaster: Any = None,
    bridge_source: str | None = None,
) -> dict[str, Any]:
    """Ingests passively sniffed snapshot payload into SQLite and in-memory feed.

    Builds/updates CompanyProfile microstructure columns and automatically appends
    or updates today's candle bar in price_history so 7-30 day curves build organically.
    """
    active_feed = feed or get_global_passive_feed(db)
    tab = str(snapshot_payload.get("tab") or "").strip().lower()
    if tab:
        active_feed.update_tab_timestamp(tab)

    cdp_conn = snapshot_payload.get("cdp_connected")
    if cdp_conn is not None:
        active_feed.set_cdp_connected(bool(cdp_conn))

    dse_status = str(snapshot_payload.get("dse_status") or "").strip()
    resolved_source = bridge_source or snapshot_payload.get("source") or (
        "EDGE_EXTENSION_PASSIVE"
        if (cdp_conn is None and "source" in snapshot_payload)
        else ("CDP_DAEMON" if cdp_conn else "MANUAL_INGEST")
    )
    active_feed.update_ingest_telemetry(
        source=resolved_source,
        dse_status=dse_status or "UNKNOWN",
        active_tab=tab or "market_watch",
    )

    # Ingest real 5-level order ticket depth if present
    ot_depth = snapshot_payload.get("order_ticket_depth")
    raw_depth_sym = ""
    if ot_depth and isinstance(ot_depth, dict):
        raw_depth_sym = str(ot_depth.get("symbol") or "").strip()
        if raw_depth_sym:
            active_feed.update_order_ticket_depth(raw_depth_sym, ot_depth)

    # Ingest real market index (DSEX, breadth) if present
    mkt_index = snapshot_payload.get("market_index")
    if mkt_index and isinstance(mkt_index, dict):
        active_feed.update_market_index(mkt_index)

    quotes_updated = 0
    holdings_updated = 0
    summary_updated = False

    # 1. Parse & Ingest Market Watch rows
    mw_rows = snapshot_payload.get("market_watch_rows") or snapshot_payload.get("rows")
    parsed_quotes: list[MarketQuote] = []
    if mw_rows and isinstance(mw_rows, list):
        # Fetch existing company profiles for fallback caching (as pure dicts to prevent DetachedInstanceError)
        existing_profiles: dict[str, dict[str, Any]] = {}
        with db.read() as read_session:
            profiles = list(read_session.scalars(select(CompanyProfile)))
            existing_profiles = {
                p.symbol: {
                    "settlement_type": p.settlement_type,
                    "symbol_category": p.symbol_category,
                }
                for p in profiles
            }

        parsed_quotes = parse_ember_market_watch_rows(mw_rows, existing_profiles)
        active_feed.update_quotes(parsed_quotes)

        # Determine tab category: only tag GSC/L1/L2 when specifically viewing that tab
        tab_norm = (tab or "").strip().lower()
        tab_category: str | None = "ALL_DSE"
        is_fav = False
        if tab_norm == "gsc" or tab_norm.endswith(" gsc"):
            tab_category = "GSC"
            is_fav = True
        elif tab_norm in ("l1", "gsc_l1") or " l1" in tab_norm:
            tab_category = "GSC_L1"
            is_fav = True
        elif tab_norm in ("l2", "gsc_l2") or " l2" in tab_norm:
            tab_category = "GSC_L2"
            is_fav = True
        elif "my favorites" in tab_norm or tab_norm == "favorites":
            is_fav = True
            tab_category = None  # preserve existing category
        else:
            tab_category = "ALL_DSE"
            is_fav = False

        with db.write() as session:
            state = portfolio_state(session)
            today_str = state.clock_date.isoformat()

            # Automatic purge of polluted GSC rows on full DSE view
            if tab_norm in ("dhaka stock exchange", "market_watch", "all", "all_dse", ""):
                cleanup_polluted_gsc_symbols(session)
            elif (tab_norm == "gsc" or tab_norm.endswith(" gsc")) and len(parsed_quotes) >= 5:
                # Sync GSC: demote unheld non-present GSC rows back to ALL_DSE
                gsc_symbols_in_tab = {q.symbol for q in parsed_quotes}
                all_gsc_cps = list(session.scalars(select(CompanyProfile).where(CompanyProfile.watchlist_category == "GSC")))
                held_syms = set(session.scalars(select(TaxLot.symbol).where(TaxLot.remaining_qty > 0)))
                for gsc_cp in all_gsc_cps:
                    if gsc_cp.symbol not in gsc_symbols_in_tab and gsc_cp.symbol not in held_syms:
                        r = session.get(CustomRule, gsc_cp.symbol)
                        if not (r and (r.enabled or (r.buy_allocation_pct or ZERO) > ZERO)):
                            gsc_cp.watchlist_category = "ALL_DSE"
                            gsc_cp.favorite = False

            for q in parsed_quotes:
                cp = session.get(CompanyProfile, q.symbol)
                if cp is None:
                    # Create new company profile if symbol does not exist
                    cp = CompanyProfile(
                        symbol=q.symbol,
                        name=q.symbol,
                        sector="DSE",
                        favorite=is_fav,
                        settlement_days=2,
                        last_price=q.ltp if q.ltp > ZERO else Decimal("0.00"),
                        price_history=[],
                        quote_on=state.clock_date,
                        source="TRADEXPRESS_PASSIVE",
                        watchlist_category=tab_category,
                    )
                    session.add(cp)
                else:
                    # For existing company: ONLY update category if operator is viewing a specific GSC/L1/L2 tab
                    if tab_category in ("GSC", "GSC_L1", "GSC_L2"):
                        cp.watchlist_category = tab_category
                        cp.favorite = True

                # Ensure a CustomRule exists for the symbol so no KeyError can ever occur
                rule = session.get(CustomRule, q.symbol)
                if rule is None:
                    rule = CustomRule(
                        symbol=q.symbol,
                        enabled=False,
                        buy_allocation_pct=ZERO,
                        profit_tiers=["1.5", "3.5", "6.0"],
                        tier_slices=["25", "25", "25"],
                        pullback_pct=Decimal("3.0"),
                        buy_zone_fraction=Decimal("0.35"),
                        crash_daily_pct=Decimal("8.0"),
                        crash_drawdown_pct=Decimal("15.0"),
                    )
                    session.add(rule)

                # Update live microstructure telemetry
                if q.ltp > ZERO:
                    cp.last_price = q.ltp
                cp.bid = q.bid
                cp.bid_qty = q.bid_qty
                cp.offer = q.offer
                cp.offer_qty = q.offer_qty
                cp.min_limit = q.min_limit
                cp.max_limit = q.max_limit
                if q.settlement_type and q.settlement_type.upper() != "N/A":
                    cp.settlement_type = q.settlement_type
                if q.symbol_category and q.symbol_category.upper() != "N/A":
                    cp.symbol_category = q.symbol_category
                cp.hit_52w_high = q.hit_52w_high
                cp.hit_upper_circuit = q.hit_upper_circuit
                cp.last_trade_time = q.last_trade_time
                cp.source = "TRADEXPRESS_PASSIVE"
                cp.quote_on = state.clock_date

                # Organically maintain closing candle bar in price_history ONLY if q.ltp > ZERO
                # In SOD phase (q.ltp == 0.00), do NOT overwrite last_price or append 0.00 candle!
                if q.ltp > ZERO:
                    from sqlalchemy.orm.attributes import flag_modified
                    from backend.adapters.tradexpress.history_provider import sanitize_price_history

                    candle = {
                        "date": today_str,
                        "close": str(q.ltp),
                        "open": str(q.open_price if q.open_price > ZERO else q.ltp),
                        "high": str(q.high if q.high > ZERO else q.ltp),
                        "low": str(q.low if q.low > ZERO else q.ltp),
                        "volume": str(q.volume),
                    }
                    history = list(cp.price_history or [])
                    history.append(candle)
                    cp.price_history = sanitize_price_history(history, max_bars=30)
                    flag_modified(cp, "price_history")
                quotes_updated += 1

            session.flush()

    # 1.5. Ingest order ticket limits if present
    ot_limits = snapshot_payload.get("order_ticket_limits")
    if ot_limits and isinstance(ot_limits, dict):
        raw_sym = str(ot_limits.get("symbol") or "").strip()
        if raw_sym:
            sym = from_tradexpress_symbol(raw_sym)
            min_l = ot_limits.get("min_limit")
            max_l = ot_limits.get("max_limit")
            min_val = decimal(min_l) if min_l is not None and str(min_l).strip() != "" else None
            max_val = decimal(max_l) if max_l is not None and str(max_l).strip() != "" else None
            if min_val is not None or max_val is not None:
                with db.write() as session:
                    cp = session.get(CompanyProfile, sym)
                    if cp:
                        if min_val is not None and min_val > ZERO:
                            cp.min_limit = min_val
                        if max_val is not None and max_val > ZERO:
                            cp.max_limit = max_val
                        session.flush()

    # 2. Parse & Ingest Portfolio rows
    pf_rows = snapshot_payload.get("portfolio_rows")
    if pf_rows and isinstance(pf_rows, list):
        parsed_holdings = parse_ember_portfolio_rows(pf_rows)
        active_feed.update_holdings(parsed_holdings)
        holdings_updated = len(parsed_holdings)

    # 2.5. Parse & Ingest Passive Broker Order List
    broker_orders = snapshot_payload.get("broker_order_list")
    if broker_orders is not None and isinstance(broker_orders, list) and (broker_orders or tab in ("order_list", "order list")):
        active_feed.update_broker_order_list(broker_orders)

    # 3. Parse & Ingest Account Summary
    acct_data = snapshot_payload.get("account_summary")
    is_offhours_closed = dse_status.upper() in ("CLOSE", "CLOSED")
    if acct_data and isinstance(acct_data, dict):
        summary = parse_account_summary_dict(acct_data)
        prev_summary = active_feed.get_account_summary()

        # Cash & Buying Power Preservation Guard:
        # Preserve positive cached cash balances whenever an incoming tick has
        # cash_balance == 0 or buying_power == 0 (e.g. off-hours or viewing another tab like Portfolio)
        if summary.cash_balance <= ZERO and prev_summary.cash_balance > ZERO:
            summary.cash_balance = prev_summary.cash_balance
        elif summary.cash_balance <= ZERO and summary.buying_power > ZERO:
            summary.cash_balance = summary.buying_power

        if summary.available_cash_balance <= ZERO and prev_summary.available_cash_balance > ZERO:
            summary.available_cash_balance = prev_summary.available_cash_balance
        elif summary.available_cash_balance <= ZERO and summary.buying_power > ZERO:
            summary.available_cash_balance = summary.buying_power

        if summary.cash_available_for_withdrawal <= ZERO and prev_summary.cash_available_for_withdrawal > ZERO:
            summary.cash_available_for_withdrawal = prev_summary.cash_available_for_withdrawal
        elif summary.cash_available_for_withdrawal <= ZERO and summary.buying_power > ZERO:
            summary.cash_available_for_withdrawal = summary.buying_power

        if summary.buying_power <= ZERO and prev_summary.buying_power > ZERO:
            summary.buying_power = prev_summary.buying_power
        if summary.unsettled_sales <= ZERO and prev_summary.unsettled_sales > ZERO:
            summary.unsettled_sales = prev_summary.unsettled_sales
        if summary.blocked_amount <= ZERO and prev_summary.blocked_amount > ZERO:
            summary.blocked_amount = prev_summary.blocked_amount

        active_feed.update_account_summary(summary)
        summary_updated = True
        with db.write() as session:
            state = portfolio_state(session)
            if summary.unsettled_sales > ZERO or not is_offhours_closed:
                state.unsettled_sales_bdt = summary.unsettled_sales
            if (state.initial_capital or ZERO) <= ZERO:
                real_bp = summary.buying_power if summary.buying_power > ZERO else summary.cash_balance
                if real_bp > ZERO:
                    from backend.database import TaxLot, TradeLog

                    has_trades = session.scalar(select(TradeLog.id).where(TradeLog.portfolio_id == "H9210_SHADOW").limit(1)) is not None
                    has_lots = session.scalar(select(TaxLot.id).where(TaxLot.portfolio_id == "H9210_SHADOW").limit(1)) is not None
                    if not has_trades and not has_lots:
                        state.initial_capital = real_bp
            session.flush()

    # 3.5. Ingest net tap events if present in snapshot
    net_events = snapshot_payload.get("net_tap_events")
    if net_events and isinstance(net_events, list):
        active_feed.record_net_tap_events(net_events)

    # 4. SSE broadcast if available
    if broadcaster:
        try:
            broadcaster.publish(
                "tradexpress_feed_update",
                {
                    "tab": tab,
                    "quotes_count": quotes_updated,
                    "holdings_count": holdings_updated,
                    "summary_updated": summary_updated,
                    "bridge_source": resolved_source,
                    "dse_status": dse_status,
                    "timestamp": utc_now_iso(),
                },
            )
        except Exception as exc:
            logger.debug("Failed publishing SSE feed update: %s", exc)

    return {
        "status": "INGESTED",
        "tab": tab,
        "quotes_updated": quotes_updated,
        "holdings_updated": holdings_updated,
        "summary_updated": summary_updated,
        "bridge_source": resolved_source,
        "dse_status": dse_status,
        "bridge_connected": active_feed.is_bridge_connected(),
        "guidance": active_feed.get_health_and_guidance(),
        "net_tap": active_feed.get_net_tap_summary(),
        "order_ticket_depth": active_feed.get_order_ticket_depth(raw_depth_sym) if raw_depth_sym else None,
        "market_index": active_feed.get_market_index(),
    }
