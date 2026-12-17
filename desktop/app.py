
import sys
from pathlib import Path

# Ensure project root is available for backend imports
PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QLabel,
    QPushButton, QFileDialog, QVBoxLayout,
    QFrame, QMessageBox
)
from PyQt6.QtCore import Qt

from backend.sandbox.model_loader import ModelInspector


class NeuroFenceApp(QMainWindow):

    def __init__(self):
        super().__init__()

        self.model_path = None
        self.inspector = None
        self.model_loaded = False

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

            QPushButton:disabled {
                background-color: #40534F;
                color: #AAB7B2;
            }
        """)

        self.build_ui()

    def build_ui(self):

        central = QWidget()
        self.setCentralWidget(central)

        main = QVBoxLayout(central)
        main.setContentsMargins(30, 25, 30, 25)
        main.setSpacing(16)

        heading = QLabel("NEUROFENCE")
        heading.setObjectName("heading")

        subtitle = QLabel(
            "LLM WEIGHT POISONING & BACKDOOR SCANNER"
        )
        subtitle.setObjectName("subtitle")

        main.addWidget(heading)
        main.addWidget(subtitle)

        self.status = QLabel(
            "SYSTEM STATUS: WAITING FOR MODEL"
        )
        self.status.setStyleSheet(
            "color: #E9B949; font-weight: bold;"
        )
        main.addWidget(self.status)

        self.browse_btn = QPushButton(
            "SELECT LOCAL MODEL FOLDER"
        )
        self.browse_btn.clicked.connect(
            self.select_model
        )
        main.addWidget(self.browse_btn)

        self.path_label = QLabel(
            "No model directory selected"
        )
        self.path_label.setWordWrap(True)
        self.path_label.setObjectName("subtitle")
        main.addWidget(self.path_label)

        self.load_btn = QPushButton(
            "LOAD & INSPECT MODEL"
        )
        self.load_btn.setEnabled(False)
        self.load_btn.clicked.connect(
            self.load_model
        )
        main.addWidget(self.load_btn)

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
            "Configuration SHA-256: --\n"
            "Parameter Count: --\n"
            "Execution Device: --"
        )

        self.metadata.setObjectName("value")
        self.metadata.setWordWrap(True)

        self.metadata.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )

        panel_layout.addWidget(self.metadata)
        main.addWidget(panel)

        activity = QFrame()
        activity.setObjectName("panel")

        activity_layout = QVBoxLayout(activity)

        activity_title = QLabel(
            "FORENSIC ACTIVITY"
        )
        activity_title.setObjectName("section")

        self.activity = QLabel(
            "- Application initialized\n"
            "- Waiting for local model selection\n"
            "- Model loading: Not started\n"
            "- Activation monitoring: Not started"
        )

        self.activity.setObjectName("value")
        self.activity.setWordWrap(True)

        activity_layout.addWidget(activity_title)
        activity_layout.addWidget(self.activity)

        main.addWidget(activity)
        main.addStretch()

        footer = QLabel(
            "NEUROFENCE | LOCAL OFFLINE FORENSIC ENVIRONMENT"
        )
        footer.setObjectName("subtitle")
        footer.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        main.addWidget(footer)

    def set_status(self, message, color="#35D49A"):

        self.status.setText(
            f"SYSTEM STATUS: {message}"
        )

        self.status.setStyleSheet(
            f"color: {color}; font-weight: bold;"
        )

    def select_model(self):

        folder = QFileDialog.getExistingDirectory(
            self,
            "Select Local Model Directory"
        )

        if not folder:
            return

        self.model_path = Path(folder)

        self.inspector = None
        self.model_loaded = False

        self.path_label.setText(
            str(self.model_path)
        )

        self.metadata.setText(
            "Model Name: --\n"
            "Architecture: --\n"
            "Hidden Size: --\n"
            "Transformer Layers: --\n"
            "Safetensors Files: --\n"
            "Configuration SHA-256: --\n"
            "Parameter Count: --\n"
            "Execution Device: --"
        )

        self.load_btn.setEnabled(False)

        try:

            self.inspector = ModelInspector(
                self.model_path
            )

            info = self.inspector.inspect()

            architecture = info["architecture"]

            if architecture:
                architecture_name = ", ".join(
                    architecture
                )
            else:
                architecture_name = info["model_type"]

            self.metadata.setText(
                f"Model Name: {self.model_path.name}\n"
                f"Architecture: {architecture_name}\n"
                f"Hidden Size: {info['hidden_size']}\n"
                f"Transformer Layers: {info['number_of_layers']}\n"
                f"Safetensors Files: {len(info['weight_files'])}\n"
                f"Configuration SHA-256: {info['config_sha256']}\n"
                "Parameter Count: Not loaded yet\n"
                "Execution Device: Not loaded yet"
            )

            self.set_status(
                "MODEL METADATA INSPECTED"
            )

            self.activity.setText(
                "- Local model directory selected\n"
                "- Model configuration validated\n"
                "- Configuration SHA-256 calculated\n"
                "- Waiting for model loading"
            )

            self.load_btn.setEnabled(True)

        except Exception as error:

            self.inspector = None

            self.set_status(
                "MODEL VALIDATION FAILED",
                "#FF6B6B"
            )

            self.activity.setText(
                "- Model inspection failed\n"
                f"- Error: {error}"
            )

            QMessageBox.critical(
                self,
                "Model Inspection Error",
                str(error)
            )

    def load_model(self):

        if self.inspector is None:
            QMessageBox.warning(
                self,
                "No Model",
                "Please select a valid model folder first."
            )
            return

        self.load_btn.setEnabled(False)
        self.browse_btn.setEnabled(False)

        self.set_status(
            "LOADING LOCAL MODEL",
            "#E9B949"
        )

        self.activity.setText(
            "- Model metadata inspected\n"
            "- Loading local Safetensors weights\n"
            "- Initializing PyTorch model on CPU"
        )

        QApplication.processEvents()

        try:

            result = self.inspector.load_model()

            self.model_loaded = True

            current_text = self.metadata.text()

            self.metadata.setText(
                current_text.replace(
                    "Parameter Count: Not loaded yet",
                    f"Parameter Count: {result['parameter_count']:,}"
                ).replace(
                    "Execution Device: Not loaded yet",
                    f"Execution Device: {result['device']}"
                )
            )

            self.set_status(
                "MODEL LOADED SUCCESSFULLY"
            )

            self.activity.setText(
                "- Local model directory validated\n"
                "- Safetensors weights loaded\n"
                "- PyTorch model initialized successfully\n"
                f"- Parameter count: {result['parameter_count']:,}\n"
                f"- Device: {result['device']}\n"
                f"- Training mode: {result['training_mode']}\n"
                "- Activation monitoring: Ready for analysis"
            )

            QMessageBox.information(
                self,
                "Model Loaded",
                "The local model was loaded successfully."
            )

        except Exception as error:

            self.model_loaded = False

            self.set_status(
                "MODEL LOADING FAILED",
                "#FF6B6B"
            )

            self.activity.setText(
                "- Model loading failed\n"
                f"- Error: {error}"
            )

            QMessageBox.critical(
                self,
                "Model Loading Error",
                str(error)
            )

        finally:

            self.load_btn.setEnabled(
                self.inspector is not None
            )

            self.browse_btn.setEnabled(True)


if __name__ == "__main__":

    app = QApplication(sys.argv)

    window = NeuroFenceApp()
    window.show()

    sys.exit(app.exec())
