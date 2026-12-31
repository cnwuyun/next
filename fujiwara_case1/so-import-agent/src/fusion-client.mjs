// Fusion Order Hub REST API への薄いクライアント。
// Authorization ヘッダは内部でのみ生成し、ログや例外には含めない。
export function createFusionClient({ baseUrl, crmBaseUrl, user, password, timeoutMs = 60000 }) {
  const authorization = 'Basic ' + Buffer.from(`${user}:${password}`).toString('base64');

  async function send(url, method, body) {
    const headers = { Authorization: authorization, Accept: 'application/json' };
    if (body !== undefined) headers['Content-Type'] = 'application/json';

    const res = await fetch(url, {
      method,
      headers,
      body: body === undefined ? undefined : JSON.stringify(body),
      signal: AbortSignal.timeout(timeoutMs),
    });
    const text = await res.text();
    let json = null;
    try {
      json = JSON.parse(text);
    } catch {
      // テキスト応答（エラーページ等）は text のまま返す
    }
    return { status: res.status, ok: res.ok, json, text };
  }

  function request(method, resourcePath, body) {
    return send(baseUrl + resourcePath, method, body);
  }

  // 得意先（CX アカウント）は別 API 配下
  function crmRequest(method, resourcePath, body) {
    return send(crmBaseUrl + resourcePath, method, body);
  }

  return {
    request,
    crmRequest,

    // 帳票番号による重複チェック
    findOrderBySourceNumber(sourceOrderNumber) {
      const q = `SourceTransactionNumber="${sourceOrderNumber}"`;
      return request(
        'GET',
        `/salesOrdersForOrderHub?q=${encodeURIComponent(q)}&onlyData=true&limit=5`
      );
    },

    createHeader(payload) {
      return request('POST', '/salesOrdersForOrderHub', payload);
    },

    createLine(orderKey, payload) {
      return request(
        'POST',
        `/salesOrdersForOrderHub/${encodeURIComponent(orderKey)}/child/lines`,
        payload
      );
    },

    getOrder(orderKey) {
      return request(
        'GET',
        `/salesOrdersForOrderHub/${encodeURIComponent(orderKey)}?expand=lines&onlyData=true`
      );
    },

    // 明細は expand では返らないため child リソースで取得する
    getLines(orderKey) {
      return request(
        'GET',
        `/salesOrdersForOrderHub/${encodeURIComponent(orderKey)}/child/lines?onlyData=true`
      );
    },
  };
}

// エラー本文をログ用に切り詰める（長大な応答を避ける）
export function summarizeResponse(res, limit = 1200) {
  if (res.json) return JSON.stringify(res.json).slice(0, limit);
  return String(res.text || '').slice(0, limit);
}
