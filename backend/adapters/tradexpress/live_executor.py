"""Stage 2 Live 2-Step Order Executor for LankaBangla TradeXpress 2.0 (TRADEXPRESS_LIVE).

2-TOUCHPOINT HARD BROKER FIREWALL:
- Connects ONLY over local Chrome DevTools Protocol (http://127.0.0.1:9222) to the operator's
  manually opened, manually authenticated TradeXpress browser session.
- NEVER automates login, password entry, OTP submission, or standalone HTTP requests.
- Executes ONLY when `execution_venue == "TRADEXPRESS_LIVE"` AND `confirm=True` (explicit operator
  confirmation) via human-paced interactions:
    Step 1: Fill Order Ticket (`#order-ticket-landscape-id`) -> Click Buy/Sell
    Step 2: Wait for `#confirmationPopup-8-1-1-1` -> Read-back verify every field 100%
            -> Click `button.btn-confirm` (`Confirm Order`) or `Cancel` on any mismatch.
"""

from __future__ import annotations

import asyncio
import logging
import random
import re
from decimal import Decimal
from typing import Any
from urllib.parse import urlparse

from backend.adapters.base import from_tradexpress_symbol, to_tradexpress_symbol
from backend.adapters.tradexpress.passive_feed import TradeXpressPassiveFeed, get_global_passive_feed
from backend.config import Settings, utc_now_iso
from backend.database import (
    CompanyProfile,
    Database,
    OrderIdempotencyKey,
    TradeLearningLog,
    portfolio_state,
)
from backend.engine.checkpoint import CheckpointManager
from backend.engine.money import ZERO, decimal, money, price as round_price
from sqlalchemy import select

logger = logging.getLogger("hummingbird.tradexpress.live_executor")


def _parse_money_text(raw: str | None) -> float | None:
    if not raw:
        return None
    cleaned = re.sub(r"[^0-9.]", "", str(raw).replace(",", ""))
    if not cleaned:
        return None
    try:
        return float(cleaned)
    except ValueError:
        return None


def verify_confirmation_modal_text(
    modal_text: str,
    expected_symbol: str,
    expected_side: str,
    expected_qty: int,
    expected_price: Decimal,
) -> tuple[bool, str]:
    """Read-back verifies Step 2 `#confirmationPopup-8-1-1-1` DOM text before clicking Confirm Order."""
    if not modal_text or not modal_text.strip():
        return False, "Confirmation modal text was empty."

    upper = modal_text.upper()
    sym_clean = from_tradexpress_symbol(expected_symbol)
    tx_sym = to_tradexpress_symbol(sym_clean).upper()

    if sym_clean not in upper and tx_sym not in upper:
        return False, f"Modal symbol mismatch: expected {sym_clean}."

    side_upper = expected_side.strip().upper()
    if side_upper not in upper:
        return False, f"Modal side mismatch: expected {side_upper}."

    # Verify quantity appears as a standalone number/token
    qty_pat = rf"(?<![0-9.]){int(expected_qty)}(?![0-9.])"
    qty_str_comma = f"{int(expected_qty):,}"
    if not re.search(qty_pat, modal_text) and qty_str_comma not in modal_text:
        return False, f"Modal quantity mismatch: expected {expected_qty}."

    # Verify price appears with 2 decimal places or 1 decimal place
    exp_p = f"{float(expected_price):.2f}"
    exp_p_short = f"{float(expected_price):.1f}"
    if exp_p not in modal_text and exp_p_short not in modal_text:
        return False, f"Modal price mismatch: expected {exp_p}."

    return True, "Read-back verification matched 100%."


async def probe_cdp_tradexpress_session(cdp_url: str = "http://127.0.0.1:9222") -> dict[str, Any]:
    """Read-only check whether local Edge/Chrome CDP exposes an authenticated itrade.lbsbd.com tab."""
    try:
        import httpx

        async with httpx.AsyncClient(timeout=1.5) as client:
            resp = await client.get(f"{cdp_url.rstrip('/')}/json/list")
            if resp.status_code != 200:
                return {"connected": False, "has_tradexpress_tab": False, "reason": f"CDP HTTP {resp.status_code}"}
            tabs = resp.json() if isinstance(resp.json(), list) else []
            tx_tabs = [
                t for t in tabs
                if isinstance(t, dict) and "itrade.lbsbd.com" in str(t.get("url") or "").lower()
            ]
            return {
                "connected": True,
                "has_tradexpress_tab": len(tx_tabs) > 0,
                "tabs_count": len(tx_tabs),
                "cdp_url": cdp_url,
                "reason": "" if tx_tabs else "CDP reachable, but no open itrade.lbsbd.com tab found.",
            }
    except Exception as exc:
        return {
            "connected": False,
            "has_tradexpress_tab": False,
            "cdp_url": cdp_url,
            "reason": f"CDP port 9222 offline ({type(exc).__name__}). Launch Edge with --remote-debugging-port=9222.",
        }


