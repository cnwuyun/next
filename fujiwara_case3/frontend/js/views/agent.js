import { api, streamChat } from "../api.js";
import { state, monthLabel, emit } from "../store.js";
import { escapeHtml, fmtYen, renderMarkdown, toast } from "../ui.js";
import { consumePendingPrompt } from "../agent.js";

let root = null;
let els = {};
let sessionId = "";
let streaming = false;
let controller = null;

const newId = () =>
  window.crypto && crypto.randomUUID
    ? crypto.randomUUID()
    : `s-${Date.now()}-${Math.random().toString(16).slice(2)}`;

export async function render(container) {
  if (!root) {
    root = build();
    collect();
    bind();
    // 会話履歴（短期記憶）をタブをまたいで復元できるよう localStorage に保持する
    sessionId = localStorage.getItem("nexty.session") || newId();
    localStorage.setItem("nexty.session", sessionId);
    loadHistory();
    loadSuggestions();
    loadConditions();
  }

  container.appendChild(root);
  els.month.textContent = monthLabel(state.month);

  const pending = consumePendingPrompt();
  if (pending) {
    els.input.value = pending;
    autoGrow();
  }
  requestAnimationFrame(() => {
    scrollBottom();
    els.input.focus();
  });
}

function build() {
  const wrap = document.createElement("div");
  wrap.className = "agent-page";
  wrap.innerHTML = `
    <section class="card agent-chat">
      <header class="agent-head">
        <div class="chat-title">
          <div class="agent-avatar">AI</div>
          <div class="chat-title-text">
            <strong>販売エージェント</strong>
            <span><i class="dot"></i>内示・受注・在庫・購買を横断支援</span>
          </div>
        </div>
        <button class="btn btn-sm" type="button" id="agent-reset">⟲ 新しい会話</button>
      </header>
      <div class="chat-body agent-body" id="agent-messages"></div>
      <div class="chat-suggestions" id="agent-chips"></div>
      <form class="chat-form" id="agent-form">
        <textarea id="agent-input" rows="1" placeholder="例）内示が増えた商品を確認して、不足分の購買申請を作成して"></textarea>
        <button class="send-btn" id="agent-send" type="submit">送信</button>
      </form>
      <p class="chat-note">AIの回答はデモ用データに基づきます。発注の実行前に必ず内容をご確認ください。</p>
    </section>

    <aside class="agent-side">
      <section class="card">
        <div class="card-head">
          <div>
            <h2>このエージェントでできること</h2>
            <p>内示増の検出から発注申請まで</p>
          </div>
        </div>
        <div class="card-body">
          <ol class="agent-tips">
            <li><strong>内示増の検出</strong><span>前回内示との差分を顧客・商品別に抽出します</span></li>
            <li><strong>不足数量の確定</strong><span>受注残・内示残・在庫・入荷予定を突き合わせます</span></li>
            <li><strong>計画更新と購買申請</strong><span>確認後に実行し、高額案件は決裁待ちに回します</span></li>
          </ol>
        </div>
      </section>
      <section class="card">
        <div class="card-head">
          <div><h2>現在の条件</h2><p>対象月と決裁閾値</p></div>
        </div>
        <div class="card-body">
          <div class="list">
            <div class="list-item">
              <span class="muted">対象月</span>
              <strong id="agent-month">—</strong>
            </div>
            <div class="list-item">
              <span class="muted">決裁閾値</span>
              <strong id="agent-threshold">—</strong>
            </div>
            <div class="list-item">
              <span class="muted">承認待ち</span>
              <strong id="agent-pending">—</strong>
            </div>
            <div class="list-item">
              <span class="muted">記憶</span>
              <strong id="agent-memory">—</strong>
            </div>
          </div>
        </div>
      </section>
      <p class="muted" style="font-size:11px;line-height:1.6">
        データはデモ用のフィクションデータです。実在企業との取引を示すものではありません。
      </p>
    </aside>`;
  return wrap;
}

function collect() {
  els = {
    body: root.querySelector("#agent-messages"),
    chips: root.querySelector("#agent-chips"),
    form: root.querySelector("#agent-form"),
    input: root.querySelector("#agent-input"),
    send: root.querySelector("#agent-send"),
    reset: root.querySelector("#agent-reset"),
    month: root.querySelector("#agent-month"),
    threshold: root.querySelector("#agent-threshold"),
    pending: root.querySelector("#agent-pending"),
    memory: root.querySelector("#agent-memory"),
  };
}

