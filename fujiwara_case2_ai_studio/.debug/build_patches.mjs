import fs from 'node:fs';
import path from 'node:path';

const root = path.resolve(process.cwd(), '.debug');
const srcDir = path.join(root, 'src');
const outDir = path.join(root, 'patch');
fs.mkdirSync(outDir, { recursive: true });

const read = (name) => fs.readFileSync(path.join(srcDir, name), 'utf8');

const codeOutputSpec = JSON.stringify(
  {
    $schema: 'http://json-schema.org/draft-04/schema#',
    type: 'object',
    properties: {
      result: { type: 'object' },
      timeout: { type: 'boolean' },
      error: { type: 'string' }
    },
    additionalProperties: false,
    required: ['result', 'timeout', 'error']
  },
  null,
  2
);

const extractSpec = JSON.stringify(
  {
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
            itemName: { type: 'string' },
            quantity: { type: 'number' }
          },
          required: ['itemName', 'quantity']
        }
      }
    },
    required: ['customerName', 'items']
  },
  null,
  2
);

const write = (name, value) => {
  fs.writeFileSync(path.join(outDir, name), JSON.stringify(value, null, 2), 'utf8');
};

write('extract_needs.inputs.json', {
  systemPrompt: read('extract_needs.system.txt'),
  prompt: read('extract_needs.prompt.txt')
});
fs.writeFileSync(path.join(outDir, 'extract_needs.output.json'), extractSpec, 'utf8');

write('match_products.metadata.json', {
  sourceCode: read('match_products.js'),
  returnType: 'object'
});
write('create_sales_order.metadata.json', {
  sourceCode: read('create_sales_order.js'),
  returnType: 'object'
});
write('create_purchase_requests.metadata.json', {
  sourceCode: read('create_purchase_requests.js'),
  returnType: 'object'
});
fs.writeFileSync(path.join(outDir, 'code.output.json'), codeOutputSpec, 'utf8');

write('check_needs.inputs.json', {
  condition: '{{$context.$nodes.MATCH_PRODUCTS.$output.result.ready === true}}'
});
write('check_shortage.inputs.json', {
  condition: '{{$context.$nodes.CREATE_SALES_ORDER.$output.result.hasShortage === true}}'
});

write('report_issues.inputs.json', {
  systemPrompt: read('report_issues.system.txt'),
  prompt: read('report_issues.prompt.txt')
});
write('report_result.inputs.json', {
  systemPrompt: read('report_result.system.txt'),
  prompt: read('report_result.prompt.txt')
});
write('report_no_shortage.inputs.json', {
  systemPrompt: read('report_no_shortage.system.txt'),
  prompt: read('report_no_shortage.prompt.txt')
});

console.log('patch files written to', outDir);
