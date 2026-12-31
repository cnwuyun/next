/* NEXTY Electronics 進銷存システム - フロントエンド */
'use strict';

/* ===== Helpers ===== */
const $ = (sel, root = document) => root.querySelector(sel);
const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));

const ICONS = {
  spark: '<svg viewBox="0 0 24 24"><path d="M12 3v3M12 18v3M3 12h3M18 12h3M5.6 5.6l2.1 2.1M16.3 16.3l2.1 2.1M18.4 5.6l-2.1 2.1M7.7 16.3l-2.1 2.1"/></svg>',
  order: '<svg viewBox="0 0 24 24"><path d="M7 3h10a2 2 0 0 1 2 2v16l-7-3-7 3V5a2 2 0 0 1 2-2Z"/><path d="M9 8h6M9 12h6"/></svg>',
  cart: '<svg viewBox="0 0 24 24"><path d="M4 5h2l2 11h10l2-8H7"/><circle cx="9" cy="20" r="1.4"/><circle cx="17" cy="20" r="1.4"/></svg>',
  box: '<svg viewBox="0 0 24 24"><path d="m3 8 9-5 9 5-9 5-9-5Z"/><path d="m3 8v8l9 5 9-5V8"/><path d="M12 13v8"/></svg>',
  yen: '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="m8 7 4 5 4-5M12 12v6M8.5 13.5h7M8.5 16.5h7"/></svg>',
  warn: '<svg viewBox="0 0 24 24"><path d="M12 3 2.5 20h19L12 3Z"/><path d="M12 9v5M12 17.2v.2"/></svg>',
  plus: '<svg viewBox="0 0 24 24"><path d="M12 5v14M5 12h14"/></svg>',
  trash: '<svg viewBox="0 0 24 24"><path d="M4 7h16M9 7V4h6v3M6 7l1 14h10l1-14"/></svg>',
  arrow: '<svg viewBox="0 0 24 24"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
};

const PAGE_META = {
  dashboard: ['ダッシュボード', '電子部品・半導体の販売・購買・在庫状況をひと目で把握できます。'],
  orders: ['販売注文', '顧客からの電子部品・半導体の受注を管理します。下書きの確定・出荷・完了までを一元管理。'],
  purchase: ['購買申請', '在庫不足に基づく仕入申請を管理します。AIエージェントが不足分を自動計算します。'],
  inventory: ['在庫一覧', '商品別の在庫・引当・発注残を確認できます。入出庫機能はありません（参照のみ）。'],
};

const ORDER_STATUS = {
  '下書き': { cls: 'draft', label: '下書き' },
  '確定': { cls: 'confirmed', label: '確定' },
  '出荷済': { cls: 'shipped', label: '出荷済' },
  '完了': { cls: 'done', label: '完了' },
  'キャンセル': { cls: 'cancelled', label: 'キャンセル' },
};
const PURCHASE_STATUS = {
  '下書き': { cls: 'draft', label: '下書き' },
  '申請中': { cls: 'pending', label: '申請中' },
  '承認済': { cls: 'approved', label: '承認済' },
  '却下': { cls: 'rejected', label: '却下' },
  '入荷済': { cls: 'received', label: '入荷済' },
};
const ORDER_NEXT = {
  '下書き': [['確定', '確定する', 'btn-primary'], ['キャンセル', 'キャンセル', 'btn-danger-ghost']],
  '確定': [['出荷済', '出荷済にする', 'btn-primary'], ['キャンセル', 'キャンセル', 'btn-danger-ghost']],
  '出荷済': [['完了', '完了にする', 'btn-primary']],
};
const PURCHASE_NEXT = {
  '下書き': [['申請中', '申請する', 'btn-primary'], ['却下', '却下', 'btn-danger-ghost']],
  '申請中': [['承認済', '承認する', 'btn-primary'], ['却下', '却下', 'btn-danger-ghost']],
  '承認済': [['入荷済', '入荷済にする', 'btn-primary']],
};

const state = {
  page: 'dashboard',
  summary: null,
  orders: [],
  purchases: [],
  inventory: [],
  customers: [],
  products: [],
  categories: [],
  orderStatus: '',
  orderKeyword: '',
  purchaseStatus: '',
  purchaseKeyword: '',
  invKeyword: '',
  invCategory: '',
  invLowOnly: false,
  chatBusy: false,
  sessionId: sessionStorage.getItem('nexty_agent_session') || `sess-${Date.now()}`,
};
sessionStorage.setItem('nexty_agent_session', state.sessionId);

/* ===== Utils ===== */
const fmtMoney = (v) => `¥${Math.round(Number(v) || 0).toLocaleString('ja-JP')}`;
const fmtCompact = (v) => {
  const n = Number(v) || 0;
  if (n >= 100000000) return `¥${(n / 100000000).toFixed(1)}億`;
  if (n >= 10000) return `¥${Math.round(n / 10000).toLocaleString('ja-JP')}万`;
  return fmtMoney(n);
};
const fmtDate = (v) => (v ? String(v).slice(0, 10).replace(/-/g, '/') : '—');
const escapeHtml = (s) =>
  String(s == null ? '' : s)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
const escapeAttr = escapeHtml;
const badge = (map, status) => {
  const info = map[status] || { cls: 'draft', label: status || '—' };
  return `<span class="badge ${info.cls}">${escapeHtml(info.label)}</span>`;
};
const stockBadge = (status) => {
  const cls = status === '不足' ? 'stock-low' : status === '注意' ? 'stock-watch' : 'stock-ok';
  return `<span class="badge ${cls}">${escapeHtml(status)}</span>`;
};
const aiTag = () =>
  `<span class="ai-tag">${ICONS.spark}AI</span>`;
const creatorTag = (createdBy) =>
  createdBy === 'AIエージェント' ? aiTag() : '<span class="muted" style="font-size:11px">手動</span>';

function toast(message, type = 'success') {
  const root = $('#toastRoot');
  const el = document.createElement('div');
  el.className = `toast ${type === 'error' ? 'error' : ''}`;
  el.textContent = message;
  root.appendChild(el);
  setTimeout(() => {
    el.classList.add('leaving');
    setTimeout(() => el.remove(), 220);
  }, 3200);
}

