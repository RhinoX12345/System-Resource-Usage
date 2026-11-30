import psutil as ps
import sqlite3
import time

DB_PATH = "sysmon.db"
INTERVAL = 5

SCHEMA = """
    CREATE TABLE IF NOT EXISTS system_samples(
        id INTEGER PRIMARY KEY, 
        time INTEGER NOT NULL,
        cpu_percent DECIMAL NOT NULL,
        mem_percent DECIMAL NOT NULL,
        mem_total INTEGER NOT NULL,
        swap_percent DECIMAL NOT NULL
    );
    CREATE INDEX IF NOT EXISTS id_samples_time on system_samples(time);
    CREATE TABLE IF NOT EXISTS disk_samples(
        id INTEGER PRIMARY KEY,
        sample_id INTEGER NOT NULL REFERENCES system_samples(id) ON DELETE CASCADE,
        device TEXT NOT NULL,
        mountpoint TEXT NOT NULL,
        total INTEGER NOT NULL,
        used INTEGER NOT NULL,
        percent DECIMAL NOT NULL
    );
    CREATE INDEX IF NOT EXISTS id_disk_samples on disk_samples(sample_id);
"""
SAMPLE_INSERT = """
    INSERT INTO system_samples (time, cpu_percent, mem_percent, mem_total, swap_percent) 
    VALUES(:time, :cpu_percent, :mem_percent, :mem_total, :swap_percent)
"""
DISK_INSERT = """
    INSERT INTO disk_samples (sample_id, device, mountpoint, total, used, percent)
    VALUES (:sample_id, :device, :mountpoint, :total, :used, :percent)
"""
    
def collect():
    cp = ps.cpu_percent(interval=None)
    vm = ps.virtual_memory()
    sm = ps.swap_memory()
    return {
        "time": int(time.time()),
        "cpu_percent": cp,
        "mem_percent": vm.percent,
        "mem_total": vm.total,
        "swap_percent": sm.percent
    }
    
def collect_disks():
    disks = []
    disk_parts = ps.disk_partitions(all=False)
    for part in disk_parts:
        try:
            usage = ps.disk_usage(part.mountpoint)
        except (PermissionError, OSError):
            continue
        disks.append({
            "device": part.device,
            "mountpoint": part.mountpoint,
            "total": usage.total,
            "used": usage.used,
            "percent": usage.percent
        })
    return disks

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
    
def insert_sample(con: sqlite3.Connection, sample: dict, disks: list[dict]):
    with con:
        cur = con.execute(SAMPLE_INSERT, sample)
        sample_id = cur.lastrowid
        con.executemany(DISK_INSERT, [{"sample_id": sample_id, **d} for d in disks])
        print(sample_id)
        
def main():
    init_db()
    ps.cpu_percent(interval=None)
    con = connect()
    try:
        time.sleep(INTERVAL)
        while True:
            start = time.monotonic()
            insert_sample(con, collect(), collect_disks())
            time.sleep(max(0, INTERVAL - (time.monotonic() - start)))
    finally:
        con.close()
    
if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt):
        pass