
import json
from pathlib import Path

import torch
import torch.nn as nn


class ActivationTracker:
    """
    Capture activation statistics from selected PyTorch layers.

    Only summary statistics are retained, not full activation tensors.
    This helps reduce memory usage during forensic analysis.
    """

    def __init__(self):
        self.records = []
        self.handles = []
        self.enabled = True

    def _get_tensor(self, output):
        if isinstance(output, torch.Tensor):
            return output

        if isinstance(output, (tuple, list)):
            for item in output:
                if isinstance(item, torch.Tensor):
                    return item

        if isinstance(output, dict):
            for item in output.values():
                if isinstance(item, torch.Tensor):
                    return item

        return None

    def _hook(self, layer_name):
        def capture(module, inputs, output):
            if not self.enabled:
                return

            tensor = self._get_tensor(output)

            if tensor is None or tensor.numel() == 0:
                return

            with torch.no_grad():
                values = tensor.detach().float()

                record = {
                    "layer": layer_name,
                    "shape": list(values.shape),
                    "mean_activation": values.abs().mean().item(),
                    "rms_activation": torch.sqrt(
                        torch.mean(values ** 2)
                    ).item(),
                    "max_activation": values.abs().max().item(),
                    "nonzero_ratio": (
                        torch.count_nonzero(values).item()
                        / values.numel()
                    )
                }

                self.records.append(record)

        return capture

    def attach(self, model, layer_names=None):
        """Register hooks on selected model layers."""

        if self.handles:
            raise RuntimeError(
                "Hooks already attached. Call remove_hooks() first."
            )

        modules = dict(model.named_modules())

        if layer_names is None:
            selected = [
                (name, module)
                for name, module in modules.items()
                if name and not list(module.children())
            ]
        else:
            missing = [
                name for name in layer_names
                if name not in modules
            ]

            if missing:
                raise ValueError(
                    f"Unknown layer names: {missing}"
                )

            selected = [
                (name, modules[name])
                for name in layer_names
            ]

        if not selected:
            raise ValueError("No eligible layers found.")

        for name, module in selected:
            handle = module.register_forward_hook(
                self._hook(name)
            )
            self.handles.append(handle)

        return [name for name, _ in selected]

    def remove_hooks(self):
        """Remove all registered hooks."""

        for handle in self.handles:
            handle.remove()

        self.handles.clear()

    def clear(self):
        """Clear captured activation statistics."""

        self.records.clear()

    def get_summary(self):
        return {
            "total_records": len(self.records),
            "layers": sorted({
                record["layer"]
                for record in self.records
            }),
            "records": self.records
        }

    def save_json(self, output_path):
        """Save activation statistics to a JSON file."""

        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)

        with path.open("w", encoding="utf-8") as file:
            json.dump(
                self.get_summary(),
                file,
                indent=4
            )

        return path


if __name__ == "__main__":
    print("NeuroFence Activation Tracker")
    print("Module imported successfully.")
