"""Self-test for check_docs.py: builds a small synthetic workspace and injects one drift at a time.

Run: python .github/tools/docs-check/test_check_docs.py
"""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import check_docs  # noqa: E402

FILES = {
    ".github/docs/contracts/mqtt-topics.md": """# MQTT
## Topics
| Enum | Template |
|---|---|
| `NodeOnline` (1) | `riot2/node/{id}/online` |
| `Report` (4) | `riot2/node/{id}/report` |
## Payloads
`0` Unknown, `1` Device. `Boolean` (0), `Number` (2).
""",
    ".github/docs/contracts/configuration.md": "# Config\n`Boolean` (0), `Number` (2).\n",
    ".github/docs/contracts/env-vars.md": """# Env
| `RIOT2_NODE_ID` | yes |
## Planned (not implemented)
`RIOT2_SECURITY_MODE`
""",
    ".github/docs/contracts/http-api.md": """# HTTP
| GET | `/api/nodes/{id}/configuration` | config |
| GET | `/health` | health |
""",
    ".github/docs/README.md": "# Index\n\nSee [env](contracts/env-vars.md#env) and ![shot](guides/images/a.png).\n",
    ".github/docs/guides/images/a.png": "png",
    "RIoT2.Core/src/Contracts/Constants.cs": 'class C { string a = "riot2/node/{id}/online"; string b = "riot2/node/{id}/report"; }',
    "RIoT2.Core/src/Contracts/Enums.cs": """enum MqttTopic { NodeOnline = 1, Report = 4 }
enum NodeType { Unknown = 0, Device = 1 }
enum ValueType { Boolean = 0, Number = 2 }""",
    "RIoT2.Core/Config.cs": 'var id = Environment.GetEnvironmentVariable("RIOT2_NODE_ID");',
    "RIoT2.Core/README.md": "# Core\n",
    "RIoT2.Core/AGENTS.md": "# AGENTS.md\nhttps://github.com/Revolutionized-IoT2/.github/blob/main/AGENTS.md\n"
                            "## What this is\n## Commands\n## Layout\n## Rules\n## Pitfalls\n## Related work\n",
    "RIoT2.Core/CLAUDE.md": "@AGENTS.md\n",
    "RIoT2.Core/CHANGELOG.md": "# Changelog\n## [Unreleased]\n",
    "RIoT2.Net.Orchestrator/Controllers/NodesController.cs": """
[ApiController]
[Route("api/[controller]")]
public class NodesController : ControllerBase
{
    [HttpGet("{id}/configuration")]
    public IActionResult Get(string id) => Ok();
}""",
    "RIoT2.Net.Orchestrator/Program.cs": 'app.MapHealthChecks("/health");',
    "RIoT2.Net.Orchestrator/Protos/riot_trigger.proto": 'option csharp_namespace = "A";\npackage riot;\nmessage T { string id = 1; }\n',
    "RIoT2.Elsa/RIoT2.Elsa.Server/RIoT/Protos/riot.proto": 'option csharp_namespace = "B";\npackage riot;\nmessage T { string id = 1; }\n',
    ".github/deploy/docker-compose.yml": """services:
  node:
    environment:
      RIOT2_NODE_ID: ${RIOT2_NODE_ID:?set it in .env}
      TZ: ${TZ:-UTC}
      LITERAL: $${NOT_A_VARIABLE}
""",
    ".github/deploy/.env.example": "# Required\nRIOT2_NODE_ID=\n# TZ=UTC\n",
    ".github/docs/contracts/metrics.md": """# Metrics
| `riot2.commands` | Counter |
| `riot2.command.latency` | Histogram |
## Prometheus exporter
| `riot2_value` | Gauge |
## Planned (not implemented)
`riot2.connector.spool_bytes`
""",
    "RIoT2.Net.Orchestrator/Services/Metrics.cs": 'const string A = "riot2.commands"; const string B = "riot2.command.latency";',
    "RIoT2.Connector.Prometheus/Services/PrometheusText.cs": 'const string V = "riot2_value";',
    ".github/deploy/grafana/dashboards/system.json": '{"expr": "sum(rate(riot2_commands_total[5m])) riot2_command_latency_seconds_bucket riot2_value"}',
}
LAYOUT_REPOS = ("RIoT2.Net.Orchestrator", "RIoT2.Elsa", "RIoT2.Net.Node", "RIoT2.Net.Devices",
                "RIoT2.Connector.InfluxDB", "RIoT2.Connector.Prometheus", "RIoT2.Connector.HomeAssistant", "RIoT2.UI")  # every repository the env/route checks require


