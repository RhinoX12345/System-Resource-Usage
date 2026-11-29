import psutil as ps
import sqlite3

def cpu_stuff():
    print("Total CPU%", ps.cpu_percent(interval=1))
    print("Each CPU%", ps.cpu_percent(interval=1, percpu=True))
    print("CPU Stats", ps.cpu_stats())
    print("CPU Freqs", ps.cpu_freq(percpu=True))
def memory_stuff():
    print("Virtual Memory", ps.virtual_memory())
    print("Swap Memory", ps.swap_memory())
def disk_stuff():
    print("Disk Partitions", ps.disk_partitions(all=True))
    print("Disk Partitions", ps.disk_usage("C:\\"))
def network_stuff():
    for i in ps.net_connections(kind="all"):
        print("LAddr:", i.laddr, "RAddr:", i.raddr, "PID:", i.pid)
# network_stuff()
# memory_stuff()
# disk_stuff()
# cpu_stuff()

DB_PATH = "sysmon.db"

SCHEMA = """
    CREATE TABLE IF NOT EXISTS system_samples(
        id INTEGER PRIMARY KEY, 
        time INTEGER NOT NULL,
        cpu_percent INTEGER NOT NULL,
        mem_percent INTEGER NOT NULL,
        mem_total INTEGER NOT NULL,
        swap_percent INTEGER NOT NULL,
        disk
    );
    CREATE INDEX IF NOT EXISTS id_samples_time on system_samples(time);
    CREATE TABLE IF NOT EXISTS disk_samples(
        id INTEGER PRIMARY KEY,
        sample_id INTEGER NOT NULL REFERENCES system_samples(id) ON DELETE CASCADE,
        device TEXT NOT NULL,
        mountpoint TEXT NOT NULL,
        total INTEGER NOT NULL,
        used INTEGER NOT NULL,
        percent INTEGER NOT NULL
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
        con.executemany(DISK_INSERT, [(sample_id, d["device"], d["mountpoint"], d["total"], d["used"], d["percent"]) for d in disks])
        
def main():
    init_db()
    con = connect()
    try:
        # collect data here
        pass
    finally:
        con.close()
    
if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt):
        pass