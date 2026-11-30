import psutil as ps
import sqlite3
import time

def process_res():
    procs = []
    for p in ps.process_iter(attrs=["pid", "name", "create_time", "cpu_percent", "memory_full_info", "memory_info", "memory_percent", "num_threads"]):
        info = p.info
        procs.append({
            "pid": info["pid"], 
            "name": info["name"], 
            "create_time": info["create_time"], 
            "cpu_percent": info["cpu_percent"], 
            "memory_percent": info["memory_percent"], 
            "rss": info["memory_info"].rss if info["memory_info"] else None, 
            "num_threads": info["num_threads"]
        })
    return procs
print(process_res())

