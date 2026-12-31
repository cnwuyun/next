import { api } from "../api.js";
import { state } from "../store.js";
import {
  approvalBadge,
  emptyState,
  escapeHtml,
  fmtDate,
  fmtDateTime,
  fmtInt,
  fmtYen,
  kpi,
  openModal,
  sourceBadge,
  statusBadge,
  toast,
} from "../ui.js";

const STATUSES = ["申請中", "承認待ち", "承認済", "却下", "発注済"];
let currentFilter = "all";
let threshold = 3000000;

export async function render(el) {
  el.innerHTML = `
    <div id="purchase-summary"></div>
    <section class="card">
      <div class="filter-bar">
        <div class="seg" id="status-tabs">
          <button type="button" data-status="all">すべて</button>
          ${STATUSES.map(
            (status) => `<button type="button" data-status="${status}">${status}</button>`
          ).join("")}
        </div>
        <div class="spacer"></div>
        <button class="btn btn-primary" type="button" id="btn-new-request">＋ 購買申請を作成</button>
      </div>
      <div class="table-wrap">
        <table class="data">
          <thead>
            <tr>
              <th>申請番号</th>
              <th>商品</th>
              <th>仕入先</th>
              <th class="num">数量</th>
              <th class="num">発注金額</th>
              <th>希望納期</th>
              <th>決裁</th>
              <th>作成</th>
              <th>ステータス</th>
              <th></th>
            </tr>
          </thead>
          <tbody id="purchase-rows"></tbody>
        </table>
      </div>
    </section>`;

  const tbody = el.querySelector("#purchase-rows");
  const summaryEl = el.querySelector("#purchase-summary");
  const tabs = el.querySelector("#status-tabs");

  const paintTabs = () => {
    tabs.querySelectorAll("button").forEach((button) => {
      button.classList.toggle("active", button.dataset.status === currentFilter);
    });
  };

  const load = async () => {
    tbody.innerHTML = `<tr><td colspan="10"><div class="empty">読み込み中…</div></td></tr>`;
    try {
      const data = await api.purchases({ status: currentFilter });
      threshold = data.threshold;
      const rows = data.rows;

      summaryEl.innerHTML = `
        <div class="kpi-grid">
          ${kpi({
            label: "承認待ち（決裁待ち）",
            value: `${data.summary.pending_count}<small>件</small>`,
            sub: `<span class="up">${fmtYen(data.summary.pending_amount)}</span>`,
            tone: "amber",
          })}
          ${kpi({
            label: "承認済 発注金額",
            value: fmtYen(data.summary.approved_amount),
            sub: "この一覧の合計",
            tone: "blue",
          })}
          ${kpi({
            label: "決裁閾値",
            value: fmtYen(threshold),
            sub: "以上は承認待ち／未満は自動承認",
            tone: "indigo",
          })}
        </div>`;

      tbody.innerHTML = rows.length
        ? rows
            .map((row) => {
              let actions = "";
              if (row.status === "承認待ち") {
                actions = `
                  <button class="btn btn-sm btn-success" type="button" data-action="approve" data-id="${row.id}">承認</button>
                  <button class="btn btn-sm btn-danger" type="button" data-action="reject" data-id="${row.id}">却下</button>`;
              } else if (row.status === "承認済") {
                actions = `<button class="btn btn-sm" type="button" data-action="ordered" data-id="${row.id}">発注済</button>`;
              } else if (row.status === "申請中") {
                actions = `<button class="btn btn-sm" type="button" data-action="submit" data-id="${row.id}">決裁へ</button>`;
              }
              actions += `<button class="btn btn-sm btn-ghost" type="button" data-action="detail" data-id="${row.id}">詳細</button>`;

              return `
              <tr class="${row.status === "承認待ち" ? "alert" : ""}">
                <td class="mono">${escapeHtml(row.request_no)}<div class="cell-sub">${fmtDate(row.request_date)}</div></td>
                <td>
                  <div class="cell-main">${escapeHtml(row.product_name)}</div>
                  <div class="cell-sub mono">${escapeHtml(row.product_code)}</div>
                </td>
                <td class="muted">${escapeHtml(row.supplier_name)}</td>
                <td class="num">${fmtInt(row.quantity)}</td>
                <td class="num strong-num">${fmtYen(row.amount)}</td>
                <td class="nowrap">${fmtDate(row.required_date)}</td>
                <td>${approvalBadge(row.approval_required)}</td>
                <td>${sourceBadge(row.source)}</td>
                <td>${statusBadge(row.status)}</td>
                <td class="num nowrap">${actions}</td>
              </tr>`;
            })
            .join("")
        : `<tr><td colspan="10">${emptyState("該当する購買申請はありません。", "—")}</td></tr>`;
    } catch (error) {
      tbody.innerHTML = `<tr><td colspan="10">${emptyState(escapeHtml(error.message), "!")}</td></tr>`;
    }
  };

  tabs.addEventListener("click", (event) => {
    const button = event.target.closest("[data-status]");
    if (!button) return;
    currentFilter = button.dataset.status;
    paintTabs();
    load();
  });

  tbody.addEventListener("click", async (event) => {
    const button = event.target.closest("[data-action]");
    if (!button) return;
    const id = button.dataset.id;
    const action = button.dataset.action;

    if (action === "detail") {
      showDetail(id, load);
      return;
    }

    const map = {
      approve: { status: "承認済", note: "画面から承認", asset: "承認" },
      ordered: { status: "発注済", note: "発注処理済", asset: "発注済" },
      submit: { status: "承認待ち", note: "決裁へ回付", asset: "決裁へ回付" },
    };

    if (action === "reject") {
      openReject(id, load);
      return;
    }

    const config = map[action];
    if (!config) return;
    button.disabled = true;
    try {
      await api.updatePurchaseStatus(id, { status: config.status, approver_note: config.note });
      toast(`${config.asset}に更新しました。`, "ok");
      await load();
    } catch (error) {
      toast(error.message, "err");
      button.disabled = false;
    }
  });

  el.querySelector("#btn-new-request").addEventListener("click", () => openCreate(load));
  paintTabs();
  await load();
}

