const fs = require('fs');
const path = require('path');
const root = __dirname;
const p = (f) => fs.readFileSync(path.join(root, f), 'utf8');
const outDir = path.join(root, 'p');
fs.mkdirSync(outDir, { recursive: true });
const write = (name, obj) => fs.writeFileSync(path.join(outDir, name), typeof obj === 'string' ? obj : JSON.stringify(obj, null, 2));

write('extract_inputs.json', {
  systemPrompt: p('prompts/extract_system.txt'),
  prompt: p('prompts/extract_prompt.txt'),
});
write('extract_schema.json', JSON.stringify({
  type: 'object',
  properties: {
    customerName: { type: 'string' },
    requiredDate: { type: 'string' },
    notes: { type: 'string' },
    items: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          itemNumber: { type: 'string' },
          itemName: { type: 'string' },
          quantity: { type: 'number' },
        },
        required: ['itemName', 'quantity'],
      },
    },
  },
  required: ['customerName', 'items'],
}, null, 2));

write('build_queries_meta.json', { sourceCode: p('src/build_queries.js'), returnType: 'object' });
write('resolve_meta.json', { sourceCode: p('src/resolve.js'), returnType: 'object' });
write('code_schema.json', JSON.stringify({
  $schema: 'http://json-schema.org/draft-04/schema#',
  type: 'object',
  properties: {
    result: { type: 'object' },
    timeout: { type: 'boolean' },
    error: { type: 'string' },
  },
  additionalProperties: false,
  required: ['result', 'timeout', 'error'],
}, null, 2));

write('report_issues_inputs.json', {
  systemPrompt: p('prompts/report_issues_system.txt'),
  prompt: p('prompts/report_issues_prompt.txt'),
});
write('report_result_inputs.json', {
  systemPrompt: p('prompts/report_result_system.txt'),
  prompt: p('prompts/report_result_prompt.txt'),
});
write('report_no_shortage_inputs.json', {
  systemPrompt: p('prompts/report_no_shortage_system.txt'),
  prompt: p('prompts/report_no_shortage_prompt.txt'),
});

write('bo_fetch_customer_inputs.json', {
  AccountName: '{{$context.$nodes.BUILD_QUERIES.$output.result.customerName}}',
});
write('bo_fetch_items_inputs.json', {
  q: '{{$context.$nodes.BUILD_QUERIES.$output.result.itemsQuery}}',
  pLimit: '60',
  pOffset: '0',
});
write('bo_fetch_stock_inputs.json', {
  QueryParam: '{{$context.$nodes.BUILD_QUERIES.$output.result.stockFilter}}',
});
write('bo_fetch_asl_inputs.json', {
  q: '{{$context.$nodes.BUILD_QUERIES.$output.result.aslQuery}}',
});
write('bo_create_so_inputs.json', {
  payload_body: '{{$context.$nodes.RESOLVE.$output.result.salesOrderPayload}}',
});
write('bo_create_pr_inputs.json', {
  payload_body: '{{$context.$nodes.RESOLVE.$output.result.purchaseRequestPayload}}',
});
write('cond_ready_inputs.json', {
  condition: '{{$context.$nodes.RESOLVE.$output.result.ready === true}}',
});
write('cond_shortage_inputs.json', {
  condition: '{{$context.$nodes.RESOLVE.$output.result.hasShortage === true}}',
});
console.log('patches written to', outDir);
