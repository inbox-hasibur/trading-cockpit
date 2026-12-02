/**
 * TradeXpress 2.0 3-Pane Cockpit UI Controller
 * Manages Market Watch interactions, 2-step limit order execution, 5-level market depth,
 * monitor panels (Order List, Portfolio, Account Summary, Order Search), learning views,
 * and passive feed guidance.
 */

(function () {
  "use strict";

  const DOCK_STORAGE_KEY = "hb_tx_dock_v1";

  const state = {
    selectedSymbol: "BANKASIA",
    selectedSide: "BUY",
    qty: 10,
    price: 18.40,
    activeNavView: "trade",
    activeMonPane: "order-list",
    gainerMode: "pct",
    loserMode: "pct",
    chartSymbol: null,
    pendingPreview: null,
    orders: [],
    learningSummary: null,
    feedStatus: null,
    dsexHistory: [],
    dock: {
      minimized: false,
      expanded: false,
      bottomHeightPx: null,
      leftWidthPct: 50,
      hiddenPane: null, // null | "ticket" | "monitor"
    },
  };

  function toTradeXpressSymbol(sym) {
    if (!sym) return "";
    const clean = sym.replace(/[`'][A-Za-z0-9_]+$/, "").trim().toUpperCase();
    return `${clean}\`PB`;
  }

  function cleanSymbol(raw) {
    if (!raw) return "";
    return raw.replace(/[`'][A-Za-z0-9_]+$/, "").trim().toUpperCase();
  }

  function calcBrokerFee(gross) {
    const commission = gross * 0.004;
    const vat = commission * 0.15;
    return Math.round((commission + vat) * 100) / 100;
  }

  function formatMoney(val) {
    const n = Number(val) || 0;
    return `${n < 0 ? "-" : ""}৳${Math.abs(n).toFixed(2)}`;
  }

  function formatPlainInt(val) {
    return String(Math.round(Number(val) || 0));
  }

  function formatPct(val) {
    const n = Number(val) || 0;
    const sign = n >= 0 ? "+" : "";
    return `${sign}${n.toFixed(2)}%`;
  }

  // --- 1. Secondary Navigation Switching ---
  function switchNavView(viewName) {
    viewName = (viewName || "trade").replace("#", "");
    const mapping = {
      overview: "trade",
      dashboard: "trade",
      "system-control": "settings",
    };
    viewName = mapping[viewName] || viewName;
    state.activeNavView = viewName;
    document.querySelectorAll(".tx-nav-tab").forEach((tab) => {
      tab.classList.toggle("active", tab.dataset.txView === viewName);
    });

    const views = {
      trade: document.getElementById("view-dashboard") || document.getElementById("tx-trade-workspace"),
      decisions: document.getElementById("tx-decisions-view"),
      topstocks: document.getElementById("tx-topstocks-view"),
      heatmap: document.getElementById("view-heatmap-wrap"),
      chart: document.getElementById("tx-chart-view"),
      rules: document.getElementById("view-rules-wrap"),
      ledger: document.getElementById("view-ledger-wrap"),
      learning: document.getElementById("tx-learning-view"),
      settings: document.getElementById("view-settings"),
    };

    Object.entries(views).forEach(([k, el]) => {
      if (!el) return;
      if (k === viewName) {
        el.classList.remove("view-hidden");
        el.classList.add("active");
        el.hidden = false;
        el.removeAttribute("hidden");
        el.style.display = "";
      } else {
        el.classList.add("view-hidden");
        el.classList.remove("active");
        el.hidden = true;
        el.setAttribute("hidden", "true");
      }
    });

    if (window.location.hash.slice(1) !== viewName) {
      try {
        history.replaceState(null, "", `#${viewName}`);
      } catch (_) {
        window.location.hash = viewName;
      }
    }

    if (viewName === "decisions") {
      loadDecisions();
    } else if (viewName === "topstocks") {
      renderTopStocksView();
    } else if (viewName === "chart") {
      renderChartView();
    } else if (viewName === "learning") {
      loadLearningSummary();
    } else if (viewName === "settings") {
      loadFeedStatus();
      if (typeof window.loadApiKeysSettings === "function") {
        try { window.loadApiKeysSettings(); } catch (err) { console.warn("Failed to load settings:", err); }
      }
    } else if (viewName === "heatmap" && typeof window.renderMarketMap === "function") {
      setTimeout(() => {
        window.renderMarketMap();
        if (typeof window.renderTopSectorsChart === "function") {
          window.renderTopSectorsChart();
        }
      }, 50);
    }
  }

  // --- 2. Monitor Panel Switching ---
  function switchMonPane(paneName) {
    state.activeMonPane = paneName;
    document.querySelectorAll(".tx-mon-tab").forEach((tab) => {
      tab.classList.toggle("active", tab.dataset.monPane === paneName);
    });

    const panes = {
      "order-list": document.getElementById("tx-pane-order-list"),
      portfolio: document.getElementById("tx-pane-portfolio"),
      "account-summary": document.getElementById("tx-pane-account-summary"),
      "order-search": document.getElementById("tx-pane-order-search"),
    };

    Object.entries(panes).forEach(([k, el]) => {
      if (!el) return;
      el.hidden = k !== paneName;
    });

    if (paneName === "order-list") {
      loadOrders();
    }
  }

  // --- 3. Order Ticket Calculation & Update ---
  function updateOrderTicketCalculations() {
    const qtyInput = document.getElementById("tx-order-qty");
    const priceInput = document.getElementById("tx-order-price");
    const submitBtn = document.getElementById("tx-order-submit-btn");

    const qty = parseInt(qtyInput ? qtyInput.value : "10", 10) || 1;
    const price = parseFloat(priceInput ? priceInput.value : "18.40") || 0;
    state.qty = qty;
    state.price = price;

    const gross = qty * price;
    const fee = calcBrokerFee(gross);
    const net = state.selectedSide === "BUY" ? gross + fee : Math.max(0, gross - fee);

    const valEl = document.getElementById("tx-ticket-order-val");
    const feeEl = document.getElementById("tx-ticket-fee");
    const netEl = document.getElementById("tx-ticket-net-val");

    if (valEl) valEl.textContent = formatMoney(gross);
    if (feeEl) feeEl.textContent = formatMoney(fee);
    if (netEl) netEl.textContent = formatMoney(net);

    if (submitBtn) {
      submitBtn.textContent = `${state.selectedSide === "BUY" ? "Buy" : "Sell"} @ ${price.toFixed(2)}`;
      submitBtn.className = `button primary ${state.selectedSide === "BUY" ? "tx-submit-buy" : "tx-submit-sell"}`;
    }
    updateBottomDockSummary();
  }

  function selectSymbolForTicket(symbol) {
    const sym = cleanSymbol(symbol);
    state.selectedSymbol = sym;

    let company = null;
    const comps = state.lastSnapshot?.companies || window.state?.snapshot?.companies || [];
    if (comps && comps.length > 0) {
      company = comps.find((c) => c.symbol === sym);
    }

    const txSym = toTradeXpressSymbol(sym);

    // Update Header
    const venue = state.lastSnapshot?.execution_venue || "TRADEXPRESS_LIVE";
    const hdrTitle = document.getElementById("tx-ticket-header-title");
    if (hdrTitle) hdrTitle.textContent = `New Order - ${txSym}`;

    // Update Symbol Info Strip
    const catEl = document.getElementById("tx-ticket-cat");
    const symEl = document.getElementById("tx-ticket-sym");
    const ltpEl = document.getElementById("tx-ticket-ltp");
    const chgEl = document.getElementById("tx-ticket-chgpct");
    const minmaxEl = document.getElementById("tx-ticket-minmax");
    const bidofferEl = document.getElementById("tx-ticket-bidoffer");
    const lowhighEl = document.getElementById("tx-ticket-lowhigh");
    const availQtyEl = document.getElementById("tx-ticket-avail-qty");
    const gainlossEl = document.getElementById("tx-ticket-gainloss");

    if (catEl) catEl.textContent = (company && company.symbol_category) || "A";
    if (symEl) symEl.textContent = txSym;

    const ltp = (company && (company.last_price ?? company.price)) || 17.50;
    const chgPct = (company && company.curve && company.curve.day_change_pct) || 0;
    if (ltpEl) ltpEl.textContent = Number(ltp).toFixed(2);
    if (chgEl) {
      chgEl.textContent = formatPct(chgPct);
      chgEl.className = chgPct >= 0 ? "positive" : "negative";
    }

    const minLimit = (company && company.min_limit) || (ltp * 0.9).toFixed(2);
    const maxLimit = (company && company.max_limit) || (ltp * 1.1).toFixed(2);
    if (minmaxEl) minmaxEl.textContent = `${Number(minLimit).toFixed(2)} / ${Number(maxLimit).toFixed(2)}`;

    const bid = (company && company.bid) || (ltp - 0.10);
    const offer = (company && company.offer) || ltp;
    if (bidofferEl) {
      bidofferEl.innerHTML = `<span class="positive">${Number(bid).toFixed(2)}</span> / <span class="negative">${Number(offer).toFixed(2)}</span>`;
    }

    const low = (company && company.curve && company.curve.low) || ltp;
    const high = (company && company.curve && company.curve.high) || ltp;
    if (lowhighEl) lowhighEl.textContent = `${Number(low).toFixed(2)} / ${Number(high).toFixed(2)}`;

    // Available Matured / Total Qty (from kernel OR live H9210 broker_holdings mirror)
    const bhList = state.lastSnapshot?.broker_holdings || window.state?.snapshot?.broker_holdings || [];
    const bhMatch = Array.isArray(bhList) ? bhList.find((bh) => bh.symbol === sym) : null;
    let matureQty = (company && (company.mature_shares ?? company.mature_qty)) || 0;
    let totalQty = (company && (company.holding_qty ?? company.total_shares ?? company.shares_held)) || 0;
    if (bhMatch) {
      if (!matureQty) matureQty = Number(bhMatch.available_dse_qty ?? bhMatch.total_qty ?? bhMatch.qty ?? 0);
      if (!totalQty) totalQty = Number(bhMatch.total_qty ?? bhMatch.qty ?? matureQty);
    }
    if (totalQty < matureQty) totalQty = matureQty;
    if (availQtyEl) availQtyEl.textContent = String(matureQty);
    const totalQtyEl = document.getElementById("tx-ticket-total-qty");
    if (totalQtyEl) totalQtyEl.textContent = String(totalQty);

    // Gain/Loss pill
    if (gainlossEl) {
      const netProfit = (company && company.net_profit_bdt) || 0;
      const profitPct = (company && company.net_profit_pct) || 0;
      gainlossEl.textContent = `${netProfit >= 0 ? "+" : ""}${netProfit.toFixed(2)} (${formatPct(profitPct)})`;
      gainlossEl.className = `tx-gainloss-pill ${netProfit >= 0 ? "positive" : "negative"}`;
    }

    // Default Price
    const priceInput = document.getElementById("tx-order-price");
    if (priceInput) {
      const targetP = state.selectedSide === "BUY" ? (offer > 0 ? offer : ltp) : (bid > 0 ? bid : ltp);
      priceInput.value = Number(targetP).toFixed(2);
    }

    renderMarketDepthTable(bid, offer, company ? company.order_book_depth : null, company);
    updateOrderTicketCalculations();
  }

  function setOrderSide(side) {
    state.selectedSide = side;
    const buyBtn = document.getElementById("tx-side-buy-btn");
    const sellBtn = document.getElementById("tx-side-sell-btn");

    if (buyBtn) buyBtn.classList.toggle("active", side === "BUY");
    if (sellBtn) sellBtn.classList.toggle("active", side === "SELL");

    const ticketHdr = document.getElementById("tx-ticket-header") || document.querySelector("#tx-order-ticket .tx-panel-header");
    if (ticketHdr) ticketHdr.classList.toggle("is-sell-mode", side === "SELL");

    // Adjust price to best bid/offer for selected symbol
    selectSymbolForTicket(state.selectedSymbol);
  }

  function quickSell(symbol, matureQty, ltp) {
    setOrderSide("SELL");
    selectSymbolForTicket(symbol);
    const qtyInput = document.getElementById("tx-order-qty");
    if (qtyInput) {
      qtyInput.value = matureQty > 0 ? matureQty : 1;
    }
    updateOrderTicketCalculations();

    const ticketEl = document.getElementById("tx-order-ticket");
    if (ticketEl) {
      ticketEl.scrollIntoView({ behavior: "smooth", block: "nearest" });
    }
  }

  // --- 4. 5-Level Market Depth Table ---
  function renderMarketDepthTable(baseBid, baseOffer, customDepth, company) {
    const tableBody = document.getElementById("tx-depth-body");
    if (!tableBody) return;

    // Check if real 5-level depth captured from TradeXpress Order Ticket
    if (customDepth && Array.isArray(customDepth.levels) && customDepth.levels.length > 0) {
      let rowsHtml = "";
      customDepth.levels.forEach((lvl) => {
        const bQty = Number(lvl.bid_qty || 0);
        const bP = Number(lvl.bid_price || 0).toFixed(2);
        const oP = Number(lvl.offer_price || 0).toFixed(2);
        const oQty = Number(lvl.offer_qty || 0);
        rowsHtml += `
          <tr>
            <td class="align-right tx-depth-qty">${bQty > 0 ? formatPlainInt(bQty) : "—"}</td>
            <td class="align-right tx-depth-bid" data-price="${bP}" title="Click to fill price">${bP !== "0.00" ? bP : "—"}</td>
            <td class="align-right tx-depth-offer" data-price="${oP}" title="Click to fill price">${oP !== "0.00" ? oP : "—"}</td>
            <td class="align-right tx-depth-qty">${oQty > 0 ? formatPlainInt(oQty) : "—"}</td>
          </tr>
        `;
      });
      tableBody.innerHTML = rowsHtml;
      _attachDepthClickToFill(tableBody);
      return;
    }

    // Clean 5-Row Depth Ladder (Level 1 live BBO + 4 empty levels; zero noisy filler text)
    const b = Number(baseBid) || 0;
    const o = Number(baseOffer) || 0;
    const bQty = (company && company.bid_qty) ? formatPlainInt(company.bid_qty) : "—";
    const oQty = (company && company.offer_qty) ? formatPlainInt(company.offer_qty) : "—";

    if (b > 0 || o > 0) {
      const bStr = b > 0 ? b.toFixed(2) : "—";
      const oStr = o > 0 ? o.toFixed(2) : "—";
      const blankRow = `
        <tr>
          <td class="align-right tx-depth-qty">—</td>
          <td class="align-right tx-depth-bid">—</td>
          <td class="align-right tx-depth-offer">—</td>
          <td class="align-right tx-depth-qty">—</td>
        </tr>
      `;
      tableBody.innerHTML = `
        <tr>
          <td class="align-right tx-depth-qty">${bQty}</td>
          <td class="align-right tx-depth-bid" data-price="${b > 0 ? b.toFixed(2) : ''}" title="Click to fill price">${bStr}</td>
          <td class="align-right tx-depth-offer" data-price="${o > 0 ? o.toFixed(2) : ''}" title="Click to fill price">${oStr}</td>
          <td class="align-right tx-depth-qty">${oQty}</td>
        </tr>
        ${blankRow}${blankRow}${blankRow}${blankRow}
      `;
      _attachDepthClickToFill(tableBody);
      return;
    }

    // Off-hours / SOD
    tableBody.innerHTML = `
      <tr>
        <td colspan="4" class="align-center muted small" style="padding: 12px 4px; font-size: 10.5px;">
          Market depth waiting for quotes…
        </td>
      </tr>
    `;
  }

  function _attachDepthClickToFill(tableBody) {
    tableBody.querySelectorAll("td[data-price]").forEach((td) => {
      td.addEventListener("click", () => {
        const p = parseFloat(td.dataset.price);
        const priceInput = document.getElementById("tx-order-price");
        if (priceInput && p > 0) {
          priceInput.value = p.toFixed(2);
          updateOrderTicketCalculations();
        }
      });
    });
  }

  // --- 5. 2-Step Limit Execution Lifecycle ---
  function _isLiveStage2() {
    return (state.lastSnapshot?.execution_venue || window.state?.snapshot?.execution_venue || "TRADEXPRESS_LIVE") === "TRADEXPRESS_LIVE";
  }

  async function submitOrderPreview() {
    const sym = state.selectedSymbol;
    const side = state.selectedSide;
    const qty = state.qty;
    const price = state.price;

    if (!sym || qty <= 0 || price <= 0) {
      alert("Please enter a valid symbol, quantity, and limit price.");
      return;
    }

    const useLive = _isLiveStage2();
    const endpoint = useLive ? "/api/tradexpress/live-order" : "/api/tradexpress/shadow-order";
    try {
      const res = await fetch(endpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          symbol: sym,
          side: side,
          quantity: qty,
          price: price,
          confirm: false,
          portfolio_id: useLive ? "H9210" : "H9210_SHADOW",
        }),
      });

      const data = await res.json();
      if (!res.ok || data.status === "REJECTED") {
        const errorMsg = (data.errors && data.errors.join("; ")) || data.message || data.detail || "Order rejected by preflight.";
        showToast(`Order Rejected: ${errorMsg}`, true);
        return;
      }

      data._useLive = useLive;
      state.pendingPreview = data;
      openConfirmModal(data);
    } catch (err) {
      showToast(`Network error: ${err.message}`, true);
    }
  }

  function openConfirmModal(data) {
    const modal = document.getElementById("tx-confirm-order-modal");
    if (!modal) return;

    const isBuy = data.side === "BUY";
    const useLive = Boolean(data._useLive || data.execution_venue === "TRADEXPRESS_LIVE");
    const banner = document.getElementById("tx-confirm-banner");
    const bannerTitle = document.getElementById("tx-confirm-banner-title");
    const subtitle = document.getElementById("tx-confirm-subtitle");
    const submitBtn = document.getElementById("tx-confirm-submit-btn");

    if (banner) {
      banner.className = `tx-confirm-banner ${isBuy ? "tx-confirm-banner-buy" : "tx-confirm-banner-sell"}`;
    }
    if (bannerTitle) {
      bannerTitle.textContent = `Confirm Order  ${data.tradexpress_symbol || toTradeXpressSymbol(data.symbol)}`;
    }
    if (subtitle) {
      if (useLive) {
        const cdpReady = Boolean(data.cdp && data.cdp.has_tradexpress_tab);
        const extReady = Boolean(data.extension_ready || data.transport === "EXTENSION");
        const modeTag = cdpReady ? "CDP READY" : (extReady ? "EXTENSION READY" : "⚠ Open TradeXpress tab with Extension");
        subtitle.textContent = `${data.symbol} | DSE | STAGE 2 LIVE · 2-STEP ${modeTag}`;
      } else {
        subtitle.textContent = `${data.symbol} | DSE | Main (SHADOW DUMMY — 0 BDT RISK)`;
      }
    }

    // Grid fields
    setText("tx-confirm-side", data.side);
    setText("tx-confirm-price", Number(data.limit_price).toFixed(2));
    setText("tx-confirm-qty", String(data.quantity));
    setText("tx-confirm-fee", formatMoney(data.estimated_fee));
    setText("tx-confirm-order-val", formatMoney(data.order_value));
    setText("tx-confirm-net-val", formatMoney(data.net_value));

    if (submitBtn) {
      submitBtn.className = `button primary ${isBuy ? "tx-btn-confirm-buy" : "tx-btn-confirm-sell"}`;
      submitBtn.textContent = useLive ? `Confirm Live ${data.side}` : `Confirm ${data.side} Order`;
    }

    modal.showModal();
  }

  async function executeConfirmedOrder() {
    const preview = state.pendingPreview;
    if (!preview) return;

    const modal = document.getElementById("tx-confirm-order-modal");
    const submitBtn = document.getElementById("tx-confirm-submit-btn");
    const prevBtnText = submitBtn ? submitBtn.textContent : "";
    const useLive = Boolean(preview._useLive || preview.execution_venue === "TRADEXPRESS_LIVE");
    const endpoint = useLive ? "/api/tradexpress/live-order" : "/api/tradexpress/shadow-order";
    if (submitBtn) {
      submitBtn.disabled = true;
      submitBtn.textContent = useLive ? "Executing 2-Step…" : "Submitting…";
    }
    try {
      const res = await fetch(endpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          symbol: preview.symbol,
          side: preview.side,
          quantity: preview.quantity,
          price: preview.limit_price,
          confirm: true,
          portfolio_id: useLive ? "H9210" : "H9210_SHADOW",
        }),
      });

      const data = await res.json();
      if (modal) modal.close();

      if (!res.ok || data.status === "REJECTED" || data.status === "REJECTED_READBACK_MISMATCH") {
        const errorMsg = (data.errors && data.errors.join("; ")) || data.message || data.detail || "Execution failed.";
        showToast(`Execution Failed: ${errorMsg}`, true);
        return;
      }

      const txSym = preview.tradexpress_symbol || toTradeXpressSymbol(preview.symbol);
      const toastText = `${preview.side} ${txSym} : ${preview.quantity} @ ${Number(preview.limit_price).toFixed(2)} : ${data.toast || data.status}`;
      showToast(toastText, false);

      // Refresh monitor panels and snapshot
      loadOrders();
      loadLearningSummary();
      if (typeof window.refresh === "function") {
        window.refresh(true);
      }
    } catch (err) {
      if (modal) modal.close();
      showToast(`Execution error: ${err.message}`, true);
    } finally {
      if (submitBtn) {
        submitBtn.disabled = false;
        if (prevBtnText) submitBtn.textContent = prevBtnText;
      }
    }
  }

  // --- 6. Order List & Cancellation ---
  async function loadOrders() {
    try {
      const res = await fetch("/api/tradexpress/orders?portfolio_id=H9210_SHADOW&limit=50");
      if (!res.ok) return;
      const orders = await res.json();
      state.orders = orders;
      renderOrdersTable(orders);
    } catch (err) {
      console.warn("Failed loading orders:", err);
    }
  }

  function renderOrdersTable(orders) {
    const tbody = document.getElementById("tx-orders-body");
    const countEl = document.getElementById("tx-order-count");
    if (countEl) countEl.textContent = String(orders.length);
    if (!tbody) return;

    if (!orders.length) {
      tbody.innerHTML = `<tr><td colspan="11" class="loading-cell">No broker or queued orders yet.</td></tr>`;
      return;
    }

    tbody.innerHTML = orders
      .map((o) => {
        const st = String(o.status || "").toUpperCase();
        const statusClass = `tx-status-${st.toLowerCase()}`;
        const isBroker = o.source === "BROKER_H9210" || String(o.order_ref || "").startsWith("BROKER-") || Boolean(o.is_broker);
        const brokerTag = isBroker ? ' <span class="badge badge-live" style="font-size:9px; padding:1px 4px;">BROKER H9210</span>' : "";
        const cancelBtn =
          !isBroker && st === "QUEUED"
            ? `<button type="button" class="tx-cancel-order-btn" data-ref="${o.order_ref}" title="Cancel resting order">Cancel</button>`
            : `<span class="muted">—</span>`;

        return `
          <tr>
            <td><strong>${toTradeXpressSymbol(o.symbol)}</strong>${brokerTag}</td>
            <td class="small muted">${o.order_ref || "—"}</td>
            <td>${o.cash_account || "H9210"}</td>
            <td><span class="tx-badge-status ${statusClass}">${o.status || "—"}</span></td>
            <td><span class="${String(o.side || "").toUpperCase() === "BUY" ? "positive" : "negative"}">${o.side || "—"}</span></td>
            <td class="align-right">${o.quantity ?? 0}</td>
            <td class="align-right">৳${Number(o.limit_price ?? o.price ?? 0).toFixed(2)}</td>
            <td class="align-right">${o.filled_qty ?? 0}</td>
            <td class="align-right">${o.pending_qty ?? 0}</td>
            <td class="align-right">৳${Number(o.order_value ?? 0).toFixed(2)}</td>
            <td class="align-center">${cancelBtn}</td>
          </tr>
        `;
      })
      .join("");

    tbody.querySelectorAll(".tx-cancel-order-btn").forEach((btn) => {
      btn.addEventListener("click", () => cancelOrder(btn.dataset.ref));
    });
    syncTableSpreadsheet("tx-orders-table", "orders");
  }

  async function cancelOrder(orderRef) {
    try {
      const res = await fetch(`/api/tradexpress/shadow-order/${orderRef}/cancel`, { method: "POST" });
      const data = await res.json();
      if (!res.ok || data.status === "ERROR") {
        showToast(data.message || "Failed to cancel order.", true);
        return;
      }
      showToast(`Order ${orderRef} cancelled.`, false);
      loadOrders();
      if (typeof window.refresh === "function") {
        window.refresh(true);
      }
    } catch (err) {
      showToast(`Cancel error: ${err.message}`, true);
    }
  }

  // --- 7. Learning Summary View ---
  async function loadLearningSummary() {
    try {
      const res = await fetch("/api/tradexpress/learning?limit=50");
      if (!res.ok) return;
      const data = await res.json();
      state.learningSummary = data;
      renderLearningView(data);
    } catch (err) {
      console.warn("Failed loading learning summary:", err);
    }
  }

  function renderLearningView(data) {
    setText("tx-learn-total", String(data.total_records));
    setText("tx-learn-win-rate", `${data.win_rate_pct.toFixed(1)}%`);
    setText("tx-learn-buys", String(data.buys_count));
    setText("tx-learn-sells", String(data.sells_count));
    setText("tx-learn-avg-pnl", formatPct(data.avg_net_pnl_pct));

    const tbody = document.getElementById("tx-learn-body");
    if (!tbody) return;

    if (!data.recent_logs || !data.recent_logs.length) {
      tbody.innerHTML = `<tr><td colspan="10" class="loading-cell">No trade learning records logged yet.</td></tr>`;
      return;
    }

    tbody.innerHTML = data.recent_logs
      .map((l) => {
        const pnlStr = l.net_pnl_pct !== null ? formatPct(l.net_pnl_pct) : "—";
        const pnlClass = l.net_pnl_pct !== null && l.net_pnl_pct >= 0 ? "positive" : "negative";
        return `
          <tr>
            <td class="small muted">${l.session_on || "—"}</td>
            <td><strong>${toTradeXpressSymbol(l.symbol)}</strong></td>
            <td><span class="cat-tag cat-${(l.tier || "GSC").toLowerCase()}">${l.tier}</span></td>
            <td><span class="${l.side === "BUY" ? "positive" : "negative"}">${l.side}</span></td>
            <td><span class="tx-badge-outcome">${l.outcome_type}</span></td>
            <td class="align-right">৳${Number(l.entry_price).toFixed(2)}</td>
            <td class="align-right">${l.exit_price ? "৳" + Number(l.exit_price).toFixed(2) : "—"}</td>
            <td class="align-right ${pnlClass}">${pnlStr}</td>
            <td class="small">${l.actor}</td>
            <td class="small muted">${l.lesson_summary}</td>
          </tr>
        `;
      })
      .join("");
  }

  // --- 8. Passive Feed Status & Guidance ---
  async function loadFeedStatus() {
    try {
      const res = await fetch("/api/tradexpress/status");
      if (!res.ok) return;
      const data = await res.json();
      state.feedStatus = data;
      renderFeedStatusCard(data);
    } catch (err) {
      console.warn("Failed loading feed status:", err);
    }
  }

  async function controlBridge(action) {
    const spyBtn = document.getElementById("tx-passive-spy-btn");
    try {
      if (spyBtn) spyBtn.disabled = true;
      const resp = await fetch("/api/tradexpress/bridge", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ action, cdp_url: "http://127.0.0.1:9222" }),
      });
      const data = await resp.json();
      showToast(action === "attach" ? "Connecting to Chrome CDP Spy (port 9222)..." : "CDP Spy detached.");
      await loadFeedStatus();
    } catch (err) {
      showToast(`Bridge error: ${err.message}`, true);
    } finally {
      if (spyBtn) spyBtn.disabled = false;
    }
  }

  function renderFeedStatusCard(data) {
    const cdpBadge = document.getElementById("tx-feed-cdp-badge");
    const healthBadge = document.getElementById("tx-feed-health-badge");
    const guidanceList = document.getElementById("tx-feed-guidance-list");
    const tabsStatus = document.getElementById("tx-feed-tabs-status");
    const spyBtn = document.getElementById("tx-passive-spy-btn");
    const bridgeStats = document.getElementById("tx-feed-bridge-stats");

    const daemon = data.daemon || {};
    const isSpyLive = daemon.running && daemon.cdp_connected;
    const isExtLive = data.bridge_connected && data.bridge_source === "EDGE_EXTENSION_PASSIVE";

    const spyDotEl = document.getElementById("tx-dot-bridge-spy");
    if (spyDotEl) {
      spyDotEl.classList.toggle("is-online", Boolean(isExtLive || isSpyLive));
    }

    const lastLoginEl = document.getElementById("tx-banner-last-login");
    const realLastLogin = state.lastSnapshot?.dse_index?.last_login;
    const tsRaw = data.last_ingest_at || daemon.last_sync_at || "";
    if (lastLoginEl && realLastLogin) {
      lastLoginEl.textContent = String(realLastLogin);
    } else if (lastLoginEl && tsRaw) {
      try {
        const dt = new Date(tsRaw);
        if (!Number.isNaN(dt.getTime())) {
          const dd = String(dt.toLocaleString("en-GB", { timeZone: "Asia/Dhaka", day: "2-digit" }));
          const mm = String(dt.toLocaleString("en-GB", { timeZone: "Asia/Dhaka", month: "2-digit" }));
          const tm = dt.toLocaleString("en-GB", { timeZone: "Asia/Dhaka", hour: "2-digit", minute: "2-digit", hour12: false });
          lastLoginEl.textContent = `${dd}-${mm} ${tm}`;
        }
      } catch (_) { }
    }

    if (spyBtn) {
      const spyLabel = document.getElementById("tx-passive-spy-label") || spyBtn;
      spyLabel.textContent = "Passive Mirror";
      if (isExtLive) {
        spyBtn.classList.add("active");
        spyBtn.title = `Passive Mirror LIVE (${data.active_tab || "market_watch"}). Click to view feed settings.`;
      } else if (isSpyLive) {
        spyBtn.classList.add("active");
        spyBtn.title = `CDP Connected (${daemon.active_tab || "TradeXpress"}). Click to inspect.`;
      } else if (daemon.running) {
        spyBtn.classList.remove("active");
        spyBtn.title = "Attempting to connect to CDP port 9222... Click to inspect.";
      } else {
        spyBtn.classList.remove("active");
        spyBtn.title = "TradeXpress Passive Mirror Status & Settings";
      }
    }

    if (cdpBadge) {
      if (isExtLive) {
        cdpBadge.textContent = `MIRROR: LIVE (Edge Ext · ${data.active_tab || "MW"})`;
        cdpBadge.className = "sys-badge teal-badge";
      } else if (data.cdp_connected || isSpyLive) {
        cdpBadge.textContent = "CDP: ONLINE";
        cdpBadge.className = "sys-badge teal-badge";
      } else {
        cdpBadge.textContent = "FEED: OFFLINE";
        cdpBadge.className = "sys-badge amber-badge";
      }
    }

    if (healthBadge) {
      const isHealthy = data.guidance && data.guidance.is_healthy;
      healthBadge.textContent = isHealthy ? "FEED HEALTHY" : "ATTENTION REQUIRED";
      healthBadge.className = `sys-badge ${isHealthy ? "teal-badge" : "red-badge"}`;
    }

    if (bridgeStats) {
      const execReadyTxt = data.live_executor_ready
        ? '<span class="positive">● 2-STEP LIVE READY (' + (data.extension_executor_ready ? 'Edge Extension' : 'CDP') + ')</span>'
        : '<span class="muted">Offline</span>';
      bridgeStats.innerHTML = `
        <div class="tx-tab-status-row"><span>Active Source</span><span>${isExtLive ? '<span class="positive">● EDGE EXTENSION PASSIVE</span>' : (isSpyLive ? '<span class="positive">● CDP SPY (PORT 9222)</span>' : '<span class="muted">OFFLINE</span>')}</span></div>
        <div class="tx-tab-status-row"><span>Order Execution</span><span>${execReadyTxt}</span></div>
        <div class="tx-tab-status-row"><span>Active Tab</span><span>${data.active_tab || daemon.active_tab || '<span class="muted">None</span>'}</span></div>
        <div class="tx-tab-status-row"><span>DSE Status</span><span><strong>${data.dse_status || "UNKNOWN"}</strong></span></div>
        <div class="tx-tab-status-row"><span>Telemetry Ingested</span><span><small>${data.total_ingests_count || 0} Ingests · ${daemon.dom_syncs_count || 0} DOM · ${daemon.ws_frames_count || 0} WS</small></span></div>
        ${daemon.last_error ? `<div class="tx-tab-status-row negative"><small>${daemon.last_error}</small></div>` : ""}
      `;
    }

    if (tabsStatus && data.guidance && data.guidance.freshness) {
      const f = data.guidance.freshness;
      tabsStatus.innerHTML = Object.entries(f)
        .map(([k, item]) => {
          const freshTag = item.is_fresh ? `<span class="positive">● Fresh</span>` : `<span class="negative">○ Stale</span>`;
          const ageStr = item.age_seconds !== null ? `(${Math.round(item.age_seconds)}s ago)` : "(No ticks)";
          return `<div class="tx-tab-status-row"><span>${item.label}</span><span>${freshTag} <small class="muted">${ageStr}</small></span></div>`;
        })
        .join("");
    }

    if (guidanceList && data.guidance && data.guidance.operator_instructions) {
      guidanceList.innerHTML = data.guidance.operator_instructions
        .map((i) => `<li>${i}</li>`)
        .join("");
    }
  }

  // --- 9. Filled Pie Chart for Account Summary (TradeXpress Parity) ---
  function renderAccountDonut(settled, unsettled, invested, pieOverrides = null) {
    const container = document.getElementById("tx-account-donut");
    if (!container) return;

    const sVal = Math.max(0, Number(settled) || 0);
    const uVal = Math.max(0, Number(unsettled) || 0);
    let iVal = Math.max(0, Number(invested) || 0);
    const useOverridePct = Boolean(
      pieOverrides &&
      Number(pieOverrides.cashPct) > 0 &&
      Number(pieOverrides.holdingsPct) > 0 &&
      iVal <= 0
    );
    if (useOverridePct) {
      iVal = sVal > 0
        ? sVal * (Number(pieOverrides.holdingsPct) / Number(pieOverrides.cashPct))
        : Number(pieOverrides.holdingsPct);
    }
    const effectiveCash = (sVal <= 0 && useOverridePct) ? Number(pieOverrides.cashPct) : sVal;
    const total = effectiveCash + uVal + iVal;
    if (total <= 0) {
      container.innerHTML = `<span class="muted small">No asset data</span>`;
      return;
    }

    const slices = [
      { label: "Cash Balance", val: effectiveCash, rawVal: sVal, color: "#2d6a5c", pctOverride: useOverridePct ? Number(pieOverrides.cashPct) : null },
      { label: "Holdings", val: iVal, rawVal: iVal, color: "#eb7b2d", pctOverride: useOverridePct ? Number(pieOverrides.holdingsPct) : null },
      { label: "Unsettled T+2", val: uVal, rawVal: uVal, color: "#2563eb", pctOverride: null },
    ].filter((s) => s.val > 0);

    const cx = 62;
    const cy = 62;
    const r = 54;
    let pathsHtml = "";
    let labelsHtml = "";

    if (slices.length === 1) {
      const only = slices[0];
      pathsHtml = `<circle cx="${cx}" cy="${cy}" r="${r}" fill="${only.color}" stroke="#ffffff" stroke-width="1.8" />`;
      labelsHtml = `<text x="${cx}" y="${cy + 3}" text-anchor="middle" font-size="11" font-weight="800" fill="#ffffff">100.0%</text>`;
    } else {
      let angle = -Math.PI / 2;
      slices.forEach((s) => {
        const frac = s.val / total;
        const pctDisplay = s.pctOverride !== null ? s.pctOverride.toFixed(1) : (frac * 100).toFixed(1);
        const sweep = frac * Math.PI * 2;
        const x1 = cx + r * Math.cos(angle);
        const y1 = cy + r * Math.sin(angle);
        const x2 = cx + r * Math.cos(angle + sweep);
        const y2 = cy + r * Math.sin(angle + sweep);
        const largeArc = sweep > Math.PI ? 1 : 0;
        const d = `M ${cx} ${cy} L ${x1.toFixed(2)} ${y1.toFixed(2)} A ${r} ${r} 0 ${largeArc} 1 ${x2.toFixed(2)} ${y2.toFixed(2)} Z`;
        pathsHtml += `<path d="${d}" fill="${s.color}" stroke="#ffffff" stroke-width="1.8" stroke-linejoin="round"><title>${s.label}: ৳${s.rawVal.toFixed(2)} (${pctDisplay}%)</title></path>`;
        if (frac >= 0.08) {
          const mid = angle + sweep / 2;
          const lx = cx + r * 0.56 * Math.cos(mid);
          const ly = cy + r * 0.56 * Math.sin(mid);
          labelsHtml += `<text x="${lx.toFixed(1)}" y="${(ly + 3).toFixed(1)}" text-anchor="middle" font-size="9.5" font-weight="800" fill="#ffffff">${pctDisplay}%</text>`;
        }
        angle += sweep;
      });
    }

    const legendHtml = slices
      .map(
        (s) =>
          `<span class="tx-pie-leg-item"><i style="background:${s.color};"></i>${s.label}: <strong>৳${s.rawVal.toFixed(0)}</strong></span>`
      )
      .join("");

    container.innerHTML = `
      <svg viewBox="0 0 124 124" class="tx-donut-svg tx-pie-svg" aria-label="Portfolio Allocation Pie Chart">
        ${pathsHtml}
        ${labelsHtml}
      </svg>
      <div class="tx-donut-legend tx-pie-legend">${legendHtml}</div>
    `;
  }

  function renderDseMarketBanner(snapshot) {
    if (!snapshot) return;
    const dseIdx = snapshot.dse_index || {};
    const companies = Array.isArray(snapshot.companies) ? snapshot.companies : [];
    const mktClock = snapshot.market_clock || {};

    // Session & Dhaka Date
    const isOpen = mktClock.within_configured_hours === true || (document.getElementById("market-status-text")?.textContent || "").includes("OPEN");
    const sessEl = document.getElementById("tx-banner-session");
    if (sessEl) {
      sessEl.textContent = isOpen ? "Open" : "Close";
      sessEl.className = `tx-dse-session ${isOpen ? "is-open" : "is-closed"}`;
    }
    try {
      const dhakaDate = new Intl.DateTimeFormat("en-GB", {
        timeZone: "Asia/Dhaka",
        day: "2-digit",
        month: "2-digit",
        year: "numeric",
      }).format(new Date()).replace(/\//g, "-");
      setText("tx-banner-date", dhakaDate);
    } catch (_err) {
      setText("tx-banner-date", "—");
    }

    // DSEX Value, Arrow, Solid Pill Delta & Area Sparkline
    const dsexNum = Number(dseIdx.dsex_value || 0);
    const dsexChg = dseIdx.dsex_chg !== undefined && dseIdx.dsex_chg !== null ? Number(dseIdx.dsex_chg) : null;
    const dsexPct = dseIdx.dsex_pct_chg !== undefined && dseIdx.dsex_pct_chg !== null ? Number(dseIdx.dsex_pct_chg) : null;
    const isIdxDown = dsexChg !== null && dsexChg < 0;
    const dirCls = isIdxDown ? "down" : "up";
    if (dsexNum > 0) {
      setText("tx-banner-dsex", dsexNum.toFixed(2));
      if (state.dsexHistory.length === 0 || state.dsexHistory[state.dsexHistory.length - 1] !== dsexNum) {
        state.dsexHistory.push(dsexNum);
        if (state.dsexHistory.length > 32) state.dsexHistory.shift();
      }
    }
    if (dseIdx.last_login) {
      setText("tx-banner-last-login", String(dseIdx.last_login));
    }
    const arrowEl = document.getElementById("tx-banner-dsex-arrow");
    if (arrowEl) {
      arrowEl.textContent = isIdxDown ? "▼" : "▲";
      arrowEl.className = `tx-dsex-arrow ${dirCls}`;
    }
    const chgEl = document.getElementById("tx-banner-dsex-chg");
    if (chgEl) {
      chgEl.textContent = dsexChg !== null ? Math.abs(dsexChg).toFixed(2) : "0.00";
      chgEl.className = `tx-dsex-chg-pill tabular-nums ${dirCls}`;
    }
    const pctEl = document.getElementById("tx-banner-dsex-pct");
    if (pctEl) {
      if (dsexPct !== null) {
        pctEl.textContent = `${dsexPct >= 0 ? "+" : ""}${dsexPct.toFixed(2)}%`;
        pctEl.className = `tx-dsex-pct tabular-nums ${dirCls}`;
      } else {
        pctEl.textContent = dsexNum > 0 ? "Live" : "Awaiting";
        pctEl.className = `tx-dsex-pct tabular-nums ${dsexNum > 0 ? "up" : "muted"}`;
      }
    }
    const sparkWrap = document.getElementById("tx-banner-dsex-spark");
    if (sparkWrap && state.dsexHistory.length > 0) {
      const pts = state.dsexHistory.length === 1 ? [state.dsexHistory[0], state.dsexHistory[0]] : state.dsexHistory;
      const minV = Math.min(...pts);
      const maxV = Math.max(...pts);
      const span = maxV - minV || 1;
      const coords = pts.map((v, i) => {
        const x = (i / Math.max(1, pts.length - 1)) * 64 + 2;
        const y = 19 - ((v - minV) / span) * 14;
        return `${x.toFixed(1)},${y.toFixed(1)}`;
      });
      const stroke = isIdxDown ? "#dc2626" : "#059669";
      const areaFill = isIdxDown ? "rgba(220,38,38,0.12)" : "rgba(5,150,105,0.12)";
      const polyPts = coords.join(" ");
      const lastX = (66).toFixed(1);
      const firstX = (2).toFixed(1);
      const areaPath = `M${firstX},21 L${coords.join(" L")} L${lastX},21 Z`;
      sparkWrap.innerHTML = `<svg viewBox="0 0 68 22" width="68" height="22"><path d="${areaPath}" fill="${areaFill}"/><polyline fill="none" stroke="${stroke}" stroke-width="1.5" points="${polyPts}"/></svg>`;
    }

    // Animated Right-to-Left Marquee Ticker from passively mirrored companies
    const trackEl = document.getElementById("tx-ticker-marquee-track");
    const getCompanyPct = (c) => Number(c.day_change_pct ?? c.change_pct ?? c.pct_change ?? c.curve?.day_change_pct ?? 0);
    const getCompanyChg = (c) => {
      if (c.change !== undefined && c.change !== null) return Number(c.change);
      const ltp = Number(c.last_price ?? c.price ?? 0);
      const pct = getCompanyPct(c);
      return ltp > 0 && pct !== 0 ? (ltp * pct) / (100 + pct) : 0;
    };
    if (trackEl && companies.length > 0) {
      const candidates = companies
        .filter((c) => Number(c.last_price ?? c.price ?? 0) > 0)
        .sort((a, b) => {
          const favA = a.watchlist_category && a.watchlist_category !== "ALL_DSE" ? 1 : 0;
          const favB = b.watchlist_category && b.watchlist_category !== "ALL_DSE" ? 1 : 0;
          if (favA !== favB) return favB - favA;
          return Math.abs(getCompanyPct(b)) - Math.abs(getCompanyPct(a));
        })
        .slice(0, 24);

      if (candidates.length > 0) {
        const sig = candidates.map((c) => `${c.symbol}:${getCompanyChg(c).toFixed(2)}`).join("|");
        if (state.lastTickerSignature !== sig) {
          state.lastTickerSignature = sig;
          const buildPass = (clone) => {
            const frag = document.createDocumentFragment();
            candidates.forEach((c) => {
              const chg = getCompanyChg(c);
              const pct = getCompanyPct(c);
              const ltp = Number(c.last_price ?? c.price ?? 0);
              const txSym = toTradeXpressSymbol(c.symbol);
              const item = document.createElement("button");
              item.type = "button";
              const tone = chg > 0.001 ? "up" : chg < -0.001 ? "down" : "flat";
              item.className = `tx-ticker-item ${tone}`;
              item.title = `${txSym} · LTP ${ltp.toFixed(2)} (${pct >= 0 ? "+" : ""}${pct.toFixed(2)}%) — Click to select`;
              if (clone) {
                item.tabIndex = -1;
                item.setAttribute("aria-hidden", "true");
              }
              const symSpan = document.createElement("strong");
              symSpan.textContent = txSym;
              const valSpan = document.createElement("span");
              const tri = tone === "up" ? "▲" : "▼";
              valSpan.textContent = ` ${tri} ${chg.toFixed(2)}`;
              item.append(symSpan, valSpan);
              item.addEventListener("click", () => selectSymbolForTicket(c.symbol));
              frag.appendChild(item);
            });
            return frag;
          };
          trackEl.replaceChildren(buildPass(false), buildPass(true));
        }
      }
    }

    // Market Breadth + Liquidity Totals + Vertical Histogram
    let adv = Number(dseIdx.advancers ?? dseIdx.up_count ?? 0);
    let dec = Number(dseIdx.decliners ?? dseIdx.down_count ?? 0);
    let unch = Number(dseIdx.unchanged ?? dseIdx.unchanged_count ?? 0);
    if (adv + dec + unch === 0 && companies.length > 0) {
      companies.forEach((c) => {
        if (Number(c.last_price ?? c.price ?? 0) <= 0) return;
        const chg = getCompanyPct(c);
        if (chg > 0) adv += 1;
        else if (chg < 0) dec += 1;
        else unch += 1;
      });
    }
    const symTotal = Number(dseIdx.symbols_traded || 0) || (adv + dec + unch);
    const totalVol = Number(dseIdx.total_volume ?? dseIdx.volume ?? 0);
    let totalTurn = Number(dseIdx.total_turnover ?? dseIdx.turnover ?? 0);
    if (totalTurn <= 0 && companies.length > 0) {
      totalTurn = companies.reduce((acc, c) => acc + (Number(c.turnover || 0) || 0), 0);
    }
    const totalTrades = Number(dseIdx.total_trades ?? dseIdx.trades ?? 0);
    const ytdRaw = dseIdx.ytd_pct;

    setText("tx-breadth-vol", totalVol > 0 ? formatPlainInt(totalVol) : "—");
    setText("tx-breadth-turnover", totalTurn > 0 ? formatPlainInt(totalTurn) : "—");
    setText("tx-breadth-trades", totalTrades > 0 ? formatPlainInt(totalTrades) : "—");
    setText("tx-breadth-ytd", ytdRaw !== undefined && ytdRaw !== null && String(ytdRaw).trim() !== "" ? String(ytdRaw) : "—");
    setText("tx-breadth-total", symTotal > 0 ? String(symTotal) : "—");
    setText("tx-breadth-up", String(adv));
    setText("tx-breadth-down", String(dec));
    setText("tx-breadth-unchanged", String(unch));

    const maxBreadth = Math.max(adv, dec, unch, 1);
    const upBar = document.getElementById("tx-breadth-bar-up");
    const dnBar = document.getElementById("tx-breadth-bar-down");
    const flBar = document.getElementById("tx-breadth-bar-flat");
    if (upBar && dnBar && flBar) {
      if (adv + dec + unch > 0) {
        upBar.style.height = `${Math.max(18, Math.round((adv / maxBreadth) * 100))}%`;
        dnBar.style.height = `${Math.max(18, Math.round((dec / maxBreadth) * 100))}%`;
        flBar.style.height = `${Math.max(15, Math.round((unch / maxBreadth) * 100))}%`;
      } else {
        upBar.style.height = "65%";
        dnBar.style.height = "40%";
        flBar.style.height = "24%";
      }
    }

    // Circular Ring Gauges (Cash Map% & Net Cash%)
    const bp = Number(snapshot.buying_power_bdt ?? snapshot.metrics?.available_cash ?? 0);
    const portVal = Number(snapshot.metrics?.market_value ?? snapshot.metrics?.total_holdings_value ?? 0);
    const totalEq = bp + portVal;
    const netCashPct = dseIdx.net_cash_pct !== undefined && dseIdx.net_cash_pct !== null
      ? Number(dseIdx.net_cash_pct)
      : (totalEq > 0 ? (bp / totalEq) * 100 : null);
    const cashMapPct = dseIdx.cash_map_pct !== undefined && dseIdx.cash_map_pct !== null
      ? Number(dseIdx.cash_map_pct)
      : (totalEq > 0 ? (portVal / totalEq) * 100 : null);

    setText("tx-banner-cashmap", cashMapPct !== null && !Number.isNaN(cashMapPct) ? cashMapPct.toFixed(1) : "—");
    setText("tx-banner-netcash", netCashPct !== null && !Number.isNaN(netCashPct) ? netCashPct.toFixed(1) : "—");

    const RING_CIRC = 94.25;
    const cmArc = document.getElementById("tx-ring-cashmap-arc");
    if (cmArc) {
      const pct = Math.max(0, Math.min(100, Number(cashMapPct ?? 0)));
      cmArc.style.strokeDashoffset = (RING_CIRC * (1 - pct / 100)).toFixed(2);
    }
    const ncArc = document.getElementById("tx-ring-netcash-arc");
    if (ncArc) {
      const pct = Math.max(0, Math.min(100, Number(netCashPct ?? 0)));
      ncArc.style.strokeDashoffset = (RING_CIRC * (1 - pct / 100)).toFixed(2);
    }
  }

  function updateBottomDockSummary() {
    const ordCount = Array.isArray(state.orders) ? state.orders.length : (document.getElementById("tx-order-count")?.textContent || "0");
    const sym = state.selectedSymbol ? toTradeXpressSymbol(state.selectedSymbol) : "TICKET";
    const fMon = document.getElementById("tx-floating-monitor-restore");
    if (fMon) fMon.textContent = `\u25b4 Orders (${ordCount}) & Portfolio`;
    const fTick = document.getElementById("tx-floating-ticket-restore");
    if (fTick) fTick.textContent = `\u25b4 New Order (${sym})`;
  }

  // --- 10. Update From Global Snapshot ---
  function updateFromSnapshot(snapshot) {
    if (!snapshot) return;
    state.lastSnapshot = snapshot;

    // Buying Power & Live Broker Mirror Holdings Valuation (H9210 Single Real Truth)
    const venue = snapshot.execution_venue || "TRADEXPRESS_LIVE";
    const hdrTitle = document.getElementById("tx-ticket-header-title");
    if (hdrTitle && state.selectedSymbol) {
      hdrTitle.textContent = `New Order - ${toTradeXpressSymbol(state.selectedSymbol)}`;
    }

    const metrics = snapshot.metrics || {};
    const dseIdx = snapshot.dse_index || {};
    const bm = snapshot.broker_mirror_account || {};
    const hasMirror = Boolean(bm.last_updated || (bm.buying_power && bm.buying_power > 0) || (bm.cash_balance && bm.cash_balance > 0));
    const liveBp = (bm.buying_power !== undefined && Number(bm.buying_power) > 0) ? Number(bm.buying_power) : Number(bm.cash_balance || 0);
    const bp = (venue === "TRADEXPRESS_LIVE" && hasMirror && liveBp > 0)
      ? liveBp
      : (snapshot.buying_power_bdt !== undefined ? Number(snapshot.buying_power_bdt) : Number(metrics.available_cash || 0));

    setText("tx-hdr-buying-power", formatMoney(bp));
    setText("tx-ticket-bp", formatMoney(bp));
    setText("tx-acct-opt-bp", `Hasibur Rahman · BP ${formatMoney(bp)}`);

    // Live Broker Holdings Valuation & Gain/Loss
    const compList = Array.isArray(snapshot.companies) ? snapshot.companies : [];
    const compPriceMap = new Map(compList.map((c) => [c.symbol, Number(c.price ?? c.last_price ?? 0)]));
    const bhList = Array.isArray(snapshot.broker_holdings) ? snapshot.broker_holdings : [];
    let mirrorHoldingsVal = 0;
    let mirrorHoldingsCost = 0;
    let mirrorHoldingsGain = 0;
    let hasMirrorHoldings = false;
    bhList.forEach((h) => {
      const qty = Number(h.qty ?? h.total_qty ?? 0);
      if (qty <= 0) return;
      hasMirrorHoldings = true;
      const sym = String(h.symbol || "").toUpperCase();
      const px = [h.market_price, compPriceMap.get(sym), h.ltp, h.avg_cost]
        .map((v) => Number(v || 0))
        .find((n) => Number.isFinite(n) && n > 0) || 0;
      const mv = Number(h.market_value || 0) > 0 ? Number(h.market_value) : qty * px;
      const cv = Number(h.cost_value || 0) > 0 ? Number(h.cost_value) : qty * Number(h.avg_cost || 0);
      const gl = (h.gain_loss !== null && h.gain_loss !== undefined) ? Number(h.gain_loss) : (cv > 0 ? mv - cv : 0);
      mirrorHoldingsVal += mv;
      mirrorHoldingsCost += cv;
      mirrorHoldingsGain += gl;
    });

    const useMirrorGl = venue === "TRADEXPRESS_LIVE" && (hasMirrorHoldings || bm.unrealized_pnl !== undefined);
    const unPnl = useMirrorGl
      ? (bm.unrealized_pnl !== undefined ? Number(bm.unrealized_pnl) : mirrorHoldingsGain)
      : Number(metrics.unrealized_pnl || 0);
    const unPnlCost = useMirrorGl
      ? (bm.holdings_cost_value !== undefined ? Number(bm.holdings_cost_value) : mirrorHoldingsCost)
      : Number(metrics.open_cost_basis || 0);
    const unPnlPct = useMirrorGl && bm.unrealized_pnl_pct !== undefined
      ? Number(bm.unrealized_pnl_pct)
      : (unPnlCost > 0 ? (unPnl / unPnlCost) * 100 : 0);

    const glEl = document.getElementById("tx-hdr-gain-loss");
    if (glEl) {
      glEl.textContent = `${unPnl >= 0 ? "+" : ""}${formatMoney(unPnl)} (${formatPct(unPnlPct)})`;
      glEl.className = `tx-tele-val tabular-nums ${unPnl >= 0 ? "positive" : "negative"}`;
    }

    // Topbar DSEX index & DirectFN Market Banner strip
    const dsexItem = document.getElementById("tx-hdr-dsex-item");
    const dsexVal = document.getElementById("tx-hdr-dsex-val");
    if (dseIdx && dseIdx.dsex_value && dsexItem && dsexVal) {
      dsexItem.style.display = "flex";
      const chgStr = dseIdx.dsex_chg !== undefined && dseIdx.dsex_chg !== null ? ` (${Number(dseIdx.dsex_chg) >= 0 ? "+" : ""}${Number(dseIdx.dsex_chg).toFixed(2)})` : "";
      dsexVal.textContent = `${Number(dseIdx.dsex_value).toFixed(2)}${chgStr}`;
      dsexVal.className = `tx-tele-val tabular-nums ${Number(dseIdx.dsex_chg || 0) >= 0 ? "positive" : "negative"}`;
    }
    renderDseMarketBanner(snapshot);
    updateBottomDockSummary();

    // Account Summary values (Single Real H9210 Live Mirror; never fake)
    setText("tx-acc-customer-no", bm.customer_number || "H9210");
    setText("tx-acc-settled-cash", hasMirror ? formatMoney(bm.cash_balance || 0) : "—");
    setText("tx-acc-buying-power", hasMirror ? formatMoney(liveBp || bp || 0) : (bp > 0 ? formatMoney(bp) : "—"));
    setText("tx-acc-strip-bp", hasMirror ? Number(liveBp || bp || 0).toFixed(2) : (bp > 0 ? Number(bp).toFixed(2) : "0.00"));
    setText("tx-acc-blocked", hasMirror ? formatMoney(bm.blocked_amount || 0) : "—");
    setText("tx-acc-unsettled-sales", hasMirror ? formatMoney(bm.unsettled_sales || 0) : "—");
    setText("tx-acc-withdrawable", hasMirror ? formatMoney(bm.cash_available_for_withdrawal || bm.cash_balance || 0) : "—");
    setText("tx-acc-realized-pnl", formatMoney(metrics.realized_pnl || 0));
    setText("tx-acc-unrealized-pnl", formatMoney(unPnl || 0));

    // Update Market Watch "Curve N" counter dynamically when real curves are present
    if (Array.isArray(snapshot.companies)) {
      const curveCount = snapshot.companies.filter(
        (c) =>
          (c.history_days || 0) >= 7 ||
          (Array.isArray(c.sparkline_points) && c.sparkline_points.length >= 7) ||
          (Array.isArray(c.history) && c.history.length >= 7)
      ).length;
      if (curveCount > 0 && !state._syncInFlight) {
        updateCurveButtonLabel(curveCount);
      }
    }

    if (state.activeNavView === "topstocks") renderTopStocksView();
    if (state.activeNavView === "chart") renderChartView();

    // Real-time Order List update from SSE snapshot.broker_orders
    if (Array.isArray(snapshot.broker_orders)) {
      if (snapshot.broker_orders.length > 0) {
        renderOrdersTable(snapshot.broker_orders);
      } else {
        loadOrders();
      }
    }

    // Pie chart (uses live H9210 cash + broker_holdings value when available, falling back to kernel metrics)
    const pieCash = hasMirror
      ? Number(bm.cash_balance ?? liveBp ?? metrics.available_cash ?? 0)
      : Number(metrics.available_cash || 0);
    const pieUnsettled = hasMirror
      ? Number(bm.unsettled_sales ?? snapshot.unsettled_sales_bdt ?? 0)
      : Number(snapshot.unsettled_sales_bdt || metrics.unsettled_proceeds || 0);
    const pieInvested = mirrorHoldingsVal > 0 ? mirrorHoldingsVal : Number(metrics.open_cost_basis || 0);
    const pieOverrides = (bm.pie_cash_pct > 0 && bm.pie_holdings_pct > 0)
      ? { cashPct: Number(bm.pie_cash_pct), holdingsPct: Number(bm.pie_holdings_pct) }
      : null;
    renderAccountDonut(pieCash, pieUnsettled, pieInvested, pieOverrides);

    if (hasMirror && bm.last_updated) {
      const lastLoginEl = document.getElementById("tx-banner-last-login");
      if (lastLoginEl && (!lastLoginEl.textContent || lastLoginEl.textContent === "—")) {
        try {
          const dt = new Date(bm.last_updated);
          if (!Number.isNaN(dt.getTime())) {
            const dd = dt.toLocaleString("en-GB", { timeZone: "Asia/Dhaka", day: "2-digit" });
            const mm = dt.toLocaleString("en-GB", { timeZone: "Asia/Dhaka", month: "2-digit" });
            const tm = dt.toLocaleString("en-GB", { timeZone: "Asia/Dhaka", hour: "2-digit", minute: "2-digit", hour12: false });
            lastLoginEl.textContent = `${dd}-${mm} ${tm}`;
          }
        } catch (_) { }
      }
    }

    // Auto-select first GSC_L1 or held company if not already selected or valid
    if (snapshot.companies && snapshot.companies.length) {
      const exists = snapshot.companies.some((c) => c.symbol === state.selectedSymbol);
      if (!exists || !state.selectedSymbol) {
        const l1 = snapshot.companies.find((c) => c.watchlist_category === "GSC_L1") ||
          snapshot.companies.find((c) => (c.holding_qty || 0) > 0) ||
          snapshot.companies[0];
        if (l1) state.selectedSymbol = l1.symbol;
      }
    }

    // Refresh symbol ticket
    selectSymbolForTicket(state.selectedSymbol);
  }

  function setText(id, text) {
    const el = document.getElementById(id);
    if (el) el.textContent = text;
  }

  function showToast(msg, isError) {
    if (typeof window.notify === "function") {
      window.notify(msg, isError);
      return;
    }
    const t = document.getElementById("toast");
    if (t) {
      t.textContent = msg;
      t.hidden = false;
      t.style.display = "block";
      setTimeout(() => {
        t.hidden = true;
        t.style.display = "none";
      }, 4000);
    }
  }

  function saveDockLayout() {
    try {
      localStorage.setItem(DOCK_STORAGE_KEY, JSON.stringify(state.dock));
    } catch (_err) {
      // ignore storage quota / private mode
    }
  }

  function applyDockLayout() {
    const ws = document.getElementById("tx-trade-workspace");
    const mwPane = document.getElementById("tx-market-watch");
    const bottomSplit = document.getElementById("tx-bottom-split");
    const ticketPane = document.getElementById("tx-order-ticket");
    const monitorPane = document.getElementById("tx-monitor-panel");
    const hSplit = document.getElementById("tx-horizontal-splitter");
    const vSplit = document.getElementById("tx-vertical-splitter");
    const minBtn = document.getElementById("tx-bottom-min-btn");
    const ticketMaxBtn = document.getElementById("tx-ticket-max-btn");
    const monitorMaxBtn = document.getElementById("tx-monitor-max-btn");
    const fBottom = document.getElementById("tx-floating-bottom-restore");
    const fTicket = document.getElementById("tx-floating-ticket-restore");
    const fMonitor = document.getElementById("tx-floating-monitor-restore");
    if (!bottomSplit || !ticketPane || !monitorPane) return;

    const isNarrow = window.innerWidth <= 1120;
    const isCollapsed = Boolean(state.dock.minimized);
    bottomSplit.classList.toggle("is-collapsed", isCollapsed);
    if (vSplit) vSplit.classList.toggle("is-dock-collapsed", isCollapsed);
    if (mwPane) mwPane.classList.toggle("is-expanded-full", isCollapsed);

    if (!isCollapsed && !isNarrow) {
      if (state.dock.bottomHeightPx && ws && ws.clientHeight > 320) {
        const clampedH = Math.max(140, Math.min(state.dock.bottomHeightPx, ws.clientHeight - 140));
        bottomSplit.style.flex = `0 0 ${clampedH}px`;
      } else {
        bottomSplit.style.flex = "";
      }
    } else {
      bottomSplit.style.flex = "";
    }

    const hideTicket = state.dock.hiddenPane === "ticket";
    const hideMonitor = state.dock.hiddenPane === "monitor";
    ticketPane.classList.toggle("is-pane-hidden", hideTicket);
    monitorPane.classList.toggle("is-pane-hidden", hideMonitor);
    if (hSplit) hSplit.classList.toggle("is-pane-hidden", hideTicket || hideMonitor || isNarrow);

    if (!hideTicket && !hideMonitor && !isNarrow) {
      const pct = Math.max(25, Math.min(75, Number(state.dock.leftWidthPct) || 50));
      ticketPane.style.flex = `0 0 calc(${pct}% - 3px)`;
      monitorPane.style.flex = "1 1 0%";
    } else {
      ticketPane.style.flex = "";
      monitorPane.style.flex = "";
    }

    if (minBtn) {
      minBtn.textContent = isCollapsed ? "\u25b4" : "\u25be";
      minBtn.classList.toggle("is-active", isCollapsed);
      minBtn.setAttribute("aria-expanded", isCollapsed ? "false" : "true");
    }
    if (ticketMaxBtn) {
      ticketMaxBtn.textContent = hideMonitor ? "◱" : "□";
      ticketMaxBtn.title = hideMonitor ? "Restore split view" : "Maximize Order Ticket";
    }
    if (monitorMaxBtn) {
      monitorMaxBtn.textContent = hideTicket ? "◱" : "□";
      monitorMaxBtn.title = hideTicket ? "Restore split view" : "Maximize Monitor Panel";
    }

    if (fBottom) fBottom.hidden = !isCollapsed;
    if (fTicket) fTicket.hidden = isCollapsed || !hideTicket;
    if (fMonitor) fMonitor.hidden = isCollapsed || !hideMonitor;
    updateBottomDockSummary();
  }

  function initAccountDropdown() {
    const btn = document.getElementById("tx-acct-dropdown-btn");
    const menu = document.getElementById("tx-acct-dropdown-menu");
    if (!btn || !menu) return;

    btn.addEventListener("click", (e) => {
      e.stopPropagation();
      const willOpen = menu.hidden;
      menu.hidden = !willOpen;
      btn.setAttribute("aria-expanded", willOpen ? "true" : "false");
    });

    menu.querySelectorAll(".tx-acct-option").forEach((opt) => {
      opt.addEventListener("click", () => {
        menu.hidden = true;
        btn.setAttribute("aria-expanded", "false");
      });
    });

    document.addEventListener("click", (e) => {
      if (!menu.hidden && !menu.contains(e.target) && !btn.contains(e.target)) {
        menu.hidden = true;
        btn.setAttribute("aria-expanded", "false");
      }
    });
  }

  function initDockResizersAndMinimize() {
    try {
      const saved = JSON.parse(localStorage.getItem(DOCK_STORAGE_KEY) || "null");
      if (saved && typeof saved === "object") {
        Object.assign(state.dock, saved);
      }
    } catch (_err) {
      // ignore corrupted layout state
    }

    const vSplit = document.getElementById("tx-vertical-splitter");
    const hSplit = document.getElementById("tx-horizontal-splitter");
    const minBtn = document.getElementById("tx-bottom-min-btn");
    const fBottom = document.getElementById("tx-floating-bottom-restore");
    const fTicket = document.getElementById("tx-floating-ticket-restore");
    const fMonitor = document.getElementById("tx-floating-monitor-restore");
    const ticketMinBtn = document.getElementById("tx-ticket-min-btn");
    const ticketMaxBtn = document.getElementById("tx-ticket-max-btn");
    const monitorMinBtn = document.getElementById("tx-monitor-min-btn");
    const monitorMaxBtn = document.getElementById("tx-monitor-max-btn");

    if (fBottom) {
      fBottom.addEventListener("click", () => {
        state.dock.minimized = false;
        applyDockLayout();
        saveDockLayout();
      });
    }
    if (fTicket) {
      fTicket.addEventListener("click", () => {
        state.dock.hiddenPane = null;
        state.dock.minimized = false;
        applyDockLayout();
        saveDockLayout();
      });
    }
    if (fMonitor) {
      fMonitor.addEventListener("click", () => {
        state.dock.hiddenPane = null;
        state.dock.minimized = false;
        applyDockLayout();
        saveDockLayout();
      });
    }

    if (minBtn) {
      minBtn.addEventListener("click", () => {
        state.dock.minimized = !state.dock.minimized;
        applyDockLayout();
        saveDockLayout();
      });
    }

    if (ticketMinBtn) {
      ticketMinBtn.addEventListener("click", () => {
        if (state.dock.hiddenPane === "monitor") {
          state.dock.minimized = true;
          state.dock.hiddenPane = null;
        } else {
          state.dock.hiddenPane = "ticket";
        }
        applyDockLayout();
        saveDockLayout();
      });
    }

    if (monitorMinBtn) {
      monitorMinBtn.addEventListener("click", () => {
        if (state.dock.hiddenPane === "ticket") {
          state.dock.minimized = true;
          state.dock.hiddenPane = null;
        } else {
          state.dock.hiddenPane = "monitor";
        }
        applyDockLayout();
        saveDockLayout();
      });
    }

    if (ticketMaxBtn) {
      ticketMaxBtn.addEventListener("click", () => {
        state.dock.minimized = false;
        state.dock.hiddenPane = state.dock.hiddenPane === "monitor" ? null : "monitor";
        applyDockLayout();
        saveDockLayout();
      });
    }

    if (monitorMaxBtn) {
      monitorMaxBtn.addEventListener("click", () => {
        state.dock.minimized = false;
        state.dock.hiddenPane = state.dock.hiddenPane === "ticket" ? null : "ticket";
        applyDockLayout();
        saveDockLayout();
      });
    }

    if (vSplit) {
      vSplit.addEventListener("mousedown", (e) => {
        if (e.target && e.target.closest("button")) return;
        const ws = document.getElementById("tx-trade-workspace");
        if (!ws) return;
        e.preventDefault();
        state.dock.minimized = false;
        document.body.style.cursor = "ns-resize";
        vSplit.classList.add("is-dragging");

        const onMove = (mv) => {
          const wsRect = ws.getBoundingClientRect();
          const targetH = wsRect.bottom - mv.clientY - 3;
          if (targetH < 95) {
            state.dock.minimized = true;
          } else {
            state.dock.minimized = false;
            state.dock.bottomHeightPx = Math.max(140, Math.min(targetH, wsRect.height - 140));
          }
          applyDockLayout();
        };
        const onUp = () => {
          document.body.style.cursor = "";
          vSplit.classList.remove("is-dragging");
          window.removeEventListener("mousemove", onMove);
          window.removeEventListener("mouseup", onUp);
          saveDockLayout();
        };
        window.addEventListener("mousemove", onMove);
        window.addEventListener("mouseup", onUp);
      });
    }

    if (hSplit) {
      hSplit.addEventListener("mousedown", (e) => {
        const bottomSplit = document.getElementById("tx-bottom-split");
        if (!bottomSplit) return;
        e.preventDefault();
        document.body.style.cursor = "ew-resize";
        hSplit.classList.add("is-dragging");

        const onMove = (mv) => {
          const rect = bottomSplit.getBoundingClientRect();
          if (rect.width <= 0) return;
          const offsetLeft = mv.clientX - rect.left;
          if (offsetLeft < 110) {
            state.dock.hiddenPane = "ticket";
            applyDockLayout();
            return;
          }
          if (rect.width - offsetLeft < 110) {
            state.dock.hiddenPane = "monitor";
            applyDockLayout();
            return;
          }
          state.dock.hiddenPane = null;
          const pct = (offsetLeft / rect.width) * 100;
          state.dock.leftWidthPct = Math.max(25, Math.min(75, Math.round(pct)));
          applyDockLayout();
        };
        const onUp = () => {
          document.body.style.cursor = "";
          hSplit.classList.remove("is-dragging");
          window.removeEventListener("mousemove", onMove);
          window.removeEventListener("mouseup", onUp);
          saveDockLayout();
        };
        window.addEventListener("mousemove", onMove);
        window.addEventListener("mouseup", onUp);
      });
    }

    initAccountDropdown();
    window.addEventListener("resize", () => applyDockLayout());
    applyDockLayout();
  }

  // --- 11. Spreadsheet Resizable & Reorderable Columns + Figma Toolbar ---
  const GRID_STORAGE_PREFIX = "hb_grid_v3_";
  const WATCHLIST_COLUMNS = [
    { key: "symbol", label: "Symbol", sticky: true, className: "tx-sticky-col", width: 174 },
    { key: "curve", label: "Curve", width: 92 },
    { key: "ltp", label: "Last Traded", className: "align-right", width: 78 },
    { key: "signal", label: "Signal", id: "col-curve-signal", className: "align-center", width: 98 },
    { key: "last_qty", label: "Last Qty", className: "align-right", width: 68 },
    { key: "pct_open", label: "%Open", className: "align-right", width: 62 },
    { key: "vwap", label: "VWAP", className: "align-right", width: 64 },
    { key: "chg", label: "Chg", className: "align-right", width: 58 },
    { key: "pct_chg", label: "% Chg", className: "align-right", width: 62 },
    { key: "turnover", label: "Turnover", className: "align-right", width: 88 },
    { key: "trades", label: "Trades", className: "align-right", width: 60 },
    { key: "cash_map", label: "Cash Map", className: "align-right", width: 78 },
    { key: "tbq", label: "TBQ", className: "align-right", width: 66 },
    { key: "bid_pct", label: "%Bid", className: "align-right tx-col-bid-pct", width: 66 },
    { key: "bid_qty", label: "Bid Qty", className: "align-right tx-col-bid-qty", width: 68 },
    { key: "taq", label: "TAQ", className: "align-right", width: 66 },
    { key: "offer_pct", label: "%Offer", className: "align-right tx-col-offer-pct", width: 66 },
    { key: "offer_qty", label: "Offer Qty", className: "align-right tx-col-offer-qty", width: 72 },
    { key: "lt_time", label: "L.T. Time", className: "align-right", width: 74 },
    { key: "high_52w", label: "52wk High", className: "align-right", width: 72 },
    { key: "low_52w", label: "52wk Low", className: "align-right", width: 72 },
    { key: "high", label: "High", className: "align-right", width: 60 },
    { key: "low", label: "Low", className: "align-right", width: 60 },
    { key: "settlement", label: "Settlement Type", className: "align-center", width: 98 },
    { key: "category", label: "Symbol Category", className: "align-center", width: 98 },
    { key: "day", label: "Day", className: "align-center", width: 54 },
    { key: "matured_qty", label: "Matured / Qty", id: "col-held-mature", className: "align-right", width: 88 },
    { key: "bought_avg", label: "Bought Avg", className: "align-right", width: 76 },
    { key: "net_profit", label: "Net Profit", id: "col-buy-cap", className: "align-right", width: 106 },
  ];

  const toolbarState = {
    instrumentType: "ALL",
  };

  function readGridPrefs(gridId) {
    try {
      const parsed = JSON.parse(localStorage.getItem(GRID_STORAGE_PREFIX + gridId) || "null");
      if (parsed && typeof parsed === "object") {
        return {
          order: Array.isArray(parsed.order) ? parsed.order : [],
          hidden: Array.isArray(parsed.hidden) ? parsed.hidden : [],
          widths: parsed.widths && typeof parsed.widths === "object" ? parsed.widths : {},
        };
      }
    } catch (_err) {
      // ignore storage errors
    }
    return { order: [], hidden: [], widths: {} };
  }

  function saveGridPrefs(gridId, prefs) {
    try {
      localStorage.setItem(GRID_STORAGE_PREFIX + gridId, JSON.stringify(prefs));
    } catch (_err) {
      // ignore storage errors
    }
  }

  function getWatchlistColumns() {
    const prefs = readGridPrefs("watchlist");
    const byKey = Object.fromEntries(WATCHLIST_COLUMNS.map((colDef) => [colDef.key, colDef]));
    const hiddenSet = new Set(prefs.hidden);
    const orderedKeys = [];
    prefs.order.forEach((k) => {
      if (byKey[k] && !orderedKeys.includes(k)) orderedKeys.push(k);
    });
    WATCHLIST_COLUMNS.forEach((colDef) => {
      if (!orderedKeys.includes(colDef.key)) orderedKeys.push(colDef.key);
    });
    return orderedKeys
      .filter((k) => !hiddenSet.has(k))
      .map((k) => ({ ...byKey[k], savedWidth: prefs.widths[k] || byKey[k].width }));
  }

  function reorderKeysInPrefs(gridId, defaultKeys, fromKey, toKey, placeAfter) {
    const prefs = readGridPrefs(gridId);
    const list = [];
    prefs.order.forEach((k) => {
      if (defaultKeys.includes(k) && !list.includes(k)) list.push(k);
    });
    defaultKeys.forEach((k) => {
      if (!list.includes(k)) list.push(k);
    });
    const fromIdx = list.indexOf(fromKey);
    if (fromIdx === -1 || fromKey === toKey) return;
    list.splice(fromIdx, 1);
    let toIdx = list.indexOf(toKey);
    if (toIdx === -1) {
      list.push(fromKey);
    } else {
      if (placeAfter) toIdx += 1;
      list.splice(toIdx, 0, fromKey);
    }
    prefs.order = list;
    saveGridPrefs(gridId, prefs);
  }

  function attachSpreadsheetHandlers(table, gridId, onReorderCallback) {
    if (!table || !table.tHead || !table.tHead.rows.length) return;
    const headerRow = table.tHead.rows[0];
    const ths = Array.from(headerRow.children);
    const allKeys = ths.map((th, idx) => th.dataset.colKey || `col_${idx}`);
    const prefs = readGridPrefs(gridId);

    // Sync cell widths from saved or default widths
    ths.forEach((th, colIdx) => {
      const key = th.dataset.colKey || `col_${colIdx}`;
      const w = prefs.widths[key];
      if (w) {
        th.style.width = `${w}px`;
        th.style.minWidth = `${w}px`;
      }
      th.draggable = true;
      th.classList.add("tx-col-draggable");

      if (!th.querySelector(".tx-col-resizer")) {
        const resizer = document.createElement("span");
        resizer.className = "tx-col-resizer";
        resizer.title = "Drag to resize column (double-click to reset)";
        resizer.addEventListener("mousedown", (e) => {
          e.preventDefault();
          e.stopPropagation();
          th.draggable = false;
          const startX = e.clientX;
          const startW = th.getBoundingClientRect().width;
          resizer.classList.add("is-resizing");
          document.body.style.cursor = "col-resize";

          const onMove = (mv) => {
            const nextW = Math.max(46, Math.min(420, Math.round(startW + (mv.clientX - startX))));
            th.style.width = `${nextW}px`;
            th.style.minWidth = `${nextW}px`;
            const cur = readGridPrefs(gridId);
            cur.widths[key] = nextW;
            saveGridPrefs(gridId, cur);
          };
          const onUp = () => {
            resizer.classList.remove("is-resizing");
            document.body.style.cursor = "";
            th.draggable = true;
            window.removeEventListener("mousemove", onMove);
            window.removeEventListener("mouseup", onUp);
          };
          window.addEventListener("mousemove", onMove);
          window.addEventListener("mouseup", onUp);
        });
        resizer.addEventListener("dblclick", (e) => {
          e.stopPropagation();
          const cur = readGridPrefs(gridId);
          delete cur.widths[key];
          saveGridPrefs(gridId, cur);
          th.style.width = "";
          th.style.minWidth = "";
        });
        th.appendChild(resizer);
      }

      if (!th.dataset.colDragBound) {
        th.dataset.colDragBound = "1";
        th.addEventListener("dragstart", (e) => {
          if (e.target && e.target.closest && e.target.closest(".tx-col-resizer")) {
            e.preventDefault();
            return;
          }
          table.dataset.draggingColKey = key;
          th.classList.add("is-col-dragging");
          if (e.dataTransfer) {
            e.dataTransfer.effectAllowed = "move";
            e.dataTransfer.setData("text/plain", key);
          }
        });
        th.addEventListener("dragover", (e) => {
          const src = table.dataset.draggingColKey;
          if (!src || src === key) return;
          e.preventDefault();
          const rect = th.getBoundingClientRect();
          const after = (e.clientX - rect.left) > rect.width / 2;
          th.classList.toggle("tx-col-drop-after", after);
          th.classList.toggle("tx-col-drop-before", !after);
        });
        th.addEventListener("dragleave", () => {
          th.classList.remove("tx-col-drop-after", "tx-col-drop-before");
        });
        th.addEventListener("drop", (e) => {
          e.preventDefault();
          const src = table.dataset.draggingColKey;
          const after = th.classList.contains("tx-col-drop-after");
          th.classList.remove("tx-col-drop-after", "tx-col-drop-before");
          if (!src || src === key) return;
          const schemaKeys = gridId === "watchlist" ? WATCHLIST_COLUMNS.map((colDef) => colDef.key) : allKeys;
          reorderKeysInPrefs(gridId, schemaKeys, src, key, after);
          if (typeof onReorderCallback === "function") onReorderCallback();
        });
        th.addEventListener("dragend", () => {
          delete table.dataset.draggingColKey;
          headerRow.querySelectorAll("th").forEach((h) => {
            h.classList.remove("is-col-dragging", "tx-col-drop-after", "tx-col-drop-before");
          });
        });
      }
    });
  }

  function bindWatchlistHeaderSpreadsheet() {
    const table = document.getElementById("watchlist");
    if (!table) return;
    attachSpreadsheetHandlers(table, "watchlist", () => {
      if (typeof window.renderWatchlist === "function") window.renderWatchlist();
    });
  }

  function syncTableSpreadsheet(tableId, gridId) {
    const table = document.getElementById(tableId);
    if (!table || !table.tHead || !table.tHead.rows.length) return;
    const headerRow = table.tHead.rows[0];
    const ths = Array.from(headerRow.children);
    const prefs = readGridPrefs(gridId);
    if (prefs.order.length > 0) {
      const currentMap = new Map();
      ths.forEach((th, idx) => currentMap.set(th.dataset.colKey || `col_${idx}`, idx));
      const targetKeys = [];
      prefs.order.forEach((k) => {
        if (currentMap.has(k) && !targetKeys.includes(k)) targetKeys.push(k);
      });
      ths.forEach((th, idx) => {
        const k = th.dataset.colKey || `col_${idx}`;
        if (!targetKeys.includes(k)) targetKeys.push(k);
      });
      const currentOrder = ths.map((th, idx) => th.dataset.colKey || `col_${idx}`);
      if (JSON.stringify(currentOrder) !== JSON.stringify(targetKeys)) {
        const perm = targetKeys.map((k) => currentMap.get(k));
        const reorderRowCells = (row) => {
          const cells = Array.from(row.children);
          if (cells.length !== perm.length) return;
          const reordered = perm.map((oldIdx) => cells[oldIdx]);
          row.replaceChildren(...reordered);
        };
        reorderRowCells(headerRow);
        Array.from(table.tBodies).forEach((tb) => {
          Array.from(tb.rows).forEach(reorderRowCells);
        });
        if (table.tFoot) {
          Array.from(table.tFoot.rows).forEach(reorderRowCells);
        }
      }
    }
    attachSpreadsheetHandlers(table, gridId, () => syncTableSpreadsheet(tableId, gridId));
  }

  function renderColumnsMenu() {
    const menu = document.getElementById("tx-mw-columns-menu");
    if (!menu) return;
    const prefs = readGridPrefs("watchlist");
    const hiddenSet = new Set(prefs.hidden);
    menu.textContent = "";

    const titleRow = document.createElement("div");
    titleRow.className = "tx-cols-menu-head";
    titleRow.innerHTML = "<strong>Market Watch Columns</strong>";
    const resetBtn = document.createElement("button");
    resetBtn.type = "button";
    resetBtn.className = "tx-cols-reset-btn";
    resetBtn.textContent = "Reset Default";
    resetBtn.addEventListener("click", () => {
      saveGridPrefs("watchlist", { order: [], hidden: [], widths: {} });
      renderColumnsMenu();
      if (typeof window.renderWatchlist === "function") window.renderWatchlist();
    });
    titleRow.appendChild(resetBtn);
    menu.appendChild(titleRow);

    const list = document.createElement("div");
    list.className = "tx-cols-menu-list";
    WATCHLIST_COLUMNS.forEach((col) => {
      const lbl = document.createElement("label");
      lbl.className = "tx-cols-menu-item";
      const cb = document.createElement("input");
      cb.type = "checkbox";
      cb.checked = !hiddenSet.has(col.key);
      if (col.key === "symbol") cb.disabled = true;
      cb.addEventListener("change", () => {
        const next = readGridPrefs("watchlist");
        const set = new Set(next.hidden);
        if (cb.checked) set.delete(col.key);
        else set.add(col.key);
        next.hidden = Array.from(set);
        saveGridPrefs("watchlist", next);
        if (typeof window.renderWatchlist === "function") window.renderWatchlist();
      });
      const txt = document.createElement("span");
      txt.textContent = col.label;
      lbl.append(cb, txt);
      list.appendChild(lbl);
    });
    menu.appendChild(list);
  }

  function initWatchlistToolbar() {
    document.querySelectorAll("#tx-mw-inst-pills .tx-mw-inst-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll("#tx-mw-inst-pills .tx-mw-inst-btn").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        toolbarState.instrumentType = btn.dataset.inst || "ALL";
        if (typeof window.renderWatchlist === "function") window.renderWatchlist();
      });
    });

    ["tx-mw-board-select", "tx-mw-sector-select", "tx-mw-settlement-select", "filter-today-traded"].forEach((id) => {
      const el = document.getElementById(id);
      if (el) {
        el.addEventListener("change", () => {
          if (typeof window.renderWatchlist === "function") window.renderWatchlist();
        });
      }
    });

    const moreBtn = document.getElementById("tx-mw-more-cols-btn");
    const menu = document.getElementById("tx-mw-columns-menu");
    if (moreBtn && menu) {
      moreBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        if (menu.hidden) {
          renderColumnsMenu();
          menu.hidden = false;
        } else {
          menu.hidden = true;
        }
      });
      document.addEventListener("click", (e) => {
        if (!menu.hidden && !menu.contains(e.target) && e.target !== moreBtn) {
          menu.hidden = true;
        }
      });
    }
  }

  function getWatchlistToolbarState() {
    return {
      instrumentType: toolbarState.instrumentType,
      board: document.getElementById("tx-mw-board-select")?.value || "MAIN",
      sector: document.getElementById("tx-mw-sector-select")?.value || "ALL",
      settlement: document.getElementById("tx-mw-settlement-select")?.value || "ALL",
      todayTradedOnly: Boolean(document.getElementById("filter-today-traded")?.checked),
    };
  }

  // --- 12. Initialization & Event Binding ---
  function init() {
    initDockResizersAndMinimize();
    initWatchlistToolbar();

    // Nav Tabs
    document.querySelectorAll(".tx-nav-tab").forEach((tab) => {
      tab.addEventListener("click", () => switchNavView(tab.dataset.txView));
    });

    // Monitor Tabs
    document.querySelectorAll(".tx-mon-tab").forEach((tab) => {
      tab.addEventListener("click", () => switchMonPane(tab.dataset.monPane));
    });

    // Buy/Sell Toggles
    const buyBtn = document.getElementById("tx-side-buy-btn");
    const sellBtn = document.getElementById("tx-side-sell-btn");
    if (buyBtn) buyBtn.addEventListener("click", () => setOrderSide("BUY"));
    if (sellBtn) sellBtn.addEventListener("click", () => setOrderSide("SELL"));

    // Inputs live calculation
    const qtyInput = document.getElementById("tx-order-qty");
    const priceInput = document.getElementById("tx-order-price");
    if (qtyInput) qtyInput.addEventListener("input", updateOrderTicketCalculations);
    if (priceInput) priceInput.addEventListener("input", updateOrderTicketCalculations);

    // Price step buttons
    const upBtn = document.getElementById("tx-price-up");
    const downBtn = document.getElementById("tx-price-down");
    if (upBtn) {
      upBtn.addEventListener("click", () => {
        const p = parseFloat(priceInput.value) || 0;
        priceInput.value = (p + 0.10).toFixed(2);
        updateOrderTicketCalculations();
      });
    }
    if (downBtn) {
      downBtn.addEventListener("click", () => {
        const p = parseFloat(priceInput.value) || 0;
        priceInput.value = Math.max(0.10, p - 0.10).toFixed(2);
        updateOrderTicketCalculations();
      });
    }

    // Reset button
    const resetBtn = document.getElementById("tx-order-reset-btn");
    if (resetBtn) {
      resetBtn.addEventListener("click", () => {
        if (qtyInput) qtyInput.value = "10";
        selectSymbolForTicket(state.selectedSymbol);
      });
    }

    // Submit order button (Step 1)
    const submitBtn = document.getElementById("tx-order-submit-btn");
    if (submitBtn) submitBtn.addEventListener("click", submitOrderPreview);

    // Confirm Modal actions (Step 2)
    const confirmBtn = document.getElementById("tx-confirm-submit-btn");
    const cancelModalBtn = document.getElementById("tx-confirm-cancel-btn");
    const modal = document.getElementById("tx-confirm-order-modal");

    if (confirmBtn) confirmBtn.addEventListener("click", executeConfirmedOrder);
    if (cancelModalBtn && modal) {
      cancelModalBtn.addEventListener("click", () => modal.close());
    }

    // Filter checkboxes in Market Watch
    const hideZSpot = document.getElementById("filter-hide-z-spot");
    const heldOnly = document.getElementById("filter-held-only");
    if (hideZSpot && typeof window.renderWatchlist === "function") {
      hideZSpot.addEventListener("change", () => window.renderWatchlist());
    }
    if (heldOnly && typeof window.renderWatchlist === "function") {
      heldOnly.addEventListener("change", () => window.renderWatchlist());
    }

    // Passive Spy pill button navigates to Settings feed card
    const spyBtn = document.getElementById("tx-passive-spy-btn");
    if (spyBtn) {
      spyBtn.addEventListener("click", () => {
        switchNavView("settings");
        setTimeout(() => {
          const card = document.getElementById("tx-feed-status-card");
          if (card) card.scrollIntoView({ behavior: "smooth", block: "start" });
        }, 50);
      });
    }

    const attachBtn = document.getElementById("tx-bridge-attach-btn");
    const detachBtn = document.getElementById("tx-bridge-detach-btn");
    if (attachBtn) attachBtn.addEventListener("click", () => controlBridge("attach"));
    if (detachBtn) detachBtn.addEventListener("click", () => controlBridge("detach"));

    // Quick-qty buttons (25%, 50%, 100%)
    document.querySelectorAll(".tx-quick-qty-strip button[data-pct]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const pct = parseInt(btn.dataset.pct, 10) || 100;
        let baseQty = 10;
        let company = null;
        const comps = state.lastSnapshot?.companies || window.state?.snapshot?.companies || [];
        if (comps && comps.length > 0) {
          company = comps.find((c) => c.symbol === state.selectedSymbol);
        }
        if (state.selectedSide === "SELL") {
          const mature = (company && (company.mature_shares ?? company.mature_qty)) || (company && company.holding_qty) || 0;
          baseQty = Math.max(1, Math.round((mature * pct) / 100));
        } else {
          const bp = (state.lastSnapshot && (state.lastSnapshot.buying_power_bdt || (state.lastSnapshot.metrics && state.lastSnapshot.metrics.available_cash))) ||
            (window.state && window.state.snapshot && (window.state.snapshot.buying_power_bdt || (window.state.snapshot.metrics && window.state.snapshot.metrics.available_cash))) || 10000;
          const p = parseFloat(priceInput?.value) || (company && (company.last_price ?? company.price)) || 17.50;
          if (p > 0) {
            const maxShares = Math.floor(bp / p);
            baseQty = Math.max(1, Math.floor((maxShares * pct) / 100));
          }
        }
        if (qtyInput) {
          qtyInput.value = String(baseQty);
          updateOrderTicketCalculations();
        }
      });
    });

    // Initial load of orders, feed status & depth table auto-population
    loadOrders();
    loadFeedStatus();
    selectSymbolForTicket(state.selectedSymbol || "BANKASIA");

    // Checkpoint 1 & 2: Sync 30d Curves & Analyze & Decide
    const analyzeDecideBtn = document.getElementById("tx-analyze-decide-btn");
    const syncHistoryBtn = document.getElementById("tx-sync-history-btn");
    const decSyncBtn = document.getElementById("tx-decisions-sync-btn");
    const decRefreshBtn = document.getElementById("tx-decisions-refresh-btn");

    if (analyzeDecideBtn) {
      analyzeDecideBtn.addEventListener("click", () => runDecisionRecalculation(analyzeDecideBtn));
    }
    if (syncHistoryBtn) {
      syncHistoryBtn.addEventListener("click", () => sync30dCurves(syncHistoryBtn));
    }
    if (decSyncBtn) {
      decSyncBtn.addEventListener("click", () => sync30dCurves(decSyncBtn));
    }
    if (decRefreshBtn) {
      decRefreshBtn.addEventListener("click", () => loadDecisions());
    }
    bindTopStocksAndChart();

    // Auto poll orders, feed status, and live decisions when active
    setInterval(loadOrders, 10000);
    setInterval(loadFeedStatus, 10000);
    setInterval(() => {
      if (state.activeNavView === "decisions") {
        loadDecisions(true);
      }
    }, 10000);
    // Background auto-sync 30d curves once per page load so operator doesn't have to click manually
    setTimeout(() => {
      if (!state._autoSyncTried) {
        state._autoSyncTried = true;
        sync30dCurves(document.getElementById("tx-sync-history-btn"), true);
      }
    }, 2000);
  }

  function updateCurveButtonLabel(count, isSyncing = false) {
    const lblEl = document.getElementById("tx-sync-curve-label");
    if (lblEl) {
      lblEl.textContent = isSyncing ? "Syncing…" : count > 0 ? `Curve ${count}` : "Curve";
    }
    const decBtn = document.getElementById("tx-decisions-sync-btn");
    if (decBtn) {
      decBtn.textContent = isSyncing ? "Syncing…" : count > 0 ? `Curve ${count}` : "Sync 30d Curves";
    }
  }

  async function sync30dCurves(btn, silent = false) {
    if (state._syncInFlight) return;
    state._syncInFlight = true;
    const prevLbl = document.getElementById("tx-sync-curve-label")?.textContent || "Curve";
    if (btn) btn.disabled = true;
    updateCurveButtonLabel(0, true);
    try {
      const res = await fetch("/api/tradexpress/sync-history", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ sessions: 30 }),
      });
      const data = await res.json();
      if (res.ok && data.ok) {
        updateCurveButtonLabel(data.synced_count || 0, false);
        if (!silent && typeof window.notify === "function") {
          window.notify(`Synced ${data.synced_count || 0} real 30-day DSE curves.`, false);
        }
        if (typeof window.refreshSnapshot === "function") {
          window.refreshSnapshot();
        }
        if (state.activeNavView === "decisions") {
          loadDecisions(true);
        }
      } else {
        const lblEl = document.getElementById("tx-sync-curve-label");
        if (lblEl) lblEl.textContent = prevLbl;
        if (!silent && typeof window.notify === "function") {
          window.notify(`Curve sync failed: ${data.detail || res.statusText}`, true);
        }
      }
    } catch (err) {
      const lblEl = document.getElementById("tx-sync-curve-label");
      if (lblEl) lblEl.textContent = prevLbl;
      if (!silent && typeof window.notify === "function") {
        window.notify(`Curve sync error: ${err.message}`, true);
      }
    } finally {
      state._syncInFlight = false;
      if (btn) btn.disabled = false;
    }
  }

  async function runDecisionRecalculation(btn) {
    if (state._decisionCalcInFlight) return;
    state._decisionCalcInFlight = true;
    const origHtml = btn ? btn.innerHTML : "";
    if (btn) {
      btn.disabled = true;
      btn.classList.add("is-busy");
      const txtNode = Array.from(btn.childNodes).find((n) => n.nodeType === 3 && n.textContent.trim());
      if (txtNode) txtNode.textContent = " Calculating…";
    }
    try {
      const res = await fetch("/api/tradexpress/decisions/analyze", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ sync_history: false }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || res.statusText || "Calculation failed");
      if (typeof window.refreshSnapshot === "function") {
        await window.refreshSnapshot();
      }
      await loadDecisions(true);
      const summary = data.data_truth_summary || {};
      const buys = summary.buy_ideas_count ?? 0;
      const sells = summary.sell_ideas_count ?? 0;
      const verified = summary.verified_curves_count ?? 0;
      if (typeof window.notify === "function") {
        window.notify(`Decision recalculated: ${buys} Buy, ${sells} Sell across ${verified} verified curves.`, false);
      }
    } catch (err) {
      if (typeof window.notify === "function") {
        window.notify(`Decision calculation failed: ${err.message}`, true);
      }
    } finally {
      state._decisionCalcInFlight = false;
      if (btn) {
        btn.disabled = false;
        btn.classList.remove("is-busy");
        if (origHtml) btn.innerHTML = origHtml;
      }
    }
  }

  async function loadDecisions(silent = false) {
    const tbody = document.getElementById("tx-decisions-tbody");
    if (tbody && !silent) {
      tbody.innerHTML = '<tr><td colspan="11" class="loading-cell">Analyzing real TradeXpress quotes and 30d DSE curves…</td></tr>';
    }
    try {
      const res = await fetch("/api/tradexpress/decisions");
      if (!res.ok) throw new Error(res.statusText || "Failed to load decisions");
      const data = await res.json();
      const summary = data.data_truth_summary || {};
      setText("tx-dec-live-quotes", String(summary.live_quotes_count ?? 0));
      setText("tx-dec-verified-curves", String(summary.verified_curves_count ?? 0));
      setText("tx-dec-h9210-bp", formatMoney(summary.real_h9210_bp ?? 0));
      setText("tx-dec-buy-count", String(summary.buy_ideas_count ?? 0));
      setText("tx-dec-sell-count", String(summary.sell_ideas_count ?? 0));

      const rows = data.all_decisions || [];
      if (!tbody) return;
      if (!rows.length) {
        tbody.innerHTML = '<tr><td colspan="11" class="loading-cell">No watchlist or held symbols found.</td></tr>';
        return;
      }

      tbody.innerHTML = rows.map((r) => {
        const badgeClass =
          r.action === "BUY_CANDIDATE" ? "positive" :
            r.action === "SELL_CANDIDATE" ? "negative" :
              r.action === "BLOCKED" ? "negative" : "muted";
        const srText = (r.support > 0 && r.resistance > 0) ? `${Number(r.support).toFixed(2)} – ${Number(r.resistance).toFixed(2)}` : "—";
        const upsideText = r.history_verified ? `${r.est_net_upside_pct >= 0 ? "+" : ""}${Number(r.est_net_upside_pct).toFixed(2)}%` : "—";
        const bidOfferText = `${Number(r.bid || 0).toFixed(2)} / ${Number(r.offer || 0).toFixed(2)}`;
        const qtyText = r.action === "SELL_CANDIDATE" ? `${r.mature_qty || 0} sell` : `${r.affordable_qty_h9210 || 0}`;
        const overBudgetBadge = (r.action === "BUY_CANDIDATE" && (r.affordable === false || (r.affordable_qty_h9210 || 0) === 0))
          ? ' <span class="tx-dec-badge muted" title="Exceeds real H9210 Buying Power">Over Budget (Qty 0)</span>'
          : "";
        return `
          <tr data-dec-symbol="${r.symbol}">
            <td><strong>${r.symbol}</strong> <span class="muted small">(${r.category}/${r.settlement_type})</span></td>
            <td>${r.tier}</td>
            <td><span class="tx-dec-badge ${badgeClass}">${r.action}</span>${overBudgetBadge}</td>
            <td class="align-right tabular-nums">${Number(r.ltp || 0).toFixed(2)}</td>
            <td class="align-right tabular-nums">${bidOfferText}</td>
            <td class="align-right tabular-nums"><strong>${Number(r.suggested_limit_price || 0).toFixed(2)}</strong></td>
            <td class="align-right tabular-nums">${srText}</td>
            <td class="align-right tabular-nums ${r.est_net_upside_pct > 0 ? "positive" : "muted"}">${upsideText}</td>
            <td class="align-right tabular-nums">${qtyText}</td>
            <td class="tx-dec-reason">${r.reason || ""}</td>
            <td class="align-center tx-dec-row-actions">
              <button type="button" class="button tiny secondary tx-dec-load-btn" data-sym="${r.symbol}" data-action="${r.action}" data-price="${r.suggested_limit_price}">Load in Ticket</button>
              <button type="button" class="button tiny primary tx-dec-hermes-btn" data-sym="${r.symbol}" data-action="${r.action}" data-price="${r.suggested_limit_price}" data-upside="${r.est_net_upside_pct}" data-sr="${srText}">Ask Hermes</button>
            </td>
          </tr>
        `;
      }).join("");

      tbody.querySelectorAll(".tx-dec-load-btn").forEach((b) => {
        b.addEventListener("click", () => {
          const sym = b.dataset.sym;
          const act = b.dataset.action;
          const pr = b.dataset.price;
          switchNavView("trade");
          selectSymbolForTicket(sym);
          setOrderSide(act === "SELL_CANDIDATE" ? "SELL" : "BUY");
          const pInp = document.getElementById("tx-order-price");
          if (pInp && Number(pr) > 0) {
            pInp.value = Number(pr).toFixed(2);
            updateOrderTicketCalculations();
          }
        });
      });

      tbody.querySelectorAll(".tx-dec-hermes-btn").forEach((b) => {
        b.addEventListener("click", () => {
          const sym = b.dataset.sym;
          const act = b.dataset.action;
          const pr = b.dataset.price;
          const up = b.dataset.upside;
          const sr = b.dataset.sr;
          const prompt = `Check ${sym} (${act}) at Limit ৳${pr} (Support-Resist ${sr}, Est Net Upside ${up}%). Use hb_analyze_market and our GSC/L1/L2 + Strict No-Loss rules to advise in Banglish: should I place this order manually on TradeXpress today?`;
          const chatTab = document.getElementById("tab-hermes-chat");
          if (chatTab) chatTab.click();
          const chatInput = document.getElementById("chat-input");
          const chatForm = document.getElementById("chat-form");
          if (chatInput) {
            chatInput.value = prompt;
            chatInput.focus();
            if (chatForm) {
              chatForm.dispatchEvent(new Event("submit", { cancelable: true, bubbles: true }));
            }
          }
        });
      });
    } catch (err) {
      if (tbody) {
        tbody.innerHTML = `<tr><td colspan="11" class="negative">Error loading decisions: ${err.message}</td></tr>`;
      }
    }
  }

  function bindTopStocksAndChart() {
    document.querySelectorAll("[data-gainer-mode]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.gainerMode = btn.dataset.gainerMode || "pct";
        document.querySelectorAll("[data-gainer-mode]").forEach((b) =>
          b.classList.toggle("active", b === btn)
        );
        renderTopStocksView();
      });
    });

    document.querySelectorAll("[data-loser-mode]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.loserMode = btn.dataset.loserMode || "pct";
        document.querySelectorAll("[data-loser-mode]").forEach((b) =>
          b.classList.toggle("active", b === btn)
        );
        renderTopStocksView();
      });
    });

    const chartSel = document.getElementById("tx-chart-symbol-select");
    if (chartSel) {
      chartSel.addEventListener("change", () => {
        state.chartSymbol = chartSel.value;
        renderChartView();
      });
    }

    const chartTradeBtn = document.getElementById("tx-chart-trade-btn");
    if (chartTradeBtn) {
      chartTradeBtn.addEventListener("click", () => {
        const sym = state.chartSymbol || state.selectedSymbol;
        if (sym) selectSymbolForTicket(sym);
        switchNavView("trade");
      });
    }

    const bannerSettingsBtn = document.getElementById("tx-banner-settings-btn");
    if (bannerSettingsBtn) {
      bannerSettingsBtn.addEventListener("click", () => switchNavView("settings"));
    }

    const bannerFsBtn = document.getElementById("tx-banner-fullscreen-btn");
    if (bannerFsBtn) {
      bannerFsBtn.addEventListener("click", () => {
        if (!document.fullscreenElement) {
          document.documentElement.requestFullscreen?.().catch(() => { });
        } else {
          document.exitFullscreen?.().catch(() => { });
        }
      });
    }

    const bannerKillBtn = document.getElementById("tx-banner-kill-btn");
    if (bannerKillBtn) {
      bannerKillBtn.addEventListener("click", () => {
        const compatKill = document.getElementById("topbar-kill-btn");
        if (compatKill) compatKill.click();
      });
    }
  }

  function renderTopStocksView() {
    const snap = state.lastSnapshot || {};
    const companies = Array.isArray(snap.companies) ? snap.companies : [];
    const activeRows = companies.filter((c) => Number(c.ltp || c.last_price || 0) > 0);

    const fmtNum = (n, dec = 2) => Number(n || 0).toFixed(dec);
    const fmtInt = (n) => formatPlainInt(n);
    const getChgPct = (c) => Number(c.day_change_pct ?? c.change_pct ?? c.pct_change ?? c.curve?.day_change_pct ?? 0);
    const getChgAbs = (c) => Number(c.day_change ?? c.change ?? c.curve?.change ?? 0);

    const renderBoardRows = (tbodyId, rows, colsFn, emptyCols) => {
      const tbody = document.getElementById(tbodyId);
      if (!tbody) return;
      if (!rows.length) {
        tbody.innerHTML = `<tr><td colspan="${emptyCols}" class="loading-cell">Waiting for DSE market quotes…</td></tr>`;
        return;
      }
      tbody.innerHTML = rows
        .map((c) => {
          const chgPct = getChgPct(c);
          const cls = chgPct > 0 ? "positive" : chgPct < 0 ? "negative" : "";
          const cat = c.market_category || c.category || "A";
          return `<tr class="tx-leader-row" data-sym="${c.symbol}">
            <td><span class="tx-leader-sym">${toTradeXpressSymbol(c.symbol)}</span></td>
            <td><span class="tx-cat-mini">${cat}</span></td>
            ${colsFn(c, cls)}
          </tr>`;
        })
        .join("");
      tbody.querySelectorAll("tr[data-sym]").forEach((tr) => {
        tr.addEventListener("click", () => {
          const sym = tr.dataset.sym;
          if (sym) {
            selectSymbolForTicket(sym);
            state.chartSymbol = sym;
            switchNavView("trade");
          }
        });
      });
    };

    const gainers = [...activeRows]
      .filter((c) => (state.gainerMode === "chg" ? getChgAbs(c) : getChgPct(c)) > 0)
      .sort((a, b) =>
        state.gainerMode === "chg"
          ? getChgAbs(b) - getChgAbs(a)
          : getChgPct(b) - getChgPct(a)
      )
      .slice(0, 10);

    const losers = [...activeRows]
      .filter((c) => (state.loserMode === "chg" ? getChgAbs(c) : getChgPct(c)) < 0)
      .sort((a, b) =>
        state.loserMode === "chg"
          ? getChgAbs(a) - getChgAbs(b)
          : getChgPct(a) - getChgPct(b)
      )
      .slice(0, 10);

    const byVol = [...activeRows]
      .filter((c) => Number(c.volume || 0) > 0)
      .sort((a, b) => Number(b.volume || 0) - Number(a.volume || 0))
      .slice(0, 10);

    const byTrades = [...activeRows]
      .filter((c) => Number(c.trades || 0) > 0)
      .sort((a, b) => Number(b.trades || 0) - Number(a.trades || 0))
      .slice(0, 10);

    const byTurnover = [...activeRows]
      .filter((c) => Number(c.value_bdt ?? c.turnover ?? 0) > 0)
      .sort((a, b) => Number(b.value_bdt ?? b.turnover ?? 0) - Number(a.value_bdt ?? a.turnover ?? 0))
      .slice(0, 10);

    const fullCols = (c, cls) => `
      <td class="align-right tabular-nums">${fmtNum(c.ltp || c.last_price)}</td>
      <td class="align-right tabular-nums ${cls}">${getChgAbs(c) > 0 ? "+" : ""}${fmtNum(getChgAbs(c))}</td>
      <td class="align-right tabular-nums ${cls}">${getChgPct(c) > 0 ? "+" : ""}${fmtNum(getChgPct(c))}%</td>
      <td class="align-right tabular-nums">${fmtInt(c.volume)}</td>
      <td class="align-right tabular-nums">${fmtInt(c.trades)}</td>
      <td class="align-right tabular-nums">${fmtInt(c.value_bdt ?? c.turnover ?? 0)}</td>
    `;

    renderBoardRows("tx-top-gainers-body", gainers, fullCols, 8);
    renderBoardRows("tx-top-losers-body", losers, fullCols, 8);
    renderBoardRows(
      "tx-active-vol-body",
      byVol,
      (c, cls) => `
        <td class="align-right tabular-nums">${fmtNum(c.ltp || c.last_price)}</td>
        <td class="align-right tabular-nums ${cls}">${fmtNum(getChgAbs(c))}</td>
        <td class="align-right tabular-nums ${cls}">${fmtNum(getChgPct(c))}%</td>
        <td class="align-right tabular-nums"><strong>${fmtInt(c.volume)}</strong></td>
      `,
      6
    );
    renderBoardRows(
      "tx-active-trades-body",
      byTrades,
      (c, cls) => `
        <td class="align-right tabular-nums">${fmtNum(c.ltp || c.last_price)}</td>
        <td class="align-right tabular-nums ${cls}">${fmtNum(getChgAbs(c))}</td>
        <td class="align-right tabular-nums ${cls}">${fmtNum(getChgPct(c))}%</td>
        <td class="align-right tabular-nums"><strong>${fmtInt(c.trades)}</strong></td>
      `,
      6
    );
    renderBoardRows(
      "tx-active-turnover-body",
      byTurnover,
      (c, cls) => `
        <td class="align-right tabular-nums">${fmtNum(c.ltp || c.last_price)}</td>
        <td class="align-right tabular-nums ${cls}">${fmtNum(getChgAbs(c))}</td>
        <td class="align-right tabular-nums ${cls}">${fmtNum(getChgPct(c))}%</td>
        <td class="align-right tabular-nums"><strong>${fmtInt(c.value_bdt ?? c.turnover ?? 0)}</strong></td>
      `,
      6
    );
  }

  function renderChartView() {
    const snap = state.lastSnapshot || {};
    const companies = Array.isArray(snap.companies) ? snap.companies : [];
    const selEl = document.getElementById("tx-chart-symbol-select");
    const hostEl = document.getElementById("tx-chart-svg-host");
    if (!selEl || !hostEl) return;

    if (!companies.length) {
      hostEl.innerHTML = `<div class="loading-cell">Waiting for TradeXpress market quotes…</div>`;
      return;
    }

    const extractCurvePts = (c) => {
      const src =
        Array.isArray(c?.sparkline_points) && c.sparkline_points.length >= 2
          ? c.sparkline_points
          : Array.isArray(c?.history) && c.history.length >= 2
            ? c.history
            : [];
      return src
        .map((p) => Number(p && typeof p === "object" ? (p.close ?? p.price ?? p.value ?? p.ltp) : p))
        .filter((v) => Number.isFinite(v) && v > 0);
    };

    const sorted = [...companies].sort((a, b) => {
      const aPts = extractCurvePts(a).length;
      const bPts = extractCurvePts(b).length;
      if (bPts !== aPts) return bPts - aPts;
      return String(a.symbol).localeCompare(String(b.symbol));
    });

    const targetSym =
      state.chartSymbol && sorted.some((c) => c.symbol === state.chartSymbol)
        ? state.chartSymbol
        : sorted.some((c) => c.symbol === state.selectedSymbol)
          ? state.selectedSymbol
          : sorted[0].symbol;
    state.chartSymbol = targetSym;

    selEl.innerHTML = sorted
      .map((c) => {
        const ptsLen = extractCurvePts(c).length || (c.history_days || 0);
        const tag = ptsLen >= 7 ? ` (${ptsLen}d)` : "";
        return `<option value="${c.symbol}"${c.symbol === targetSym ? " selected" : ""}>${toTradeXpressSymbol(c.symbol)}${tag}</option>`;
      })
      .join("");

    const company = sorted.find((c) => c.symbol === targetSym) || sorted[0];
    const ltp = Number(company.ltp || company.last_price || 0);
    const chg = Number(company.day_change ?? company.change ?? company.curve?.change ?? 0);
    const chgPct = Number(company.day_change_pct ?? company.change_pct ?? company.curve?.day_change_pct ?? 0);

    setText("tx-chart-ltp", ltp > 0 ? `৳${ltp.toFixed(2)}` : "—");
    const chgEl = document.getElementById("tx-chart-chg");
    if (chgEl) {
      chgEl.textContent = `${chg >= 0 ? "+" : ""}${chg.toFixed(2)} (${chgPct >= 0 ? "+" : ""}${chgPct.toFixed(2)}%)`;
      chgEl.className = `tx-chart-chg tabular-nums ${chgPct > 0 ? "positive" : chgPct < 0 ? "negative" : ""}`;
    }

    const sigSlot = document.getElementById("tx-chart-signal-slot");
    if (sigSlot) {
      sigSlot.innerHTML = "";
      if (typeof window.badge === "function" && company.curve?.signal) {
        sigSlot.appendChild(window.badge(company.curve.signal));
      } else {
        const s = company.curve?.signal || "NO_DATA";
        sigSlot.innerHTML = `<span class="signal-badge tone-neutral">${s.replaceAll("_", " ")}</span>`;
      }
    }

    const rawPts = extractCurvePts(company);

    setText("tx-chart-curve-meta", rawPts.length >= 2 ? `${rawPts.length}-Session Real Curve` : "Intraday Quote Only (Sync Curve for 30d)");

    const pts = rawPts.length >= 2 ? rawPts : (ltp > 0 ? [ltp, ltp] : []);
    const sortedVals = [...pts].sort((a, b) => a - b);
    const q = (p) => {
      if (!sortedVals.length) return 0;
      const idx = Math.min(sortedVals.length - 1, Math.max(0, Math.round((sortedVals.length - 1) * p)));
      return sortedVals[idx];
    };
    const low30 = sortedVals.length ? sortedVals[0] : (company.curve?.low || ltp);
    const high30 = sortedVals.length ? sortedVals[sortedVals.length - 1] : (company.curve?.high || ltp);
    const buyCeil = q(0.35) || low30;
    const sellTarget = q(0.80) || high30;
    const netRoom = ltp > 0 && sellTarget > 0 ? ((sellTarget / ltp) - 1 - 0.01) * 100 : 0;

    setText("tx-cs-ltp", ltp > 0 ? `৳${ltp.toFixed(2)}` : "—");
    setText("tx-cs-range", low30 > 0 ? `৳${low30.toFixed(2)} – ৳${high30.toFixed(2)}` : "—");
    setText("tx-cs-buy", buyCeil > 0 ? `৳${buyCeil.toFixed(2)}` : "—");
    setText("tx-cs-sell", sellTarget > 0 ? `৳${sellTarget.toFixed(2)}` : "—");
    setText("tx-cs-room", ltp > 0 && rawPts.length >= 2 ? `${netRoom >= 0 ? "+" : ""}${netRoom.toFixed(2)}%` : "—");
    setText("tx-cs-tier", company.watchlist_category || "UNASSIGNED");
    setText("tx-cs-cat", `${company.market_category || "A"} / ${company.settlement_type || "PUBLIC"}`);

    if (!pts.length) {
      hostEl.innerHTML = `<div class="loading-cell">No live price points available for ${company.symbol} yet.</div>`;
      return;
    }

    const W = 760;
    const H = 290;
    const padL = 48;
    const padR = 16;
    const padT = 18;
    const padB = 28;
    const plotW = W - padL - padR;
    const plotH = H - padT - padB;

    const minV = Math.min(...pts, buyCeil || pts[0]) * 0.985;
    const maxV = Math.max(...pts, sellTarget || pts[0]) * 1.015;
    const span = Math.max(0.05, maxV - minV);
    const xOf = (i) => padL + (pts.length === 1 ? plotW / 2 : (i / (pts.length - 1)) * plotW);
    const yOf = (v) => padT + ((maxV - v) / span) * plotH;

    const p15 = q(0.15) || minV;
    const p40 = q(0.40) || buyCeil;
    const p75 = q(0.75) || sellTarget;
    const p95 = q(0.95) || high30;

    const buyTop = yOf(Math.max(p15, p40));
    const buyBot = yOf(Math.min(p15, p40));
    const sellTop = yOf(Math.max(p75, p95));
    const sellBot = yOf(Math.min(p75, p95));

    const linePts = pts.map((v, i) => `${xOf(i).toFixed(1)},${yOf(v).toFixed(1)}`).join(" ");
    const areaPts = `${xOf(0).toFixed(1)},${(padT + plotH).toFixed(1)} ${linePts} ${xOf(pts.length - 1).toFixed(1)},${(padT + plotH).toFixed(1)}`;

    let gridLines = "";
    for (let g = 0; g <= 4; g += 1) {
      const val = minV + (span * g) / 4;
      const y = yOf(val);
      gridLines += `<line x1="${padL}" y1="${y.toFixed(1)}" x2="${W - padR}" y2="${y.toFixed(1)}" stroke="#e2e8f0" stroke-dasharray="3 3"/>`;
      gridLines += `<text x="${padL - 6}" y="${(y + 3).toFixed(1)}" text-anchor="end" font-size="10" fill="#64748b">${val.toFixed(1)}</text>`;
    }

    const dots = pts
      .map(
        (v, i) =>
          `<circle class="tx-chart-dot" data-idx="${i}" data-val="${v.toFixed(2)}" cx="${xOf(i).toFixed(1)}" cy="${yOf(v).toFixed(1)}" r="3.5" fill="#0b4a3c" stroke="#ffffff" stroke-width="1.2"><title>Session ${i + 1}: ৳${v.toFixed(2)}</title></circle>`
      )
      .join("");

    hostEl.innerHTML = `
      <svg viewBox="0 0 ${W} ${H}" class="tx-tech-chart-svg" role="img" aria-label="${company.symbol} 30-day technical price curve">
        ${gridLines}
        <rect x="${padL}" y="${sellTop.toFixed(1)}" width="${plotW}" height="${Math.max(4, sellBot - sellTop).toFixed(1)}" fill="rgba(5, 150, 105, 0.13)"/>
        <rect x="${padL}" y="${buyTop.toFixed(1)}" width="${plotW}" height="${Math.max(4, buyBot - buyTop).toFixed(1)}" fill="rgba(234, 88, 12, 0.13)"/>
        <line x1="${padL}" y1="${yOf(buyCeil).toFixed(1)}" x2="${W - padR}" y2="${yOf(buyCeil).toFixed(1)}" stroke="#ea580c" stroke-width="1.1" stroke-dasharray="4 3"/>
        <line x1="${padL}" y1="${yOf(sellTarget).toFixed(1)}" x2="${W - padR}" y2="${yOf(sellTarget).toFixed(1)}" stroke="#059669" stroke-width="1.1" stroke-dasharray="4 3"/>
        <polygon points="${areaPts}" fill="rgba(11, 74, 60, 0.09)"/>
        <polyline points="${linePts}" fill="none" stroke="#0b4a3c" stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round"/>
        ${dots}
        <text x="${padL}" y="${H - 8}" font-size="10" fill="#64748b">Start (T-${Math.max(1, pts.length - 1)})</text>
        <text x="${W - padR}" y="${H - 8}" text-anchor="end" font-size="10" fill="#0b4a3c" font-weight="700">Latest: ৳${pts[pts.length - 1].toFixed(2)}</text>
      </svg>
    `;
  }

  // Expose global controller
  window.TradeXpressUI = window.tradexpressUI = {
    init,
    selectSymbol: selectSymbolForTicket,
    selectSymbolForTicket,
    quickSell,
    switchNavView,
    switchMonPane,
    loadOrders,
    loadDecisions,
    sync30dCurves,
    loadLearningSummary,
    loadFeedStatus,
    updateFromSnapshot,
    renderTopStocksView,
    renderChartView,
    toTradeXpressSymbol,
    getWatchlistColumns,
    bindWatchlistHeaderSpreadsheet,
    syncTableSpreadsheet,
    getWatchlistToolbarState,
  };

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
