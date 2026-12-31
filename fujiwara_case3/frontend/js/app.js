import { api } from "./api.js";
import { state, on, emit } from "./store.js";
import { escapeHtml, skeleton, toast } from "./ui.js";
import * as dashboardView from "./views/dashboard.js";
import * as plansView from "./views/plans.js";
import * as ordersView from "./views/orders.js";
import * as inventoryView from "./views/inventory.js";
import * as purchaseView from "./views/purchase.js";
import * as agentView from "./views/agent.js";

const ICONS = {
  dashboard:
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><rect x="3" y="3" width="7.5" height="9" rx="1.6"/><rect x="13.5" y="3" width="7.5" height="5.5" rx="1.6"/><rect x="13.5" y="11.5" width="7.5" height="9.5" rx="1.6"/><rect x="3" y="15" width="7.5" height="6" rx="1.6"/></svg>',
  plans:
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M4 4.5h16v15H4z"/><path d="M4 9.5h16M9.5 9.5v10"/></svg>',
  orders:
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M6 3.5h12v17l-3-1.8-3 1.8-3-1.8-3 1.8z"/><path d="M9 8h6M9 11.5h6M9 15h3"/></svg>',
  inventory:
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M3.5 8 12 3.5 20.5 8v8L12 20.5 3.5 16z"/><path d="M3.5 8 12 12.5 20.5 8M12 12.5v8"/></svg>',
  purchase:
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M4 4.5h3l2.2 10.5h9.1l1.9-7.5H7"/><circle cx="10" cy="19" r="1.4"/><circle cx="17.5" cy="19" r="1.4"/></svg>',
  agent:
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M12 3.5l1.9 4.1 4.6.6-3.4 3.2.9 4.6-4-2.2-4 2.2.9-4.6L5.5 8.2l4.6-.6z"/></svg>',
};

const ROUTES = {
  dashboard: {
    title: "ダッシュボード",
    sub: "販売計画・受注・在庫・購買の全体状況",
    render: dashboardView.render,
  },
  plans: {
    title: "販売計画",
    sub: "顧客内示と計画数量、受注残・不足の突合",
    render: plansView.render,
  },
  orders: {
    title: "販売注文",
    sub: "受注の登録と出荷ステータス管理",
    render: ordersView.render,
  },
  inventory: {
    title: "在庫管理",
    sub: "有効在庫・引当・安全在庫の照会（入出庫なし）",
    render: inventoryView.render,
  },
  purchase: {
    title: "購買申請",
    sub: "発注申請と高額案件の決裁",
    render: purchaseView.render,
  },
  agent: {
    title: "販売エージェント",
    sub: "内示増の検出から購買申請までを対話で支援",
    render: agentView.render,
  },
};

const NAV_GROUPS = [
  { label: "サマリ", items: ["dashboard"] },
  { label: "業務メニュー", items: ["plans", "orders", "inventory", "purchase"] },
  { label: "AI アシスタント", items: ["agent"] },
];

let currentRoute = "dashboard";

function buildNav() {
  const nav = document.getElementById("nav");
  nav.innerHTML = NAV_GROUPS.map(
    (group) => `
      <div class="nav-section">${group.label}</div>
      ${group.items
        .map(
          (key) => `
        <a class="nav-item" href="#/${key}" data-route="${key}">
          <span class="nav-icon">${ICONS[key]}</span>
          <span class="nav-label">${ROUTES[key].title}</span>
        </a>`
        )
        .join("")}`
  ).join("");
}

function buildMonthSelect() {
  const select = document.getElementById("month-select");
  select.innerHTML = state.months
    .map((month) => {
      const [year, mon] = month.split("-");
      return `<option value="${month}">${year}年${Number(mon)}月</option>`;
    })
    .join("");
  select.value = state.month;
}

async function renderRoute() {
  const key = (window.location.hash.replace(/^#\/?/, "") || "dashboard").split("?")[0];
  const route = ROUTES[key] ? key : "dashboard";
  currentRoute = route;
  const config = ROUTES[route];

  document.querySelectorAll(".nav-item").forEach((item) => {
    item.classList.toggle("active", item.dataset.route === route);
  });
  document.getElementById("page-title").textContent = config.title;
  document.getElementById("page-sub").textContent = config.sub;
  document.title = `${config.title}｜NEXTY Electronics`;

  const view = document.getElementById("view");
  view.innerHTML = skeleton();
  try {
    await config.render(view);
  } catch (error) {
    console.error(error);
    view.innerHTML = `<div class="card"><div class="empty"><span class="empty-icon">!</span>画面の読み込みに失敗しました<br /><span class="muted">${escapeHtml(
      error.message
    )}</span></div></div>`;
  }
}

function bindShell() {
  document.getElementById("month-select").addEventListener("change", (event) => {
    state.month = event.target.value;
    emit("month-change", state.month);
    renderRoute();
  });
  window.addEventListener("hashchange", renderRoute);

  let timer = null;
  on("data-changed", () => {
    clearTimeout(timer);
    timer = setTimeout(renderRoute, 700);
  });
  on("refresh", () => renderRoute());
}

async function boot() {
  bindShell();
  buildNav();

  try {
    const [months, customers, products] = await Promise.all([
      api.months(),
      api.customers(),
      api.products(),
    ]);
    state.months = months.months;
    state.month = months.default_month;
    state.customers = customers;
    state.products = products;
  } catch (error) {
    console.error(error);
    toast(`初期データの取得に失敗しました: ${error.message}`, "err");
    state.month = state.month || new Date().toISOString().slice(0, 7);
  }

  buildMonthSelect();
  await renderRoute();
}

boot();
