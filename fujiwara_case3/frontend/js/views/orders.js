import { api } from "../api.js";
import { state } from "../store.js";
import {
  emptyState,
  escapeHtml,
  fmtDate,
  fmtInt,
  fmtYen,
  openModal,
  toast,
} from "../ui.js";

const STATUSES = ["受注", "出荷待ち", "出荷済", "完了", "キャンセル"];
const filters = { customer: "", status: "all" };

export async function render(el) {
  const today = new Date().toISOString().slice(0, 10);

  el.innerHTML = `
    <section class="card">
      <div class="filter-bar">
        <label class="field">
          <span>顧客</span>
          <select id="f-customer">
            <option value="">すべての顧客</option>
            ${state.customers
              .map((customer) => `<option value="${customer.id}">${escapeHtml(customer.name)}</option>`)
              .join("")}
          </select>
        </label>
        <label class="field">
          <span>ステータス</span>
          <select id="f-status">
            <option value="all">すべて</option>
            ${STATUSES.map((status) => `<option value="${status}">${status}</option>`).join("")}
          </select>
        </label>
        <div class="spacer"></div>
        <button class="btn btn-primary" type="button" id="btn-new-order">＋ 販売注文を登録</button>
      </div>
      <div class="table-wrap">
        <table class="data">
          <thead>
            <tr>
              <th>注文番号</th>
              <th>受注日</th>
              <th>顧客</th>
              <th>商品</th>
              <th class="num">数量</th>
              <th class="num">受注金額</th>
              <th>納期</th>
              <th>ステータス</th>
            </tr>
          </thead>
          <tbody id="order-rows"></tbody>
        </table>
      </div>
    </section>`;

  const customerSelect = el.querySelector("#f-customer");
  const statusSelect = el.querySelector("#f-status");
  const tbody = el.querySelector("#order-rows");
  customerSelect.value = filters.customer;
  statusSelect.value = filters.status;

  const load = async () => {
    tbody.innerHTML = `<tr><td colspan="8"><div class="empty">読み込み中…</div></td></tr>`;
    try {
      const data = await api.orders({
        month: state.month,
        customer_id: filters.customer,
        status: filters.status,
      });
      tbody.innerHTML = data.rows.length
        ? data.rows
            .map(
              (row) => `
          <tr>
            <td class="mono">${escapeHtml(row.order_no)}</td>
            <td class="nowrap">${fmtDate(row.order_date)}</td>
            <td><div class="cell-main">${escapeHtml(row.customer_name)}</div></td>
            <td>
              <div class="cell-main">${escapeHtml(row.product_name)}</div>
              <div class="cell-sub mono">${escapeHtml(row.product_code)}</div>
            </td>
            <td class="num">${fmtInt(row.quantity)}</td>
            <td class="num">${fmtYen(row.amount)}</td>
            <td class="nowrap">${fmtDate(row.delivery_date)}</td>
            <td>
              <select class="mini-select" data-order="${row.id}">
                ${STATUSES.map(
                  (status) => `<option value="${status}" ${status === row.status ? "selected" : ""}>${status}</option>`
                ).join("")}
              </select>
            </td>
          </tr>`
            )
            .join("")
        : `<tr><td colspan="8">${emptyState("該当する販売注文はありません。", "—")}</td></tr>`;
    } catch (error) {
      tbody.innerHTML = `<tr><td colspan="8">${emptyState(escapeHtml(error.message), "!")}</td></tr>`;
    }
  };

  customerSelect.addEventListener("change", () => {
    filters.customer = customerSelect.value;
    load();
  });
  statusSelect.addEventListener("change", () => {
    filters.status = statusSelect.value;
    load();
  });

  tbody.addEventListener("change", async (event) => {
    const select = event.target.closest("[data-order]");
    if (!select) return;
    select.disabled = true;
    try {
      await api.updateOrder(select.dataset.order, { status: select.value });
      toast(`ステータスを「${select.value}」に更新しました。`, "ok");
    } catch (error) {
      toast(error.message, "err");
    } finally {
      select.disabled = false;
    }
  });

  el.querySelector("#btn-new-order").addEventListener("click", () => openCreateOrder(today, load));
  await load();
}