async function api(path, options = {}) {
  const res = await fetch(path, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  });
  if (!res.ok) {
    let detail = `通信エラー (${res.status})`;
    try {
      const body = await res.json();
      if (body && body.detail) detail = typeof body.detail === 'string' ? body.detail : JSON.stringify(body.detail);
    } catch (_) { /* ignore */ }
    throw new Error(detail);
  }
  return res.json();
}

/* ===== Data loading ===== */
async function loadSummary() {
  state.summary = await api('/api/summary');
}
async function loadOrders() {
  state.orders = (await api('/api/sales-orders')).items || [];
}
async function loadPurchases() {
  state.purchases = (await api('/api/purchase-requests')).items || [];
}
async function loadInventory() {
  state.inventory = (await api('/api/inventory')).items || [];
}
async function loadMasters() {
  const [customers, products, categories] = await Promise.all([
    api('/api/customers'),
    api('/api/products'),
    api('/api/categories'),
  ]);
  state.customers = customers.items || [];
  state.products = products.items || [];
  state.categories = categories.items || [];
}
async function refreshAll() {
  await Promise.all([loadSummary(), loadOrders(), loadPurchases(), loadInventory()]);
  updateNavCounts();
  renderCurrentPage();
}

function updateNavCounts() {
  const draftOrders = state.orders.filter((o) => o.status === '下書き').length;
  const pending = state.purchases.filter((p) => ['下書き', '申請中'].includes(p.status)).length;
  $('#navOrderCount').textContent = draftOrders ? String(draftOrders) : '';
  $('#navPurchaseCount').textContent = pending ? String(pending) : '';
}

/* ===== Dashboard ===== */
function renderDashboard() {
  const s = state.summary || {};
  const months = s.monthly_sales || [];
  const lowStock = s.low_stock_items || [];
  const recent = s.recent_orders || [];

  const kpis = [
    {
      label: '今月売上', value: fmtMoney(s.month_revenue), icon: ICONS.yen,
      color: '#2563eb', soft: '#eaf0ff', glow: 'rgba(37,99,235,.12)',
      sub: `販売注文 <b>${s.month_order_count || 0}</b> 件（${(s.month || '').replace('-', '年')}月）`,
    },
    {
      label: '未処理の購買申請', value: `${s.pending_purchase_requests || 0}<small>件</small>`, icon: ICONS.cart,
      color: '#0ea5e9', soft: '#e5f6fe', glow: 'rgba(14,165,233,.12)',
      sub: `下書き注文 <b>${s.draft_order_count || 0}</b> 件`,
    },
    {
      label: '在庫アラート', value: `${s.low_stock_count || 0}<small>品目</small>`, icon: ICONS.warn,
      color: '#dc2626', soft: '#fdecec', glow: 'rgba(220,38,38,.10)',
      sub: '安全在庫を下回る商品',
    },
    {
      label: '在庫総額（原価）', value: fmtCompact(s.inventory_value), icon: ICONS.box,
      color: '#7c3aed', soft: '#f2ecff', glow: 'rgba(124,58,237,.10)',
      sub: `登録商品 <b>${state.inventory.length}</b> 点`,
    },
  ];

  const lowStockHtml = lowStock.length
    ? lowStock.map((item) => {
        const available = Number(item.quantity_available) || 0;
        const safety = Number(item.safety_stock) || 1;
        const pct = Math.max(3, Math.min(100, Math.round((Math.max(available, 0) / safety) * 100)));
        const warn = item.stock_status === '注意';
        return `<div class="stock-item">
          <div>
            <div class="stock-name">${escapeHtml(item.name)}</div>
            <div class="stock-code">${escapeHtml(item.code)} · ${escapeHtml(item.warehouse || '')}</div>
          </div>
          <div class="stock-qty">${available.toLocaleString('ja-JP')} <em>/ 安全 ${safety.toLocaleString('ja-JP')}</em></div>
          <div class="stock-bar ${warn ? 'warn' : ''}"><i style="width:${pct}%"></i></div>
        </div>`;
      }).join('')
    : '<div class="empty-mini">在庫アラートはありません</div>';

  $('#dashboardContent').innerHTML = `
    <div class="kpi-grid">
      ${kpis.map((k) => `
        <div class="kpi-card" style="--kpi-color:${k.color};--kpi-soft:${k.soft};--kpi-glow:${k.glow}">
          <div class="kpi-top"><span class="kpi-label">${k.label}</span><span class="kpi-icon">${k.icon}</span></div>
          <div class="kpi-value">${k.value}</div>
          <div class="kpi-sub">${k.sub}</div>
        </div>`).join('')}
    </div>

    <div class="grid-2">
      <div class="card chart-card">
        <div class="card-head">
          <div>
            <h3 class="card-title">月次売上推移</h3>
            <p class="card-sub">確定・出荷済・完了の販売注文を集計（直近6ヶ月）</p>
          </div>
          <div class="chart-legend"><i></i>売上金額</div>
        </div>
        <div class="chart-wrap">${renderChart(months)}</div>
      </div>

      <div class="card">
        <div class="card-head">
          <div>
            <h3 class="card-title">在庫アラート</h3>
            <p class="card-sub">引当可能在庫が安全在庫を下回る商品</p>
          </div>
          <button class="card-link" data-page-link="inventory">すべて見る</button>
        </div>
        <div class="low-stock-list">${lowStockHtml}</div>
      </div>
    </div>

    <div class="card table-card">
      <div class="card-head" style="padding-bottom:16px">
        <div>
          <h3 class="card-title">最近の販売注文</h3>
          <p class="card-sub">直近の受注状況</p>
        </div>
        <button class="card-link" data-page-link="orders">販売注文をすべて見る</button>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>注文番号</th><th>顧客</th><th>注文日</th><th>納品希望日</th>
              <th class="num">明細</th><th class="num">金額</th><th>ステータス</th><th>作成元</th>
            </tr>
          </thead>
          <tbody>${recent.length ? recent.map(orderRow).join('') : emptyRow(8, '販売注文がまだありません')}</tbody>
        </table>
      </div>
    </div>`;
}

