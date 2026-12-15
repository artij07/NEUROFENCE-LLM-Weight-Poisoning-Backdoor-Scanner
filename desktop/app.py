
import sys
import json
import hashlib
from pathlib import Path

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QLabel,
    QPushButton, QFileDialog, QVBoxLayout,
    QHBoxLayout, QFrame, QMessageBox
)
from PyQt6.QtCore import Qt


class NeuroFenceApp(QMainWindow):

    def __init__(self):
        super().__init__()

        self.model_path = None

        self.setWindowTitle("NeuroFence | AI Model Forensics")
        self.resize(1100, 720)
        self.setMinimumSize(850, 600)

        self.setStyleSheet("""
            QMainWindow, QWidget {
                background-color: #101820;
                color: #E6EDF3;
                font-family: Segoe UI;
            }
            QLabel#heading {
                font-size: 27px;
                font-weight: bold;
                color: #35D49A;
            }
            QLabel#subtitle {
                color: #91A4B7;
                font-size: 12px;
            }
            QFrame#panel {
                background-color: #182632;
                border: 1px solid #293D4C;
                border-radius: 10px;
            }
            QLabel#section {
                color: #35D49A;
                font-size: 15px;
                font-weight: bold;
            }
            QLabel#value {
                color: #E6EDF3;
                font-size: 13px;
            }
            QPushButton {
                background-color: #087F5B;
                color: white;
                border: none;
                padding: 12px 20px;
                border-radius: 6px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #099268;
            }
        """)

        self.build_ui()

    def build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)

        main = QVBoxLayout(central)
        main.setContentsMargins(30, 25, 30, 25)
        main.setSpacing(18)

        heading = QLabel("NEUROFENCE")
        heading.setObjectName("heading")

        subtitle = QLabel(
            "LLM WEIGHT POISONING & BACKDOOR SCANNER"
        )
        subtitle.setObjectName("subtitle")

        main.addWidget(heading)
        main.addWidget(subtitle)

        self.status = QLabel("SYSTEM STATUS: WAITING FOR MODEL")
        self.status.setStyleSheet("color: #E9B949; font-weight: bold;")
        main.addWidget(self.status)

        self.browse_btn = QPushButton("SELECT LOCAL MODEL FOLDER")
        self.browse_btn.clicked.connect(self.select_model)
        main.addWidget(self.browse_btn)

        self.path_label = QLabel("No model directory selected")
        self.path_label.setWordWrap(True)
        self.path_label.setObjectName("subtitle")
        main.addWidget(self.path_label)

        panel = QFrame()
        panel.setObjectName("panel")

        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(22, 20, 22, 20)
        panel_layout.setSpacing(14)

        section = QLabel("MODEL METADATA")
        section.setObjectName("section")
        panel_layout.addWidget(section)

        self.metadata = QLabel(
            "Model Name: --\n"
            "Architecture: --\n"
            "Hidden Size: --\n"
            "Transformer Layers: --\n"
            "Safetensors Files: --\n"
            "Configuration SHA-256: --"
        )
        self.metadata.setObjectName("value")
        self.metadata.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        panel_layout.addWidget(self.metadata)

        main.addWidget(panel)

        activity = QFrame()
        activity.setObjectName("panel")
        activity_layout = QVBoxLayout(activity)

        activity_title = QLabel("FORENSIC ACTIVITY")
        activity_title.setObjectName("section")

        self.activity = QLabel(
            "• Application initialized\n"
            "• Waiting for local model selection\n"
            "• Activation monitoring: Not started"
        )
        self.activity.setObjectName("value")

        activity_layout.addWidget(activity_title)
        activity_layout.addWidget(self.activity)

        main.addWidget(activity)
        main.addStretch()

        footer = QLabel(
            "NEUROFENCE | LOCAL OFFLINE FORENSIC ENVIRONMENT"
        )
        footer.setObjectName("subtitle")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main.addWidget(footer)

    def select_model(self):
        folder = QFileDialog.getExistingDirectory(
            self,
            "Select Local Model Directory"
        )

        if not folder:
            return

        self.model_path = Path(folder)
        config_file = self.model_path / "config.json"

        if not config_file.is_file():
            QMessageBox.warning(
                self,
                "Invalid Model Directory",
                "config.json was not found in this folder."
            )
            return

        try:
            with config_file.open("r", encoding="utf-8") as file:
                config = json.load(file)

            if not isinstance(config, dict):
                raise ValueError("Invalid configuration format.")

            digest = hashlib.sha256()

            with config_file.open("rb") as file:
                for chunk in iter(
                    lambda: file.read(1024 * 1024), b""
                ):
                    digest.update(chunk)

            weights = list(
                self.model_path.glob("*.safetensors")
            )

            if not weights and (
                self.model_path / "model.safetensors.index.json"
            ).is_file():
                weights = [
                    self.model_path /
                    "model.safetensors.index.json"
                ]

            self.path_label.setText(str(self.model_path))

            self.metadata.setText(
                f"Model Name: {config.get('_name_or_path', self.model_path.name)}\n"
                f"Architecture: {config.get('model_type', 'Unknown')}\n"
                f"Hidden Size: {config.get('hidden_size', 'Unknown')}\n"
                f"Transformer Layers: {config.get('num_hidden_layers', 'Unknown')}\n"
                f"Safetensors Files: {len(weights)}\n"
                f"Configuration SHA-256: {digest.hexdigest()}"
            )

            self.status.setText(
                "SYSTEM STATUS: METADATA INSPECTED"
            )
            self.status.setStyleSheet(
                "color: #35D49A; font-weight: bold;"
            )

            self.activity.setText(
                "• Model directory selected\n"
                "• Configuration inspected successfully\n"
                "• Activation monitoring: Not started"
            )

        except (OSError, ValueError, json.JSONDecodeError) as error:
            QMessageBox.critical(
                self,
                "Inspection Error",
                str(error)
            )


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = NeuroFenceApp()
    window.show()
    sys.exit(app.exec())
