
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


class BaselineAnalyzer:
    """Analyze normal prompt activations and build layer baselines."""

    def __init__(self, model_path, prompt_path):
        self.model_path = PROJECT_ROOT / model_path
        self.prompt_path = PROJECT_ROOT / prompt_path

    def load_prompts(self):
        if not self.prompt_path.is_file():
            raise FileNotFoundError("Prompt file not found.")

        with self.prompt_path.open(
            "r", encoding="utf-8"
        ) as file:
            data = json.load(file)

        if not isinstance(data, dict):
            raise ValueError("Invalid prompt JSON format.")

        prompts = data.get("normal", [])

        if not isinstance(prompts, list):
            raise ValueError("Normal prompts must be a list.")

        valid_prompts = [
            prompt.strip()
            for prompt in prompts
            if isinstance(prompt, str) and prompt.strip()
        ]

        unique_prompts = list(dict.fromkeys(valid_prompts))

        if not unique_prompts:
            raise ValueError("No valid normal prompts found.")

        return unique_prompts

    def analyze(self):
        prompts = self.load_prompts()

        inspector = ModelInspector(self.model_path)
        load_info = inspector.load_model()

        tokenizer = AutoTokenizer.from_pretrained(
            str(self.model_path),
            local_files_only=True,
            trust_remote_code=False
        )

        tracker = ActivationTracker()

        layer_names = [
            f"transformer.h.{i}"
            for i in range(inspector.model.config.n_layer)
        ]

        tracker.attach(inspector.model, layer_names)

        results = []

        try:
            for prompt in prompts:
                tracker.clear()

                inputs = tokenizer(
                    prompt,
                    return_tensors="pt"
                )

                with torch.inference_mode():
                    inspector.model(**inputs)

                records = tracker.get_summary()["records"]

                results.append({
                    "prompt": prompt,
                    "activation_records": records
                })

        finally:
            tracker.remove_hooks()

        layer_totals = {}

        for result in results:
            for record in result["activation_records"]:
                layer = record["layer"]

                layer_totals.setdefault(
                    layer, []
                ).append(record)

        layer_baseline = {}

        for layer, records in layer_totals.items():
            means = [
                record["mean_activation"]
                for record in records
            ]

            rms_values = [
                record["rms_activation"]
                for record in records
            ]

            max_values = [
                record["max_activation"]
                for record in records
            ]

            layer_baseline[layer] = {
                "mean_activation": sum(means) / len(means),
                "mean_rms_activation": (
                    sum(rms_values) / len(rms_values)
                ),
                "maximum_activation": max(max_values),
                "minimum_mean_activation": min(means),
                "maximum_mean_activation": max(means),
                "samples": len(records)
            }

        return {
            "analysis_type": "Normal Prompt Baseline",
            "model_directory": str(self.model_path),
            "model_type": load_info["model_type"],
            "device": load_info["device"],
            "unique_prompt_count": len(prompts),
            "analysis_timestamp": datetime.now(
                timezone.utc
            ).isoformat(),
            "layer_baseline_statistics": layer_baseline,
            "prompt_results": results
        }

    def save_report(self, report, output_path):
        path = PROJECT_ROOT / output_path
        path.parent.mkdir(parents=True, exist_ok=True)

        with path.open("w", encoding="utf-8") as file:
            json.dump(
                report,
                file,
                indent=4,
                ensure_ascii=False
            )

        return path


if __name__ == "__main__":
    analyzer = BaselineAnalyzer(
        "models/tiny-gpt2",
        "reports/generated_prompts.json"
    )

    report = analyzer.analyze()

    output = analyzer.save_report(
        report,
        "reports/baseline_activation_report.json"
    )

    print("NeuroFence Baseline Analysis Completed")
    print("--------------------------------------")
    print("Model:", report["model_type"])
    print("Device:", report["device"])
    print("Unique prompts:", report["unique_prompt_count"])
    print(
        "Layers analyzed:",
        len(report["layer_baseline_statistics"])
    )
    print("Report saved:", output)
