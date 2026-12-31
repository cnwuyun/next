# Sales Order Import Agent (Codex)

Scope: this directory's CLI (`src/cli.mjs`) is the only supported way to validate, preview, register, read back, or render a Fusion sales order from an agent. Use it instead of hand-written REST calls.

## Environment (never commit)

| Variable | Required | Purpose |
|---|---|---|
| `FUSION_HOST` | yes | Target environment, for example `https://<instance>.fa.oraclecloud.com`. There is no default host. |
| `FUSION_BASIC_AUTH_FILE` | one of | Path to a Basic credential file outside the repository (`id:` / `password:` lines). |
| `FUSION_BASIC_USER` + `FUSION_BASIC_PASSWORD` | one of | Credentials supplied by the runtime environment. |
| `FUSION_SOURCE_SYSTEM` | no | Defaults to `LEG1`. |
| `FUSION_TRANSACTION_TYPE` | no | Defaults to `ORDER`. |
| `FUSION_ITEM_ORGANIZATION_ID` | only for item creation | Item master organization used by `create-master`. |
| `FUSION_TIMEOUT_MS` | no | Per-request timeout, default `60000`. |

Codex must request network access for the Fusion host (sandbox with network enabled). Writes stay inside this project workspace.

## Workflow (always in this order)

1. `node src/cli.mjs validate --file <order.json> --json` — offline checks only.
2. `node src/cli.mjs preview --file <order.json> --json --out .run/preview.json` — duplicate check and exact payload.
3. Show the user: host, operation, order number, customer, business unit, currency, bill-to, ship-to, lines, totals. Ask for explicit approval.
4. Only after approval: `node src/cli.mjs register --file <order.json> --approve --json --out .run/register.json`.
5. `node src/cli.mjs readback --order-key <OrderKey> --json` and report status, line count, prices.
6. Optional receipt: `python ../../../pillars/scm/order-management/orders/import-sales-orders-rest/scripts/render_sales_order_pdf.py --file <order.json> --out <receipt.pdf>`.

## Approval rules

- Never run `register --approve`, `create-master --approve`, or any `DELETE` without an approval message from the user that names the target environment and the order.
- `--approve` is the only switch that enables writes; a preview result is not approval.
- Do not retry a failed `POST` unless `readback` proves nothing was created and the user approves the retry.
- Deleting a draft order always requires separate approval that names the `OrderKey`.

## Never

- Never pass credentials as command-line arguments, and never print the `Authorization` header, user name/password, or credential-file contents.
- Never call Fusion REST with `curl`, ad-hoc scripts, or browser automation; use this CLI.
- Never edit `project/fujiwara_case1/so-import-agent/data/*.json` values silently; if master identifiers must change, state the change and why.
- Never write outside `project/fujiwara_case1/` except the token-usage log path required by the repository.

## Output contract

- With `--json`, stdout contains exactly one JSON object; human text goes to stderr. Parse stdout only.
- Result fields: `status`, `orderKey`, `lines.succeeded`, `lines.failures[]`, `readback.lineCount`, `readback.lines[]`, `warnings[]`, `approvalRequired`.
- Use `--out` for large results and read the file instead of the console.

| Exit code | Meaning | Agent action |
|---|---|---|
| 0 | Success or preview | Continue / report |
| 1 | Input or configuration error | Fix input or environment, do not retry blindly |
| 2 | Business or duplicate error | Report; never auto-retry |
| 3 | Partial success | Run `readback`, report failures, ask before retrying |
| 4 | Authentication or authorization | Stop and report; check credentials and privileges |
| 5 | Transport or timeout | Run `readback`; retry only if nothing was created and the user approves |
| 6 | Approval missing | Show the preview and ask the user |

## Failure hints

- `FOM-4515095` ("can't identify a charge") — send `freezePriceFlag: false` plus the reference order's pricing strategy and segment.
- Invalid `OrderedUOMCode` — reuse the reference order's unit (for example `ECH`), not the item primary UOM.
- Bill-to errors — use `billToSiteUseId` (+ `billToCustomerAccountId`), never a header `AddressId`.
- A draft with the same source number — complete it with `--append-lines` after fixing the payload.

## Records

- Write run results to `project/fujiwara_case1/state/runs/` and diagnostics to `project/fujiwara_case1/artifacts/diagnostics/`.
- Append one token-usage row per run to `project/fujiwara_case1/artifacts/shared/token-usage/current/token-usage-log.md`.
