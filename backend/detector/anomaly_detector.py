
class ActivationAnomalyDetector:
    """Detect unusual activation changes in a synthetic model."""

    def __init__(self, threshold=5.0):
        self.threshold = threshold

    def analyze(self, normal_activation, trigger_activation):
        difference = abs(
            trigger_activation - normal_activation
        )

        is_anomaly = difference > self.threshold

        return {
            "normal_activation": normal_activation,
            "trigger_activation": trigger_activation,
            "activation_difference": difference,
            "threshold": self.threshold,
            "anomaly_detected": is_anomaly,
            "status": (
                "ANOMALY DETECTED"
                if is_anomaly
                else "NORMAL"
            )
        }


if __name__ == "__main__":
    detector = ActivationAnomalyDetector(
        threshold=5.0
    )

    normal_value = 0.9434
    trigger_value = 10.9434

    result = detector.analyze(
        normal_value,
        trigger_value
    )

    print("NeuroFence Anomaly Detection Report")
    print("-----------------------------------")

    for key, value in result.items():
        print(f"{key}: {value}")
