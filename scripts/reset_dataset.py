import os

DATASET_FILE = os.path.join("..", "data", "dataset.csv")

def main():
    # agar data folder missing ho to bana do
    os.makedirs(os.path.dirname(DATASET_FILE), exist_ok=True)

    # safety check: existing dataset ko overwrite nahi kar rahe
    if os.path.exists(DATASET_FILE):
        print(f"Dataset already exists: {DATASET_FILE}")
        print("Delete dataset.csv manually if you want a fresh start.")
        return

    # naya clean dataset with header bana rahe hain
    with open(DATASET_FILE, "w", encoding="utf-8") as f:
        f.write("timestamp,cpu_percent,memory_percent,disk_percent,process_count,label\n")

    print(f"Created fresh dataset file: {DATASET_FILE}")

if __name__ == "__main__":
    main()
