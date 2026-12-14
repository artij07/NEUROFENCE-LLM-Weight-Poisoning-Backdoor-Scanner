
import json
import hashlib
from pathlib import Path

from transformers import AutoConfig


class ModelInspector:
    """Safely inspect local LLM model files and metadata."""

    def __init__(self, model_path):
        self.model_path = Path(model_path).resolve()

    def calculate_sha256(self, file_path):
        sha256 = hashlib.sha256()

        with open(file_path, "rb") as file:
            for chunk in iter(lambda: file.read(1024 * 1024), b""):
                sha256.update(chunk)

        return sha256.hexdigest()

    def inspect(self):
        if not self.model_path.exists():
            raise FileNotFoundError("Model directory does not exist.")

        if not self.model_path.is_dir():
            raise ValueError("Model path must be a directory.")

        config_file = self.model_path / "config.json"

        if not config_file.is_file():
            raise FileNotFoundError("config.json not found.")

        # Read configuration as data, without executing model code.
        with config_file.open("r", encoding="utf-8") as file:
            config = json.load(file)

        if not isinstance(config, dict):
            raise ValueError("Invalid model configuration.")

        weight_files = list(self.model_path.glob("*.safetensors"))

        if not weight_files:
            weight_files = list(
                self.model_path.glob("*.safetensors.index.json")
            )

        model_info = {
            "model_directory": str(self.model_path),
            "model_type": config.get("model_type", "Unknown"),
            "architecture": config.get("architectures", []),
            "hidden_size": config.get("hidden_size", "Unknown"),
            "number_of_layers": config.get("num_hidden_layers", "Unknown"),
            "weight_files": [file.name for file in weight_files],
            "config_sha256": self.calculate_sha256(config_file),
        }

        return model_info


if __name__ == "__main__":
    print("NeuroFence Model Inspector")
    print("Import successful.")
