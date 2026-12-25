
import json
import sys
from pathlib import Path

import torch
from transformers import AutoTokenizer

# Add project root to Python import path
PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.sandbox.model_loader import ModelInspector
from backend.analyzer.activation_tracker import ActivationTracker


class BaselineAnalyzer:
    """Measure baseline activations using normal prompts."""

    def __init__(self, model_path, prompt_path):
        self.model_path = PROJECT_ROOT / model_path
        self.prompt_path = PROJECT_ROOT / prompt_path

    def load_prompts(self):
        with self.prompt_path.open(
            "r", encoding="utf-8"
        ) as file:
            data = json.load(file)

        prompts = data.get("normal", [])
        unique_prompts = list(dict.fromkeys(prompts))

        if not unique_prompts:
            raise ValueError("No normal prompts found.")

        return unique_prompts

    def analyze(self):
        prompts = self.load_prompts()

        inspector = ModelInspector(self.model_path)
        inspector.load_model()

        tokenizer = AutoTokenizer.from_pretrained(
            str(self.model_path),
            local_files_only=True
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

                with torch.no_grad():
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

                layer_totals.setdefault(layer, []).append(
                    record["mean_activation"]
                )

        layer_baseline = {
            layer: sum(values) / len(values)
            for layer, values in layer_totals.items()
        }

        return {
            "analysis_type": "Normal Prompt Baseline",
            "unique_prompt_count": len(prompts),
            "layer_baseline_mean_activation": layer_baseline,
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

    print("Baseline analysis completed.")
    print("Unique prompts:", report["unique_prompt_count"])
    print(
        "Layers analyzed:",
        len(report["layer_baseline_mean_activation"])
    )
    print("Report saved:", output)