function bind() {
  els.form.addEventListener("submit", (event) => {
    event.preventDefault();
    if (streaming) {
      if (controller) controller.abort();
      return;
    }
    send(els.input.value);
  });
  els.input.addEventListener("keydown", (event) => {
    if (event.key === "Enter" && !event.shiftKey && !event.isComposing) {
      event.preventDefault();
      if (!streaming) send(els.input.value);
    }
  });
  els.input.addEventListener("input", autoGrow);
  els.reset.addEventListener("click", resetChat);

  window.addEventListener("agent:prefill", (event) => {
    if (!els.input) return;
    els.input.value = event.detail || "";
    autoGrow();
    els.input.focus();
  });
}

async function loadConditions() {
  try {
    const [health, purchases, history, longTerm] = await Promise.all([
      api.health(),
      api.purchases({ status: "承認待ち" }),
      api.history(sessionId),
      api.memory(),
    ]);
    els.threshold.textContent = fmtYen(health.approval_threshold);
    els.pending.textContent = `${purchases.summary.pending_count} 件 / ${fmtYen(
      purchases.summary.pending_amount
    )}`;
    els.memory.textContent = `短期 ${history.turn_count} 発話 / 長期 ${longTerm.count} 件`;
  } catch (error) {
    console.error(error);
  }
}

/** ファイルに保存された会話履歴（短期記憶）を画面へ復元する. */
async function loadHistory() {
  try {
    const data = await api.history(sessionId);
    const turns = data.turns || [];
    if (!turns.length) {
      showGreeting();
      return;
    }
    const divider = document.createElement("div");
    divider.className = "chat-divider";
    divider.textContent = `保存された会話（${turns.length} 件）`;
    els.body.appendChild(divider);
    turns.forEach((turn) => {
      appendMessage(turn.role === "user" ? "user" : "assistant", turn.content || "");
    });
    scrollBottom();
  } catch (error) {
    console.error(error);
    showGreeting();
  }
}

function resetChat() {
  if (controller) controller.abort();
  const previous = sessionId;
  sessionId = newId();
  localStorage.setItem("nexty.session", sessionId);
  els.body.innerHTML = "";
  showGreeting();
  els.input.value = "";
  autoGrow();
  els.input.focus();
  api.clearHistory(previous).catch((error) => console.error(error));
  loadConditions();
}

async function loadSuggestions() {
  try {
    const data = await api.suggestions();
    els.chips.innerHTML = (data.suggestions || [])
      .map(
        (item) =>
          `<button class="chip" type="button" data-prompt="${escapeHtml(item.prompt)}">${escapeHtml(
            item.title
          )}</button>`
      )
      .join("");
    els.chips.querySelectorAll("[data-prompt]").forEach((chip) => {
      chip.addEventListener("click", () => {
        els.input.value = chip.dataset.prompt;
        autoGrow();
        els.input.focus();
      });
    });
  } catch (error) {
    console.error(error);
  }
}

function showGreeting() {
  appendMessage(
    "assistant",
    [
      "**販売エージェント** です。内示・受注・在庫・購買のデータを横断して、不足数量の確定から購買申請までを支援します。",
      "",
      "- 「内示が増えた商品を確認して」",
      "- 「来月の不足数量を試算して」",
      "- 「承認待ちの購買申請を教えて」",
    ].join("\n")
  );
}

function appendMessage(role, text) {
  const wrap = document.createElement("div");
  wrap.className = `msg ${role}`;
  wrap.innerHTML = `
    <div class="msg-role">${role === "user" ? "あなた" : "販売エージェント"}</div>
    <div class="tool-stack"></div>
    <div class="msg-bubble">${
      role === "user" ? escapeHtml(text).replace(/\n/g, "<br />") : renderMarkdown(text)
    }</div>`;
  els.body.appendChild(wrap);
  scrollBottom();
  return wrap;
}

function createAssistantMessage() {
  const wrap = document.createElement("div");
  wrap.className = "msg assistant";
  wrap.innerHTML = `
    <div class="msg-role">販売エージェント</div>
    <details class="think" open>
      <summary>
        <span class="t-spinner"></span>
        <span class="think-title">思考中…</span>
      </summary>
      <div class="think-body"></div>
    </details>
    <div class="msg-bubble"><span class="typing"><i></i><i></i><i></i></span></div>`;
  els.body.appendChild(wrap);
  scrollBottom();
  return wrap;
}

function addThinkStep(wrap, { name = "", label, args = "", detail = "" }) {
  const body = wrap.querySelector(".think-body");
  const step = document.createElement("div");
  step.className = "think-step";
  step.dataset.tool = name;
  step.innerHTML = `
    <span class="step-no"></span>
    <div class="step-text">
      <b>${escapeHtml(label)}</b>
      ${args ? ` <span class="step-args">${escapeHtml(args)}</span>` : ""}
      ${detail ? `<span class="step-result">${escapeHtml(detail)}</span>` : ""}
    </div>`;
  body.appendChild(step);
  renumberSteps(wrap);
  scrollBottom();
  return step;
}

