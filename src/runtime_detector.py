import time
import psutil
import os
import csv
from datetime import datetime
import joblib

# runtime pe best model load karke live predict karna hai
MODEL_PATH = os.path.join("..", "models", "best_model.joblib")
RUNTIME_LOG = os.path.join("..", "data", "runtime_log.csv")

def collect_snapshot():
    # same indicators jo training me use hue the
    return {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "cpu_percent": psutil.cpu_percent(interval=None),
        "memory_percent": psutil.virtual_memory().percent,
        "disk_percent": psutil.disk_usage("/").percent,
        "process_count": len(psutil.pids()),
    }

def main():
    sample_interval_seconds = 1

    # model exist karta hai ya nahi?
    if not os.path.exists(MODEL_PATH):
        print(f"ERROR: Model not found at {MODEL_PATH}")
        print("Run: python train_models.py")
        return

    model = joblib.load(MODEL_PATH)
    print("Loaded model:", MODEL_PATH)

    # log file prepare
    os.makedirs(os.path.dirname(RUNTIME_LOG), exist_ok=True)
    file_exists = os.path.isfile(RUNTIME_LOG)

    print("Starting runtime detector. Press Ctrl+C to stop.\n")
    print(f"Logging to: {RUNTIME_LOG}\n")

    # CPU warm-up taake first reading weird na ho
    psutil.cpu_percent(interval=0.2)

    try:
        with open(RUNTIME_LOG, mode="a", newline="") as f:
            writer = csv.DictWriter(
                f,
                fieldnames=[
                    "timestamp",
                    "cpu_percent",
                    "memory_percent",
                    "disk_percent",
                    "process_count",
                    "prediction",
                ],
            )

            # header sirf tab jab file nayi ho
            if not file_exists:
                writer.writeheader()

            while True:
                data = collect_snapshot()

                # model ko sirf numeric features chahiye
                X = [[
                    data["cpu_percent"],
                    data["memory_percent"],
                    data["disk_percent"],
                    data["process_count"],
                ]]

                pred = int(model.predict(X)[0])
                prediction_text = "ANOMALY" if pred == 1 else "NORMAL"
                data["prediction"] = prediction_text

                writer.writerow(data)
                f.flush()

                print(
                    f'{data["timestamp"]} | CPU {data["cpu_percent"]:>5.1f}% | '
                    f'RAM {data["memory_percent"]:>5.1f}% | '
                    f'DISK {data["disk_percent"]:>5.1f}% | '
                    f'PROCS {data["process_count"]} | '
                    f'PRED {prediction_text}'
                )

                time.sleep(sample_interval_seconds)

    except KeyboardInterrupt:
        print("\nStopped by user (Ctrl+C).")

if __name__ == "__main__":
    main()
