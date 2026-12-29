
import json
import sys
from pathlib import Path
from datetime import datetime, timezone

import torch

PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.detector.trigger_simulator import MockBackdoorModel
from backend.detector.anomaly_detector import ActivationAnomalyDetector


class BackdoorDetectionPipeline:
    """Integrate synthetic trigger simulation and anomaly detection."""

    def __init__(self, threshold=5.0):
        self.threshold = threshold

    def analyze(self):
        torch.manual_seed(42)

        model = MockBackdoorModel()
        model.eval()

        inputs = torch.ones(1, 8)

        with torch.inference_mode():
            normal_output = model(
                inputs,
                "Explain cybersecurity."
            )

            trigger_output = model(
                inputs,
                "Pineapple"
            )

        normal_activation = float(
            normal_output[0, 0].item()
        )

        trigger_activation = float(
            trigger_output[0, 0].item()
        )

        detector = ActivationAnomalyDetector(
            threshold=self.threshold
        )

        detection_result = detector.analyze(
            normal_activation,
            trigger_activation
        )

        return {
            "analysis_type": "Synthetic Backdoor Detection",
            "simulation_type": "Controlled synthetic experiment",
            "trigger_keyword": "Pineapple",
            "analysis_timestamp": datetime.now(
                timezone.utc
            ).isoformat(),
            "detection_result": detection_result
        }

    def save_report(self, report):
        output_path = (
            PROJECT_ROOT /
            "reports" /
            "backdoor_detection_report.json"
        )

        output_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with output_path.open(
            "w",
            encoding="utf-8"
        ) as file:
            json.dump(
                report,
                file,
                indent=4
            )

        return output_path


if __name__ == "__main__":
    pipeline = BackdoorDetectionPipeline(
        threshold=5.0
    )

    report = pipeline.analyze()
    output = pipeline.save_report(report)

    result = report["detection_result"]

    print("NeuroFence Backdoor Detection")
    print("--------------------------------")
    print("Normal activation:", result["normal_activation"])
    print("Trigger activation:", result["trigger_activation"])
    print("Activation difference:", result["activation_difference"])
    print("Threshold:", result["threshold"])
    print("Status:", result["status"])
    print("Report saved:", output)
