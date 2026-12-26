# Factory Digital Twin

A two-stage production line can be studied through the relationship between incoming demand, capacity and work in progress. This model separates completed throughput from unfinished inventory.

[![Tests](https://github.com/Ykpern/factory-digital-twin/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/factory-digital-twin/actions/workflows/tests.yml)

## Two capacity configurations for eight arrivals

Both scenarios receive the same arrivals. With a slower second stage, the reported model finishes five items and retains three pending; the larger-capacity configuration wins the throughput comparison.

| Measurement | Result | Report field |
| --- | --- | --- |
| Core selected scenario | `"fast"` | `best` |
| Best throughput/WIP scenario in independent model | `"fast"` | `engineering_analysis.best` |
| Timeline, finished and pending work | 2 items (see full report) | `engineering_analysis.scenarios` |

`arrivals` contains counts per tick; each scenario supplies ID, stage A capacity and stage B capacity.

Fixture: [`examples/scenario.json`](examples/scenario.json). Fields — `arrivals`: array (5 items; integer); `scenarios`: array (2 items; object).

## Throughput alone hides queued work

The core factory simulator replays arrivals through two stages. Its scenario compares capacity configurations. The independent flow model updates stage queues at each tick, records backlog and completion and compares configurations by throughput followed by peak work in progress.

Track both stage queues and accumulated finished units each tick. Peak WIP gives a second criterion when completed volume is equal and makes bottlenecks visible without a real factory connection.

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

## Interpretation limits

This is a discrete model, not a real manufacturing execution system; machine downtime, transport, setup and variability are omitted.

## Repeat the experiment

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/factory-digital-twin.git
cd factory-digital-twin
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## Implementation entry points

| Module | Responsibility | Code entry points |
| --- | --- | --- |
| [`factory_flow.py`](factory_flow.py) | Simulate production queues | `simulate` |
| [`production_scenarios.py`](production_scenarios.py) | Capacity scenario report (scenario orchestration) | `base_run`, `run` |
| [`capacity_search.py`](capacity_search.py) | Compare throughput and WIP | `flow`, `analyze` |

## Follow-up experiment

Reduce second-stage capacity while keeping incoming demand constant and inspect accumulated work in progress.

<details>
<summary>Run multiple inputs — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>

## Reproduce the checks

[`test_capacity_search.py`](test_capacity_search.py) checks the sample invariants, including:

```python
self.assertEqual(report['best'], 'fast')
self.assertEqual(report['scenarios'][1]['finished'], 8)
```

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_factory_flow.py
python test_production_scenarios.py
python test_server.py
python test_capacity_search.py
python test_client.py
python test_batch_runner.py
```
