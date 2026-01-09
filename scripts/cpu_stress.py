import time
import os
import multiprocessing as mp

# Windows pe multiprocessing ke liye worker top-level pe hona zaroori hota hai
def _cpu_worker(end_time: float):
    x = 0
    while time.time() < end_time:
        x = (x + 1) % 1000000  # bas CPU busy rakhna hai

def burn_cpu(duration_seconds: int = 20):
    print(f"CPU stress started for {duration_seconds} seconds...")

    end_time = time.time() + duration_seconds
    cores = os.cpu_count() or 2  # jitne cores, utne workers

    workers = []
    for _ in range(cores):
        p = mp.Process(target=_cpu_worker, args=(end_time,))
        p.start()
        workers.append(p)

    for p in workers:
        p.join()

    print("CPU stress finished.")

if __name__ == "__main__":
    mp.freeze_support()  # Windows safety cheez
    burn_cpu(20)