function openReject(id, reload) {
  const { root, close } = openModal({
    title: "購買申請を却下",
    subtitle: "却下理由を入力してください",
    body: `
      <label class="field">
        <span>却下理由</span>
        <textarea id="r-note" placeholder="例）在庫水準が十分なため"></textarea>
      </label>`,
    footer: `
      <button class="btn" type="button" data-modal-close>キャンセル</button>
      <button class="btn btn-danger" type="button" id="r-save">却下する</button>`,
  });

  root.querySelector("#r-save").addEventListener("click", async () => {
    const note = root.querySelector("#r-note").value.trim() || "却下";
    try {
      await api.updatePurchaseStatus(id, { status: "却下", approver_note: note });
      toast("購買申請を却下しました。", "ok");
      close();
      await reload();
    } catch (error) {
      toast(error.message, "err");
    }
  });
}

function showDetail(id, reload) {
  api
    .purchases({ status: "all" })
    .then((data) => {
      const row = data.rows.find((item) => String(item.id) === String(id));
      if (!row) return;
      const { root } = openModal({        title: `購買申請 ${row.request_no}`,
        subtitle: `${row.product_name}（${row.product_code}）`,
        body: `
          <div class="form-row">
            <label class="field"><span>仕入先</span><input value="${escapeHtml(row.supplier_name)}" disabled /></label>
            <label class="field"><span>数量</span><input value="${fmtInt(row.quantity)} ${escapeHtml(row.unit)}" disabled /></label>
          </div>
          <div class="form-row">
            <label class="field"><span>仕入単価</span><input value="${fmtYen(row.unit_price)}" disabled /></label>
            <label class="field"><span>発注金額</span><input value="${fmtYen(row.amount)}" disabled /></label>
          </div>
          <div class="form-row">
            <label class="field"><span>希望納期</span><input value="${fmtDate(row.required_date)}" disabled /></label>
            <label class="field"><span>ステータス</span><input value="${escapeHtml(row.status)}" disabled /></label>
          </div>
          <label class="field"><span>申請理由</span><textarea disabled>${escapeHtml(row.reason || "—")}</textarea></label>
          <label class="field"><span>決裁メモ</span><textarea disabled>${escapeHtml(row.approver_note || "—")}</textarea></label>
          <p class="muted" style="font-size:11.5px">
            申請日 ${fmtDate(row.request_date)} ／ 作成 ${sourceBadge(row.source)} ／ 決裁日 ${row.decided_at ? fmtDateTime(row.decided_at) : "—"}
          </p>`,
        footer: `<button class="btn" type="button" data-modal-close>閉じる</button>`,
      });
    })
    .catch((error) => toast(error.message, "err"));
}

