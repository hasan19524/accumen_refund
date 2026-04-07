/* ──────────────────────────────────────────────────────
   script.js
   Handles: sending messages, rendering responses.
   No frameworks. Pure DOM.
────────────────────────────────────────────────────── */

const API_URL = "http://127.0.0.1:8000/api/chat/";
const API_KEY =
  "809c9a6f79ad33c71bcf66603b6ffbd05394335b68e7a89f8170e6153687374f"; // Replace with your BACKEND_API_KEY

const messagesEl = document.getElementById("messages");
const inputEl = document.getElementById("user-input");
const sendBtn = document.getElementById("send-btn");
const statusDot = document.getElementById("status-dot");
const statusLabel = document.getElementById("status-label");

// ── Health check on load ───────────────────────────────
(async function checkHealth() {
  try {
    const res = await fetch("http://127.0.0.1:8000/api/health/");
    if (res.ok) {
      statusDot.className = "status-dot online";
      statusLabel.textContent = "API connected";
    } else {
      throw new Error();
    }
  } catch {
    statusDot.className = "status-dot offline";
    statusLabel.textContent = "API offline";
  }
})();

// ── Append a message bubble ────────────────────────────
function appendMessage(role, html, isError = false) {
  const row = document.createElement("div");
  row.className = `message ${role}`;

  const avatar = document.createElement("div");
  avatar.className = "avatar";
  avatar.textContent = role === "bot" ? "✈" : "👤";

  const bubble = document.createElement("div");
  bubble.className = `bubble${isError ? " error" : ""}`;
  bubble.innerHTML = html;

  row.appendChild(avatar);
  row.appendChild(bubble);
  messagesEl.appendChild(row);
  messagesEl.scrollTop = messagesEl.scrollHeight;
  return bubble;
}

// ── Show / remove typing indicator ────────────────────
function showTyping() {
  const row = document.createElement("div");
  row.className = "message bot";
  row.id = "typing-row";

  const avatar = document.createElement("div");
  avatar.className = "avatar";
  avatar.textContent = "✈";

  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.innerHTML = `<div class="typing-indicator">
    <span></span><span></span><span></span>
  </div>`;

  row.appendChild(avatar);
  row.appendChild(bubble);
  messagesEl.appendChild(row);
  messagesEl.scrollTop = messagesEl.scrollHeight;
}

function removeTyping() {
  const el = document.getElementById("typing-row");
  if (el) el.remove();
}

// ── Render structured charge data ─────────────────────
function renderData(payload) {
  const { airline, destination, region, rule_type, charges, fare_options } =
    payload;

  let html = `
    <span class="airline-tag">✈ ${airline}</span>
    <span class="region-tag">${region} Region</span>
    <p style="font-size:13px; color:var(--text-muted); margin-bottom:4px">
      Cancellation charges for flights to <strong style="color:var(--text)">${destination}</strong>:
    </p>
  `;

  if (rule_type === "route" && charges) {
    html += buildChargeTable(charges);
  }

  if (rule_type === "fare" && fare_options) {
    fare_options.forEach((opt) => {
      html += `<div class="fare-header">${opt.fare_type}</div>`;
      html += buildChargeTable(opt.charges);
    });
  }

  return html;
}

function buildChargeTable(charges) {
  if (!charges || charges.length === 0) return "";
  let rows = charges
    .map(
      (c) =>
        `<tr>
      <td>${c.window}</td>
      <td>₹${Number(c.amount).toLocaleString("en-IN")}</td>
    </tr>`,
    )
    .join("");

  return `
    <table class="charge-table">
      <thead>
        <tr><th>Time before departure</th><th>Charge</th></tr>
      </thead>
      <tbody>${rows}</tbody>
    </table>
  `;
}

// ── Send message ───────────────────────────────────────
async function sendMessage() {
  const query = inputEl.value.trim();
  if (!query) return;

  // Show user bubble
  appendMessage("user", escapeHtml(query));
  inputEl.value = "";
  sendBtn.disabled = true;
  showTyping();

  try {
    const response = await fetch(API_URL, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "x-api-key": API_KEY,
      },
      body: JSON.stringify({ query }),
    });

    removeTyping();
    const data = await response.json();

    if (!response.ok) {
      appendMessage("bot", `⚠️ ${data.error || "Something went wrong."}`, true);
      return;
    }

    if (data.type === "text") {
      // LLM-generated natural language
      appendMessage("bot", `<p>${escapeHtml(data.message)}</p>`);
    } else if (data.type === "data") {
      // Structured JSON — render as table
      appendMessage("bot", renderData(data.payload));
    } else if (data.type === "error") {
      // LLM failed, but we got fallback data
      let html = `<p style="color:var(--amber); font-size:13px; margin-bottom:8px">
        ⚠ LLM unavailable — showing raw policy data.
      </p>`;
      if (data.payload) html += renderData(data.payload);
      appendMessage("bot", html);
    }
  } catch (err) {
    removeTyping();
    appendMessage(
      "bot",
      "⚠️ Could not reach the API. Is the Django server running?",
      true,
    );
  } finally {
    sendBtn.disabled = false;
    inputEl.focus();
  }
}

// ── Suggestion buttons ─────────────────────────────────
function useSuggestion(el) {
  inputEl.value = el.textContent.trim();
  inputEl.focus();
  sendMessage();
}

// ── XSS safety ────────────────────────────────────────
function escapeHtml(str) {
  return str
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}
