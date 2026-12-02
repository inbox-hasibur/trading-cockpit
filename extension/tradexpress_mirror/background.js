/**
 * Humming Bird — TradeXpress Passive Mirror (Background Service Worker)
 *
 * MV3 Service Worker forwarding passively sniffed TradeXpress DOM snapshots
 * and network tap events exclusively to local Humming Bird Cockpit (127.0.0.1:8000).
 *
 * ZERO-BAN & STRICT LOCALHOST MANDATE:
 * Absolutely NO requests to non-localhost URLs.
 */

const LOCAL_INGEST_URL = 'http://127.0.0.1:8000/api/tradexpress/passive-ingest';
const LOCAL_NET_TAP_URL = 'http://127.0.0.1:8000/api/tradexpress/passive-net-tap';
const LOCAL_PENDING_ORDER_URL = 'http://127.0.0.1:8000/api/tradexpress/live-order/pending';
const LOCAL_ORDER_RESULT_URL = 'http://127.0.0.1:8000/api/tradexpress/live-order/result';

chrome.runtime.onInstalled.addListener(() => {
  chrome.storage.local.set({
    mirrorEnabled: true,
    connected: false,
    lastSyncAt: null,
    domRowsSent: 0,
    rowsSent: 0,
    activeTab: 'none',
    dseStatus: 'UNKNOWN',
    lastError: null,
    wsFramesIn: 0,
    wsInCount: 0,
    wsFramesOut: 0,
    wsOutCount: 0,
    xhrCaptured: 0,
    xhrCount: 0,
    netTapEventsSent: 0,
  });
});

chrome.runtime.onMessage.addListener((message, _sender, sendResponse) => {
  if (message && message.type === 'PASSIVE_SNAPSHOT') {
    const payload = message.payload || {};

    fetch(LOCAL_INGEST_URL, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'X-Hummingbird-Source': 'EDGE_EXTENSION_PASSIVE',
      },
      body: JSON.stringify(payload),
    })
      .then(async (response) => {
        if (!response.ok) {
          throw new Error(`Cockpit returned HTTP ${response.status}`);
        }
        const data = await response.json();
        const rowsCount = (payload.market_watch_rows || []).length;
        const telemetry = {
          connected: true,
          lastSyncAt: new Date().toLocaleTimeString(),
          domRowsSent: rowsCount,
          rowsSent: rowsCount,
          activeTab: payload.tab || 'Dhaka Stock Exchange',
          dseStatus: payload.dse_status || 'UNKNOWN',
          lastError: null,
        };
        chrome.storage.local.set(telemetry);
        sendResponse({ success: true, data });
      })
      .catch((err) => {
        const errorMsg = err && err.message ? err.message : String(err);
        chrome.storage.local.set({
          connected: false,
          lastError: errorMsg,
        });
        sendResponse({ success: false, error: errorMsg });
      });

    return true; // Keep message channel open for async response
  }

  if (message && message.type === 'PASSIVE_NET_BATCH') {
    const events = message.events || [];
    if (events.length === 0) {
      sendResponse({ success: true, count: 0 });
      return;
    }

    fetch(LOCAL_NET_TAP_URL, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'X-Hummingbird-Source': 'EDGE_EXTENSION_PASSIVE',
      },
      body: JSON.stringify({ events }),
    })
      .then(async (response) => {
        if (!response.ok) {
          throw new Error(`Cockpit returned HTTP ${response.status}`);
        }
        const data = await response.json();
        chrome.storage.local.get(
          [
            'wsFramesIn',
            'wsInCount',
            'wsFramesOut',
            'wsOutCount',
            'xhrCaptured',
            'xhrCount',
            'netTapEventsSent',
          ],
          (current) => {
            let wsIn = current.wsFramesIn || current.wsInCount || 0;
            let wsOut = current.wsFramesOut || current.wsOutCount || 0;
            let xhr = current.xhrCaptured || current.xhrCount || 0;
            events.forEach((e) => {
              const t = (e.type || '').toLowerCase();
              if (t === 'ws_in') wsIn++;
              else if (t === 'ws_out') wsOut++;
              else if (t === 'xhr' || t === 'fetch') xhr++;
            });
            chrome.storage.local.set({
              connected: true,
              wsFramesIn: wsIn,
              wsInCount: wsIn,
              wsFramesOut: wsOut,
              wsOutCount: wsOut,
              xhrCaptured: xhr,
              xhrCount: xhr,
              netTapEventsSent: (current.netTapEventsSent || 0) + events.length,
              lastSyncAt: new Date().toLocaleTimeString(),
              lastError: null,
            });
          }
        );
        sendResponse({ success: true, data });
      })
      .catch((err) => {
        sendResponse({ success: false, error: String(err) });
      });

    return true;
  }

  if (message && message.type === 'POLL_ORDER_COMMAND') {
    fetch(LOCAL_PENDING_ORDER_URL, { method: 'GET', cache: 'no-store' })
      .then(async (r) => {
        if (!r.ok) {
          sendResponse({ ok: false, command: null });
          return;
        }
        const data = await r.json();
        sendResponse({ ok: true, command: data && data.command ? data.command : null });
      })
      .catch(() => sendResponse({ ok: false, command: null }));
    return true;
  }

  if (message && message.type === 'LIVE_ORDER_RESULT') {
    fetch(LOCAL_ORDER_RESULT_URL, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'X-Hummingbird-Source': 'EDGE_EXTENSION_PASSIVE',
      },
      body: JSON.stringify(message.result || {}),
    })
      .then(async (r) => {
        const data = r.ok ? await r.json() : {};
        sendResponse({ ok: r.ok, data });
      })
      .catch((err) => sendResponse({ ok: false, error: String(err) }));
    return true;
  }
});