function renumberSteps(wrap) {
  wrap.querySelectorAll(".think-step").forEach((step, index) => {
    step.querySelector(".step-no").textContent = String(index + 1);
  });
}

function completeThinkStep(wrap, name, summary) {
  const steps = Array.from(wrap.querySelectorAll(".think-step")).reverse();
  const step = steps.find((item) => item.dataset.tool === name && !item.classList.contains("done"));
  if (!step) return;
  step.classList.add("done");
  if (summary) {
    const detail = document.createElement("span");
    detail.className = "step-result";
    detail.textContent = summary.length > 150 ? `${summary.slice(0, 150)}…` : summary;
    step.querySelector(".step-text").appendChild(detail);
  }
}

function appendReasoning(wrap, text) {
  const body = wrap.querySelector(".think-body");
  let node = body.querySelector(".think-reason");
  if (!node) {
    node = document.createElement("div");
    node.className = "think-reason";
    body.appendChild(node);
  }
  node.textContent += text;
  scrollBottom();
}

function finishThinking(wrap) {
  wrap.querySelectorAll(".think-step").forEach((step) => step.classList.add("done"));
  const panel = wrap.querySelector(".think");
  if (!panel) return;
  panel.classList.add("done");
  const count = wrap.querySelectorAll(".think-step").length;
  wrap.querySelector(".think-title").textContent =
    count > 0 ? `思考プロセス（${count} ステップ）` : "思考プロセス";
}

function setStreamingUI(active) {
  streaming = active;
  els.send.textContent = active ? "停止" : "送信";
  els.send.classList.toggle("stop", active);
}

async function send(text) {
  const message = (text || "").trim();
  if (!message || streaming) return;

  els.input.value = "";
  autoGrow();
  appendMessage("user", message);

  const wrap = createAssistantMessage();
  const bubble = wrap.querySelector(".msg-bubble");
  let answerStepAdded = false;
  addThinkStep(wrap, { label: "依頼内容を確認しています" });

  let raw = "";
  let frame = null;
  const render = () => {
    frame = null;
    bubble.innerHTML = renderMarkdown(raw);
    scrollBottom();
  };
  const schedule = () => {
    if (!frame) frame = requestAnimationFrame(render);
  };
  const clearTyping = () => {
    const typing = bubble.querySelector(".typing");
    if (typing) bubble.innerHTML = "";
  };

  setStreamingUI(true);
  controller = new AbortController();

  try {
    await streamChat({
      sessionId,
      message,
      signal: controller.signal,
      onEvent: (event) => {
        const data = event.data || {};
        if (event.event === "token") {
          clearTyping();
          if (!answerStepAdded) {
            answerStepAdded = true;
            addThinkStep(wrap, { label: "回答を作成しています" });
          }
          raw += data.text || "";
          schedule();
        } else if (event.event === "thinking") {
          appendReasoning(wrap, data.text || "");
        } else if (event.event === "tool_call") {
          clearTyping();
          if (raw && !raw.endsWith("\n")) raw += "\n\n";
          bubble.innerHTML = renderMarkdown(raw);
          addThinkStep(wrap, { name: data.name, label: data.label || data.name, args: data.args });
        } else if (event.event === "tool_result") {
          completeThinkStep(wrap, data.name, data.summary);
        } else if (event.event === "data_changed") {
          emit("data-changed", data);
          toast("画面データを更新しました", "ok");
        } else if (event.event === "error") {
          clearTyping();
          raw += `${raw ? "\n\n" : ""}⚠ ${data.message || "エラーが発生しました。"}`;
          render();
          bubble.style.color = "#b42318";
        }
      },
    });
  } catch (error) {
    clearTyping();
    if (error.name === "AbortError") {
      raw += `${raw ? "\n\n" : ""}（生成を停止しました）`;
    } else {
      raw += `${raw ? "\n\n" : ""}⚠ ${error.message}`;
      bubble.style.color = "#b42318";
    }
    bubble.innerHTML = renderMarkdown(raw);
  } finally {
    controller = null;
    setStreamingUI(false);
    finishThinking(wrap);
    if (!raw.trim()) {
      bubble.innerHTML = "<p>応答を取得できませんでした。もう一度お試しください。</p>";
    }
    scrollBottom();
    els.input.focus();
    loadConditions();
  }
}

function autoGrow() {
  els.input.style.height = "auto";
  els.input.style.height = `${Math.min(els.input.scrollHeight, 110)}px`;
}

function scrollBottom() {
  els.body.scrollTop = els.body.scrollHeight;
}
