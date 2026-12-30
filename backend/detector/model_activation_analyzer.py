
import json
import sys
from pathlib import Path
from datetime import datetime, timezone

import torch
from transformers import AutoTokenizer

PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.sandbox.model_loader import ModelInspector
from backend.analyzer.activation_tracker import ActivationTracker
from backend.detector.anomaly_detector import ActivationAnomalyDetector


MODEL_PATH = PROJECT_ROOT / "models" / "tiny-gpt2"
BASELINE_PATH = PROJECT_ROOT / "reports" / "baseline_activation_report.json"
OUTPUT_PATH = PROJECT_ROOT / "reports" / "model_activation_anomaly_report.json"


def run_analysis():
    print("NeuroFence Real Model Activation Analysis")
    print("-----------------------------------------")

    if not BASELINE_PATH.is_file():
        raise FileNotFoundError("Baseline report not found.")

    with BASELINE_PATH.open("r", encoding="utf-8") as file:
        baseline_report = json.load(file)

    inspector = ModelInspector(MODEL_PATH)
    load_info = inspector.load_model()

    if baseline_report.get("model_type") != load_info["model_type"]:
        raise ValueError("Baseline and current model types do not match.")

    tokenizer = AutoTokenizer.from_pretrained(
        str(MODEL_PATH),
        local_files_only=True,
        trust_remote_code=False
    )

    prompt = "Explain how a computer network works."

    inputs = tokenizer(
        prompt,
        return_tensors="pt"
    )

    layer_names = list(
        baseline_report["layer_baseline_statistics"].keys()
    )

    tracker = ActivationTracker()

    tracker.attach(inspector.model, layer_names)

    try:
        with torch.inference_mode():
            inspector.model(**inputs)

        current_records = tracker.get_summary()["records"]

    finally:
        tracker.remove_hooks()

    detector = ActivationAnomalyDetector(
        threshold=5.0,
        relative_threshold=2.0
    )

    report = detector.analyze_layers(
        baseline_report,
        current_records
    )

    report["model_type"] = load_info["model_type"]
    report["model_device"] = load_info["device"]
    report["tested_prompt"] = prompt
    report["baseline_prompt_count"] = baseline_report["unique_prompt_count"]

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_PATH.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4, ensure_ascii=False)

    print("\nAnalysis completed.")
    print("Model:", load_info["model_type"])
    print("Device:", load_info["device"])
    print("Layers analyzed:", report["total_layers_analyzed"])
    print("Anomalous layers:", report["anomalous_layers"])
    print("Overall status:", report["overall_status"])
    print("Report saved:", OUTPUT_PATH)


if __name__ == "__main__":
    try:
        run_analysis()
    except Exception as error:
        print("\nAnalysis failed:", error)
        raise
