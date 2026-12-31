# 贩售订单（Sales Order）自动导入 Agent — 需求文档

> 项目环境: Oracle Fusion AI Studio（dev20）
> 文档日期: 2026-12-21

## 1. 背景与目标

ネクスティエレクトロニクス（NEXTY Electronics）的销售业务中，销售订单以 PDF 文档（販売注文書）流转。目前需要人工将 PDF 内容录入 Oracle Fusion Order Management。

本项目目标：**构建一个 AI Agent，自动读取销售订单 PDF，抽取并校验明细内容，经用户批准后登记为 Fusion 销售订单（Order Hub）**，并通过公开 API 支持外部 AI 工具（Codex / TRAE）调用。

示例订单（本项目首个验证单据）：

| 项目 | 値 |
|---|---|
| 订单编号 | NX-SO-2026-0348 |
| 客户 | 株式会社アークデバイス |
| 明细行数 | 8 行 |
| 小计 / 税 / 合计 | 24,491,000 / 2,449,100 / 26,940,100 JPY |
| 出货预定日 | 2027-01-20 |
| 交易状态 | 用户已批准实际登记 |

## 2. 系统组成

| 组件 | 代码 / 文件 | 说明 |
|---|---|---|
| Agent | `SO_IMPORT_AGENT`（`src/agents/so_import_agent.agent`） | PDF 解析、校验、审批、调用登记流程的对话型 Agent |
| 工作流 | `SALES_ORDER_IMPORT`（`src/workflows/sales_order_import.wf`） | 头→行顺序登记的 Workflow Agent（已发布 version 1） |
| 外部 REST 工具 | `FUSION_SO_API`（`src/tools/fusion_so_api.tool`） | 封装 Fusion Order Hub REST API |
| 外部调用脚本 | `so_agent_invoke.mjs` | invokeAsync 异步调用 + jobId 轮询 |
| 直接登记脚本 | `.debug/direct_register.mjs` | Basic 认证直连 REST，头→行→回读一次完成 |
| 源单据 | `販売注文書_NEXTY_2026_SO-0348.pdf` | PDF 附件 |

## 3. 功能需求

### 3.1 文档解析与校验
- 判定单据类型：销售订单（购销订单等其他类型则中止）
- 抽取头信息：订单编号、发行日、销货方、客户名、出货预定日、交货地、支付/验收条件、币种、小计/税/合计
- 抽取全部明细行：No、品番/型号、品名/规格、数量、单位、单价、金额、交期；**不允许省略或合并行**
- 校验规则：
  - 每行 数量 × 单价 = 金额
  - 行合计 = 小计；小计 + 税 = 合计
  - 必填项齐全（订单编号、客户名、≥1 行明细、币种）
  - 发行日 ≤ 出货预定日
- 校验不通过时不登记，以表格列出差异并请求确认；无法读取的字段标记「未取得」，禁止推测补全

### 3.2 登记流程（头 → 行）
1. **重复检查**：以帳票编号作为 `SourceTransactionNumber` 查询，已存在则中止并报告既有订单
2. **头登记**：POST `salesOrdersForOrderHub`，含 `SourceTransactionSystem=LEG1`（dev20 已验证的有效值）
3. **定位订单**：通过 `SourceTransactionNumber` + `SourceTransactionSystem` 查回 OrderKey
4. **行登记**：POST `salesOrdersForOrderHub/{OrderKey}/child/lines`，按帳票行顺序逐行登记
5. **回读确认**：GET 订单与行，确认状态与行数
6. **报告**：订单编号、客户、受注番号、状态、明细数、金额、警告事项（日语）

### 3.3 安全控制
- 未经用户明确批准（如「登録して」）不得调用登记 API
- 不得输出凭据、令牌等机密信息；回答中不暴露工具调用细节

## 4. 集成需求