class DriftTests(unittest.TestCase):
    def setUp(self):
        self.ws = Path(tempfile.mkdtemp())
        for rel, content in FILES.items():
            p = self.ws / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(content, encoding="utf-8")
        for repo in LAYOUT_REPOS:
            (self.ws / repo).mkdir(parents=True, exist_ok=True)
            for rel, content in FILES.items():
                if rel.startswith("RIoT2.Core/") and rel.endswith(".md"):
                    (self.ws / repo / Path(rel).name).write_text(content, encoding="utf-8")

    def tearDown(self):
        shutil.rmtree(self.ws, ignore_errors=True)

    def run_checks(self, only=None):
        repos = {".github": self.ws / ".github"}
        repos.update({p.name: p for p in self.ws.iterdir() if p.name.startswith("RIoT2.")})
        ctx = check_docs.Context(self.ws.resolve(), repos)
        for name in (only or check_docs.CHECKS):
            check_docs.CHECKS[name](ctx)
        return [f for f in ctx.findings if f.level == "ERROR"]

    def edit(self, rel, old, new):
        p = self.ws / rel
        text = p.read_text(encoding="utf-8")
        self.assertIn(old, text)
        p.write_text(text.replace(old, new), encoding="utf-8")

    def assertCaught(self, check, fragment):
        errors = self.run_checks([check])
        self.assertTrue(any(fragment in e.message for e in errors), f"{check} did not report '{fragment}': {errors}")

    def test_baseline_is_clean(self):
        self.assertEqual(self.run_checks(), [])

    def test_undocumented_topic(self):
        self.edit("RIoT2.Core/src/Contracts/Constants.cs", "}", 'string c = "riot2/node/{id}/status"; }')
        self.assertCaught("mqtt", "riot2/node/{id}/status")

    def test_enum_value_changed(self):
        self.edit("RIoT2.Core/src/Contracts/Enums.cs", "Number = 2", "Number = 3")
        self.assertCaught("enums", "ValueType.Number = 3")

    def test_undocumented_env_var(self):
        self.edit("RIoT2.Core/Config.cs", ";", '; var u = Environment.GetEnvironmentVariable("RIOT2_NODE_URL");')
        self.assertCaught("env", "RIOT2_NODE_URL is read by")

    def test_documented_env_var_without_code(self):
        self.edit(".github/docs/contracts/env-vars.md", "| `RIOT2_NODE_ID` | yes |", "| `RIOT2_NODE_ID` | yes |\n| `RIOT2_GONE` | yes |")
        self.assertCaught("env", "RIOT2_GONE is documented as current")

    def test_undocumented_metric(self):
        self.edit("RIoT2.Net.Orchestrator/Services/Metrics.cs", """;""", '; const string C = "riot2.nodes.online";', )
        self.assertCaught("metrics", "riot2.nodes.online is recorded by")

    def test_documented_metric_without_code(self):
        self.edit(".github/docs/contracts/metrics.md", "| `riot2.commands` |", "| `riot2.gone` | Gauge |\n| `riot2.commands` |")
        self.assertCaught("metrics", "riot2.gone is documented as current")

    def test_dashboard_queries_an_unknown_metric(self):
        self.edit(".github/deploy/grafana/dashboards/system.json", "riot2_commands_total", "riot2_command_total")
        self.assertCaught("metrics", "riot2_command_total is not a documented metric")

    def test_undocumented_exporter_metric(self):
        self.edit("RIoT2.Connector.Prometheus/Services/PrometheusText.cs", '"riot2_value";', '"riot2_value"; const string T = "riot2_value_age";')
        self.assertCaught("metrics", "riot2_value_age is exported by")

    def test_documented_exporter_metric_without_code(self):
        self.edit(".github/docs/contracts/metrics.md", "| `riot2_value` | Gauge |", "| `riot2_value` | Gauge |\n| `riot2_gone` | Gauge |")
        self.assertCaught("metrics", "riot2_gone is documented under 'Prometheus exporter'")

    def test_undocumented_route(self):
        self.edit("RIoT2.Net.Orchestrator/Controllers/NodesController.cs", "public IActionResult Get(string id) => Ok();",
                  'public IActionResult Get(string id) => Ok();\n    [HttpGet("online")]\n    public IActionResult Online() => Ok();')
        self.assertCaught("routes", "/api/nodes/online")

    def test_route_documented_in_another_http_api_file(self):
        self.edit("RIoT2.Net.Orchestrator/Controllers/NodesController.cs", "public IActionResult Get(string id) => Ok();",
                  'public IActionResult Get(string id) => Ok();\n    [HttpGet("online")]\n    public IActionResult Online() => Ok();')
        (self.ws / ".github/docs/contracts/http-api-automation.md").write_text("# More\n| GET | `/api/nodes/online` | x |\n", encoding="utf-8")
        self.assertEqual([], self.run_checks(["routes"]))

    def test_second_route_on_same_method(self):
        self.edit("RIoT2.Net.Orchestrator/Controllers/NodesController.cs", '[HttpGet("{id}/configuration")]',
                  '[HttpGet("{id}/configuration")]\n    [HttpGet("{id}/config")]')
        self.assertCaught("routes", "/api/nodes/{}/config ")

    def test_absolute_route_ignores_the_controller_route(self):
        self.edit("RIoT2.Net.Orchestrator/Controllers/NodesController.cs", '[HttpGet("{id}/configuration")]',
                  '[HttpGet("{id}/configuration")]\n    [HttpDelete("/api/v2/nodes/{id}")]')
        self.assertCaught("routes", "endpoint /api/v2/nodes/{} ")

    def test_proto_drift(self):
        self.edit("RIoT2.Elsa/RIoT2.Elsa.Server/RIoT/Protos/riot.proto", "id = 1", "id = 2")
        self.assertCaught("proto", "gRPC contract differs")

    def test_broken_link_and_anchor(self):
        self.edit(".github/docs/README.md", "contracts/env-vars.md#env", "contracts/missing.md")
        self.assertCaught("links", "broken link")

    def test_missing_anchor(self):
        self.edit(".github/docs/README.md", "#env", "#nope")
        self.assertCaught("links", "missing anchor")

    def test_wrong_default_branch(self):
        subprocess.run(["git", "init", "-q", "-b", "master", str(self.ws / "RIoT2.Elsa")], check=True)
        self.edit(".github/docs/README.md", "# Index", "# Index\n[x](https://github.com/Revolutionized-IoT2/RIoT2.Elsa/blob/main/AGENTS.md)")
        self.assertCaught("links", "uses 'master'")

    def test_orphan_image(self):
        (self.ws / ".github/docs/guides/images/old.jpg").write_text("x")
        self.assertCaught("images", "not referenced")

    def test_claude_md_with_content(self):
        (self.ws / "RIoT2.Core/CLAUDE.md").write_text("# Claude\nlots of instructions\n")
        self.assertCaught("layout", "CLAUDE.md must contain only")

    def test_secret_from_launch_settings(self):
        settings = self.ws / "RIoT2.Core/Properties/launchSettings.json"
        settings.parent.mkdir(parents=True)
        settings.write_text('{"profiles":{"p":{"environmentVariables":{"RIOT2_NODE_ID":"5546B84F-E91C-423F-A80F-FF935EEBF299"}}}}')
        self.edit("RIoT2.Core/README.md", "# Core", "# Core\nRun with RIOT2_NODE_ID=5546B84F-E91C-423F-A80F-FF935EEBF299")
        self.assertCaught("secrets", "RIOT2_NODE_ID")

    def test_firmware_topics_with_two_segments(self):
        self.edit("RIoT2.Core/src/Contracts/Constants.cs", 'b = "riot2/node/{id}/report";',
                  'b = "riot2/node/{id}/report"; string c = "riot2/node/{id}/command/result";')
        self.edit(".github/docs/contracts/mqtt-topics.md", "## Payloads", "| `riot2/node/{id}/command/result` |\n## Payloads")
        topics = self.ws / "RIoT2.Ard.Shared/RIoT2Shared/include/riot2/Topics.h"
        topics.parent.mkdir(parents=True)
        body = ('String online(const String& id) { return "riot2/node/" + id + "/online"; }\n'
                'String report(const String& id) { return "riot2/node/" + id + "/report"; }\n')
        topics.write_text(body + 'String result(const String& id) { return "riot2/node/" + id + "/command/result"; }\n')
        self.assertEqual(self.run_checks(["mqtt"]), [])
        topics.write_text(body)
        self.assertCaught("mqtt", "firmware topics differ from RIoT2.Core/src/Contracts/Constants.cs: riot2/node/{id}/command/result")

    def test_dead_code_reference(self):
        self.edit(".github/docs/contracts/mqtt-topics.md", "# MQTT", "# MQTT\nSource: `RIoT2.Core/Gone.cs`.")
        self.assertCaught("coderefs", "RIoT2.Core/Gone.cs")

    def test_undocumented_compose_variable(self):
        self.edit(".github/deploy/docker-compose.yml", "      TZ:", "      RIOT2_HOST: ${RIOT2_HOST}\n      TZ:")
        self.assertCaught("env", "RIOT2_HOST is read by .github/deploy/docker-compose.yml")

    def test_compose_variable_missing_from_env_example(self):
        self.edit(".github/deploy/docker-compose.yml", "      TZ:", "      PORT: ${UI_PORT:-80}\n      TZ:")
        self.assertCaught("deploy", "UI_PORT is read by")

    def test_env_example_variable_not_read(self):
        self.edit(".github/deploy/.env.example", "# TZ=UTC", "# TZ=UTC\nOLD_PORT=80")
        self.assertCaught("deploy", "OLD_PORT is listed")

    def test_hub_only_workspace_has_no_errors(self):
        for p in list(self.ws.iterdir()):
            if p.name.startswith("RIoT2."):
                shutil.rmtree(p)
        self.assertEqual(self.run_checks(), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
