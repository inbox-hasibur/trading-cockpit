/**
 * Humming Bird — TradeXpress Humanized Stage 2 Order Executor (Touchpoint 2)
 *
 * Strictly executes confirmed 2-step BUY/SELL limit orders inside the operator's
 * already-logged-in https://itrade.lbsbd.com tab with human-like Selenium delays
 * and mandatory Step 2 confirmation modal read-back verification.
 *
 * ZERO-BAN CONSTRAINTS:
 * - Never automates login flows, credential entry, OTP, cookies, navigation, or page reload.
 * - Executes strictly when polled command is claimed from local cockpit (127.0.0.1:8000).
 * - Always verifies symbol, side, quantity, and price in #confirmationPopup-8-1-1-1 before clicking Confirm Order.
 */

(function () {
  'use strict';

  if (window.__HB_ORDER_EXECUTOR_ACTIVE) return;
  window.__HB_ORDER_EXECUTOR_ACTIVE = true;

  let __orderExecInFlight = false;

  const sleepMs = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
  const humanPause = (minMs = 220, maxMs = 580) =>
    sleepMs(minMs + Math.floor(Math.random() * Math.max(1, maxMs - minMs)));

  const safeText = (el) => (el ? (el.innerText || el.textContent || '').trim() : '');
  const cleanNum = (txt) => (txt ? String(txt).replace(/,/g, '').replace(/[^\d.-]/g, '').trim() : '');

  function isVisible(el) {
    if (!el) return false;
    const st = window.getComputedStyle(el);
    return (
      st.display !== 'none' &&
      st.visibility !== 'hidden' &&
      (el.offsetWidth > 0 || el.offsetHeight > 0 || el.getClientRects().length > 0)
    );
  }

  function setNativeInput(el, valueStr) {
    try {
      const proto = el.tagName === 'TEXTAREA' ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype;
      const desc = Object.getOwnPropertyDescriptor(proto, 'value');
      if (desc && desc.set) {
        desc.set.call(el, valueStr);
      } else {
        el.value = valueStr;
      }
    } catch (_) {
      el.value = valueStr;
    }
  }

  function humanClick(el) {
    if (!el) return;
    el.scrollIntoView({ block: 'nearest' });
    el.dispatchEvent(new MouseEvent('mouseover', { bubbles: true, cancelable: true }));
    el.dispatchEvent(new MouseEvent('mousedown', { bubbles: true, cancelable: true }));
    el.dispatchEvent(new MouseEvent('mouseup', { bubbles: true, cancelable: true }));
    el.click();
  }

  async function humanTypeInput(el, text) {
    humanClick(el);
    el.focus();
    await humanPause(140, 280);

    setNativeInput(el, '');
    el.dispatchEvent(new Event('input', { bubbles: true }));
    await humanPause(90, 170);

    let typed = '';
    for (const ch of String(text)) {
      typed += ch;
      el.dispatchEvent(new KeyboardEvent('keydown', { key: ch, bubbles: true }));
      setNativeInput(el, typed);
      try {
        el.dispatchEvent(new InputEvent('input', { bubbles: true, data: ch, inputType: 'insertText' }));
      } catch (_) {
        el.dispatchEvent(new Event('input', { bubbles: true }));
      }
      el.dispatchEvent(new KeyboardEvent('keyup', { key: ch, bubbles: true }));
      await sleepMs(45 + Math.floor(Math.random() * 75));
    }

    el.dispatchEvent(new Event('change', { bubbles: true }));
    el.dispatchEvent(new FocusEvent('blur', { bubbles: true }));
    await humanPause(180, 340);
  }

  function _verifyModalReadBack(modalText, cleanSym, txSym, sideUp, expectedQty, expectedPrice) {
    const upper = String(modalText || '').toUpperCase();
    if (!upper.trim()) return { ok: false, reason: 'Confirmation modal text was empty.' };
    if (!upper.includes(cleanSym) && !upper.includes(txSym.toUpperCase())) {
      return { ok: false, reason: `Modal symbol mismatch: expected ${cleanSym}.` };
    }
    if (!upper.includes(sideUp)) {
      return { ok: false, reason: `Modal side mismatch: expected ${sideUp}.` };
    }
    const qPat = new RegExp(`(?<![0-9.])${expectedQty}(?![0-9.])`);
    if (!qPat.test(modalText) && !modalText.includes(Number(expectedQty).toLocaleString())) {
      return { ok: false, reason: `Modal quantity mismatch: expected ${expectedQty}.` };
    }
    const p2 = Number(expectedPrice).toFixed(2);
    const p1 = Number(expectedPrice).toFixed(1);
    if (!modalText.includes(p2) && !modalText.includes(p1)) {
      return { ok: false, reason: `Modal price mismatch: expected ${p2}.` };
    }
    return { ok: true };
  }

  async function executeOrderCommandInDom(cmd) {
    const commandId = cmd.command_id;
    const cleanSym = String(cmd.symbol || '').trim().toUpperCase();
    const txSym = String(cmd.tradexpress_symbol || `${cleanSym}\`PB`).trim();
    const sideUp = String(cmd.side || 'BUY').trim().toUpperCase();
    const qty = parseInt(cmd.quantity, 10) || 0;
    const price = Number(cmd.limit_price || 0);
    const fail = (status, message, extra = {}) => ({ command_id: commandId, status, message, ...extra });

    try {
      const ticket = document.querySelector('#order-ticket-landscape-id, [container-id="orderTicket"]');
      if (!ticket || !isVisible(ticket)) {
        return fail('REJECTED', 'Order Ticket (#order-ticket-landscape-id) not visible on itrade.lbsbd.com. Open Trade tab first.');
      }

      // 1. Ensure Buy vs Sell side matches
      const buyBtnCheck = ticket.querySelector('#executeComp-8-1-1-1 button.btn-buy');
      const sellBtnCheck = ticket.querySelector('#executeComp-8-1-1-1 button.btn-sell');
      const toggleWrap = ticket.querySelector('#orderSideToggleSwitch8-1-1-1');
      if (toggleWrap) {
        if ((sideUp === 'BUY' && !buyBtnCheck && sellBtnCheck) || (sideUp === 'SELL' && !sellBtnCheck && buyBtnCheck)) {
          const clickTarget = toggleWrap.querySelector('label, input, .switch') || toggleWrap;
          humanClick(clickTarget);
          await humanPause(450, 850);
        }
      }

      // 2. Ensure target Symbol selected in Order Ticket
      const headerEl = document.querySelector('#widget-header-8-1-1-1') || ticket;
      let hdrTxt = safeText(headerEl).toUpperCase();
      if (!hdrTxt.includes(cleanSym)) {
        const searchEl = ticket.querySelector('#searchField-8-1-1-1') || document.querySelector('#searchField-8-1-1-1');
        if (!searchEl) {
          return fail('REJECTED', 'Symbol search field (#searchField-8-1-1-1) not found.');
        }
        await humanTypeInput(searchEl, txSym);
        await humanPause(650, 1050);

        const sugCandidates = Array.from(
          document.querySelectorAll('.tt-suggestion, .search-result-item, li.active, .dropdown-menu li, [role="option"]')
        ).filter(isVisible);
        const matchSug = sugCandidates.find((el) => safeText(el).toUpperCase().includes(cleanSym)) || sugCandidates[0];
        if (matchSug) {
          humanClick(matchSug);
        } else {
          searchEl.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', code: 'Enter', keyCode: 13, which: 13, bubbles: true }));
          searchEl.dispatchEvent(new KeyboardEvent('keyup', { key: 'Enter', code: 'Enter', keyCode: 13, which: 13, bubbles: true }));
        }
        await humanPause(650, 1050);

        hdrTxt = safeText(headerEl).toUpperCase();
        if (!hdrTxt.includes(cleanSym)) {
          return fail('REJECTED', `Order Ticket did not switch to ${txSym} (header: '${safeText(headerEl).slice(0, 60)}'). Aborted safely.`);
        }
      }

      // 3. Re-check DOM Buying Power / Available Quantity before entry
      if (sideUp === 'BUY') {
        const bpEl = ticket.querySelector('[data-id="bp-short"] .holding-trade-bp');
        if (bpEl) {
          const domBp = parseFloat(cleanNum(safeText(bpEl)));
          if (!Number.isNaN(domBp) && domBp > 0 && domBp < qty * price) {
            return fail('REJECTED', `DOM Buying Power ৳${domBp.toFixed(2)} < order value ৳${(qty * price).toFixed(2)}.`);
          }
        }
      } else {
        const avEl = ticket.querySelector('[data-id="available-quantity"] .holding-trade');
        if (avEl) {
          const domAvail = parseInt(cleanNum(safeText(avEl)), 10);
          if (!Number.isNaN(domAvail) && domAvail < qty) {
            return fail('REJECTED', `DOM Available Sell Qty ${domAvail} < requested ${qty}.`);
          }
        }
      }

      // 4. Fill Quantity and Limit Price with humanized typing cadence
      const qtyEl = ticket.querySelector('#qtyField-8-1-1-1') || document.querySelector('#qtyField-8-1-1-1');
      const priceEl = ticket.querySelector('#orderPriceId-8-1-1-1') || document.querySelector('#orderPriceId-8-1-1-1');
      if (!qtyEl || !priceEl) {
        return fail('REJECTED', 'Order Ticket Qty or Price input not found.');
      }
      await humanTypeInput(qtyEl, String(qty));
      await humanPause(320, 680);
      await humanTypeInput(priceEl, price.toFixed(2));
      await humanPause(420, 820);

      // 5. Step 1 Submit Click (opens Confirmation Popup)
      const submitBtn =
        ticket.querySelector(sideUp === 'BUY' ? '#executeComp-8-1-1-1 button.btn-buy' : '#executeComp-8-1-1-1 button.btn-sell') ||
        Array.from(ticket.querySelectorAll('#executeComp-8-1-1-1 button, button')).find((b) => {
          const t = safeText(b).toLowerCase();
          return isVisible(b) && (sideUp === 'BUY' ? t.startsWith('buy') : t.startsWith('sell'));
        });
      if (!submitBtn || !isVisible(submitBtn)) {
        return fail('REJECTED', `Step 1 submit button for ${sideUp} not visible on Order Ticket.`);
      }
      humanClick(submitBtn);

      // 6. Wait for Step 2 Confirmation Popup (#confirmationPopup-8-1-1-1)
      let modalEl = null;
      const deadline = Date.now() + 6500;
      while (Date.now() < deadline) {
        const candidate = document.querySelector('#confirmationPopup-8-1-1-1');
        if (isVisible(candidate) && safeText(candidate).length > 5) {
          modalEl = candidate;
          break;
        }
        await sleepMs(120);
      }

      if (!modalEl) {
        const errToast = safeText(document.querySelector('.toast-message, .alert-danger, .noty_text, .error-message'));
        return fail('REJECTED', errToast || 'Step 2 Confirmation Modal (#confirmationPopup-8-1-1-1) did not appear.');
      }

      await humanPause(450, 820);
      const modalText = safeText(modalEl);
      const rb = _verifyModalReadBack(modalText, cleanSym, txSym, sideUp, qty, price);
      if (!rb.ok) {
        const cancelBtn = modalEl.querySelector('.btn-cancel') || Array.from(modalEl.querySelectorAll('button')).find((b) => /cancel|close/i.test(safeText(b)));
        if (cancelBtn) humanClick(cancelBtn);
        return fail('REJECTED_READBACK_MISMATCH', `Aborted at Step 2 Read-Back: ${rb.reason}`, { modal_text: modalText.slice(0, 400) });
      }

      const confirmBtn = modalEl.querySelector('button.btn-confirm') || Array.from(modalEl.querySelectorAll('button')).find((b) => /confirm/i.test(safeText(b)));
      if (!confirmBtn) {
        return fail('REJECTED', 'Step 2 Confirm Order button not found in modal.', { modal_text: modalText.slice(0, 400) });
      }

      await humanPause(350, 680);
      humanClick(confirmBtn);
      await humanPause(1400, 2100);

      let toastTxt = '';
      for (const sel of ['.toast-message', '.alert-success', '.notification-message', '.noty_text']) {
        const el = document.querySelector(sel);
        if (isVisible(el)) {
          toastTxt = safeText(el);
          break;
        }
      }

      if (typeof window.__hbRunPassiveRead === 'function') {
        setTimeout(window.__hbRunPassiveRead, 600);
      }
      return {
        command_id: commandId,
        status: 'SUBMITTED_LIVE',
        toast: toastTxt || 'Dispatched via Extension 2-Step',
        modal_text: modalText.slice(0, 400),
      };
    } catch (err) {
      return fail('REJECTED', `Extension execution error: ${err && err.message ? err.message : String(err)}`);
    }
  }

  function pollOrderCommands() {
    if (__orderExecInFlight) return;
    chrome.storage.local.get({ mirrorEnabled: true }, (settings) => {
      if (!settings.mirrorEnabled || __orderExecInFlight) return;
      try {
        chrome.runtime.sendMessage({ type: 'POLL_ORDER_COMMAND' }, async (resp) => {
          if (chrome.runtime.lastError || !resp || !resp.command || __orderExecInFlight) return;
          __orderExecInFlight = true;
          try {
            const execRes = await executeOrderCommandInDom(resp.command);
            chrome.runtime.sendMessage({ type: 'LIVE_ORDER_RESULT', result: execRes });
          } finally {
            __orderExecInFlight = false;
          }
        });
      } catch (_) {}
    });
  }

  window.__hbPollOrderCommands = pollOrderCommands;
  setInterval(pollOrderCommands, 850);
})();
