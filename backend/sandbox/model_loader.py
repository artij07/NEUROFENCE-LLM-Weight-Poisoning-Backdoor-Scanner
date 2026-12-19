
import json
import hashlib
from pathlib import Path

import torch
from transformers import AutoConfig, AutoModelForCausalLM


class ModelInspector:
    """Inspect and securely load a local LLM."""

    def __init__(self, model_path):
        self.model_path = Path(model_path).resolve()
        self.model = None
        self.config = None

    def calculate_sha256(self, file_path):
        sha256 = hashlib.sha256()

        with open(file_path, "rb") as file:
            for chunk in iter(
                lambda: file.read(1024 * 1024), b""
            ):
                sha256.update(chunk)

        return sha256.hexdigest()

    def validate_model_directory(self):
        if not self.model_path.exists():
            raise FileNotFoundError(
                "Model directory does not exist."
            )

        if not self.model_path.is_dir():
            raise ValueError(
                "Model path must be a directory."
            )

        config_file = self.model_path / "config.json"

        if not config_file.is_file():
            raise FileNotFoundError(
                "config.json not found."
            )

        with config_file.open("r", encoding="utf-8") as file:
            config = json.load(file)

        if not isinstance(config, dict):
            raise ValueError("Invalid model configuration.")

        weight_files = sorted(
            self.model_path.glob("*.safetensors")
        )

        if not weight_files:
            raise FileNotFoundError(
                "No .safetensors weight files found."
            )

        return config, config_file, weight_files

    def inspect(self):
        config, config_file, weight_files = (
            self.validate_model_directory()
        )

        weight_hashes = {
            file.name: self.calculate_sha256(file)
            for file in weight_files
        }

        return {
            "model_directory": str(self.model_path),
            "model_type": config.get(
                "model_type", "Unknown"
            ),
            "architecture": config.get(
                "architectures", []
            ),
            "hidden_size": config.get(
                "hidden_size",
                config.get("n_embd", "Unknown")
            ),
            "number_of_layers": config.get(
                "num_hidden_layers",
                config.get("n_layer", "Unknown")
            ),
            "weight_files": [
                file.name for file in weight_files
            ],
            "config_sha256": self.calculate_sha256(
                config_file
            ),
            "weight_sha256": weight_hashes
        }

    def load_model(self):
        """Load a local Safetensors model on CPU."""

        config_data, _, _ = (
            self.validate_model_directory()
        )

        self.config = AutoConfig.from_pretrained(
            str(self.model_path),
            local_files_only=True,
            trust_remote_code=False
        )

        self.model = AutoModelForCausalLM.from_pretrained(
            str(self.model_path),
            config=self.config,
            local_files_only=True,
            trust_remote_code=False,
            use_safetensors=True,
            torch_dtype=torch.float32,
            low_cpu_mem_usage=True
        )

        self.model.to("cpu")
        self.model.eval()

        parameter_count = sum(
            parameter.numel()
            for parameter in self.model.parameters()
        )

        return {
            "status": "LOADED",
            "model_type": config_data.get(
                "model_type", "Unknown"
            ),
            "device": str(
                next(self.model.parameters()).device
            ),
            "training_mode": self.model.training,
            "parameter_count": parameter_count
        }


if __name__ == "__main__":
    print("NeuroFence Secure Model Loader")
    print("Module imported successfully.")
