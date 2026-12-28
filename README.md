# 🛡️ NeuroFence
### LLM Weight Poisoning & Backdoor Scanner

**NeuroFence** is an offline AI security and model forensics tool designed to inspect local Large Language Models (LLMs), analyze neural activation behaviour, and investigate potential model backdoors and weight poisoning indicators.

The project focuses on secure model inspection, adversarial prompt testing, activation analysis, and controlled backdoor simulation.

---

## 🚀 Key Features

### 1. Secure Model Inspection
- Local LLM model loading.
- Safetensors-based weight inspection.
- SHA-256 integrity verification.
- Model configuration and architecture analysis.
- CPU-based model loading with remote code execution disabled.

### 2. Activation Tracking
- PyTorch forward hooks for activation monitoring.
- Layer-wise activation statistics.
- Mean, RMS, maximum activation, and non-zero ratio analysis.
- Automated JSON forensic reports.

### 3. Adversarial Prompt Fuzzing
- Normal prompt generation.
- Random prompt generation.
- Edge-case prompt testing.
- Known trigger-based prompt generation.
- JSON export of generated test prompts.

### 4. Baseline Activation Analysis
- Establishes baseline activation behaviour using normal prompts.
- Analyzes activations across transformer layers.
- Exports baseline activation measurements.

### 5. Controlled Backdoor Simulation
- Synthetic backdoor model for controlled experiments.
- Trigger-based activation spike simulation.
- Demonstrates differences between normal and trigger-based inputs.

### 6. Activation Anomaly Detection
- Compares normal and trigger activation values.
- Uses a configurable threshold.
- Flags unusual activation changes.
- Generates a detection result.

---

## 🧰 Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core development |
| PyTorch | Neural network and activation analysis |
| HuggingFace Transformers | Local LLM loading |
| Safetensors | Model weight inspection |
| NumPy | Numerical operations |
| PyQt6 | Desktop application |
| JSON | Forensic report storage |
| Git & GitHub | Version control |

---

## 📂 Project Structure

```text
NeuroFence/
│
├── backend/
│   ├── sandbox/
│   │   └── model_loader.py
│   │
│   ├── fuzzer/
│   │   └── prompt_generator.py
│   │
│   ├── analyzer/
│   │   ├── activation_tracker.py
│   │   └── baseline_analyzer.py
│   │
│   └── detector/
│       ├── trigger_simulator.py
│       └── anomaly_detector.py
│
├── desktop/
│   └── app.py
│
├── models/
│   └── README.md
│
├── reports/
│   ├── generated_prompts.json
│   ├── baseline_activation_report.json
│   └── activation_test.json
│
├── tests/
│
├── docs/
│
├── .gitignore
└── README.md
```

---

## ⚙️ Installation

### Prerequisites
- Python 3.13
- Git
- Windows / Linux
- Recommended: 8 GB RAM or more

### Clone Repository

```bash
git clone https://github.com/artij07/NEUROFENCE-LLM-Weight-Poisoning-Backdoor-Scanner.git
```

```bash
cd NEUROFENCE-LLM-Weight-Poisoning-Backdoor-Scanner
```

### Create Virtual Environment

```bash
python -m venv venv
```

Activate on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

### Install Dependencies

```bash
pip install torch transformers safetensors accelerate numpy PyQt6
```

---

## ▶️ Running Individual Modules

### Model Inspector

```bash
python backend/sandbox/model_loader.py
```

### Prompt Generator

```bash
python backend/fuzzer/prompt_generator.py
```

### Baseline Analyzer

```bash
python backend/analyzer/baseline_analyzer.py
```

### Trigger Simulator

```bash
python backend/detector/trigger_simulator.py
```

### Anomaly Detector

```bash
python backend/detector/anomaly_detector.py
```

### Desktop Application

```bash
python desktop/app.py
```

---

## 🧪 Testing and Current Results

| Component | Current result |
|---|---|
| Secure Model Loader | Tested |
| SHA-256 Verification | Tested |
| Activation Tracking | Tested |
| Prompt Generator | 18 prompts generated |
| Baseline Analyzer | 5 transformer layers analyzed |
| Trigger Simulator | 10.0 activation spike demonstrated |
| Anomaly Detector | Anomaly successfully flagged |
| Desktop Application | Previously tested |

### Synthetic Anomaly Detection Example

A controlled experiment demonstrates how a trigger can cause an artificial activation spike.

```text
Normal Activation:  0.9434
Trigger Activation: 10.9434
Difference:         10.0
Threshold:          5.0

Detection Status: ANOMALY DETECTED
```

---

## 🗺️ Development Roadmap

- [x] Week 1 – Project setup and secure model inspection
- [x] Week 1 – PyTorch activation tracking
- [x] Week 1 – Desktop application foundation
- [x] Week 2 – Adversarial prompt generation
- [x] Week 2 – Baseline activation analysis
- [x] Week 2 – SHA-256 integrity verification
- [x] Week 3 – Controlled synthetic backdoor simulation
- [x] Week 3 – Initial activation anomaly detector
- [ ] Week 3 – Integrate simulator and anomaly detector
- [ ] Week 4 – Automated forensic PDF reporting
- [ ] Week 4 – Final testing and desktop UI refinement

---

## 🔐 Security Considerations

- Models are loaded from local directories.
- Remote model code execution is disabled.
- Safetensors loading is explicitly enabled.
- Model loading is restricted to CPU.
- SHA-256 hashes help verify model file integrity.

**Note:** Safetensors and local-only loading reduce certain risks but do not guarantee complete isolation or eliminate all model security risks.

---

## ⚠️ Current Limitations

- The current backdoor simulator is synthetic and does not modify actual LLM weights.
- The anomaly detector currently uses a simple activation-difference threshold.
- Activation anomalies alone do not prove that a model contains a backdoor.
- Further validation using controlled experiments and real model behaviour is planned.

---

## 👩‍💻 Project Information

**Project:** NeuroFence – LLM Weight Poisoning & Backdoor Scanner

**Domain:** AI Security / SecOps / Model Forensics

**Repository:** [GitHub – NeuroFence](https://github.com/artij07/NEUROFENCE-LLM-Weight-Poisoning-Backdoor-Scanner)

**Status:** Development in Progress

---

*NeuroFence aims to make local LLM security inspection and model forensics more accessible through controlled experiments and offline analysis.*