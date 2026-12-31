import fs from 'node:fs';
import path from 'node:path';

const srcDir = path.join(process.cwd(), '.debug', 'src');
const load = (name) => fs.readFileSync(path.join(srcDir, name), 'utf8');

const run = (name, context) => {
  const body = load(name);
  const fn = new Function('$context', body);
  return fn(context);
};

const compile = (label, needs) => {
  const ctx = {
    $nodes: { EXTRACT_NEEDS: { $output: { result: needs } } },
    $system: { $currentDateTime: '2026-12-30T10:45:12+09:00', $inputMessage: '' }
  };
  const prep = run('match_products.js', ctx);
  const so = run('create_sales_order.js', {
    $nodes: { MATCH_PRODUCTS: { $output: { result: prep } } },
    $system: { $currentDateTime: '2026-12-30T10:45:12+09:00' }
  });
  const pr = run('create_purchase_requests.js', {
    $nodes: { CREATE_SALES_ORDER: { $output: { result: so } } },
    $system: { $currentDateTime: '2026-12-30T10:45:12+09:00' }
  });
  console.log('\n=== ' + label + ' ===');
  console.log('ready:', prep.ready, '| issues:', JSON.stringify(prep.issues));
  console.log('order:', so.order.orderNumber, so.order.status, so.order.customerName, '| lines:', so.order.lineCount, '| subtotal:', so.order.subtotal, '| tax:', so.order.taxAmount, '| total:', so.order.totalAmount);
  so.order.lines.forEach((l) => console.log('  line', l.lineNumber, l.productCode, l.productName, 'qty', l.quantity, 'price', l.unitPrice, 'amount', l.amount, 'avail', l.availableForOrder, 'shortage', l.shortage));
  console.log('hasShortage:', so.hasShortage, '| PR count:', pr.count, '|', pr.message);
  pr.created.forEach((r) => {
    console.log('  PR', r.requestNumber, r.supplierCode, r.supplierName, 'total', r.totalAmount);
    r.items.forEach((i) => console.log('    ', i.productCode, i.productName, 'qty', i.quantity, 'cost', i.unitPrice, 'amount', i.amount, '|', i.reason));
  });
  return { prep, so, pr };
};

compile('CASE1 単一仕入先・一部不足', {
  customerName: '東海オートモーティブ',
  requiredDate: '2027-01-20',
  notes: '車載カメラ向け',
  items: [
    { itemName: '車載マイコン 32bit MCU', quantity: 3000 },
    { itemName: 'CMOSイメージセンサー 8MP', quantity: 2500 }
  ]
});

compile('CASE2 複数仕入先', {
  customerName: '関西モビリティシステムズ',
  requiredDate: '2027-02-15',
  notes: '',
  items: [
    { itemName: 'CMOSイメージセンサー', quantity: 2500 },
    { itemName: '高周波コネクタ', quantity: 12000 },
    { itemName: 'IGBTモジュール 650V', quantity: 100 }
  ]
});

compile('CASE3 顧客名なし', {
  customerName: '',
  requiredDate: '',
  notes: '',
  items: [{ itemName: 'パワーMOSFET 100V', quantity: 1000 }]
});

compile('CASE4 商品マスタに無い', {
  customerName: '九州カーエレクトロニクス',
  requiredDate: '',
  notes: '',
  items: [{ itemName: '量子コンピュータ冷却装置', quantity: 5 }]
});

compile('CASE5 在庫充足', {
  customerName: '台北・エッジAIテック',
  requiredDate: '2027-03-01',
  notes: '在庫で充足',
  items: [{ itemName: '水晶振動子 16MHz', quantity: 5000 }]
});
