export function escapeHtml(value) {
  return String(value ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

export const fmtInt = (value) => Number(value || 0).toLocaleString("ja-JP");
export const fmtYen = (value) => `¥${fmtInt(value)}`;

export function fmtCompact(value) {
  const num = Number(value || 0);
  if (Math.abs(num) >= 100000000) return `${(num / 100000000).toFixed(1)}<small>億円</small>`;
  if (Math.abs(num) >= 10000) return `${fmtInt(Math.round(num / 10000))}<small>万円</small>`;
  return `${fmtInt(num)}<small>円</small>`;
}

export function fmtDate(value) {
  if (!value) return "—";
  const [year, month, day] = String(value).slice(0, 10).split("-");
  return `${year}/${month}/${day}`;
}

export function fmtDateTime(value) {
  if (!value) return "—";
  const date = String(value).replace("T", " ").slice(0, 16);
  return date.replace(/-/g, "/");
}

const STATUS_TONES = {
  受注: "blue",
  出荷待ち: "amber",
  出荷済: "teal",
  完了: "green",
  キャンセル: "gray",
  申請中: "gray",
  承認待ち: "amber",
  承認済: "green",
  却下: "gray",
  発注済: "blue",
  不足: "red",
  注意: "amber",
  適正: "green",
};

export function badge(label, tone) {
  const resolved = tone || STATUS_TONES[label] || "gray";
  return `<span class="badge ${resolved}">${escapeHtml(label)}</span>`;
}

export const statusBadge = (status) => badge(status);

export function approvalBadge(required) {
  return required ? badge("決裁要", "red") : badge("自動承認", "gray");
}

export function sourceBadge(source) {
  return source === "agent" ? `<span class="badge ai">AI作成</span>` : `<span class="badge outline">手動</span>`;
}

export function kpi({ label, value, sub = "", tone = "" }) {
  return `
    <div class="kpi ${tone}">
      <div class="kpi-label">${escapeHtml(label)}</div>
      <div class="kpi-value">${value}</div>
      ${sub ? `<div class="kpi-sub">${sub}</div>` : ""}
    </div>`;
}

export function emptyState(message, icon = "—") {
  return `<div class="empty"><span class="empty-icon">${icon}</span>${message}</div>`;
}

export function skeleton() {
  const kpis = Array.from({ length: 5 }, () => `<div class="skel-card"></div>`).join("");
  const rows = Array.from({ length: 6 }, () => `<div class="skel-row"></div>`).join("");
  return `
    <div class="skel-grid">${kpis}</div>
    <div class="card"><div class="card-body" style="padding-top:18px;display:grid;gap:12px">${rows}</div></div>`;
}

export function debounce(fn, wait = 250) {
  let timer = null;
  return (...args) => {
    clearTimeout(timer);
    timer = setTimeout(() => fn(...args), wait);
  };
}

export function toast(message, tone = "info") {
  const root = document.getElementById("toast-root");
  const node = document.createElement("div");
  node.className = `toast ${tone}`;
  node.textContent = message;
  root.appendChild(node);
  setTimeout(() => {
    node.style.opacity = "0";
    node.style.transition = "opacity .25s";
    setTimeout(() => node.remove(), 260);
  }, 3200);
}

export function openModal({ title, subtitle = "", body = "", footer = "", wide = false }) {
  const root = document.getElementById("modal-root");
  root.innerHTML = `
    <div class="modal-backdrop" data-modal-backdrop>
      <div class="modal ${wide ? "wide" : ""}" role="dialog" aria-modal="true">
        <div class="modal-head">
          <div>
            <h3>${escapeHtml(title)}</h3>
            ${subtitle ? `<p>${escapeHtml(subtitle)}</p>` : ""}
          </div>
          <button class="icon-btn" type="button" data-modal-close>✕</button>
        </div>
        <div class="modal-body">${body}</div>
        <div class="modal-foot">${footer}</div>
      </div>
    </div>`;

  const backdrop = root.querySelector("[data-modal-backdrop]");
  const close = () => {
    root.innerHTML = "";
    document.removeEventListener("keydown", onKey);
  };
  const onKey = (event) => {
    if (event.key === "Escape") close();
  };
  backdrop.addEventListener("click", (event) => {
    if (event.target === backdrop) close();
  });
  root.querySelectorAll("[data-modal-close]").forEach((button) => button.addEventListener("click", close));
  document.addEventListener("keydown", onKey);

  return { root, close };
}

export function renderMarkdown(text) {
  const lines = String(text || "").replace(/\r/g, "").split("\n");
  const inline = (value) =>
    escapeHtml(value)
      .replace(/`([^`]+)`/g, "<code>$1</code>")
      .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
      .replace(/^\s*[-*]\s*$/, "");

  let html = "";
  let i = 0;
  while (i < lines.length) {
    const line = lines[i];

    if (/^\s*$/.test(line)) {
      i += 1;
      continue;
    }

    if (/^\s*\|/.test(line) && i + 1 < lines.length && /^\s*\|?[\s:|-]+\|?\s*$/.test(lines[i + 1])) {
      const parseRow = (row) =>
        row
          .trim()
          .replace(/^\|/, "")
          .replace(/\|$/, "")
          .split("|")
          .map((cell) => cell.trim());
      const header = parseRow(line);
      i += 2;
      const rows = [];
      while (i < lines.length && /^\s*\|/.test(lines[i])) {
        rows.push(parseRow(lines[i]));
        i += 1;
      }
      html += `<table><thead><tr>${header.map((cell) => `<th>${inline(cell)}</th>`).join("")}</tr></thead>`;
      html += `<tbody>${rows
        .map((row) => `<tr>${row.map((cell) => `<td>${inline(cell)}</td>`).join("")}</tr>`)
        .join("")}</tbody></table>`;
      continue;
    }

    if (/^\s*[-*・]\s+/.test(line)) {
      const items = [];
      while (i < lines.length && /^\s*[-*・]\s+/.test(lines[i])) {
        items.push(lines[i].replace(/^\s*[-*・]\s+/, ""));
        i += 1;
      }
      html += `<ul>${items.map((item) => `<li>${inline(item)}</li>`).join("")}</ul>`;
      continue;
    }

    if (/^\s*\d+[.)]\s+/.test(line)) {
      const items = [];
      while (i < lines.length && /^\s*\d+[.)]\s+/.test(lines[i])) {
        items.push(lines[i].replace(/^\s*\d+[.)]\s+/, ""));
        i += 1;
      }
      html += `<ol>${items.map((item) => `<li>${inline(item)}</li>`).join("")}</ol>`;
      continue;
    }

    if (/^#{1,4}\s+/.test(line)) {
      html += `<p><strong>${inline(line.replace(/^#{1,4}\s+/, ""))}</strong></p>`;
      i += 1;
      continue;
    }

    const paragraph = [];
    while (
      i < lines.length &&
      !/^\s*$/.test(lines[i]) &&
      !/^\s*[-*・]\s+/.test(lines[i]) &&
      !/^\s*\d+[.)]\s+/.test(lines[i]) &&
      !/^\s*\|/.test(lines[i])
    ) {
      paragraph.push(lines[i]);
      i += 1;
    }
    html += `<p>${paragraph.map(inline).join("<br />")}</p>`;
  }
  return html || "<p></p>";
}
