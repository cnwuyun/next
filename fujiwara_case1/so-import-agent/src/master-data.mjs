// 帳票の得意先・品目を Fusion に登録するためのマスタ整備処理。
// 既存があれば再利用し、無い場合のみ作成する（冪等）。
import { summarizeResponse } from './fusion-client.mjs';

// 品目を作成する品目マスタ組織。環境ごとに異なるため FUSION_ITEM_ORGANIZATION_ID で指定する
export const DEFAULT_ITEM_ORGANIZATION_ID = process.env.FUSION_ITEM_ORGANIZATION_ID || '';
const DEFAULT_ITEM_CLASS = 'Root Item Class';
const DEFAULT_ITEM_UOM = 'Ea';
const DEFAULT_ITEM_TYPE = 'Finished Good';

export async function findCustomerByName(client, name, partyNumber) {
  // 日本語名の部分一致は索引に載らないことがあるため、採番した PartyNumber でも照会する
  if (partyNumber) {
    const byNumber = await client.crmRequest('GET', `/accounts?q=PartyNumber='${partyNumber}'&onlyData=true&limit=1`);
    if (byNumber.ok && (byNumber.json?.items || []).length > 0) {
      const a = byNumber.json.items[0];
      return { ok: true, found: [{ PartyId: a.PartyId, PartyNumber: a.PartyNumber, OrganizationName: a.OrganizationName, AccountNumber: a.AccountNumber }] };
    }
  }
  const q = `OrganizationName like '%${name.replace(/'/g, "''")}%'`;
  const res = await client.crmRequest('GET', `/accounts?q=${encodeURIComponent(q)}&onlyData=true&limit=5`);
  if (!res.ok) return { ok: false, httpStatus: res.status, detail: summarizeResponse(res) };
  const items = res.json?.items || [];
  return { ok: true, found: items.map((a) => ({ PartyId: a.PartyId, PartyNumber: a.PartyNumber, OrganizationName: a.OrganizationName, AccountNumber: a.AccountNumber })) };
}

export async function findItemByNumber(client, itemNumber) {
  const q = `ItemNumber='${itemNumber}'`;
  const res = await client.request('GET', `/itemsV2?q=${encodeURIComponent(q)}&onlyData=true&limit=1`);
  if (!res.ok) return { ok: false, httpStatus: res.status, detail: summarizeResponse(res) };
  const item = (res.json?.items || [])[0];
  return { ok: true, found: item ? { ItemId: item.ItemId, ItemNumber: item.ItemNumber } : null };
}

export function buildCustomerPayload(customer, partyNumber) {
  // 住所番号は全社で一意（既存値と衝突しない番号を採番する）
  const addressNumber = String(customer.addressNumber || '900001');
  const payload = {
    // 得意先（組織）を新規作成する。番号系は帳票に無いため本エージェントで採番する
    PartyNumber: partyNumber,
    PartyNumberKey: partyNumber,
    OrganizationName: customer.name,
    Country: customer.country || 'JP',
    SalesProfileNumber: partyNumber,
  };
  if (customer.includeAddressNumber) payload.AddressNumber = addressNumber;
  // 住所は API 側の制約があるため、指定時のみ送る
  if (customer.includeAddress) {
    payload.Address = [
      {
        AddressNumber: addressNumber,
        Country: customer.country || 'JP',
        Address1: customer.address1,
        Address2: customer.address2 || null,
        City: customer.city,
        State: customer.state,
        PostalCode: customer.postalCode,
        PrimaryFlag: true,
        Status: 'A',
      },
    ];
  }
  return payload;
}

export function buildItemPayload(item, organizationId = DEFAULT_ITEM_ORGANIZATION_ID) {
  return {
    ItemNumber: item.productNumber,
    ItemDescription: item.description || item.productNumber,
    OrganizationId: Number(organizationId),
    ItemClass: DEFAULT_ITEM_CLASS,
    PrimaryUOMValue: DEFAULT_ITEM_UOM,
    UserItemTypeValue: DEFAULT_ITEM_TYPE,
    ItemStatusValue: 'Active',
  };
}

export async function ensureCustomer(client, customer, options = {}) {
  const existing = await findCustomerByName(client, customer.name, customer.partyNumber);
  if (!existing.ok) {
    return { status: 'error', stage: '得意先照会', httpStatus: existing.httpStatus, detail: existing.detail };
  }
  if (existing.found.length > 0) {
    return { status: 'existing', customer: existing.found[0] };
  }
  const payload = buildCustomerPayload(customer, customer.partyNumber);
  if (!options.approve) return { status: 'preview', payload };

  const res = await client.crmRequest('POST', '/accounts', payload);
  if (!res.ok) {
    return { status: 'error', stage: '得意先作成', httpStatus: res.status, detail: summarizeResponse(res), payload };
  }
  const created = res.json || {};
  return {
    status: 'created',
    customer: {
      PartyId: created.PartyId,
      PartyNumber: created.PartyNumber,
      OrganizationName: created.OrganizationName,
      AccountNumber: created.AccountNumber,
    },
  };
}

export async function ensureItems(client, order, options = {}) {
  const organizationId = options.organizationId || DEFAULT_ITEM_ORGANIZATION_ID;
  const results = [];
  for (const line of order.lines) {
    const existing = await findItemByNumber(client, line.productNumber);
    if (!existing.ok) {
      results.push({ productNumber: line.productNumber, status: 'error', httpStatus: existing.httpStatus, detail: existing.detail });
      continue;
    }
    if (existing.found) {
      results.push({ productNumber: line.productNumber, status: 'existing', ItemId: existing.found.ItemId });
      continue;
    }
    const payload = buildItemPayload(line, organizationId);
    if (!options.approve) {
      results.push({ productNumber: line.productNumber, status: 'preview', payload });
      continue;
    }
    if (!organizationId) {
      results.push({ productNumber: line.productNumber, status: 'error', detail: 'FUSION_ITEM_ORGANIZATION_ID が未設定です。' });
      continue;
    }
    const res = await client.request('POST', '/itemsV2', payload);
    results.push(
      res.ok
        ? { productNumber: line.productNumber, status: 'created', ItemId: res.json?.ItemId }
        : { productNumber: line.productNumber, status: 'error', httpStatus: res.status, detail: summarizeResponse(res, 400) }
    );
  }
  return results;
}

export function formatMasterReport(customerResult, itemResults) {
  const lines = ['=== マスタ整備結果 ==='];
  const c = customerResult;
  if (c.status === 'existing') {
    lines.push(`得意先: 既存を使用 (PartyId ${c.customer.PartyId} / ${c.customer.OrganizationName})`);
  } else if (c.status === 'created') {
    lines.push(`得意先: 新規作成 (PartyId ${c.customer.PartyId} / ${c.customer.OrganizationName})`);
  } else if (c.status === 'preview') {
    lines.push(`得意先: 作成予定 ${JSON.stringify(c.payload)}`);
  } else {
    lines.push(`得意先: 失敗（${c.stage} / HTTP ${c.httpStatus ?? '不明'}）${c.detail || ''}`);
  }

  const itemLines = itemResults || [];
  const count = (s) => itemLines.filter((r) => r.status === s).length;
  lines.push(`品目: 作成 ${count('created')} / 既存 ${count('existing')} / 失敗 ${count('error')} / 予定 ${count('preview')}`);
  itemLines.forEach((r) => {
    if (r.status === 'error') lines.push(`  - NG ${r.productNumber} (HTTP ${r.httpStatus}) ${r.detail || ''}`);
  });
  return lines.join('\n');
}
