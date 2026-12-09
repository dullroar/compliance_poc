# The security alerts of the dependencies (2026-12-09)

Step `a00-dependencies` removes these alerts. The owner made it the first step of the plan on 2026-12-09.

## The alerts

GitHub (Dependabot) reported seven open alerts for `requirements.txt` on the default branch on 2026-12-09. They are for two packages.

| Alert | Severity | Package | Versions with the defect | First patched version | Advisory |
| --- | --- | --- | --- | --- | --- |
| 2 | critical | anyio | before 4.14.2 | 4.14.2 | GHSA-82r6-8w77-94w6 (host name encoding in `TLSStream`) |
| 1 | medium | anyio | before 4.14.2 | 4.14.2 | GHSA-5p39-cfhj-2xmp (process-pool workers can block) |
| 7 | high | mcp | 2.0.0a1 to before 2.2.0 | 2.2.0 | GHSA-qx49-fqc8-xw99 (OAuth client could send credentials) |
| 6 | medium | mcp | 2.0.0 to before 2.2.0 | 2.2.0 | GHSA-w4fh-qvv9-3v23 (server bearer-token authentication) |
| 5 | medium | mcp | 2.0.0 to before 2.2.0 | 2.2.0 | GHSA-5h93-6whr-6q8j (HTTP client transports and redirects) |
| 4 | medium | mcp | 2.0.0 to before 2.2.0 | 2.2.0 | GHSA-rwrf-2pqf-9j8j (client fetched a `$ref` URL that the server chose) |
| 3 | medium | mcp | 2.0.0 to before 2.2.0 | 2.2.0 | GHSA-84m7-p3x7-pcfv (session accumulation in the StreamableHTTP transport) |

This repository uses MCP over stdio between an agent and its evaluator on one machine. Most of the defects are in network transports that it does not use. The alerts are still closed, because the pins are in a public repository and the fix is small.

## The change

| File | Old | New |
| --- | --- | --- |
| `requirements.txt` | `mcp==2.0.0`, `anyio==4.13.0` | `mcp==2.2.0`, `anyio==4.14.2` |
| `requirements-mcp.lock` | `mcp==2.0.0`, `mcp-types==2.0.0`, `anyio==4.13.0` | `mcp==2.2.0`, `mcp-types==2.2.0`, `anyio==4.14.2` |
| `tests/test_mcp_dependency_compat.py` | expects mcp 2.0.0 and anyio 4.13.0 | expects mcp 2.2.0 and anyio 4.14.2 |

No other pin changes. `python3 plans/reg-driven-regimes/tools/plan_tool.py pin-dependencies` makes the change, and `check-pins` proves it.

## Why this needs care

The old pins were chosen on purpose. Plan `fix-mcp` (archived, 2026-11-06) repaired the MCP path of the evaluators with exactly `mcp` 2.0.0 and `anyio` 4.13.0, and a test holds the two versions. So a new version is not accepted on the word of the alert. It is tested.

## What the author measured on 2026-12-09

- A new Python 3.12 environment was made with the new pins, the 21 pinned LangGraph packages of plan `langgraph-trial` and `anthropic` 0.109.1. With only the three lines of the lock changed, the installer found a solution, and `pip check` reported no broken requirement. Each other pin of the lock was installed as written.
- In that environment the full offline test suite passed, in a scratch copy that also holds the LangGraph engine and its tests: 756 tests, 8 live tests skipped. That is the same count as with the old versions. The suite includes the MCP tests (`test_mcp_dependency_compat`, `test_mcp_client_stdio`, `test_mcp_server_runtime`, `test_mcp_contract`).
- The script was run in a second scratch copy. It made the same change as the one that was tested, and a second run changed nothing.
- Not measured: the Docker test image with the new pins. The last script step of the plan builds it.

## If the MCP tests fail in the environment of the run

Do not go back to the old pins, and do not change a test to get a pass. The operator records the failed test in step `a01-environment`. The repair is then a step for an agent, before step `a02-protected-files`.
