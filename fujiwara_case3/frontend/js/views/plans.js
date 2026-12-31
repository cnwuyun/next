import { api } from "../api.js";
import { state, monthLabel, emit } from "../store.js";
import {
  emptyState,
  escapeHtml,
  fmtDate,
  fmtDateTime,
  fmtInt,
  fmtYen,
  openModal,
  toast,
} from "../ui.js";

const filters = { customer: "all", keyword: "" };

const searchIcon =
  '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>';

const changeLabel = (change, delta) => {
  if (change === "増") return `増 +${fmtInt(delta)}`;
  if (change === "減") return `減 ${fmtInt(delta)}`;
  if (change === "同") return "変更なし";
  return "";
};

const changeClass = (change) => (change === "増" ? "delta-up" : change === "減" ? "delta-down" : "muted");

export async function render(el) {
  const data = await api.plans({ month: state.month });
  const rows = data.rows;

  el.innerHTML = `
    <section class="card">
      <div class="filter-bar">
        <label class="field">
          <span>顧客</span>
          <select id="f-customer">
            <option value="all">すべての顧客</option>
            ${state.customers
              .map(
                (customer) =>
                  `<option value="${customer.id}">${escapeHtml(customer.name)}</option>`
              )
              .join("")}
          </select>
        </label>
        <label class="search-input" style="align-self:flex-end">
          ${searchIcon}
          <input id="f-keyword" type="search" placeholder="商品コード・商品名で検索" value="${escapeHtml(
            filters.keyword
          )}" />
        </label>
        <div class="spacer"></div>
        <span class="muted mono" id="plan-count"></span>
      </div>
      <div class="table-wrap">
        <table class="data">
          <thead>
            <tr>
              <th>顧客</th>
              <th>商品</th>
              <th class="num">内示</th>
              <th class="num">受注残</th>
              <th class="num">不足（商品計）</th>
              <th>更新</th>
              <th></th>
            </tr>
          </thead>
          <tbody id="plan-rows"></tbody>
        </table>
      </div>
    </section>
    <p class="muted" style="margin-top:10px;font-size:11.5px">
      ※ 内示は顧客からの暫定的な需要予測で、販売計画の数量と同一の項目です。
      変更はバージョン（第N版）として履歴に残り、ひと月に何度でも増減を登録できます。
      不足数量は商品単位（全顧客の需要を合算し、共有在庫・入荷予定で手当て）で算出しています。
    </p>`;

  const customerSelect = el.querySelector("#f-customer");
  const keywordInput = el.querySelector("#f-keyword");
  const tbody = el.querySelector("#plan-rows");
  const count = el.querySelector("#plan-count");

  customerSelect.value = filters.customer;
  customerSelect.addEventListener("change", () => {
    filters.customer = customerSelect.value;
    draw();
  });
  keywordInput.addEventListener("input", () => {
    filters.keyword = keywordInput.value.trim();
    draw();
  });

  function draw() {
    const filtered = rows.filter((row) => {
      if (filters.customer !== "all" && String(row.customer_id) !== filters.customer) return false;
      if (filters.keyword) {
        const keyword = filters.keyword.toLowerCase();
        if (
          !row.product_code.toLowerCase().includes(keyword) &&
          !row.product_name.toLowerCase().includes(keyword)
        ) {
          return false;
        }
      }
      return true;
    });

    count.textContent = `${filtered.length} / ${rows.length} 件`;
    tbody.innerHTML = filtered.length
      ? filtered.map((row) => rowHtml(row)).join("")
      : `<tr><td colspan="7">${emptyState("条件に一致する販売計画がありません。", "—")}</td></tr>`;
  }

  function rowHtml(row) {
    const version =
      row.forecast_version_count > 0
        ? `<span class="mono">第${row.forecast_revision}版</span>`
        : '<span class="muted">内示未登録</span>';
    const change = row.forecast_change
      ? `<span class="${changeClass(row.forecast_change)}">${changeLabel(
          row.forecast_change,
          row.forecast_delta
        )}</span>`
      : "";
    const historyCount =
      row.forecast_version_count > 0
        ? `<span class="muted">・全${row.forecast_version_count}回</span>`
        : "";
    return `
      <tr class="${row.projected_shortage_qty > 0 ? "alert" : ""}">
        <td><div class="cell-main">${escapeHtml(row.customer_name)}</div></td>
        <td>
          <div class="cell-main">${escapeHtml(row.product_name)}</div>
          <div class="cell-sub mono">${escapeHtml(row.product_code)} ・ ${escapeHtml(row.supplier_name)}</div>
        </td>
        <td class="num">
          <strong>${fmtInt(row.forecast_qty)}</strong>
          <div class="cell-sub">${fmtYen(row.forecast_amount)}</div>
          <div class="cell-sub">${version} ${change}${historyCount}</div>
        </td>
        <td class="num">${fmtInt(row.open_order_qty)}</td>
        <td class="num ${row.projected_shortage_qty > 0 ? "shortage" : "muted"}">
          ${fmtInt(row.projected_shortage_qty)}
        </td>
        <td>
          ${
            row.updated_by === "agent"
              ? '<span class="badge ai">AI更新</span>'
              : '<span class="badge outline">手動</span>'
          }
          <div class="cell-sub">${fmtDateTime(row.updated_at)}</div>
        </td>
        <td class="num">
          <div class="row-actions">
            <button class="btn btn-sm" type="button" data-history="${row.id}">履歴</button>
            <button class="btn btn-sm" type="button" data-edit="${row.id}">変更</button>
          </div>
        </td>
      </tr>`;
  }

  draw();

  tbody.addEventListener("click", (event) => {
    const editButton = event.target.closest("[data-edit]");
    if (editButton) {
      const row = rows.find((item) => String(item.id) === editButton.dataset.edit);
      if (row) openEditor(row);
      return;
    }
    const historyButton = event.target.closest("[data-history]");
    if (historyButton) {
      const row = rows.find((item) => String(item.id) === historyButton.dataset.history);
      if (row) openHistory(row);
    }
  });
}

