# HTTP API: orchestrator workflows, language models and MCP

Applies to: Orchestrator, Elsa, UI. The orchestrator's automation routes; the conventions, the other orchestrator
routes and the firmware are in [http-api.md](http-api.md), the node's, Elsa's, the connector's and the UI's in
[http-api-services.md](http-api-services.md). The docs check reads all three.

## Workflows (`WorkflowsController`, `api/workflows`)

The workflow designer's API ([ADR 0016](../adr/0016-integrated-workflows-and-llm.md), Orchestrator 1.21.0).
It answers the same in both workflow modes: from Elsa in process (`embedded`), or forwarded to the
online workflow host's `/riot/workflows` (`remote`). `503` (problem details) means the remote host is
offline. A workflow is Elsa's definition model JSON (`model`), the format of an Elsa export. Saves
answer `{ succeeded, workflow, errors }`, which is `400` when `succeeded` is false.

| Method | Route | Purpose |
|---|---|---|
| GET | `/api/workflows` | `[{ definitionId, name, description, latestVersion, publishedVersion, isReadonly, updatedAt }]` |
| GET | `/api/workflows/status` | `{ mode, available, engine, host }`: `embedded` or `remote`, and whether the engine answers |
| GET | `/api/workflows/catalog` | The activities the designer offers: type, category, kind, inputs (with UI hints), outputs and outcomes |
| GET | `/api/workflows/templates` | Templates for a RIoT selector, `?types=Report,Command,Variable` (default all); `400` on an unknown type |
| GET | `/api/workflows/runs` | `{ items, totalCount, page, pageSize }`, newest first; `?definitionId=&status=&page=0&pageSize=25` (1–100) |
| GET | `/api/workflows/runs/{instanceId}` | `{ run, activities, incidents }`: each executed activity with its status, outcomes and error |
| POST | `/api/workflows/runs/{instanceId}/cancel` | Cancels a run; `204`/`404`. Operator. |
| POST | `/api/workflows` | Creates a workflow: `{ model, publish }`. Admin. |
| POST | `/api/workflows/import` | Imports an Elsa export or a template from RIoT2.Elsa's `templates/`: `{ model, publish }`. Admin. |
| GET | `/api/workflows/{definitionId}` | The latest version with its `model`, or `?version=` |
| GET | `/api/workflows/{definitionId}/versions` | `[{ id, version, isLatest, isPublished, createdAt }]` |
| GET | `/api/workflows/{definitionId}/export` | `{ fileName, model }` |
| PUT | `/api/workflows/{definitionId}` | Saves the draft (a new version when the latest is published): `{ model, publish }`. Admin. |
| POST | `/api/workflows/{definitionId}/publish` | Publishes the latest version. Admin. |
| POST | `/api/workflows/{definitionId}/retract` | Unpublishes, so the triggers stop; `204`/`404`. Admin. |
| DELETE | `/api/workflows/{definitionId}` | Deletes every version; `204`/`404`. Admin. |

## Language models (`LlmController`, `api/llm`)

The *Run LLM* step's connections and runs (ADR 0016, Orchestrator 1.21.0). API keys are stored
encrypted and never returned.

| Method | Route | Purpose |
|---|---|---|
| GET | `/api/llm/connections` | `[{ id, name, description, provider, endpoint, model, apiVersion, hasApiKey, temperature, maxOutputTokens, enabled }]`; `provider` is `OpenAI`, `AzureOpenAI`, `Anthropic` or `OpenAICompatible` |
| POST | `/api/llm/connections` | Creates one: the fields above with `apiKey` instead of `hasApiKey`. `400 { errors }`. Admin. |
| PUT | `/api/llm/connections/{id}` | Changes one; `apiKey` null keeps the stored key, `""` removes it. Admin. |
| DELETE | `/api/llm/connections/{id}` | `204`/`404`. Admin. |
| POST | `/api/llm/connections/{id}/test` | Asks the model for a one-word answer; the run result. Admin. |
| POST | `/api/llm/run` | Runs a step: `{ connection, instructions, input, responseFormat, jsonSchema, tools, allowedCommands, maxCommands, maxToolCalls, timeoutSeconds, workflowDefinitionId, workflowInstanceId, activityId }`. `200` or `422` with `{ succeeded, text, json, commands, toolCalls, usage, errorCode, error }`. The remote workflow host calls it. Operator. |
| GET | `/api/llm/usage` | `{ from, connections, days, recent }`: runs, failures and tokens per connection and per day, and the latest runs; `?days=30` (1–90) and `?connection=` |

## MCP server (`McpController`, `api/v2/mcp`, and `/mcp`)

The AI access page's routes (`/api/v2/mcp/status`, `/api/v2/mcp/configuration`, `/api/v2/mcp/activity`), `/mcp`, the
remote listener and the tools: [mcp.md](mcp.md) (Orchestrator 1.22.0).
