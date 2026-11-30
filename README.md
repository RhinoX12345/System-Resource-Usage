# System-Resource-Usage
a repository for scripts to retrieve and analyze system resource usage

## The Problem
Sometimes, the system of its resources but it's unclear what specific programs contribute to that usage. Task manager and resource manager don't show certain programs and don't allow for easy analysis of the data.

## How It Works
- Retrieve overall CPU, Memory, & Disk usage measurements
- Retrieve each program's usage measurements
- Insert data into their respective databases alongside timestamps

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
python scripts/system_monitor.py
python scripts/program_monitor.py
```
Query
```bash
# Template
python -m sqlite3 sysmon.db "SELECT <columns> FROM <table>"
python -m sqlite3 progmon.db "SELECT <columns> FROM <table>"

# Examples
python -m sqlite3 sysmon.db "SELECT * FROM system_samples"
python -m sqlite3 progmon.db "SELECT * FROM process_samples"
```

## Future features
- Continuous monitoring
- Pattern analysis from historical data