import psutil as ps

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
network_stuff()
memory_stuff()
disk_stuff()
cpu_stuff()