# System-Resource-Usage
a repository for scripts to retrieve and analyze system resource usage

[Video Walkthrough](https://drive.google.com/file/d/1HIc1qEyN5uUmDDGV7NOT_F2iG1pE9qYz/view)

## The Problem
Sometimes, the system of its resources but it's unclear what specific programs contribute to that usage. Task manager and resource manager don't show certain programs and don't allow for easy analysis of the data.

## How It Works
- Retrieve overall CPU, Memory, & Disk usage measurements
- Retrieve each program's usage measurements
- Insert data into their respective databases alongside timestamps
- Continuously samples data on an interval

![System Resource diagram](docs/system_diagram.png)
![Program Resource diagram](docs/program_diagram.png)

## Tech Stack
- **Language:** Python
- **Libraries:** PSUtil, SQLite3, time

## Setup
```bash
git clone https://github.com/RhinoX12345/System-Resource-Usage
cd System-Resource-Usage
py -3.14 -m venv .venv
.venv\scripts\Activate.ps1
pip install -r requirements.txt
```

## Usage
Data Collection
```bash
# In separate terminals
python scripts/system_monitor.py
python scripts/program_monitor.py
```
Query
```bash
# Template
python -m sqlite3 sysmon.db "SELECT <columns> FROM <table> WHERE <condition>"
python -m sqlite3 progmon.db "SELECT <columns> FROM <table> WHERE <condition>"

# Examples
python -m sqlite3 sysmon.db "SELECT * FROM system_samples"
python -m sqlite3 sysmon.db "SELECT * FROM disk_samples WHERE sample_id = 1"

python -m sqlite3 progmon.db "SELECT * FROM process_snapshots"
python -m sqlite3 progmon.db "SELECT * FROM process_samples WHERE snapshot_id = 1"
```

## Database Schema
Tables are created automatically on first run. Timestamps are Unix epoch seconds (UTC).

**sysmon.db**
| Table | One row per | Key columns |
|---|---|---|
| `system_samples` | sampling pass | `time`, `cpu_percent`, `mem_percent`, `mem_total`, `swap_percent` |
| `disk_samples` | disk, per sampling pass | `sample_id` → `system_samples.id`, `device`, `mountpoint`, `total`, `used`, `percent` |

**progmon.db**
| Table | One row per | Key columns |
|---|---|---|
| `process_snapshots` | sampling pass | `time` |
| `process_samples` | process, per snapshot | `snapshot_id` → `process_snapshots.id`, `pid`, `ppid`, `name`, `cpu_percent`, `memory_percent`, `rss` |

## Future features
- Pattern analysis from historical data
