let pendingPrompt = "";

function currentRoute() {
  return (window.location.hash.replace(/^#\/?/, "") || "dashboard").split("?")[0];
}

/** 販売エージェント画面へ遷移し、指定があれば入力欄に質問文をセットする（送信はしない). */
export function openAgent(prompt = "") {
  pendingPrompt = prompt || "";
  if (currentRoute() === "agent") {
    window.dispatchEvent(new CustomEvent("agent:prefill", { detail: pendingPrompt }));
    pendingPrompt = "";
  } else {
    window.location.hash = "#/agent";
  }
}

/** 画面遷移時に一度だけ取り出す、入力欄へ反映する質問文. */
export function consumePendingPrompt() {
  const value = pendingPrompt;
  pendingPrompt = "";
  return value;
}
