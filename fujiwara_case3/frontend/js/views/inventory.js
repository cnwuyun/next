import { api } from "../api.js";
import { state, monthLabel } from "../store.js";
import {
  badge,
  debounce,
  emptyState,
  escapeHtml,
  fmtInt,
  fmtYen,
  kpi,
} from "../ui.js";

let keyword = "";

const searchIcon =
  '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>';

export async function render(el) {
  el.innerHTML = `
    <div id="inv-summary"></div>
    <section class="card">
      <div class="filter-bar">
        <label class="search-input">
          ${searchIcon}
          <input id="inv-search" type="search" placeholder="商品コード・商品名・カテゴリで検索" value="${escapeHtml(
            keyword
          )}" />
        </label>
        <div class="spacer"></div>
        <span class="muted">${monthLabel(state.month)} の受注残で判定</span>
      </div>
      <div class="table-wrap">
        <table class="data">
          <thead>
            <tr>
              <th>商品</th>
              <th>仕入先</th>
              <th class="num">在庫数</th>
              <th class="num">引当</th>
              <th class="num">有効在庫</th>
              <th class="num">安全在庫</th>
              <th class="num">入荷予定</th>
              <th class="num">受注残</th>
              <th class="num">在庫金額</th>
              <th>状態</th>
            </tr>
          </thead>
          <tbody id="inv-rows"></tbody>
        </table>
      </div>
    </section>
    <p class="muted" style="margin-top:10px;font-size:11.5px">
      ※ 在庫は照会のみです（入庫・出庫の登録は行いません）。有効在庫 = 在庫数 − 引当数。
    </p>`;

  const tbody = el.querySelector("#inv-rows");
  const summary = el.querySelector("#inv-summary");
  const search = el.querySelector("#inv-search");

  const load = async () => {
    tbody.innerHTML = `<tr><td colspan="10"><div class="empty">読み込み中…</div></td></tr>`;
    try {
      const data = await api.inventory({ q: keyword, month: state.month });
      const rows = data.rows;
      const totalValue = rows.reduce((sum, row) => sum + row.stock_value, 0);
      const shortage = rows.filter((row) => row.stock_status === "不足").length;
      const attention = rows.filter((row) => row.stock_status === "注意").length;

      summary.innerHTML = `
        <div class="kpi-grid">
          ${kpi({ label: "在庫評価額", value: fmtYen(totalValue), sub: `${rows.length} SKU`, tone: "indigo" })}
          ${kpi({ label: "不足", value: `${shortage}<small>件</small>`, sub: "受注残・安全在庫を満たせない", tone: "red" })}
          ${kpi({ label: "注意", value: `${attention}<small>件</small>`, sub: "有効在庫が安全在庫を下回る", tone: "amber" })}
        </div>`;

      tbody.innerHTML = rows.length
        ? rows
            .map(
              (row) => `
          <tr class="${row.stock_status === "不足" ? "alert" : ""}">
            <td>
              <div class="cell-main">${escapeHtml(row.product_name)}</div>
              <div class="cell-sub mono">${escapeHtml(row.product_code)} ・ ${escapeHtml(row.category)}</div>
            </td>
            <td class="muted">${escapeHtml(row.supplier_name)}</td>
            <td class="num">${fmtInt(row.inventory_qty)}</td>
            <td class="num muted">${fmtInt(row.reserved_qty)}</td>
            <td class="num strong-num">${fmtInt(row.available_qty)}</td>
            <td class="num muted">${fmtInt(row.safety_stock)}</td>
            <td class="num">${row.incoming_qty ? fmtInt(row.incoming_qty) : '<span class="muted">—</span>'}</td>
            <td class="num">${row.open_order_qty ? fmtInt(row.open_order_qty) : '<span class="muted">—</span>'}</td>
            <td class="num">${fmtYen(row.stock_value)}</td>
            <td>${badge(row.stock_status)}</td>
          </tr>`
            )
            .join("")
        : `<tr><td colspan="10">${emptyState("該当する商品はありません。", "—")}</td></tr>`;
    } catch (error) {
      tbody.innerHTML = `<tr><td colspan="10">${emptyState(escapeHtml(error.message), "!")}</td></tr>`;
    }
  };

  search.addEventListener(
    "input",
    debounce(() => {
      keyword = search.value.trim();
      load();
    }, 220)
  );

  await load();
}