class TradeXpressLiveExecutor:
    """Stage 2 (TRADEXPRESS_LIVE) 2-Step Human-Paced Broker Executor over Local CDP."""

    def __init__(
        self,
        database: Database,
        settings: Settings,
        feed: TradeXpressPassiveFeed | None = None,
        cdp_url: str = "http://127.0.0.1:9222",
    ):
        self.database = database
        self.settings = settings
        self.feed = feed or get_global_passive_feed(database)
        self.cdp_url = cdp_url

    def validate_preflight(
        self,
        symbol: str,
        side: str,
        quantity: int,
        limit_price: Decimal,
        session: Any | None = None,
    ) -> dict[str, Any]:
        """Runs deterministic preflight checks without touching the browser DOM."""
        clean_sym = from_tradexpress_symbol(symbol)
        tx_sym = to_tradexpress_symbol(clean_sym)
        side_up = side.strip().upper()
        l_price = round_price(decimal(limit_price))
        errors: list[str] = []

        if side_up not in ("BUY", "SELL"):
            errors.append(f"Unsupported side '{side_up}'. Expected BUY or SELL.")
        if quantity <= 0:
            errors.append("Quantity must be greater than zero.")
        if l_price <= ZERO:
            errors.append("Limit price must be positive.")

        def _check_with_session(s: Any) -> dict[str, Any]:
            state = portfolio_state(s)
            if getattr(state, "kill_switch_active", False):
                errors.append("Global kill switch is ACTIVE.")

            comp = s.get(CompanyProfile, clean_sym)
            if comp:
                if getattr(comp, "settlement_type", "PUBLIC").upper() == "SPOT":
                    errors.append(f"{clean_sym} is SPOT settlement (blocked).")
                if getattr(comp, "symbol_category", "A").upper() == "Z":
                    errors.append(f"{clean_sym} is Category Z (blocked).")
                if side_up == "BUY" and getattr(comp, "quarantined", False):
                    errors.append(f"{clean_sym} is quarantined.")
                if comp.min_limit and l_price < comp.min_limit:
                    errors.append(f"Price ৳{l_price:.2f} below lower circuit limit ৳{comp.min_limit:.2f}.")
                if comp.max_limit and l_price > comp.max_limit:
                    errors.append(f"Price ৳{l_price:.2f} above upper circuit limit ৳{comp.max_limit:.2f}.")
                if (comp.last_price or ZERO) <= ZERO:
                    errors.append(f"{clean_sym} LTP is 0.00 (halted/inactive).")

            order_val = money(l_price * decimal(quantity))
            fee_est = money(order_val * Decimal("0.0040"))  # ~0.40% real LBSL clearing fee

            max_order = getattr(state, "max_order_bdt", None)
            if max_order is not None and order_val > max_order:
                errors.append(f"Order value ৳{order_val:.2f} exceeds max order cap ৳{max_order:.2f}.")

            acct = self.feed.get_account_summary()
            live_bp = acct.buying_power if acct.buying_power > ZERO else acct.cash_balance
            holding = self.feed.get_all_holdings().get(clean_sym)

            if side_up == "BUY":
                if live_bp > ZERO and order_val > live_bp:
                    errors.append(f"Order value ৳{order_val:.2f} exceeds H9210 Buying Power ৳{live_bp:.2f}.")
                return {
                    "clean_sym": clean_sym,
                    "tx_sym": tx_sym,
                    "order_val": order_val,
                    "fee_est": fee_est,
                    "net_val": money(order_val + fee_est),
                    "live_bp": float(live_bp),
                    "available_qty": int(holding.available_dse_qty) if holding else 0,
                    "avg_cost": float(holding.avg_cost) if holding else 0.0,
                }
            else:
                avai_qty = int(holding.available_dse_qty) if holding else 0
                total_qty = int(holding.total_qty) if holding else 0
                avg_c = decimal(holding.avg_cost) if holding and holding.avg_cost > ZERO else ZERO
                if holding is not None and avai_qty < quantity:
                    errors.append(
                        f"Insufficient matured DSE qty for {clean_sym}: saleable {avai_qty} (total {total_qty}) < requested {quantity}."
                    )
                if avg_c > ZERO:
                    # Enforce strict no-loss after ~1.00% round-trip hurdle when avg_cost is known
                    gross_cost = avg_c * decimal(quantity)
                    net_proceeds = order_val * (Decimal("1") - Decimal("0.0050"))
                    min_breakeven = round_price(avg_c * Decimal("1.0091"))
                    if net_proceeds < gross_cost * Decimal("1.0040"):
                        errors.append(
                            f"Strict No-Loss Block: SELL {clean_sym} @ ৳{l_price:.2f} is below breakeven ~৳{min_breakeven:.2f} (Avg Cost ৳{avg_c:.2f})."
                        )
                return {
                    "clean_sym": clean_sym,
                    "tx_sym": tx_sym,
                    "order_val": order_val,
                    "fee_est": fee_est,
                    "net_val": money(order_val - fee_est),
                    "live_bp": float(live_bp),
                    "available_qty": avai_qty,
                    "avg_cost": float(avg_c),
                }

        if session is not None:
            info = _check_with_session(session)
        else:
            with self.database.read() as read_session:
                info = _check_with_session(read_session)

        return {
            "ok": len(errors) == 0,
            "errors": errors,
            "symbol": clean_sym,
            "tradexpress_symbol": tx_sym,
            "side": side_up,
            "quantity": int(quantity),
            "limit_price": float(l_price),
            "order_value": float(info["order_val"]),
            "estimated_fee": float(info["fee_est"]),
            "net_value": float(info["net_val"]),
            "buying_power_h9210": info["live_bp"],
            "available_qty_h9210": info["available_qty"],
            "avg_cost_h9210": info["avg_cost"],
        }

    @staticmethod
    async def _human_pause(min_s: float = 0.35, max_s: float = 0.85) -> None:
        await asyncio.sleep(random.uniform(min_s, max_s))

    @staticmethod
    async def _human_fill(locator: Any, text: str) -> None:
        await locator.click()
        await asyncio.sleep(random.uniform(0.15, 0.35))
        await locator.press("Control+a")
        await asyncio.sleep(random.uniform(0.08, 0.18))
        await locator.press("Backspace")
        await asyncio.sleep(random.uniform(0.10, 0.25))
        await locator.type(text, delay=random.randint(55, 125))

    async def execute_live_order(
        self,
        symbol: str,
        side: str,
        quantity: int,
        limit_price: Decimal,
        confirm: bool = False,
        actor: str = "OPERATOR_MANUAL",
        reason: str = "",
        idempotency_key: str | None = None,
    ) -> dict[str, Any]:
        """2-Step Live TradeXpress Execution (`confirm=False` preview, `confirm=True` CDP 2-step click)."""
        l_price = round_price(decimal(limit_price))
        preflight = self.validate_preflight(symbol, side, quantity, l_price)
        cdp_info = await probe_cdp_tradexpress_session(self.cdp_url)

        if not preflight["ok"]:
            return {
                "status": "REJECTED",
                "execution_venue": "TRADEXPRESS_LIVE",
                "confirm_required": False,
                **preflight,
                "cdp": cdp_info,
                "message": "; ".join(preflight["errors"]),
            }

        if not confirm:
            return {
                "status": "PREVIEW",
                "execution_venue": "TRADEXPRESS_LIVE",
                "confirm_required": True,
                "cdp": cdp_info,
                **preflight,
                "message": (
                    f"READY FOR TRADEXPRESS LIVE 2-STEP EXECUTION: {preflight['side']} "
                    f"{preflight['quantity']} {preflight['tradexpress_symbol']} @ ৳{preflight['limit_price']:.2f}"
                    if cdp_info.get("has_tradexpress_tab")
                    else f"Preview valid, but {cdp_info.get('reason')}"
                ),
            }

        if not cdp_info.get("connected") or not cdp_info.get("has_tradexpress_tab"):
            return {
                "status": "REJECTED",
                "execution_venue": "TRADEXPRESS_LIVE",
                "errors": [cdp_info.get("reason") or "CDP browser not connected to itrade.lbsbd.com."],
                "cdp": cdp_info,
                **preflight,
                "message": cdp_info.get("reason") or "CDP browser not connected to itrade.lbsbd.com.",
            }

        clean_sym = preflight["symbol"]
        tx_sym = preflight["tradexpress_symbol"]
        side_up = preflight["side"]
        price_str = f"{float(l_price):.2f}"
        qty_str = str(int(quantity))

        try:
            from playwright.async_api import async_playwright
        except ImportError as exc:
            return {
                "status": "ERROR",
                "execution_venue": "TRADEXPRESS_LIVE",
                "message": f"Playwright not available: {exc}",
            }

        async with async_playwright() as pw:
            browser = await pw.chromium.connect_over_cdp(self.cdp_url)
            target_page = None
            for ctx in browser.contexts:
                for p in ctx.pages:
                    if "itrade.lbsbd.com" in (p.url or "").lower():
                        target_page = p
                        break
                if target_page:
                    break

            if not target_page:
                return {
                    "status": "REJECTED",
                    "execution_venue": "TRADEXPRESS_LIVE",
                    "message": "No logged-in itrade.lbsbd.com tab found in CDP browser.",
                }

            ticket = target_page.locator("#order-ticket-landscape-id")
            if await ticket.count() == 0:
                return {
                    "status": "REJECTED",
                    "execution_venue": "TRADEXPRESS_LIVE",
                    "message": "Order Ticket (#order-ticket-landscape-id) not visible. Ensure TradeXpress workspace is logged in.",
                }

            # --- STEP 1: Select Side + Symbol + Qty + Price with Human Delays ---
            # Ensure Buy vs Sell toggle matches desired side
            toggle_input = ticket.locator('#orderSideToggleSwitch8-1-1-1 input[name="buy-sell-switch"]')
            if await toggle_input.count() > 0:
                is_checked = await toggle_input.is_checked()
                # DirectFN toggle: checked vs unchecked depends on theme/DOM; also look for .btn-buy / .btn-sell
                want_buy = side_up == "BUY"
                buy_btn_exists = await ticket.locator("#executeComp-8-1-1-1 button.btn-buy").count() > 0
                sell_btn_exists = await ticket.locator("#executeComp-8-1-1-1 button.btn-sell").count() > 0
                if want_buy and not buy_btn_exists and sell_btn_exists:
                    await ticket.locator("#orderSideToggleSwitch8-1-1-1").click()
                    await self._human_pause(0.45, 0.85)
                elif not want_buy and not sell_btn_exists and buy_btn_exists:
                    await ticket.locator("#orderSideToggleSwitch8-1-1-1").click()
                    await self._human_pause(0.45, 0.85)
                elif want_buy and is_checked is False and not buy_btn_exists:
                    await ticket.locator("#orderSideToggleSwitch8-1-1-1").click()
                    await self._human_pause(0.45, 0.85)

            # Check current symbol header before re-searching if already selected
            header_loc = target_page.locator("#widget-header-8-1-1-1")
            header_txt = (await header_loc.inner_text()) if await header_loc.count() > 0 else ""
            if clean_sym not in header_txt.upper():
                search_input = target_page.locator("#searchField-8-1-1-1")
                if await search_input.count() == 0:
                    return {
                        "status": "REJECTED",
                        "execution_venue": "TRADEXPRESS_LIVE",
                        "message": "Symbol search input (#searchField-8-1-1-1) not found.",
                    }
                await self._human_fill(search_input, tx_sym)
                await self._human_pause(0.6, 1.1)
                # Click first matching autocomplete item or press Enter
                dropdown_item = target_page.locator(".tt-suggestion, .search-result-item, li.active").first
                if await dropdown_item.count() > 0 and await dropdown_item.is_visible():
                    await dropdown_item.click()
                else:
                    await search_input.press("Enter")
                await self._human_pause(0.6, 1.1)

                header_txt = (await header_loc.inner_text()) if await header_loc.count() > 0 else ""
                if clean_sym not in header_txt.upper():
                    return {
                        "status": "REJECTED",
                        "execution_venue": "TRADEXPRESS_LIVE",
                        "message": f"Order Ticket did not switch to {tx_sym} (header: '{header_txt.strip()}'). Aborted safely.",
                    }

            # Verify live DOM Buying Power / Available Quantity
            if side_up == "BUY":
                bp_loc = ticket.locator('[data-id="bp-short"] .holding-trade-bp')
                if await bp_loc.count() > 0:
                    dom_bp = _parse_money_text(await bp_loc.inner_text())
                    if dom_bp is not None and dom_bp < preflight["order_value"]:
                        return {
                            "status": "REJECTED",
                            "execution_venue": "TRADEXPRESS_LIVE",
                            "message": f"DOM Buying Power ৳{dom_bp:.2f} < order value ৳{preflight['order_value']:.2f}.",
                        }
            else:
                avail_loc = ticket.locator('[data-id="available-quantity"] .holding-trade')
                if await avail_loc.count() > 0:
                    dom_qty = _parse_money_text(await avail_loc.inner_text())
                    if dom_qty is not None and int(dom_qty) < quantity:
                        return {
                            "status": "REJECTED",
                            "execution_venue": "TRADEXPRESS_LIVE",
                            "message": f"DOM Available Sell Qty {int(dom_qty)} < requested {quantity}.",
                        }

            # Fill Qty and Price with human keystroke cadence
            qty_input = target_page.locator("#qtyField-8-1-1-1")
            price_input = target_page.locator("#orderPriceId-8-1-1-1")
            await self._human_fill(qty_input, qty_str)
            await self._human_pause(0.35, 0.75)
            await self._human_fill(price_input, price_str)
            await self._human_pause(0.45, 0.90)

            submit_btn = target_page.locator(
                "#executeComp-8-1-1-1 button.btn-buy" if side_up == "BUY" else "#executeComp-8-1-1-1 button.btn-sell"
            )
            if await submit_btn.count() == 0:
                return {
                    "status": "REJECTED",
                    "execution_venue": "TRADEXPRESS_LIVE",
                    "message": f"Step 1 submit button for {side_up} not visible on Order Ticket.",
                }

            await submit_btn.click()

            # --- STEP 2: Confirmation Modal Read-Back Verification ---
            modal = target_page.locator("#confirmationPopup-8-1-1-1")
            try:
                await modal.wait_for(state="visible", timeout=6000)
            except Exception:
                return {
                    "status": "REJECTED",
                    "execution_venue": "TRADEXPRESS_LIVE",
                    "message": "Step 2 Confirmation Modal (#confirmationPopup-8-1-1-1) did not appear.",
                }

            await self._human_pause(0.45, 0.85)
            modal_text = await modal.inner_text()
            verified, verify_reason = verify_confirmation_modal_text(
                modal_text=modal_text,
                expected_symbol=clean_sym,
                expected_side=side_up,
                expected_qty=quantity,
                expected_price=l_price,
            )
            if not verified:
                cancel_btn = modal.locator('button:has-text("Cancel"), .btn-cancel').first
                if await cancel_btn.count() > 0:
                    await cancel_btn.click()
                return {
                    "status": "REJECTED_READBACK_MISMATCH",
                    "execution_venue": "TRADEXPRESS_LIVE",
                    "message": f"Aborted at Step 2 Read-Back: {verify_reason}",
                    "modal_text": modal_text[:400],
                }

            confirm_btn = modal.locator("button.btn-confirm, button:has-text('Confirm Order')").first
            if await confirm_btn.count() == 0:
                return {
                    "status": "REJECTED",
                    "execution_venue": "TRADEXPRESS_LIVE",
                    "message": "Step 2 Confirm Order button not found in modal.",
                }

            await self._human_pause(0.35, 0.70)
            await confirm_btn.click()
            await self._human_pause(1.5, 2.3)

            toast_txt = ""
            for sel in (".toast-message", ".alert-success", ".notification-message", ".noty_text"):
                loc = target_page.locator(sel).first
                if await loc.count() > 0 and await loc.is_visible():
                    toast_txt = (await loc.inner_text()).strip()
                    break

            order_ref = f"LIVE-{clean_sym}-{side_up}-{int(quantity)}"
            # Record checkpoint + idempotency in local DB
            with self.database.write() as session:
                st = portfolio_state(session)
                res_payload = {
                    "status": "SUBMITTED_LIVE",
                    "execution_venue": "TRADEXPRESS_LIVE",
                    "order_ref": order_ref,
                    "symbol": clean_sym,
                    "tradexpress_symbol": tx_sym,
                    "side": side_up,
                    "quantity": int(quantity),
                    "limit_price": float(l_price),
                    "order_value": preflight["order_value"],
                    "toast": toast_txt,
                    "actor": actor,
                    "submitted_at": utc_now_iso(),
                }
                if idempotency_key and not session.get(OrderIdempotencyKey, idempotency_key):
                    session.add(
                        OrderIdempotencyKey(
                            idempotency_key=idempotency_key,
                            symbol=clean_sym,
                            side=side_up,
                            quantity=int(quantity),
                            price=l_price,
                            response_payload=res_payload,
                        )
                    )
                CheckpointManager.create_checkpoint(
                    session=session,
                    state=st,
                    action=f"LIVE_ORDER_{side_up}",
                    actor=actor,
                    description=f"TradeXpress Stage 2 {side_up} {tx_sym} {quantity} @ ৳{l_price:.2f} (Toast: {toast_txt or 'Dispatched'})",
                )
                session.flush()

            return res_payload