function openEditor(row) {
  const current = row.forecast_qty;
  const { root, close } = openModal({
    title: "内示の変更",
    subtitle: `${row.customer_name} / ${row.product_name}（${monthLabel(state.month)}）`,
    body: `
      <div class="form-row">
        <label class="field">
          <span>現在の内示（${row.forecast_revision ? `第${row.forecast_revision}版` : "未登録"}）</span>
          <input value="${fmtInt(current)}" disabled />
        </label>
        <label class="field">
          <span>前回の内示</span>
          <input value="${
            row.forecast_previous_qty === null ? "—" : fmtInt(row.forecast_previous_qty)
          }" disabled />
        </label>
      </div>
      <label class="field">
        <span>変更後の内示数量</span>
        <input id="m-qty" type="number" min="1" step="1" value="${current}" />
      </label>
      <label class="field">
        <span>変更理由</span>
        <input id="m-note" type="text" placeholder="例）顧客内示の減産を反映" />
      </label>
      <p class="muted" id="m-preview" style="font-size:11.5px">
        受注残 ${fmtInt(row.open_order_qty)} 個 ／ 不足（商品計） ${fmtInt(row.projected_shortage_qty)} 個
      </p>`,
    footer: `
      <button class="btn" type="button" data-modal-close>キャンセル</button>
      <button class="btn btn-primary" type="button" id="m-save">新しい版として登録</button>`,
  });

  const qtyInput = root.querySelector("#m-qty");
  const preview = root.querySelector("#m-preview");
  const updatePreview = () => {
    const value = Number(qtyInput.value);
    if (!Number.isInteger(value) || value <= 0) {
      preview.innerHTML = "内示数量は 1 以上の整数で指定してください。";
      return;
    }
    const delta = value - current;
    const next = row.forecast_revision ? row.forecast_revision + 1 : 1;
    const label = delta > 0 ? `増 +${fmtInt(delta)}` : delta < 0 ? `減 ${fmtInt(delta)}` : "変更なし";
    const tone = delta > 0 ? "delta-up" : delta < 0 ? "delta-down" : "muted";
    preview.innerHTML = `第${next}版として登録：${fmtInt(current)} → <strong>${fmtInt(
      value
    )}</strong> ／ <span class="${tone}">${label}</span>`;
  };
  qtyInput.addEventListener("input", updatePreview);
  updatePreview();

  const save = root.querySelector("#m-save");
  save.addEventListener("click", async () => {
    const qty = Number(qtyInput.value);
    const note = root.querySelector("#m-note").value.trim();
    if (!Number.isInteger(qty) || qty <= 0) {
      toast("内示数量は 1 以上の整数で指定してください。", "err");
      return;
    }
    save.disabled = true;
    try {
      const result = await api.changePlanForecast(row.id, { quantity: qty, note });
      const label = changeLabel(result.change, result.delta);
      toast(
        result.created
          ? `内示を第${result.revision}版として登録しました${label ? `（${label}）` : ""}`
          : "内示数量に変更はありません（計画のみ同期しました）",
        "ok"
      );
      close();
      emit("refresh");
    } catch (error) {
      toast(error.message, "err");
      save.disabled = false;
    }
  });
}

async function openHistory(row) {
  const { root } = openModal({
    title: "内示のバージョン履歴",
    subtitle: `${row.customer_name} / ${row.product_name}（${monthLabel(state.month)}）`,
    wide: true,
    body: `<div class="table-wrap" id="m-history"><div class="muted">読み込み中…</div></div>`,
    footer: `<button class="btn" type="button" data-modal-close>閉じる</button>`,
  });

  const holder = root.querySelector("#m-history");
  try {
    const data = await api.planForecasts(row.id);
    const versions = data.versions || [];
    holder.innerHTML = versions.length
      ? `
        <table class="data">
          <thead>
            <tr>
              <th>版</th>
              <th class="num">内示数量</th>
              <th class="num">前回比</th>
              <th>受領日</th>
              <th>変更理由</th>
            </tr>
          </thead>
          <tbody>
            ${versions
              .slice()
              .reverse()
              .map(
                (version) => `
              <tr>
                <td>
                  <span class="mono">第${version.revision}版</span>
                  ${version.is_latest ? '<span class="badge teal">最新</span>' : ""}
                </td>
                <td class="num"><strong>${fmtInt(version.quantity)}</strong></td>
                <td class="num">
                  ${
                    version.change
                      ? `<span class="${changeClass(version.change)}">${changeLabel(
                          version.change,
                          version.delta
                        )}</span>`
                      : '<span class="muted">初回</span>'
                  }
                </td>
                <td>${fmtDate(version.received_date)}</td>
                <td>${version.note ? escapeHtml(version.note) : '<span class="muted">—</span>'}</td>
              </tr>`
              )
              .join("")}
          </tbody>
        </table>`
      : `<div class="muted">内示の登録履歴がありません。</div>`;
  } catch (error) {
    holder.innerHTML = `<div class="muted">履歴の取得に失敗しました：${escapeHtml(error.message)}</div>`;
  }
}
