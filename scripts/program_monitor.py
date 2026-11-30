import psutil as ps
import sqlite3
import time

DB_PATH = "progmon.db"
INTERVAL = 1

SCHEMA = """
    CREATE TABLE IF NOT EXISTS process_snapshots(
        id INTEGER PRIMARY KEY,
        time INTEGER NOT NULL
    );
    CREATE INDEX IF NOT EXISTS idx_snapshots_time ON process_snapshots(time);
    CREATE TABLE IF NOT EXISTS process_samples(
        id INTEGER PRIMARY KEY,
        snapshot_id INTEGER NOT NULL REFERENCES process_snapshots(id) ON DELETE CASCADE,
        pid INTEGER NOT NULL,
        ppid INTEGER NOT NULL,
        name TEXT,
        create_time REAL,
        status TEXT,
        cpu_percent REAL,
        memory_percent REAL,
        rss INTEGER,
        num_threads INTEGER
    );
    CREATE INDEX IF NOT EXISTS idx_process_samples_snapshot ON process_samples(snapshot_id);
"""
SNAPSHOT_INSERT = """
    INSERT INTO process_snapshots (time) VALUES (:time)
"""
PROCESS_INSERT = """
    INSERT INTO process_samples (snapshot_id, pid, ppid, name, create_time, status, cpu_percent, memory_percent, rss, num_threads)
    VALUES (:snapshot_id, :pid, :ppid, :name, :create_time, :status, :cpu_percent, :memory_percent, :rss, :num_threads)
"""

def collect():
    procs = []
    for p in ps.process_iter(attrs=["pid", "ppid", "name", "create_time", "status", "cpu_percent", "memory_full_info", "memory_info", "memory_percent", "num_threads"]):
        info = p.info
        procs.append({
            "pid": info["pid"], 
            "ppid": info["ppid"],
            "name": info["name"], 
            "create_time": info["create_time"], 
            "status": info["status"],
            "cpu_percent": info["cpu_percent"], 
            "memory_percent": info["memory_percent"], 
            "rss": info["memory_info"].rss if info["memory_info"] else None, 
            "num_threads": info["num_threads"]
        })
    return procs

def connect(path: str = DB_PATH):
    con = sqlite3.connect(path)
    con.execute("PRAGMA journal_mode = WAL")
    con.execute("PRAGMA foreign_keys = ON")
    return con

def init_db():
    con = connect()
    try:
        con.executescript(SCHEMA)
    finally:
        con.close()
        
def insert_snapshot(con: sqlite3.Connection, ts: int, procs: list[dict]):
    with con:
        snapshot_id = con.execute(SNAPSHOT_INSERT, {"time": ts}).lastrowid
        con.executemany(PROCESS_INSERT, [{"snapshot_id": snapshot_id, **p} for p in procs])
        
def main():
    init_db()
    con = connect()
    for p in ps.process_iter(attrs=["cpu_percent"]):
        pass
    
    try:
        time.sleep(INTERVAL)
        while True:
            start = time.monotonic()
            insert_snapshot(con, int(time.time()), collect())
            time.sleep(max(0, INTERVAL - (time.monotonic() - start)))
    finally:
        con.close()
    
if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt):
        pass