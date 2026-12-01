# Docs drift check

Applies to: the documentation of every RIoT2 repository. It enforces the rules from
[ADR 0001](../../docs/adr/0001-documentation-structure.md), and checks the platform contracts in
[docs/contracts](../../docs/contracts/) against the code.

## Run it

From the workspace root (the folder that holds `.github` and the `RIoT2.*` repositories),
Python 3.9+ only:

```powershell
python .github\tools\docs-check\check_docs.py                 # all checks
python .github\tools\docs-check\check_docs.py --only links,env  # a subset
python .github\tools\docs-check\check_docs.py --list           # what each check does
python .github\tools\docs-check\test_check_docs.py             # self-test of the checker
```

- Exit code 1 means at least one ERROR (or a WARN, with `--warnings-as-errors`).
- Contract checks compare against the repositories that are present. Repositories that are
  missing are skipped, not reported.
- CI runs the same commands in
  [.github/workflows/docs-check.yml](../../.github/workflows/docs-check.yml):
  - on every hub change;
  - weekly (code in other repositories may have moved);
  - on demand;
  - as a reusable workflow that other repositories can call for their pull requests, with
    `repository` and `ref` inputs.
  - Private repositories (RIoT2.Net.RasPi.Devices, RIoT2.Tests) are cloned only if the
    `DOCS_CHECK_TOKEN` secret is set. It needs a token with read access to them. Without the
    token, CI skips them with a warning. Callers pass the secret with `secrets: inherit`.

## Checks

| Check | Fails when |
|---|---|
| `links` | A relative link, an anchor, or a link to another RIoT2 repository doesn't resolve, or a `blob/<branch>` link doesn't use that repository's default branch (RIoT2.Elsa uses `master`). |
| `images` | An image in the hub isn't referenced by any document. Obsolete screenshots must be deleted. |
| `size` | A document is over 20 KB (error) or about 15 KB (warning). `CHANGELOG.md` is exempt. |
| `layout` | A repository lacks `README.md`, `AGENTS.md` (with its required sections and the hub link), `CLAUDE.md` (exactly `@AGENTS.md`) or `CHANGELOG.md` (with `## [Unreleased]`). Also fails on a `copilot-instructions.md` that isn't a pointer, a leftover `.github/upgrades`, or session hand-off or test-count text in a README or AGENTS.md. |
| `secrets` | A document contains a value from a local `launchSettings*.json` or `appsettings*.json` (ids, passwords, tokens, keys). |
| `mqtt` | The topic templates in `RIoT2.Core/src/Contracts/Constants.cs`, `RIoT2.Ard.Shared/RIoT2Shared/include/riot2/Topics.h` and the Topics table of `mqtt-topics.md` differ. |
| `enums` | A `MqttTopic`, `NodeType` or `ValueType` member or number (wire format) isn't stated in the contract docs. |
| `env` | A `RIOT2_*`, `VITE_MQTT_*` or `ELSA_*` variable read by product code or by a compose file in `deploy/` is missing from `env-vars.md`, or a variable documented as current is read by neither. Not-yet-implemented variables go under "Planned (not implemented)". |
| `routes` | An endpoint mapped in Orchestrator, Node, Devices, Elsa, InfluxDB or Prometheus exporter code is missing from `http-api.md` and the other `http-api-*.md` files. A documented endpoint that no code maps is a warning. |
| `proto` | The Orchestrator and Elsa `.proto` files define different contracts (only `csharp_namespace` may differ). |
| `coderefs` | A `` `RIoT2.X/path` `` reference in a current-state hub document points to a file that doesn't exist. Snapshots (reviews, designs, plans, backlog) are exempt. |
| `deploy` | A compose file in `deploy/` reads a `${VARIABLE}` that `deploy/.env.example` doesn't list (a commented-out `# NAME=` line counts), or `.env.example` lists one that no compose file reads. |
| `metrics` | A `riot2.*` instrument name in Core, Orchestrator, Node, Elsa or connector code is missing from `metrics.md`, a metric documented as current is in no code, or a dashboard in `deploy/grafana/dashboards/` queries a `riot2_*` series that is no documented metric (with the Prometheus suffixes `_total`, `_seconds`, `_bucket`, `_sum`, `_count`). The Prometheus exporter's own families (`"riot2_..."` in its code) must match the backticked names under "Prometheus exporter" in `metrics.md`, both ways; dashboards may use them. |

## When it fails

- **Contract findings mean the code and the docs disagree.** The code is the source of truth:
  fix the contract document in the same change. If the code is wrong, fix the code, or list the
  difference under "Known divergences" in that document.
- **Test projects don't count as product code** (`Tests/`, `*.Tests/`, `*Tests.cs`, `*.test.*`).
- **Extending the checker:** add a check function, register it in `CHECKS`, and add a test to
  `test_check_docs.py` that injects the drift and expects the error.