function openCreate(reload) {
  const productOptions = state.products
    .map(
      (product) =>
        `<option value="${product.id}" data-cost="${product.unit_cost}">${escapeHtml(
          product.code
        )}　${escapeHtml(product.name)}（仕入 ${fmtYen(product.unit_cost)}）</option>`
    )
    .join("");
  const today = new Date().toISOString().slice(0, 10);

  const { root, close } = openModal({
    title: "購買申請の作成",
    subtitle: `発注金額が ${fmtYen(threshold)} 以上の場合は決裁（承認待ち）になります`,
    body: `
      <label class="field"><span>商品</span><select id="p-product">${productOptions}</select></label>
      <div class="form-row">
        <label class="field">
          <span>発注数量</span>
          <input id="p-qty" type="number" min="1" step="1" value="100" />
        </label>
        <label class="field">
          <span>希望納期</span>
          <input id="p-required" type="date" value="${today}" />
        </label>
      </div>
      <label class="field"><span>申請理由</span><input id="p-reason" type="text" placeholder="例）内示増に伴う不足分の手配" /></label>
      <p class="muted" id="p-preview" style="font-size:11.5px"></p>`,
    footer: `
      <button class="btn" type="button" data-modal-close>キャンセル</button>
      <button class="btn btn-primary" type="button" id="p-save">申請する</button>`,
  });

  const productSelect = root.querySelector("#p-product");
  const qtyInput = root.querySelector("#p-qty");
  const preview = root.querySelector("#p-preview");

  const updatePreview = () => {
    const cost = Number(productSelect.selectedOptions[0]?.dataset.cost || 0);
    const qty = Number(qtyInput.value) || 0;
    const amount = cost * qty;
    preview.innerHTML = `発注金額：<strong>${fmtYen(amount)}</strong>　${
      amount >= threshold ? '<span class="badge amber">決裁要</span>' : '<span class="badge gray">自動承認</span>'
    }`;
  };
  productSelect.addEventListener("change", updatePreview);
  qtyInput.addEventListener("input", updatePreview);
  updatePreview();

  root.querySelector("#p-save").addEventListener("click", async () => {
    const quantity = Number(qtyInput.value);
    const requiredDate = root.querySelector("#p-required").value;
    if (!Number.isInteger(quantity) || quantity <= 0) {
      toast("発注数量は 1 以上の整数で指定してください。", "err");
      return;
    }
    if (!requiredDate) {
      toast("希望納期を入力してください。", "err");
      return;
    }
    try {
      await api.createPurchase({
        product_id: Number(productSelect.value),
        quantity,
        required_date: requiredDate,
        reason: root.querySelector("#p-reason").value.trim(),
      });
      toast("購買申請を作成しました。", "ok");
      close();
      await reload();
    } catch (error) {
      toast(error.message, "err");
    }
  });
}