function openCreateOrder(today, reload) {
  const productOptions = state.products
    .map(
      (product) =>
        `<option value="${product.id}" data-price="${product.unit_price}">${escapeHtml(
          product.code
        )}　${escapeHtml(product.name)}</option>`
    )
    .join("");

  const { root, close } = openModal({
    title: "販売注文の登録",
    subtitle: "受注日・納期・数量を入力してください",
    wide: true,
    body: `
      <div class="form-row">
        <label class="field">
          <span>顧客</span>
          <select id="o-customer">
            ${state.customers
              .map((customer) => `<option value="${customer.id}">${escapeHtml(customer.name)}</option>`)
              .join("")}
          </select>
        </label>
        <label class="field">
          <span>ステータス</span>
          <select id="o-status">
            ${STATUSES.map((status) => `<option value="${status}">${status}</option>`).join("")}
          </select>
        </label>
      </div>
      <label class="field">
        <span>商品</span>
        <select id="o-product">${productOptions}</select>
      </label>
      <div class="form-row">
        <label class="field">
          <span>数量</span>
          <input id="o-qty" type="number" min="1" step="1" value="100" />
        </label>
        <label class="field">
          <span>単価（円）</span>
          <input id="o-price" type="number" min="0" step="1" value="${state.products[0]?.unit_price ?? 0}" />
        </label>
      </div>
      <div class="form-row">
        <label class="field">
          <span>受注日</span>
          <input id="o-order-date" type="date" value="${today}" />
        </label>
        <label class="field">
          <span>納期</span>
          <input id="o-delivery" type="date" value="${today}" />
        </label>
      </div>
      <p class="muted" id="o-preview" style="font-size:11.5px"></p>`,
    footer: `
      <button class="btn" type="button" data-modal-close>キャンセル</button>
      <button class="btn btn-primary" type="button" id="o-save">登録する</button>`,
  });

  const productSelect = root.querySelector("#o-product");
  const qtyInput = root.querySelector("#o-qty");
  const priceInput = root.querySelector("#o-price");
  const preview = root.querySelector("#o-preview");

  const updatePreview = () => {
    const qty = Number(qtyInput.value) || 0;
    const price = Number(priceInput.value) || 0;
    preview.textContent = `受注金額：${fmtYen(qty * price)}`;
  };
  productSelect.addEventListener("change", () => {
    priceInput.value = productSelect.selectedOptions[0]?.dataset.price || 0;
    updatePreview();
  });
  qtyInput.addEventListener("input", updatePreview);
  priceInput.addEventListener("input", updatePreview);
  updatePreview();

  root.querySelector("#o-save").addEventListener("click", async () => {
    const quantity = Number(qtyInput.value);
    const unitPrice = Number(priceInput.value);
    const orderDate = root.querySelector("#o-order-date").value;
    const deliveryDate = root.querySelector("#o-delivery").value;

    if (!Number.isInteger(quantity) || quantity <= 0) {
      toast("数量は 1 以上の整数で指定してください。", "err");
      return;
    }
    if (!orderDate || !deliveryDate) {
      toast("受注日と納期を入力してください。", "err");
      return;
    }
    if (deliveryDate < orderDate) {
      toast("納期は受注日以降を指定してください。", "err");
      return;
    }

    try {
      await api.createOrder({
        customer_id: Number(root.querySelector("#o-customer").value),
        product_id: Number(productSelect.value),
        quantity,
        unit_price: unitPrice,
        order_date: orderDate,
        delivery_date: deliveryDate,
        status: root.querySelector("#o-status").value,
      });
      toast("販売注文を登録しました。", "ok");
      close();
      await reload();
    } catch (error) {
      toast(error.message, "err");
    }
  });
}
