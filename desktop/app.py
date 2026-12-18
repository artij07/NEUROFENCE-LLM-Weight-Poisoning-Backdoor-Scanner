
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QLabel,
    QPushButton, QFileDialog, QVBoxLayout,
    QFrame, QMessageBox, QLineEdit, QPlainTextEdit
)
from PyQt6.QtCore import Qt

from transformers import AutoTokenizer
from backend.sandbox.model_loader import ModelInspector
from backend.analyzer.activation_tracker import ActivationTracker


class NeuroFenceApp(QMainWindow):

    def __init__(self):
        super().__init__()

        self.model_path = None
        self.inspector = None
        self.model_loaded = False
        self.tokenizer = None
        self.tracker = ActivationTracker()

        self.setWindowTitle("NeuroFence | AI Model Forensics")
        self.resize(1100, 780)
        self.setMinimumSize(850, 650)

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
            QLineEdit, QPlainTextEdit {
                background-color: #101820;
                color: #E6EDF3;
                border: 1px solid #365064;
                border-radius: 5px;
                padding: 8px;
            }
        """)

        self.build_ui()

    def build_ui(self):

        central = QWidget()
        self.setCentralWidget(central)

        main = QVBoxLayout(central)
        main.setContentsMargins(30, 25, 30, 25)
        main.setSpacing(13)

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
        self.browse_btn.clicked.connect(self.select_model)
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
        self.load_btn.clicked.connect(self.load_model)
        main.addWidget(self.load_btn)

        metadata_panel = QFrame()
        metadata_panel.setObjectName("panel")

        metadata_layout = QVBoxLayout(metadata_panel)

        section = QLabel("MODEL METADATA")
        section.setObjectName("section")
        metadata_layout.addWidget(section)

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
        metadata_layout.addWidget(self.metadata)

        main.addWidget(metadata_panel)

        analysis_panel = QFrame()
        analysis_panel.setObjectName("panel")
        analysis_layout = QVBoxLayout(analysis_panel)

        analysis_title = QLabel("ACTIVATION ANALYSIS")
        analysis_title.setObjectName("section")
        analysis_layout.addWidget(analysis_title)

        self.prompt_input = QLineEdit()
        self.prompt_input.setPlaceholderText(
            "Enter a test prompt..."
        )
        self.prompt_input.setText(
            "Cybersecurity protects computer systems"
        )
        analysis_layout.addWidget(self.prompt_input)

        self.analysis_btn = QPushButton(
            "RUN ACTIVATION ANALYSIS"
        )
        self.analysis_btn.setEnabled(False)
        self.analysis_btn.clicked.connect(
            self.run_activation_analysis
        )
        analysis_layout.addWidget(self.analysis_btn)

        self.analysis_output = QPlainTextEdit()
        self.analysis_output.setReadOnly(True)
        self.analysis_output.setPlaceholderText(
            "Activation results will appear here..."
        )
        self.analysis_output.setMaximumHeight(150)
        analysis_layout.addWidget(self.analysis_output)

        main.addWidget(analysis_panel)

        activity_panel = QFrame()
        activity_panel.setObjectName("panel")
        activity_layout = QVBoxLayout(activity_panel)

        activity_title = QLabel("FORENSIC ACTIVITY")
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

        main.addWidget(activity_panel)

        footer = QLabel(
            "NEUROFENCE | LOCAL OFFLINE FORENSIC ENVIRONMENT"
        )
        footer.setObjectName("subtitle")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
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
        self.tokenizer = None

        self.path_label.setText(str(self.model_path))
        self.load_btn.setEnabled(False)
        self.analysis_btn.setEnabled(False)
        self.analysis_output.clear()

        try:
            self.inspector = ModelInspector(self.model_path)
            info = self.inspector.inspect()

            architecture = info["architecture"]
            architecture_name = (
                ", ".join(architecture)
                if architecture else info["model_type"]
            )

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

            self.set_status("MODEL METADATA INSPECTED")

            self.activity.setText(
                "- Local model directory selected\n"
                "- Configuration validated\n"
                "- Configuration SHA-256 calculated\n"
                "- Waiting for model loading"
            )

            self.load_btn.setEnabled(True)

        except Exception as error:

            self.inspector = None
            self.set_status(
                "MODEL VALIDATION FAILED", "#FF6B6B"
            )

            QMessageBox.critical(
                self, "Model Inspection Error", str(error)
            )

    def load_model(self):

        if self.inspector is None:
            return

        self.load_btn.setEnabled(False)
        self.browse_btn.setEnabled(False)

        self.set_status("LOADING LOCAL MODEL", "#E9B949")

        try:
            result = self.inspector.load_model()

            self.tokenizer = AutoTokenizer.from_pretrained(
                str(self.model_path),
                local_files_only=True,
                trust_remote_code=False
            )

            self.model_loaded = True

            self.metadata.setText(
                self.metadata.text().replace(
                    "Parameter Count: Not loaded yet",
                    f"Parameter Count: {result['parameter_count']:,}"
                ).replace(
                    "Execution Device: Not loaded yet",
                    f"Execution Device: {result['device']}"
                )
            )

            self.analysis_btn.setEnabled(True)
            self.set_status("MODEL LOADED SUCCESSFULLY")

            self.activity.setText(
                "- Model configuration validated\n"
                "- Safetensors weights loaded\n"
                "- Local tokenizer loaded\n"
                f"- Parameters: {result['parameter_count']:,}\n"
                f"- Device: {result['device']}\n"
                "- Activation analysis: Ready"
            )

            QMessageBox.information(
                self,
                "Model Loaded",
                "Model and tokenizer loaded successfully."
            )

        except Exception as error:

            self.model_loaded = False
            self.set_status(
                "MODEL LOADING FAILED", "#FF6B6B"
            )

            QMessageBox.critical(
                self, "Model Loading Error", str(error)
            )

        finally:
            self.load_btn.setEnabled(
                self.inspector is not None
            )
            self.browse_btn.setEnabled(True)

    def run_activation_analysis(self):

        if not self.model_loaded or self.tokenizer is None:
            QMessageBox.warning(
                self, "Model Required",
                "Load a model before running analysis."
            )
            return

        prompt = self.prompt_input.text().strip()

        if not prompt:
            QMessageBox.warning(
                self, "Prompt Required",
                "Enter a test prompt first."
            )
            return

        self.analysis_btn.setEnabled(False)
        self.browse_btn.setEnabled(False)
        self.set_status("RUNNING ACTIVATION ANALYSIS", "#E9B949")

        model = self.inspector.model
        hooks_attached = False

        try:
            layer_names = [
                name
                for name, _ in model.named_modules()
                if name.startswith("transformer.h.")
                and len(name.split(".")) == 3
            ]

            layer_names.sort(
                key=lambda name: int(name.split(".")[-1])
            )

            if not layer_names:
                raise RuntimeError(
                    "No supported transformer layers found."
                )

            self.tracker.clear()

            attached = self.tracker.attach(
                model, layer_names
            )
            hooks_attached = True

            inputs = self.tokenizer(
                prompt,
                return_tensors="pt"
            )

            import torch

            with torch.no_grad():
                model(**inputs)

            summary = self.tracker.get_summary()

            report_path = (
                PROJECT_ROOT
                / "reports"
                / "desktop_activation_report.json"
            )

            self.tracker.save_json(report_path)

            lines = [
                f"Prompt: {prompt}",
                f"Layers monitored: {len(attached)}",
                f"Activation records: {summary['total_records']}",
                "",
                "LAYER ACTIVATION STATISTICS"
            ]

            for record in summary["records"]:
                lines.append(
                    f"{record['layer']}: "
                    f"Mean={record['mean_activation']:.6f} | "
                    f"RMS={record['rms_activation']:.6f} | "
                    f"Max={record['max_activation']:.6f}"
                )

            lines.extend([
                "",
                f"JSON report: {report_path}"
            ])

            self.analysis_output.setPlainText(
                "\n".join(lines)
            )

            self.set_status("ACTIVATION ANALYSIS COMPLETED")

            self.activity.setText(
                "- Local inference completed\n"
                f"- Transformer layers monitored: {len(attached)}\n"
                f"- Activation records captured: {summary['total_records']}\n"
                "- Hook cleanup completed\n"
                "- JSON forensic report saved"
            )

        except Exception as error:

            self.set_status(
                "ACTIVATION ANALYSIS FAILED", "#FF6B6B"
            )

            self.analysis_output.setPlainText(
                f"Analysis failed:\n{error}"
            )

            QMessageBox.critical(
                self, "Activation Analysis Error", str(error)
            )

        finally:

            if hooks_attached:
                self.tracker.remove_hooks()

            self.analysis_btn.setEnabled(self.model_loaded)
            self.browse_btn.setEnabled(True)

    def closeEvent(self, event):

        self.tracker.remove_hooks()
        event.accept()


if __name__ == "__main__":

    app = QApplication(sys.argv)

    window = NeuroFenceApp()
    window.show()

    sys.exit(app.exec())
