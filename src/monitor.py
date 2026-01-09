import time
import psutil
import csv
import os
import argparse
from datetime import datetime

# yeh file sirf dataset collect karti hai (training ke liye)
DATA_FILE = os.path.join("..", "data", "dataset.csv")

def collect_snapshot():
    # yahan system indicators uth rahe hain
    return {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "cpu_percent": psutil.cpu_percent(interval=None),
        "memory_percent": psutil.virtual_memory().percent,
        "disk_percent": psutil.disk_usage("/").percent,
        "process_count": len(psutil.pids()),
    }

def parse_args():
    # label aur interval command se set karna easy ho jata hai
    parser = argparse.ArgumentParser(
        description="DCML monitor: samples system indicators and writes to dataset.csv"
    )
    parser.add_argument(
        "--label",
        type=int,
        default=0,
        choices=[0, 1],
        help="0=normal, 1=anomaly",
    )
    parser.add_argument(
        "--interval",
        type=float,
        default=1.0,
        help="Sampling interval in seconds (default: 1.0)",
    )
    return parser.parse_args()

def main():
    args = parse_args()
    label = args.label
    sample_interval_seconds = args.interval

    # data folder missing ho to bana do
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)

    print("Starting monitor. Press Ctrl+C to stop.\n")
    print(f"Writing to: {DATA_FILE}")
    print(f"Label: {label} (0=normal, 1=anomaly)")
    print(f"Interval: {sample_interval_seconds} seconds\n")

    # pehla cpu_percent kabhi kabhi 0 aata hai, warm-up kar lete hain
    psutil.cpu_percent(interval=0.2)

    try:
        with open(DATA_FILE, mode="a", newline="") as f:
            writer = csv.DictWriter(
                f,
                fieldnames=[
                    "timestamp",
                    "cpu_percent",
                    "memory_percent",
                    "disk_percent",
                    "process_count",
                    "label",
                ],
            )

            # header sirf tab likhna hai jab file empty ho / nayi ho
            if f.tell() == 0:
                writer.writeheader()

            while True:
                data = collect_snapshot()
                data["label"] = label  # yahan label attach ho raha hai

                writer.writerow(data)
                f.flush()  # crash ho bhi jaye to data save rahe

                print(
                    f'{data["timestamp"]} | CPU {data["cpu_percent"]:>5.1f}% | '
                    f'RAM {data["memory_percent"]:>5.1f}% | '
                    f'DISK {data["disk_percent"]:>5.1f}% | '
                    f'PROCS {data["process_count"]} | '
                    f'LABEL {data["label"]}'
                )

                time.sleep(sample_interval_seconds)

    except KeyboardInterrupt:
        print("\nStopped by user (Ctrl+C).")

if __name__ == "__main__":
    main()
