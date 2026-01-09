import os
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
)

DATASET_PATH = "../data/dataset.csv"
MODELS_DIR = "../models"

def eval_metrics(model, X_test, y_test):
    # yahan test set pe performance nikal rahe hain
    y_pred = model.predict(X_test)
    return {
        "accuracy": float(accuracy_score(y_test, y_pred)),
        "precision": float(precision_score(y_test, y_pred)),
        "recall": float(recall_score(y_test, y_pred)),
        "f1": float(f1_score(y_test, y_pred)),
        "cm": confusion_matrix(y_test, y_pred),
    }

def print_block(name, m):
    print(f"\n=== {name} ===")
    print("Accuracy :", m["accuracy"])
    print("Precision:", m["precision"])
    print("Recall   :", m["recall"])
    print("F1-score :", m["f1"])
    print("Confusion Matrix:\n", m["cm"])

def main():
    # dataset load
    df = pd.read_csv(DATASET_PATH)

    # timestamp ML ke liye useful nahi, label target hai
    X = df.drop(columns=["timestamp", "label"])
    y = df["label"]

    # stratify se class balance train/test dono me similar rahta hai
    X_train, X_test, y_train, y_test = train_test_split(
        X, y,
        test_size=0.30,
        random_state=42,
        stratify=y,
    )

    # models folder missing ho to bana do
    os.makedirs(MODELS_DIR, exist_ok=True)

    # 1) Logistic Regression - simple baseline
    lr = LogisticRegression(max_iter=1000)
    lr.fit(X_train, y_train)
    lr_m = eval_metrics(lr, X_test, y_test)
    print_block("Logistic Regression", lr_m)

    # 2) Random Forest - non-linear + strong
    rf = RandomForestClassifier(n_estimators=100, random_state=42)
    rf.fit(X_train, y_train)
    rf_m = eval_metrics(rf, X_test, y_test)
    print_block("Random Forest", rf_m)

    # 3) SVM (RBF) - boundary based model
    svm = SVC(kernel="rbf")
    svm.fit(X_train, y_train)
    svm_m = eval_metrics(svm, X_test, y_test)
    print_block("SVM (RBF)", svm_m)

    # models save (reproducibility + runtime)
    joblib.dump(lr, os.path.join(MODELS_DIR, "logreg.joblib"))
    joblib.dump(rf, os.path.join(MODELS_DIR, "rf.joblib"))
    joblib.dump(svm, os.path.join(MODELS_DIR, "svm.joblib"))

    # best model: RF (hamare results me best tha)
    joblib.dump(rf, os.path.join(MODELS_DIR, "best_model.joblib"))

    print("\nSaved models in:", os.path.abspath(MODELS_DIR))
    print("- logreg.joblib")
    print("- rf.joblib")
    print("- svm.joblib")
    print("- best_model.joblib (Random Forest)")

if __name__ == "__main__":
    main()