function renderChart(months) {
  const W = 720, H = 240, PL = 48, PR = 16, PT = 24, PB = 30;
  const innerW = W - PL - PR;
  const innerH = H - PT - PB;
  const values = months.map((m) => Number(m.revenue) || 0);
  const rawMax = Math.max(...values, 1);
  const step = Math.pow(10, Math.floor(Math.log10(rawMax)));
  const max = Math.ceil(rawMax / step) * step || 1;
  const baseY = PT + innerH;
  const n = months.length;
  const x = (i) => PL + (n <= 1 ? innerW / 2 : (innerW * i) / (n - 1));
  const y = (v) => PT + innerH * (1 - v / max);

  const grid = [0, 0.25, 0.5, 0.75, 1].map((p) => {
    const gy = PT + innerH * p;
    const val = max * (1 - p);
    return `<line x1="${PL}" y1="${gy}" x2="${W - PR}" y2="${gy}" stroke="#eef2f7" stroke-width="1"/>
      <text x="${PL - 8}" y="${gy + 3}" text-anchor="end" font-size="9.5" fill="#94a3b8">${fmtCompact(val)}</text>`;
  }).join('');

  const points = months.map((m, i) => ({ x: x(i), y: y(values[i]), v: values[i], label: m.label }));
  const line = points.map((p, i) => `${i === 0 ? 'M' : 'L'}${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(' ');
  const area = `M${points[0].x.toFixed(1)},${baseY} L${points.map((p) => `${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(' L')} L${points[points.length - 1].x.toFixed(1)},${baseY} Z`;

  const dots = points.map((p, i) => {
    const current = i === points.length - 1;
    return `<circle cx="${p.x}" cy="${p.y}" r="${current ? 3.6 : 3}" fill="#fff" stroke="${current ? '#0ea5e9' : '#2563eb'}" stroke-width="2">
        <title>${escapeHtml(months[i].label)}: ${fmtMoney(p.v)}</title>
      </circle>
      ${p.v > 0 ? `<text x="${p.x}" y="${p.y - 10}" text-anchor="middle" font-size="9.5" font-weight="700" fill="${current ? '#0284c7' : '#475569'}">${fmtCompact(p.v)}</text>` : ''}`;
  }).join('');

  const labels = points.map((p, i) =>
    `<text x="${p.x}" y="${H - 8}" text-anchor="middle" font-size="10" font-weight="${i === points.length - 1 ? '700' : '500'}" fill="${i === points.length - 1 ? '#0284c7' : '#94a3b8'}">${escapeHtml(months[i].label)}</text>`
  ).join('');

  return `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="月次売上推移">
    <defs>
      <linearGradient id="areaGrad" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0%" stop-color="#3b82f6" stop-opacity=".22"/>
        <stop offset="100%" stop-color="#3b82f6" stop-opacity="0"/>
      </linearGradient>
    </defs>
    ${grid}
    <path d="${area}" fill="url(#areaGrad)"/>
    <path d="${line}" fill="none" stroke="#2563eb" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"/>
    ${dots}${labels}
  </svg>`;
}

/* ===== Sales orders ===== */
function orderRow(o) {
  return `<tr class="clickable" data-order-no="${escapeAttr(o.order_no)}">
    <td>
      <div class="mono">${escapeHtml(o.order_no)}</div>
      ${o.notes ? `<div class="cell-sub">${escapeHtml(o.notes).slice(0, 28)}</div>` : ''}
    </td>
    <td><div class="cell-main">${escapeHtml(o.customer_name)}</div><div class="cell-sub">${escapeHtml(o.customer_country || '')}</div></td>
    <td>${fmtDate(o.order_date)}</td>
    <td>${fmtDate(o.required_date)}</td>
    <td class="num">${o.item_count || 0}</td>
    <td class="num amount">${fmtMoney(o.total_amount)}</td>
    <td>${badge(ORDER_STATUS, o.status)}</td>
    <td>${creatorTag(o.created_by)}</td>
  </tr>`;
}

function renderOrders() {
  const keyword = state.orderKeyword.trim().toLowerCase();
  const filtered = state.orders.filter((o) => {
    const byStatus = !state.orderStatus || o.status === state.orderStatus;
    const byKeyword = !keyword ||
      [o.order_no, o.customer_name, o.notes].some((v) => String(v || '').toLowerCase().includes(keyword));
    return byStatus && byKeyword;
  });
  $('#orderRows').innerHTML = filtered.length ? filtered.map(orderRow).join('') : emptyRow(8, '条件に一致する販売注文がありません');
  $('#orderMeta').textContent = `${filtered.length} 件`;
}

/* ===== Purchase requests ===== */
function purchaseRow(p) {
  return `<tr class="clickable" data-request-no="${escapeAttr(p.request_no)}">
    <td><div class="mono">${escapeHtml(p.request_no)}</div></td>
    <td><div class="cell-main">${escapeHtml(p.supplier_name)}</div><div class="cell-sub">${escapeHtml(p.supplier_country || '')}</div></td>
    <td>${p.sales_order_no ? `<span class="mono">${escapeHtml(p.sales_order_no)}</span>` : '<span class="muted">—</span>'}</td>
    <td>${fmtDate(p.request_date)}</td>
    <td class="num">${p.item_count || 0}</td>
    <td class="num amount">${fmtMoney(p.total_amount)}</td>
    <td>${badge(PURCHASE_STATUS, p.status)}</td>
    <td>${creatorTag(p.created_by)}</td>
  </tr>`;
}

function renderPurchases() {
  const keyword = state.purchaseKeyword.trim().toLowerCase();
  const filtered = state.purchases.filter((p) => {
    const byStatus = !state.purchaseStatus || p.status === state.purchaseStatus;
    const byKeyword = !keyword ||
      [p.request_no, p.supplier_name, p.sales_order_no, p.notes].some((v) => String(v || '').toLowerCase().includes(keyword));
    return byStatus && byKeyword;
  });
  $('#purchaseRows').innerHTML = filtered.length ? filtered.map(purchaseRow).join('') : emptyRow(8, '条件に一致する購買申請がありません');
  $('#purchaseMeta').textContent = `${filtered.length} 件`;
}

/* ===== Inventory ===== */
function renderInventory() {
  const keyword = state.invKeyword.trim().toLowerCase();
  const filtered = state.inventory.filter((item) => {
    const byKeyword = !keyword ||
      [item.code, item.name, item.category].some((v) => String(v || '').toLowerCase().includes(keyword));
    const byCategory = !state.invCategory || item.category === state.invCategory;
    const byLow = !state.invLowOnly || item.stock_status === '不足';
    return byKeyword && byCategory && byLow;
  });

  const lowCount = state.inventory.filter((i) => i.stock_status === '不足').length;
  const totalValue = state.inventory.reduce((sum, i) => sum + i.quantity_on_hand * i.cost_price, 0);
  $('#invStats').innerHTML = `
    <span class="inv-stat">登録商品 <b>${state.inventory.length}</b> 点</span>
    <span class="inv-stat">在庫不足 <b class="red">${lowCount}</b> 品目</span>
    <span class="inv-stat">在庫総額 <b>${fmtCompact(totalValue)}</b></span>`;

  $('#inventoryRows').innerHTML = filtered.length
    ? filtered.map((item) => {
        const available = Number(item.quantity_available) || 0;
        const safety = Number(item.safety_stock) || 1;
        const pct = Math.max(2, Math.min(100, Math.round((Math.max(available, 0) / (safety * 2)) * 100)));
        const levelCls = item.stock_status === '不足' ? 'low' : item.stock_status === '注意' ? 'warn' : '';
        return `<tr>
          <td class="mono">${escapeHtml(item.code)}</td>
          <td><div class="cell-main">${escapeHtml(item.name)}</div><div class="cell-sub">${escapeHtml(item.unit)} · ${escapeHtml(item.supplier_name || '')}</div></td>
          <td>${escapeHtml(item.category)}</td>
          <td>${escapeHtml(item.warehouse)}</td>
          <td class="num">${Number(item.quantity_on_hand).toLocaleString('ja-JP')}</td>
          <td class="num">${Number(item.quantity_reserved).toLocaleString('ja-JP')}</td>
          <td class="num"><strong style="color:${available < 0 ? '#dc2626' : 'inherit'}">${available.toLocaleString('ja-JP')}</strong></td>
          <td class="num">${Number(item.quantity_on_order).toLocaleString('ja-JP')}</td>
          <td class="num">${Number(item.safety_stock).toLocaleString('ja-JP')}</td>
          <td>
            <div class="level-cell">
              <div class="level-track ${levelCls}"><i style="width:${pct}%"></i></div>
              ${stockBadge(item.stock_status)}
            </div>
          </td>
        </tr>`;
      }).join('')
    : emptyRow(10, '条件に一致する商品がありません');

  $('#invMeta').textContent = `${filtered.length} 件`;
}

function emptyRow(cols, message) {
  return `<tr><td colspan="${cols}" class="empty-row">${escapeHtml(message)}</td></tr>`;
}

/* ===== Page switching ===== */
function renderCurrentPage() {
  if (state.page === 'dashboard') renderDashboard();
  if (state.page === 'orders') renderOrders();
  if (state.page === 'purchase') renderPurchases();
  if (state.page === 'inventory') renderInventory();
}

function setPage(page) {
  if (!PAGE_META[page]) return;
  state.page = page;
  $$('.nav-item').forEach((btn) => btn.classList.toggle('active', btn.dataset.page === page));
  $$('.page').forEach((section) => section.classList.toggle('active', section.id === `page-${page}`));
  const [title, desc] = PAGE_META[page];
  $('#pageTitle').textContent = title;
  $('#pageDesc').textContent = desc;
  renderCurrentPage();
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

/* ===== Modal ===== */
function openModal(html, wide = false) {
  $('#modalRoot').innerHTML = `<div class="modal-overlay"><div class="modal ${wide ? 'wide' : ''}" role="dialog" aria-modal="true">${html}</div></div>`;
  document.body.style.overflow = 'hidden';
  const overlay = $('.modal-overlay');
  overlay.addEventListener('click', (e) => {
    if (e.target === overlay) closeModal();
  });
}
function closeModal() {
  $('#modalRoot').innerHTML = '';
  document.body.style.overflow = '';
}

function statusActions(type, status, number) {
  const map = type === 'order' ? ORDER_NEXT : PURCHASE_NEXT;
  const actions = map[status] || [];
  if (!actions.length) return '<span class="muted" style="font-size:11.5px">これ以上の操作はありません</span>';
  return actions.map(([next, label, cls], idx) => {
    const attr = type === 'order' ? 'data-order-status-target' : 'data-purchase-status-target';
    return `<button class="btn btn-sm ${cls}" ${attr}="${escapeAttr(next)}" data-number="${escapeAttr(number)}" ${idx === 0 ? '' : ''}>${escapeHtml(label)}</button>`;
  }).join('');
}

async function openOrderDetail(orderNo) {
  try {
    const o = await api(`/api/sales-orders/${encodeURIComponent(orderNo)}`);
    const itemRows = o.items.map((item) => `
      <tr>
        <td><div class="cell-main">${escapeHtml(item.product_name)}</div><div class="cell-sub">${escapeHtml(item.product_code)} · ${escapeHtml(item.unit)}</div></td>
        <td class="num">${Number(item.quantity).toLocaleString('ja-JP')}</td>
        <td class="num">${fmtMoney(item.unit_price)}</td>
        <td class="num amount">${fmtMoney(item.amount)}</td>
        <td class="num">${Number(item.quantity_available_for_order).toLocaleString('ja-JP')}</td>
        <td class="num">${item.shortage > 0 ? `<strong style="color:#dc2626">${item.shortage}</strong>` : '<span class="muted">0</span>'}</td>
      </tr>`).join('');

    const shortageBox = o.shortages && o.shortages.length
      ? `<div class="note-box warn">
          <strong>在庫不足があります。</strong> 不足分の購買申請ドラフトをAIエージェントが作成できます。
          <div class="shortage-list">
            ${o.shortages.map((s) => `<div class="shortage-item"><span>${escapeHtml(s.product_name)}（${escapeHtml(s.product_code)}）</span><b>不足 ${s.quantity} ${escapeHtml(s.unit)}</b></div>`).join('')}
          </div>
          <div style="margin-top:10px">
            <button class="btn btn-sm btn-accent" data-ai-purchase="${escapeAttr(o.order_no)}">${ICONS.spark} 購買申請ドラフトをAIで作成</button>
          </div>
        </div>`
      : '';

    openModal(`
      <div class="modal-head">
        <div>
          <h2><span class="mono">${escapeHtml(o.order_no)}</span> ${badge(ORDER_STATUS, o.status)}</h2>
          <p>販売注文の明細</p>
        </div>
        <button class="icon-btn" data-modal-close aria-label="閉じる"><svg viewBox="0 0 24 24"><path d="M6 6l12 12M18 6 6 18"/></svg></button>
      </div>
      <div class="modal-body">
        <div class="detail-grid">
          <div class="detail-item"><label>顧客</label><div>${escapeHtml(o.customer_name)}<div class="sub">${escapeHtml(o.customer_code)} · ${escapeHtml(o.customer_country)}</div></div></div>
          <div class="detail-item"><label>注文日</label><div>${fmtDate(o.order_date)}</div></div>
          <div class="detail-item"><label>納品希望日</label><div>${fmtDate(o.required_date)}</div></div>
          <div class="detail-item"><label>作成元</label><div>${creatorTag(o.created_by)}</div></div>
          <div class="detail-item"><label>担当・連絡先</label><div>${escapeHtml(o.customer_contact || '—')}<div class="sub">${escapeHtml(o.customer_email || '')}</div></div></div>
          <div class="detail-item"><label>通貨</label><div>${escapeHtml(o.currency || 'JPY')}</div></div>
        </div>

        <div class="section-title">明細 <span>${o.items.length} 行</span></div>
        <div class="table-wrap">
          <table class="items-table">
            <thead><tr><th>商品</th><th class="num">数量</th><th class="num">単価</th><th class="num">金額</th><th class="num">引当可能在庫</th><th class="num">不足</th></tr></thead>
            <tbody>${itemRows}</tbody>
          </table>
        </div>
        <div class="total-line"><span>合計金額</span><b>${fmtMoney(o.total_amount)}</b></div>
        ${o.notes ? `<div class="note-box">備考: ${escapeHtml(o.notes)}</div>` : ''}
        ${shortageBox}
      </div>
      <div class="modal-foot">
        <div class="left">${statusActions('order', o.status, o.order_no)}</div>
        <button class="btn btn-ghost btn-sm" data-modal-close>閉じる</button>
      </div>
    `, true);
  } catch (err) {
    toast(err.message, 'error');
  }
}

async function openPurchaseDetail(requestNo) {
  try {
    const p = await api(`/api/purchase-requests/${encodeURIComponent(requestNo)}`);
    const itemRows = p.items.map((item) => `
      <tr>
        <td><div class="cell-main">${escapeHtml(item.product_name)}</div><div class="cell-sub">${escapeHtml(item.product_code)} · ${escapeHtml(item.unit)}</div></td>
        <td class="num">${Number(item.quantity).toLocaleString('ja-JP')}</td>
        <td class="num">${fmtMoney(item.unit_price)}</td>
        <td class="num amount">${fmtMoney(item.amount)}</td>
      </tr>`).join('');
    openModal(`
      <div class="modal-head">
        <div>
          <h2><span class="mono">${escapeHtml(p.request_no)}</span> ${badge(PURCHASE_STATUS, p.status)}</h2>
          <p>購買申請の明細</p>
        </div>
        <button class="icon-btn" data-modal-close aria-label="閉じる"><svg viewBox="0 0 24 24"><path d="M6 6l12 12M18 6 6 18"/></svg></button>
      </div>
      <div class="modal-body">
        <div class="detail-grid">
          <div class="detail-item"><label>仕入先</label><div>${escapeHtml(p.supplier_name)}<div class="sub">${escapeHtml(p.supplier_code)} · ${escapeHtml(p.supplier_country)}</div></div></div>
          <div class="detail-item"><label>対象販売注文</label><div>${p.sales_order_no ? `<span class="mono">${escapeHtml(p.sales_order_no)}</span>` : '—'}<div class="sub">${escapeHtml(p.customer_name || '')}</div></div></div>
          <div class="detail-item"><label>申請日</label><div>${fmtDate(p.request_date)}</div></div>
          <div class="detail-item"><label>リードタイム</label><div>${p.lead_time_days ? `${p.lead_time_days} 日` : '—'}</div></div>
          <div class="detail-item"><label>作成元</label><div>${creatorTag(p.created_by)}</div></div>
          <div class="detail-item"><label>ステータス</label><div>${badge(PURCHASE_STATUS, p.status)}</div></div>
        </div>
        <div class="section-title">明細 <span>${p.items.length} 行</span></div>
        <div class="table-wrap">
          <table class="items-table">
            <thead><tr><th>商品</th><th class="num">数量</th><th class="num">仕入単価</th><th class="num">金額</th></tr></thead>
            <tbody>${itemRows}</tbody>
          </table>
        </div>
        <div class="total-line"><span>合計金額</span><b>${fmtMoney(p.total_amount)}</b></div>
        ${p.notes ? `<div class="note-box">備考: ${escapeHtml(p.notes)}</div>` : ''}
      </div>
      <div class="modal-foot">
        <div class="left">${statusActions('purchase', p.status, p.request_no)}</div>
        <button class="btn btn-ghost btn-sm" data-modal-close>閉じる</button>
      </div>
    `);
  } catch (err) {
    toast(err.message, 'error');
  }
}

async function changeOrderStatus(orderNo, status) {
  try {
    await api(`/api/sales-orders/${encodeURIComponent(orderNo)}/status`, {
      method: 'PATCH',
      body: JSON.stringify({ status }),
    });
    toast(`販売注文 ${orderNo} を「${status}」に変更しました`);
    await refreshAll();
    closeModal();
  } catch (err) {
    toast(err.message, 'error');
  }
}

async function changePurchaseStatus(requestNo, status) {
  try {
    await api(`/api/purchase-requests/${encodeURIComponent(requestNo)}/status`, {
      method: 'PATCH',
      body: JSON.stringify({ status }),
    });
    toast(`購買申請 ${requestNo} を「${status}」に変更しました`);
    await refreshAll();
    closeModal();
  } catch (err) {
    toast(err.message, 'error');
  }
}

/* ===== New sales order ===== */
function openNewOrderModal() {
  const today = new Date();
  const required = new Date(today.getTime() + 14 * 86400000).toISOString().slice(0, 10);
  const customerOptions = state.customers
    .map((c) => `<option value="${escapeAttr(c.name)}">${escapeHtml(c.country)}</option>`)
    .join('');

  openModal(`
    <div class="modal-head">
      <div>
        <h2>新規販売注文</h2>
        <p>入力した内容は「下書き」として保存されます</p>
      </div>
      <button class="icon-btn" data-modal-close aria-label="閉じる"><svg viewBox="0 0 24 24"><path d="M6 6l12 12M18 6 6 18"/></svg></button>
    </div>
    <div class="modal-body">
      <div class="form-grid">
        <div class="field full">
          <label>顧客名 *</label>
          <input id="noCustomer" list="customerOptions" placeholder="顧客名を入力（未登録の場合は新規登録されます）" autocomplete="off">
          <datalist id="customerOptions">${customerOptions}</datalist>
        </div>
        <div class="field"><label>納品希望日</label><input type="date" id="noRequired" value="${required}"></div>
        <div class="field"><label>作成時のステータス</label><input value="下書き" disabled></div>
        <div class="field full"><label>備考</label><textarea id="noNotes" placeholder="例: 顧客からの見積依頼、納期希望など"></textarea></div>
      </div>
      <div class="section-title">明細 <span>商品と数量を入力してください</span></div>
      <div class="form-item-head"><span>商品 *</span><span>数量</span><span>販売単価</span><span></span></div>
      <div class="form-items" id="noItems"></div>
      <button type="button" class="btn btn-ghost btn-sm add-row" id="noAddRow">${ICONS.plus} 明細を追加</button>
      <div class="form-total">合計金額 <b id="noTotal">¥0</b></div>
    </div>
    <div class="modal-foot">
      <button class="btn btn-ghost btn-sm" data-modal-close>キャンセル</button>
      <button class="btn btn-primary btn-sm" id="noSubmit">下書きで作成</button>
    </div>
  `, true);

  const itemsRoot = $('#noItems');
  const addItemRow = () => {
    const row = document.createElement('div');
    row.className = 'form-item-row';
    row.innerHTML = `
      <select class="item-product">
        <option value="">商品を選択</option>
        ${state.products.map((p) => `<option value="${escapeAttr(p.code)}" data-price="${p.unit_price}">${escapeHtml(p.code)} ${escapeHtml(p.name)}（在庫 ${p.quantity_available}）</option>`).join('')}
      </select>
      <input type="number" class="item-qty" min="1" value="1">
      <input type="number" class="item-price" min="0" placeholder="単価">
      <button type="button" class="icon-btn" title="削除">${ICONS.trash}</button>`;
    itemsRoot.appendChild(row);
    row.querySelector('select').addEventListener('change', (e) => {
      const opt = e.target.selectedOptions[0];
      row.querySelector('.item-price').value = opt && opt.dataset.price ? opt.dataset.price : '';
      updateTotal();
    });
    row.querySelectorAll('input').forEach((input) => input.addEventListener('input', updateTotal));
    row.querySelector('button').addEventListener('click', () => {
      if (itemsRoot.children.length > 1) {
        row.remove();
        updateTotal();
      } else {
        toast('明細は1行以上必要です', 'error');
      }
    });
  };

  const updateTotal = () => {
    let total = 0;
    $$('.form-item-row', itemsRoot).forEach((row) => {
      const qty = Number(row.querySelector('.item-qty').value) || 0;
      const price = Number(row.querySelector('.item-price').value) || 0;
      total += qty * price;
    });
    $('#noTotal').textContent = fmtMoney(total);
  };

  $('#noAddRow').addEventListener('click', addItemRow);
  addItemRow();
  $('#noCustomer').focus();

  $('#noSubmit').addEventListener('click', async () => {
    const customerName = $('#noCustomer').value.trim();
    const items = $$('.form-item-row', itemsRoot)
      .map((row) => ({
        product_code: row.querySelector('.item-product').value,
        quantity: Number(row.querySelector('.item-qty').value),
        unit_price: row.querySelector('.item-price').value ? Number(row.querySelector('.item-price').value) : null,
      }))
      .filter((i) => i.product_code && i.quantity > 0);
    if (!customerName) return toast('顧客名を入力してください', 'error');
    if (!items.length) return toast('商品と数量を入力してください', 'error');
    const btn = $('#noSubmit');
    btn.disabled = true;
    try {
      const order = await api('/api/sales-orders', {
        method: 'POST',
        body: JSON.stringify({
          customer_name: customerName,
          required_date: $('#noRequired').value,
          notes: $('#noNotes').value.trim(),
          status: '下書き',
          items,
        }),
      });
      toast(`販売注文 ${order.order_no} を下書きで作成しました`);
      closeModal();
      await refreshAll();
      openOrderDetail(order.order_no);
    } catch (err) {
      toast(err.message, 'error');
      btn.disabled = false;
    }
  });
}

/* ===== Chat ===== */
function openChat(prefill = '', autoSend = false) {
  $('#chatPanel').classList.add('open');
  $('#chatOverlay').classList.add('open');
  const textarea = $('#chatTextarea');
  if (prefill) {
    textarea.value = prefill;
    autoResizeTextarea();
  }
  if (autoSend && prefill) {
    sendChat(prefill);
  } else {
    setTimeout(() => textarea.focus(), 260);
  }
}
function closeChat() {
  $('#chatPanel').classList.remove('open');
  $('#chatOverlay').classList.remove('open');
}

function scrollChat() {
  const body = $('#chatBody');
  body.scrollTop = body.scrollHeight;
}

function appendMessage(role, text, actions = []) {
  const welcome = $('.chat-welcome');
  if (welcome) welcome.remove();
  const wrap = document.createElement('div');
  wrap.className = `msg ${role}`;
  if (role === 'user') {
    wrap.innerHTML = `<div class="msg-bubble">${escapeHtml(text).replace(/\n/g, '<br>')}</div>`;
  } else {
    const chips = actions && actions.length
      ? `<div class="msg-actions">${actions.map((a) => {
          const attr = a.type === 'sales_order' ? 'data-order-no' : 'data-request-no';
          const icon = a.type === 'sales_order' ? ICONS.order : ICONS.cart;
          return `<button class="action-chip" ${attr}="${escapeAttr(a.number)}">${icon}${escapeHtml(a.label)}</button>`;
        }).join('')}</div>`
      : '';
    wrap.innerHTML = `<div class="msg-avatar">${ICONS.spark}</div><div><div class="msg-bubble">${mdToHtml(text)}${chips}</div></div>`;
  }
  $('#chatBody').appendChild(wrap);
  scrollChat();
  return wrap;
}

function appendTyping() {
  const wrap = document.createElement('div');
  wrap.className = 'msg agent';
  wrap.id = 'typingMsg';
  wrap.innerHTML = `<div class="msg-avatar">${ICONS.spark}</div><div class="msg-bubble"><span class="typing"><i></i><i></i><i></i></span></div>`;
  $('#chatBody').appendChild(wrap);
  scrollChat();
}

function removeTyping() {
  const el = $('#typingMsg');
  if (el) el.remove();
}

async function sendChat(text) {
  const message = String(text || '').trim();
  if (!message || state.chatBusy) return;
  state.chatBusy = true;
  $('#chatSendBtn').disabled = true;
  $('#chatTextarea').disabled = true;
  appendMessage('user', message);
  appendTyping();
  $('#chatSuggestions').style.display = 'none';

  try {
    const result = await api('/api/chat', {
      method: 'POST',
      body: JSON.stringify({ session_id: state.sessionId, message }),
    });
    removeTyping();
    appendMessage('agent', result.reply || '処理を完了しました。', result.actions || []);
    if (result.actions && result.actions.length) {
      await refreshAll();
      toast('AIエージェントが下書きを作成しました。一覧に反映されました。');
    }
  } catch (err) {
    removeTyping();
    const wrap = appendMessage('agent', '');
    wrap.querySelector('.msg-bubble').classList.add('error');
    wrap.querySelector('.msg-bubble').innerHTML = `<strong>エラーが発生しました。</strong><br>${escapeHtml(err.message)}`;
  } finally {
    state.chatBusy = false;
    $('#chatSendBtn').disabled = false;
    $('#chatTextarea').disabled = false;
    $('#chatSuggestions').style.display = '';
    scrollChat();
  }
}

function mdToHtml(src) {
  const lines = String(src || '').replace(/\r/g, '').split('\n');
  let html = '';
  let i = 0;
  let para = [];
  const flush = () => {
    if (para.length) {
      html += `<p>${inlineMd(para.join(' '))}</p>`;
      para = [];
    }
  };
  const splitRow = (line) => line.trim().replace(/^\|/, '').replace(/\|$/, '').split('|').map((s) => s.trim());

  while (i < lines.length) {
    const line = lines[i];
    if (line.trim().startsWith('```')) {
      flush();
      const code = [];
      i++;
      while (i < lines.length && !lines[i].trim().startsWith('```')) { code.push(lines[i]); i++; }
      i++;
      html += `<pre><code>${escapeHtml(code.join('\n'))}</code></pre>`;
      continue;
    }
    if (/^\s*\|.*\|\s*$/.test(line) && i + 1 < lines.length && /^\s*\|[\s:|-]+\|\s*$/.test(lines[i + 1])) {
      flush();
      const header = splitRow(line);
      i += 2;
      const rows = [];
      while (i < lines.length && /^\s*\|.*\|\s*$/.test(lines[i])) { rows.push(splitRow(lines[i])); i++; }
      html += `<table><thead><tr>${header.map((h) => `<th>${inlineMd(h)}</th>`).join('')}</tr></thead><tbody>${rows
        .map((r) => `<tr>${r.map((c) => `<td>${inlineMd(c)}</td>`).join('')}</tr>`)
        .join('')}</tbody></table>`;
      continue;
    }
    const heading = line.match(/^(#{1,4})\s+(.*)$/);
    if (heading) {
      flush();
      const level = Math.min(4, heading[1].length + 2);
      html += `<h${level}>${inlineMd(heading[2])}</h${level}>`;
      i++;
      continue;
    }
    if (/^\s*[-*]\s+/.test(line)) {
      flush();
      const items = [];
      while (i < lines.length && /^\s*[-*]\s+/.test(lines[i])) { items.push(lines[i].replace(/^\s*[-*]\s+/, '')); i++; }
      html += `<ul>${items.map((x) => `<li>${inlineMd(x)}</li>`).join('')}</ul>`;
      continue;
    }
    if (/^\s*\d+[.)]\s+/.test(line)) {
      flush();
      const items = [];
      while (i < lines.length && /^\s*\d+[.)]\s+/.test(lines[i])) { items.push(lines[i].replace(/^\s*\d+[.)]\s+/, '')); i++; }
      html += `<ol>${items.map((x) => `<li>${inlineMd(x)}</li>`).join('')}</ol>`;
      continue;
    }
    if (!line.trim()) { flush(); i++; continue; }
    para.push(line.trim());
    i++;
  }
  flush();
  return html || '<p></p>';
}

function inlineMd(s) {
  let t = escapeHtml(s);
  t = t.replace(/`([^`]+)`/g, '<code>$1</code>');
  t = t.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
  t = t.replace(/\[([^\]]+)\]\((https?:\/\/[^)]+)\)/g, '<a href="$2" target="_blank" rel="noopener">$1</a>');
  return t;
}

function autoResizeTextarea() {
  const textarea = $('#chatTextarea');
  textarea.style.height = 'auto';
  textarea.style.height = `${Math.min(textarea.scrollHeight, 130)}px`;
}

async function resetChat() {
  try {
    await api('/api/chat/reset', {
      method: 'POST',
      body: JSON.stringify({ session_id: state.sessionId }),
    });
  } catch (_) { /* ignore */ }
  state.sessionId = `sess-${Date.now()}`;
  sessionStorage.setItem('nexty_agent_session', state.sessionId);
  $('#chatBody').innerHTML = `
    <div class="chat-welcome">
      <p class="chat-kicker">AI ASSISTANT</p>
      <h3>販売・購買の下書きを<br>お手伝いします</h3>
      <p>電子部品・半導体の顧客ニーズを伝えると販売注文ドラフトを作成します。続けて「このニーズに必要な購買内容は？」と聞くと、在庫状況から不足分の購買申請ドラフトを作成します。注文番号を直接指定することもできます。</p>
    </div>`;
  $('#chatSuggestions').style.display = '';
  toast('会話をリセットしました');
}

/* ===== Event wiring ===== */
function bindEvents() {
  $$('.nav-item').forEach((btn) => btn.addEventListener('click', () => setPage(btn.dataset.page)));

  document.addEventListener('click', (e) => {
    const pageLink = e.target.closest('[data-page-link]');
    if (pageLink) { setPage(pageLink.dataset.pageLink); return; }

    const modalClose = e.target.closest('[data-modal-close]');
    if (modalClose) { closeModal(); return; }

    const orderStatus = e.target.closest('[data-order-status-target]');
    if (orderStatus) {
      changeOrderStatus(orderStatus.dataset.number, orderStatus.dataset.orderStatusTarget);
      return;
    }
    const purchaseStatus = e.target.closest('[data-purchase-status-target]');
    if (purchaseStatus) {
      changePurchaseStatus(purchaseStatus.dataset.number, purchaseStatus.dataset.purchaseStatusTarget);
      return;
    }
    const aiPurchase = e.target.closest('[data-ai-purchase]');
    if (aiPurchase) {
      closeModal();
      openChat(`販売注文 ${aiPurchase.dataset.aiPurchase} の在庫不足分から、購買申請のドラフトを作成してください。`, true);
      return;
    }

    const orderEl = e.target.closest('[data-order-no]');
    if (orderEl) { openOrderDetail(orderEl.dataset.orderNo); return; }
    const purchaseEl = e.target.closest('[data-request-no]');
    if (purchaseEl) { openPurchaseDetail(purchaseEl.dataset.requestNo); return; }
  });

  $('#orderTabs').addEventListener('click', (e) => {
    const tab = e.target.closest('.tab');
    if (!tab) return;
    $$('#orderTabs .tab').forEach((t) => t.classList.toggle('active', t === tab));
    state.orderStatus = tab.dataset.status;
    renderOrders();
  });
  $('#purchaseTabs').addEventListener('click', (e) => {
    const tab = e.target.closest('.tab');
    if (!tab) return;
    $$('#purchaseTabs .tab').forEach((t) => t.classList.toggle('active', t === tab));
    state.purchaseStatus = tab.dataset.status;
    renderPurchases();
  });

  let orderTimer;
  $('#orderSearch').addEventListener('input', (e) => {
    clearTimeout(orderTimer);
    orderTimer = setTimeout(() => { state.orderKeyword = e.target.value; renderOrders(); }, 160);
  });
  let purchaseTimer;
  $('#purchaseSearch').addEventListener('input', (e) => {
    clearTimeout(purchaseTimer);
    purchaseTimer = setTimeout(() => { state.purchaseKeyword = e.target.value; renderPurchases(); }, 160);
  });
  let invTimer;
  $('#invSearch').addEventListener('input', (e) => {
    clearTimeout(invTimer);
    invTimer = setTimeout(() => { state.invKeyword = e.target.value; renderInventory(); }, 160);
  });
  $('#invCategory').addEventListener('change', (e) => { state.invCategory = e.target.value; renderInventory(); });
  $('#invLowOnly').addEventListener('change', (e) => { state.invLowOnly = e.target.checked; renderInventory(); });

  $('#newOrderBtn').addEventListener('click', openNewOrderModal);

  $('#topAgentBtn').addEventListener('click', () => openChat());
  $('#sidebarAgentBtn').addEventListener('click', () => openChat());
  $('#chatCloseBtn').addEventListener('click', closeChat);
  $('#chatOverlay').addEventListener('click', closeChat);
  $('#chatResetBtn').addEventListener('click', resetChat);
  $('#aiPurchaseBtn').addEventListener('click', () =>
    openChat('購買申請のドラフトを作成してください。対象の販売注文は SO-2026-0016 です。')
  );

  $('#chatSuggestions').addEventListener('click', (e) => {
    const btn = e.target.closest('.suggestion');
    if (!btn) return;
    openChat(btn.dataset.prompt);
  });

  $('#chatForm').addEventListener('submit', (e) => {
    e.preventDefault();
    const textarea = $('#chatTextarea');
    const text = textarea.value.trim();
    if (!text) return;
    textarea.value = '';
    autoResizeTextarea();
    sendChat(text);
  });
  $('#chatTextarea').addEventListener('input', autoResizeTextarea);
  $('#chatTextarea').addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) {
      e.preventDefault();
      $('#chatForm').requestSubmit();
    }
  });

  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      if ($('#modalRoot').innerHTML) closeModal();
      else if ($('#chatPanel').classList.contains('open')) closeChat();
    }
  });
}

/* ===== Init ===== */
async function init() {
  const now = new Date();
  $('#todayLabel').textContent = new Intl.DateTimeFormat('ja-JP', { dateStyle: 'full' }).format(now);

  try {
    const [health] = await Promise.all([
      api('/api/health'),
      loadSummary(),
      loadOrders(),
      loadPurchases(),
      loadInventory(),
      loadMasters(),
    ]);
    if (health.configured === 'true') {
      $('#agentModelLabel').textContent = `deepagents / ${health.model}`;
    } else {
      $('#agentModelLabel').textContent = 'LLM未設定';
    }
  } catch (err) {
    toast(`データの読み込みに失敗しました: ${err.message}`, 'error');
  }

  $('#invCategory').innerHTML = '<option value="">すべてのカテゴリ</option>' +
    state.categories.map((c) => `<option value="${escapeAttr(c)}">${escapeHtml(c)}</option>`).join('');

  bindEvents();
  updateNavCounts();
  renderDashboard();
}

init();
