
import json
from pathlib import Path
from datetime import datetime, timezone


class ActivationAnomalyDetector:
    """
    Detect synthetic and multi-metric layer-wise activation anomalies.
    """

    def __init__(self, threshold=5.0, relative_threshold=2.0):
        self.threshold = threshold
        self.relative_threshold = relative_threshold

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

        metric_mapping = {
            "mean_activation": "mean_activation",
            "mean_rms_activation": "rms_activation",
            "maximum_activation": "max_activation"
        }

        results = []

        for layer, baseline_stats in baseline.items():
            current = current_by_layer.get(layer)

            if current is None:
                results.append({
                    "layer": layer,
                    "status": "MISSING ACTIVATION",
                    "anomaly_detected": True,
                    "metric_results": {}
                })
                continue

            metric_results = {}

            for baseline_key, current_key in metric_mapping.items():
                if baseline_key not in baseline_stats:
                    continue

                if current_key not in current:
                    continue

                baseline_value = float(baseline_stats[baseline_key])
                current_value = float(current[current_key])

                difference = abs(current_value - baseline_value)

                relative_change = (
                    difference / abs(baseline_value)
                    if baseline_value != 0
                    else difference
                )

                is_anomaly = (
                    relative_change > self.relative_threshold
                )

                metric_results[baseline_key] = {
                    "baseline": baseline_value,
                    "current": current_value,
                    "difference": difference,
                    "relative_change": relative_change,
                    "anomaly_detected": is_anomaly,
                    "status": (
                        "ANOMALY DETECTED" if is_anomaly else "NORMAL"
                    )
                }

            if not metric_results:
                raise ValueError(
                    f"No comparable metrics found for {layer}."
                )

            layer_anomaly = any(
                item["anomaly_detected"]
                for item in metric_results.values()
            )

            results.append({
                "layer": layer,
                "metric_results": metric_results,
                "anomaly_detected": layer_anomaly,
                "status": (
                    "ANOMALY DETECTED" if layer_anomaly else "NORMAL"
                )
            })

        detected = sum(
            item["anomaly_detected"] for item in results
        )

        return {
            "analysis_type": "Multi-Metric Layer-wise Activation Anomaly Detection",
            "analysis_timestamp": datetime.now(timezone.utc).isoformat(),
            "relative_threshold": self.relative_threshold,
            "metrics_analyzed": list(metric_mapping.keys()),
            "total_layers_analyzed": len(results),
            "anomalous_layers": detected,
            "overall_status": (
                "ANOMALY DETECTED" if detected else "NORMAL"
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
    detector = ActivationAnomalyDetector()

    result = detector.analyze(
        normal_activation=0.9434,
        trigger_activation=10.9434
    )

    print("NeuroFence Anomaly Detection")
    print(json.dumps(result, indent=4))
