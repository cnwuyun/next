import { api } from "../api.js";
import { state, monthLabel } from "../store.js";
import {
  approvalBadge,
  badge,
  emptyState,
  escapeHtml,
  fmtCompact,
  fmtDate,
  fmtInt,
  fmtYen,
  kpi,
} from "../ui.js";
import { openAgent } from "../agent.js";

export async function render(el) {
  const data = await api.dashboard(state.month);
  const k = data.kpis;

  const alertBanner =
    k.forecast_increases > 0
      ? `
      <div class="alert-banner">
        <div>
          <strong>内示の増加が ${k.forecast_increases} 件</strong> あります。
          内示を反映すると不足は ${k.projected_shortage_products} 商品・発注金額 ${fmtYen(
          k.projected_shortage_amount
        )} に拡大します（現行計画ベース：${k.shortage_products} 商品 / ${fmtYen(k.shortage_amount)}）。
        </div>
        <button class="btn btn-sm" type="button" data-agent-prompt="内示が増えている商品を確認して、不足数量と必要な購買申請を提案してください。">内示増を確認する</button>
      </div>`
      : "";

  const shortageRows = data.shortages.length
    ? data.shortages
        .map(
          (row) => `
        <tr class="${row.shortage_qty > 0 ? "alert" : ""}">
          <td>
            <div class="cell-main">${escapeHtml(row.product_name)}</div>
            <div class="cell-sub mono">${escapeHtml(row.product_code)}</div>
          </td>
          <td class="num">
            <div class="trend-cell">
              <span class="muted">${fmtInt(row.current_shortage_qty)}</span>
              <span class="arrow">→</span>
              <span class="shortage">${fmtInt(row.shortage_qty)}</span>
            </div>
            <div class="cell-sub">内示反映後</div>
          </td>
          <td class="num">${fmtInt(row.suggested_qty)}<span class="muted"> ${escapeHtml(row.unit)}</span></td>
          <td class="num strong-num">${fmtYen(row.amount)}</td>
          <td>${approvalBadge(row.approval_required)}</td>
          <td class="num">
            <button class="btn btn-sm btn-ghost" type="button"
              data-agent-prompt="${escapeHtml(
                `${row.product_code} の不足数量を、受注残・内示残・在庫・入荷予定の内訳つきで説明して、必要な購買申請を提案してください。`
              )}">相談</button>
          </td>
        </tr>`
        )
        .join("")
    : `<tr><td colspan="6">${emptyState("内示反映後の不足はありません。", "✓")}</td></tr>`;

  const increaseItems = data.increases.length
    ? data.increases
        .map(
          (row) => `
        <div class="list-item">
          <div>
            <div class="li-main">${escapeHtml(row.customer_name)}</div>
            <div class="li-sub">${escapeHtml(row.product_name)} ・ ${fmtInt(row.previous_qty)} → ${fmtInt(
            row.latest_qty
          )} ${escapeHtml("個")}</div>
          </div>
          <div class="li-right">
            <div class="delta-up">+${fmtInt(row.delta)}</div>
            <div class="cell-sub">計画 ${fmtInt(row.plan_qty)}</div>
          </div>
        </div>`
        )
        .join("")
    : emptyState("内示の増加はありません。", "—");

  const pendingItems = data.pending.length
    ? data.pending
        .map(
          (row) => `
        <div class="list-item">
          <div>
            <div class="li-main">${escapeHtml(row.product_name)}</div>
            <div class="li-sub">${escapeHtml(row.request_no)} ・ 納期 ${fmtDate(row.required_date)}</div>
          </div>
          <div class="li-right">
            <div class="strong-num">${fmtYen(row.amount)}</div>
            <div class="cell-sub">${fmtInt(row.quantity)} 個</div>
          </div>
        </div>`
        )
        .join("")
    : emptyState("承認待ちの購買申請はありません。", "✓");

  el.innerHTML = `
    <div class="kpi-grid">
      ${kpi({
        label: "当月販売計画",
        value: fmtCompact(k.plan_amount),
        sub: `<span>${fmtInt(k.plan_qty)} 個</span><span class="muted">${monthLabel(data.month)} 計画</span>`,
      })}
      ${kpi({
        label: "受注残",
        value: fmtCompact(k.open_order_amount),
        sub: `<span>${fmtInt(k.open_order_qty)} 個</span><span class="muted">出荷待ちを含む</span>`,
        tone: "blue",
      })}
      ${kpi({
        label: "在庫評価額",
        value: fmtCompact(k.inventory_value),
        sub: `<span class="muted">有効在庫 × 仕入単価</span>`,
        tone: "indigo",
      })}
      ${kpi({
        label: "不足商品（内示反映後）",
        value: `${k.projected_shortage_products}<small>件</small>`,
        sub: `<span class="up">発注金額 ${fmtYen(k.projected_shortage_amount)}</span>`,
        tone: "red",
      })}
      ${kpi({
        label: "承認待ち購買申請",
        value: `${k.pending_requests}<small>件</small>`,
        sub: `<span class="muted">${fmtYen(k.pending_amount)}</span>`,
        tone: "amber",
      })}
    </div>

    ${alertBanner}

    <div class="grid-2">
      <section class="card">
        <div class="card-head">
          <div>
            <h2>不足アラート</h2>
            <p>受注残・内示残・安全在庫 −（有効在庫 + 入荷予定）</p>
          </div>
          <button class="btn btn-sm" type="button" data-agent-prompt="来月の不足数量を、商品ごとに内訳つきで試算してください。">全体を試算</button>
        </div>
        <div class="table-wrap">
          <table class="data">
            <thead>
              <tr>
                <th>商品</th>
                <th class="num">不足（現行→内示反映）</th>
                <th class="num">推奨発注</th>
                <th class="num">発注金額</th>
                <th>決裁</th>
                <th></th>
              </tr>
            </thead>
            <tbody>${shortageRows}</tbody>
          </table>
        </div>
      </section>

      <div class="stack">
        <section class="card">
          <div class="card-head">
            <div>
              <h2>内示の増加</h2>
              <p>前回改訂から増加した内示</p>
            </div>
            ${badge(`${data.increases.length} 件`, "teal")}
          </div>
          <div class="card-body"><div class="list">${increaseItems}</div></div>
        </section>

        <section class="card">
          <div class="card-head">
            <div>
              <h2>承認待ち（決裁）</h2>
              <p>高額購買申請の決裁待ち</p>
            </div>
            <button class="btn btn-sm btn-ghost" type="button" data-agent-prompt="承認待ちの購買申請を金額の大きい順に教えてください。">詳細</button>
          </div>
          <div class="card-body"><div class="list">${pendingItems}</div></div>
        </section>
      </div>
    </div>`;

  el.querySelectorAll("[data-agent-prompt]").forEach((button) => {
    button.addEventListener("click", () => openAgent(button.dataset.agentPrompt));
  });
}
