# Factory Digital Twin

[![Tests](https://github.com/Ykpern/factory-digital-twin/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/factory-digital-twin/actions/workflows/tests.yml)

A two-stage production line can be studied through the relationship between incoming demand, capacity and work in progress. This model separates completed throughput from unfinished inventory.

## How it works

The core factory simulator replays arrivals through two stages. Its scenario compares capacity configurations. The independent flow model updates stage queues at each tick, records backlog and completion and compares configurations by throughput followed by peak work in progress.

### Two-stage production queue replay

The discrete model moves work through each stage subject to capacity, tracks unfinished work and ranks supplied configurations by throughput and peak backlog.

```mermaid
flowchart TD
    A["Arrivals and stage capacities"] --> B["Initialize stage queues and finished count"]
    B --> C{"Another arrival tick?"}
    C -->|Yes| D["Add arriving units to stage A"]
    D --> E["Move up to stage A capacity into B"]
    E --> F["Complete up to stage B capacity"]
    F --> G["Update stage queues and finished total"]
    G --> H["Record WIP and peak WIP"]
    H --> C
    C -->|No| I["Save scenario throughput and pending units"]
    I --> J{"Other capacity scenarios?"}
    J -->|Yes| B
    J -->|No| K["Rank by finished units then lower peak WIP"]
```

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/factory-digital-twin.git
cd factory-digital-twin
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

## Input and sample results

`arrivals` contains counts per tick; each scenario supplies ID, stage A capacity and stage B capacity.

| Field | Shape in the fixture |
| --- | --- |
| `arrivals` | array (5 items; integer) |
| `scenarios` | array (2 items; object) |

The shipped input in `examples/scenario.json` is reproduced below.

```json
{
  "arrivals": [
    4,
    4,
    0,
    0,
    0
  ],
  "scenarios": [
    {
      "id": "slow",
      "stage_a": 2,
      "stage_b": 1
    },
    {
      "id": "fast",
      "stage_a": 4,
      "stage_b": 4
    }
  ]
}
```

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `best` | Core selected scenario | `"fast"` |
| `engineering_analysis.best` | Best throughput/WIP scenario in independent model | `"fast"` |
| `engineering_analysis.scenarios` | Timeline, finished and pending work | 2 items (see full report) |

The `engineering_analysis` section comes from `capacity_search.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Reduce second-stage capacity while keeping incoming demand constant and inspect accumulated work in progress.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`factory_flow.py`](factory_flow.py) | Simulate production queues. |
| [`production_scenarios.py`](production_scenarios.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`capacity_search.py`](capacity_search.py) | Compare throughput and WIP. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

The scenario and `capacity_search.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_capacity_search.py`](test_capacity_search.py) pins the following sample expectations (excerpt):

```python
self.assertEqual(report['best'], 'fast')
self.assertEqual(report['scenarios'][1]['finished'], 8)
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_factory_flow.py
python test_production_scenarios.py
python test_server.py
python test_capacity_search.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

This is a discrete model, not a real manufacturing execution system; machine downtime, transport, setup and variability are omitted.