### 4.1 Fusion REST API（dev20）
- 环境: `https://fa-eqkz-dev20-saasfademo1.ds-fa.oraclepdemos.com`
- 资源: **`/fscmRestApi/resources/latest/salesOrdersForOrderHub`**（注意：`salesOrders` 资源在 dev20 不存在）
- 已验证端点：
  - `GET  .../salesOrdersForOrderHub?q=SourceTransactionNumber="..."`（重复检查）
  - `POST .../salesOrdersForOrderHub`（头登记）
  - `POST .../salesOrdersForOrderHub/{OrderKey}/child/lines`（行登记）
  - `GET  .../salesOrdersForOrderHub/{OrderKey}?expand=lines`（回读）
- 有效 `SourceTransactionSystem`（已验证）: `LEG1` / `SEBL1` / `JDE1`

### 4.2 对外公开 API（已完成调查）
- Agent Team 方案已废弃；**直接以 workflowCode 调用**（26C 官方规范）：
  - 发起: `POST /api/fusion-ai/orchestrator/agent/v2/{workflowCode}/invokeAsync`
  - 轮询: `GET  /api/fusion-ai/orchestrator/agent/v2/{workflowCode}/invokeAsync/status/{jobId}`
- 认证: OAuth2 client credentials（confidential app: `aidp_ai_agent_oauth_app`）
- 前提条件：
  - workflow 版本必须已 **Publish**
  - 访问角色需在 workflow 的 **Security** 页签配置（已完成）

## 5. 已完成事项

- [x] PDF 解析与数据校验（8 行全部与帳票一致）
- [x] `FUSION_SO_API` 工具创建并发布（OrderHub 端点版）
- [x] `SO_IMPORT_AGENT` 创建并发布（头先行→行后续的手顺）
- [x] `SALES_ORDER_IMPORT` 工作流创建并 **Publish version 1**（workflowId 300000343848530）
- [x] 修复工作流节点重名错误（明細の起票 → 明細の一括起票 / 明細の起票（1行））
- [x] 外部调用脚本 `so_agent_invoke.mjs`（invokeAsync + 轮询，26C 规范）
- [x] invokeAsync 联通性验证（任务能启动并执行到工具节点）
- [x] 工作流 DRAFT 追加 `sourceSystem=LEG1`（待重新 Publish）
- [x] 确认 dev20 上 `salesOrdersForOrderHub` 可用及有效 SourceTransactionSystem
- [x] 用户终端 Basic 认证直连测试 **200 OK**（凭据有效）

## 6. 未完成事项（待办）

### 6.1 实际登记（最高优先级）
- [ ] 用户在终端执行 `node .debug\direct_register.mjs` 完成 SO-0348 实际登记（头→行→回读）
- [ ] 确认登记结果（受注番号、状态 OPEN?、8 行明细）

### 6.2 工具凭据 401 问题（待解决）
- 现象：AI Studio relay 调用 Fusion REST 一律 401，与工具凭据配置（Basic / OAuth / none）无关
- 已排除：凭据本身有效（用户终端 200 OK）；Basic / OAuth client credentials / none 三种配置均复现
- 疑点：relay 内部凭据解析异常
- [ ] 定位 401 根因并修复（必要时重建工具或在 UI 重设凭据）

### 6.3 工作流与 Agent 收尾
- [ ] 工作流 DRAFT（含 `sourceSystem=LEG1`）重新 **Publish**
- [ ] invokeAsync E2E 再验证（外部发起 → 头登记 → 行登记 → 回读 → 报告）
- [ ] 确认 OAuth 工具凭据对 `fscmRestApi` 的正确 scope（当前 `fusion-ai/`、`fusion-common/` 均无效）

## 7. 验收标准

1. 上传销售订单 PDF 后，Agent 能输出抽取结果与校验结论（日语报告）
2. 校验通过且获用户批准后，Fusion 中生成订单：头 1 条 + 明细 8 条，金额与帳票一致
3. 同一订单编号重复导入时被阻止并报告既有订单
4. 外部工具可通过 `invokeAsync`（workflowCode=`SALES_ORDER_IMPORT`）发起同样流程
5. 登记结果可通过回读 API 确认，状态与行数正确
