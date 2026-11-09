// Landing page logic: get a 402 challenge, show the invoice as a QR code, wait for the
// payment, then replay the request with the L402 token. No libraries.
(function () {
  "use strict";

  const $ = (id) => document.getElementById(id);
  const SVG_NS = "http://www.w3.org/2000/svg";
  const FEE_LABELS = [
    ["fastestFee", "Next block"],
    ["halfHourFee", "About 30 minutes"],
    ["hourFee", "About 1 hour"],
    ["economyFee", "Economy"],
    ["minimumFee", "Minimum"],
  ];
  let cfg = { price_sat: 10, network: "regtest", public_url: location.origin };
  let pollTimer = null;
  let runId = 0;

  function setStatus(text, kind) {
    const el = $("status");
    el.textContent = text;
    el.className = "status" + (kind ? " " + kind : "");
  }

  // The L402 challenge: WWW-Authenticate: L402 macaroon="...", invoice="..."
  function parseChallenge(header) {
    const m = /L402 macaroon="([^"]+)", invoice="([^"]+)"/.exec(header);
    return m ? { macaroon: m[1], invoice: m[2] } : null;
  }

  // The payment hash sits in the macaroon's identifier: version (2 bytes), payment hash (32), token ID (32).
  function paymentHashFromMacaroon(b64) {
    const bin = atob(b64.replace(/-/g, "+").replace(/_/g, "/"));
    const bytes = Uint8Array.from(bin, (c) => c.charCodeAt(0));
    if (bytes[0] !== 2) throw new Error("not a version 2 macaroon");
    let pos = 1;
    const varint = () => {
      let result = 0;
      let shift = 0;
      for (;;) {
        const b = bytes[pos++];
        result |= (b & 0x7f) << shift;
        if ((b & 0x80) === 0) return result;
        shift += 7;
      }
    };
    while (pos < bytes.length) {
      const type = varint();
      if (type === 0) break;
      const len = varint();
      const data = bytes.slice(pos, pos + len);
      pos += len;
      if (type === 2) {
        return Array.from(data.slice(2, 34), (b) => b.toString(16).padStart(2, "0")).join("");
      }
    }
    throw new Error("macaroon has no identifier");
  }

  function drawQr(text) {
    const qr = QR.encode(text.toUpperCase(), "M");
    const border = 4;
    const dim = qr.size + border * 2;
    const svg = $("qr");
    svg.setAttribute("viewBox", `0 0 ${dim} ${dim}`);
    svg.setAttribute("shape-rendering", "crispEdges");
    while (svg.firstChild) svg.removeChild(svg.firstChild);
    const bg = document.createElementNS(SVG_NS, "rect");
    bg.setAttribute("width", dim);
    bg.setAttribute("height", dim);
    bg.setAttribute("fill", "#ffffff");
    const path = document.createElementNS(SVG_NS, "path");
    path.setAttribute("d", QR.svgPath(qr, border));
    path.setAttribute("fill", "#000000");
    svg.appendChild(bg);
    svg.appendChild(path);
  }

  function stopPolling() {
    if (pollTimer) clearTimeout(pollTimer);
    pollTimer = null;
  }

  async function start() {
    stopPolling();
    const myRun = ++runId;
    $("result").hidden = true;
    $("invoice-box").hidden = true;
    setStatus("Asking the API without paying…");
    let resp;
    try {
      resp = await fetch("/v1/fees", { cache: "no-store" });
    } catch (e) {
      return setStatus("The demo server is not reachable.", "error");
    }
    if (resp.status === 503) {
      return setStatus("The Lightning backend is down, so the API is closed for now. Try again in a minute.", "error");
    }
    if (resp.status !== 402) return setStatus(`Unexpected answer: HTTP ${resp.status}.`, "error");
    const challenge = parseChallenge(resp.headers.get("WWW-Authenticate") || "");
    if (!challenge) return setStatus("The 402 answer had no L402 challenge.", "error");
    let hash;
    try {
      hash = paymentHashFromMacaroon(challenge.macaroon);
    } catch (e) {
      return setStatus("Could not read the token: " + e.message, "error");
    }

    drawQr("lightning:" + challenge.invoice);
    $("invoice-text").value = challenge.invoice;
    $("regtest-cmd").value = `docker compose -f lab/net/docker-compose.yml exec bob lncli --network=regtest payinvoice --force ${challenge.invoice}`;
    $("invoice-box").hidden = false;
    setStatus(`402 Payment Required. Scan the code and pay ${cfg.price_sat} sats. Waiting for payment…`);
    poll(myRun, hash, challenge, 0);
  }

  function poll(myRun, hash, challenge, tries) {
    if (myRun !== runId) return;
    if (tries > 900) return setStatus("Stopped waiting. Get a new invoice to try again.", "error");
    fetch(`/l402/invoice/${hash}`, { cache: "no-store" })
      .then((r) => (r.ok || r.status === 503 ? r.json().then((j) => [r.status, j]) : [r.status, null]))
      .then(([status, st]) => {
        if (myRun !== runId) return;
        if (status === 503) setStatus("The Lightning node is unreachable. Still waiting…", "error");
        if (st && st.state === "SETTLED" && st.preimage) return redeem(myRun, challenge, st.preimage);
        if (st && st.state === "CANCELED") return setStatus("This invoice expired before it was paid. Get a new one.", "error");
        pollTimer = setTimeout(() => poll(myRun, hash, challenge, tries + 1), 2000);
      })
      .catch(() => {
        pollTimer = setTimeout(() => poll(myRun, hash, challenge, tries + 1), 2000);
      });
  }

  async function redeem(myRun, challenge, preimage) {
    setStatus("Paid. Sending the request again with the L402 token…");
    let resp;
    try {
      resp = await fetch("/v1/fees", {
        cache: "no-store",
        headers: { Authorization: `L402 ${challenge.macaroon}:${preimage}` },
      });
    } catch (e) {
      return setStatus("The paid request did not reach the server. Your token is still unused.", "error");
    }
    if (myRun !== runId) return;
    if (resp.status !== 200) return setStatus(`The paid request was refused: HTTP ${resp.status}.`, "error");
    const data = await resp.json();
    showResult(data);
    $("invoice-box").hidden = true;
    setStatus(`Done: you paid ${cfg.price_sat} sats and got one answer.`, "ok");
  }

  function showResult(data) {
    const rows = $("fee-rows");
    while (rows.firstChild) rows.removeChild(rows.firstChild);
    for (const [key, label] of FEE_LABELS) {
      const tr = document.createElement("tr");
      const a = document.createElement("td");
      const b = document.createElement("td");
      a.textContent = label;
      b.textContent = `${data.fees[key]} ${data.unit}`;
      tr.appendChild(a);
      tr.appendChild(b);
      rows.appendChild(tr);
    }
    $("fee-source").textContent = data.note
      ? `${data.note} Network: ${data.network}.`
      : `Source: ${data.source}, fetched ${data.fetched_at}.`;
    $("raw-json").textContent = JSON.stringify(data, null, 2);
    $("result").hidden = false;
  }

  function fillStaticText() {
    document.querySelectorAll("[data-price]").forEach((el) => (el.textContent = cfg.price_sat));
    const url = `${cfg.public_url}/v1/fees`;
    $("api-url").textContent = url;
    $("curl-steps").textContent = [
      "# 1. Ask. The answer is 402 with a macaroon and an invoice.",
      `curl -i ${url}`,
      "",
      "# 2. Pay the invoice from your node or wallet, and keep the preimage.",
      "",
      "# 3. Ask again with the token: macaroon, a colon, then the preimage in hex.",
      `curl -H "Authorization: L402 <macaroon>:<preimage>" ${url}`,
    ].join("\n");
    const regtest = cfg.network === "regtest";
    $("regtest-banner").hidden = !regtest;
    $("regtest-pay").hidden = !regtest;
  }

  document.addEventListener("click", (ev) => {
    const target = ev.target.closest("[data-copy]");
    if (!target) return;
    const input = $(target.getAttribute("data-copy"));
    input.select();
    if (navigator.clipboard) navigator.clipboard.writeText(input.value).catch(() => document.execCommand("copy"));
    else document.execCommand("copy");
    target.textContent = "Copied";
    setTimeout(() => (target.textContent = "Copy"), 1500);
  });

  fetch("/config.json", { cache: "no-store" })
    .then((r) => r.json())
    .then((c) => (cfg = c))
    .catch(() => {})
    .then(() => {
      fillStaticText();
      $("get-invoice").addEventListener("click", start);
    });
})();
