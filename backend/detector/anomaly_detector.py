
import json
from pathlib import Path
from datetime import datetime, timezone


class ActivationAnomalyDetector:
    """
    Detect synthetic and layer-wise activation anomalies.
    """

    def __init__(self, threshold=5.0, relative_threshold=2.0):
        self.threshold = threshold
        self.relative_threshold = relative_threshold

    # Existing synthetic detection functionality
    def analyze(self, normal_activation, trigger_activation):
        difference = abs(trigger_activation - normal_activation)

        is_anomaly = difference > self.threshold

        return {
            "normal_activation": normal_activation,
            "trigger_activation": trigger_activation,
            "activation_difference": difference,
            "threshold": self.threshold,
            "anomaly_detected": is_anomaly,
            "status": "ANOMALY DETECTED" if is_anomaly else "NORMAL"
        }

    # New real model layer-wise detection
    def analyze_layers(self, baseline_report, current_records):
        baseline = baseline_report.get("layer_baseline_statistics", {})

        if not baseline:
            raise ValueError("Baseline layer statistics are missing.")

        if not isinstance(current_records, list) or not current_records:
            raise ValueError("Current activation records are empty.")

        current_by_layer = {}

        for record in current_records:
            layer = record.get("layer")

            if layer:
                current_by_layer[layer] = record

        results = []

        for layer, baseline_stats in baseline.items():
            current = current_by_layer.get(layer)

            if current is None:
                results.append({
                    "layer": layer,
                    "status": "MISSING ACTIVATION",
                    "anomaly_detected": True
                })
                continue

            baseline_mean = float(baseline_stats["mean_activation"])
            current_mean = float(current["mean_activation"])

            difference = abs(current_mean - baseline_mean)

            relative_change = (
                difference / baseline_mean
                if baseline_mean > 0
                else difference
            )

            is_anomaly = (
                difference > self.threshold
                or relative_change > self.relative_threshold
            )

            results.append({
                "layer": layer,
                "baseline_activation": baseline_mean,
                "current_activation": current_mean,
                "activation_difference": difference,
                "relative_change": relative_change,
                "anomaly_detected": is_anomaly,
                "status": (
                    "ANOMALY DETECTED"
                    if is_anomaly else "NORMAL"
                )
            })

        detected = sum(
            item["anomaly_detected"] for item in results
        )

        return {
            "analysis_type": "Layer-wise Activation Anomaly Detection",
            "analysis_timestamp": datetime.now(
                timezone.utc
            ).isoformat(),
            "threshold": self.threshold,
            "relative_threshold": self.relative_threshold,
            "total_layers_analyzed": len(results),
            "anomalous_layers": detected,
            "overall_status": (
                "ANOMALY DETECTED"
                if detected else "NORMAL"
            ),
            "layer_results": results
        }

    def save_report(self, report, output_path):
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)

        with path.open("w", encoding="utf-8") as file:
            json.dump(report, file, indent=4)

        return path


if __name__ == "__main__":
    detector = ActivationAnomalyDetector(threshold=5.0)

    result = detector.analyze(
        normal_activation=0.9434,
        trigger_activation=10.9434
    )

    print("NeuroFence Anomaly Detection")
    print(json.dumps(result, indent=4))
