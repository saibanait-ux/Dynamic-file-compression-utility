
<div align="center">

# 🗜️ DYNAMIC FILE COMPRESSION UTILITY

### Intelligent • Content-Aware • Lossless Compression

**A smarter approach to file compression, integrity verification, and efficient data management.**

<br>

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Compression](https://img.shields.io/badge/Compression-Lossless-2EA44F?style=for-the-badge)](#key-features)
[![License](https://img.shields.io/badge/License-To%20Be%20Added-lightgrey?style=for-the-badge)](#license)

<br>

### 🚀 [EXPLORE LIVE DEMO](YOUR_STREAMLIT_LIVE_DEMO_URL)

**Replace the live demo URL above with your deployed Streamlit application URL.**

</div>

---

## 📌 About the Project

**Dynamic File Compression Utility (DFC)** is a Python-based intelligent file compression system that analyses file characteristics and selects a suitable compression strategy.

Traditional compression workflows often rely on a fixed algorithm. DFC takes a content-aware approach by examining file properties and selecting from multiple established compression codecs.

The project combines compression, streaming processing, integrity verification, and performance analytics into one modular platform.

> **Project vision:** Make file compression smarter, more efficient, and easier to integrate into real-world data workflows.

---

## ✨ Key Features

<table>
<tr>
<td width="50%">

### 🧠 Intelligent Detection
Analyses file types, entropy, text ratio, and other content characteristics.

</td>
<td width="50%">

### ⚡ Multiple Codecs
Supports Zstandard, Gzip, Bzip2, LZMA, and Brotli.

</td>
</tr>
<tr>
<td width="50%">

### 🔄 Streaming Processing
Processes files in chunks to support larger datasets without loading the entire file into memory.

</td>
<td width="50%">

### 🔐 Integrity Verification
Uses SHA-256 checksums to verify restored files against compression metadata.

</td>
</tr>
<tr>
<td width="50%">

### 📊 Performance Analytics
Records compression time, file sizes, selected codecs, and space-saving metrics.

</td>
<td width="50%">

### 🖥️ Interactive Dashboard
Provides a Streamlit interface for compression, decompression, analytics, and strategy inspection.

</td>
</tr>
</table>

---

## 🎯 Compression Modes

| Mode | Description |
|:---|:---|
| 🧠 Auto | Automatically selects a suitable strategy |
| ⚡ Fast | Prioritises compression speed |
| ⚖️ Balanced | Balances speed and compression ratio |
| 📦 Max | Prioritises compression ratio |
| 🗃️ Archive | Uses an archival-oriented strategy |
| 📄 NDJSON | Applies a strategy intended for newline-delimited JSON |

### Supported Compression Algorithms

| Codec | Main Purpose |
|:---|:---|
| Zstandard | High-performance general-purpose compression |
| Gzip | General-purpose compression |
| Bzip2 | Alternative compression approach |
| LZMA/XZ | High-compression archival |
| Brotli | Text and web-oriented compression |
| Store | Preserves input without compression |

---

## 🏗️ System Architecture

DFC follows a modular processing pipeline:

```text
             ┌──────────────────┐
             │    INPUT FILE    │
             └────────┬─────────┘
                      │
                      ▼
             ┌──────────────────┐
             │ CONTENT DETECTOR │
             └────────┬─────────┘
                      │
                      ▼
             ┌──────────────────┐
             │    STRATEGY      │
             │    SELECTION     │
             └────────┬─────────┘
                      │
                      ▼
             ┌──────────────────┐
             │   COMPRESSION    │
             │     ENGINE       │
             └────────┬─────────┘
                      │
                      ▼
             ┌──────────────────┐
             │ SHA-256 CHECKSUM │
             └────────┬─────────┘
                      │
                      ▼
             ┌──────────────────┐
             │    METADATA      │
             │    MANIFEST      │
             └────────┬─────────┘
                      │
                      ▼
             ┌──────────────────┐
             │ COMPRESSED FILE  │
             └──────────────────┘
```

### Core Modules

| Module | Responsibility |
|:---|:---|
| `detector.py` | File detection and content analysis |
| `strategy.py` | Compression strategy selection |
| `compress.py` | Compression engine and streaming |
| `verify.py` | Decompression and integrity verification |
| `archive.py` | Folder archiving and extraction |
| `dict_train.py` | Zstandard dictionary training |
| `telemetry.py` | Performance data collection |
| `compression_api.py` | Python API |
| `cli.py` | Command-line interface |
| `main.py` | Streamlit dashboard |

---

## 🖥️ Live Application

<div align="center">

### Experience DFC in Action

🔗 **[OPEN DFC LIVE APPLICATION](YOUR_STREAMLIT_LIVE_DEMO_URL)**

*Explore file compression, decompression, strategy selection, and performance analytics.*

</div>

---

## 📸 Application Screenshots

Add your actual application screenshots in the `screenshots/` folder.

<div align="center">

### Dashboard Overview

![Dashboard](screenshots/dashboard.png)

### File Compression

![Compression](screenshots/compression.png)

### Integrity Verification

![Verification](screenshots/verification.png)

### Performance Analytics

![Analytics](screenshots/analytics.png)

</div>

---

## 🛠️ Technology Stack

<div align="center">

| Technology | Application |
|:---|:---|
| 🐍 Python | Core development |
| 🎨 Streamlit | Interactive dashboard |
| 🐼 Pandas | Data processing |
| 📊 Plotly | Visual analytics |
| ⚡ Zstandard | Compression engine |
| 📦 Brotli | Compression support |
| 🔧 gzip / bz2 / LZMA | Compression codecs |
| 🧪 Pytest | Automated testing |

</div>

---

## ⚙️ Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/saibanait-ux/Dynamic-File-Compression-Utility.git
```

### 2. Navigate to the Project

```bash
cd Dynamic-File-Compression-Utility
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it:

**Windows**
```bash
venv\Scripts\activate
```

**Linux / macOS**
```bash
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Launch the Dashboard

```bash
streamlit run main.py
```

---

## 💻 Command-Line Interface

DFC supports command-line operations for users who prefer terminal-based workflows.

**Compress a file**
```bash
python cli.py compress input.txt --mode auto
```

**Compress using Zstandard**
```bash
python cli.py compress input.txt --codec zstd
```

**Parallel Zstandard compression**
```bash
python cli.py compress input.txt --workers 4
```

**Decompress a file**
```bash
python cli.py decompress input.txt.zst
```

**Verify file integrity**
```bash
python cli.py verify input.txt.zst.dfc.json
```

**Archive a folder**
```bash
python cli.py archive my_folder
```

---

## 🐍 Python API

DFC can also be integrated into Python applications.

```python
from api.compression_api import DFC

dfc = DFC()

# Compress a file
result = dfc.compress(
    "input.txt",
    mode="auto"
)

print(result)

# Decompress the file
restored = dfc.decompress(
    result["output_path"]
)

print(restored)
```

---

## 📊 Testing & Benchmarking

DFC includes automated tests and a benchmarking module.

**Run automated tests**

```bash
pytest -v
```

**Run compression benchmarks**

```bash
python -m benchmarks.benchmark_dfc
```

The benchmark module evaluates compression modes using generated text and binary sample files.

Actual results vary depending on the input data, codec, compression level, and hardware.

---

## 🌍 Real-World Applications

| Industry / Domain | Potential Application |
|:---|:---|
| 📈 Data Engineering | Compression of CSV, JSON, and analytics exports |
| ☁️ Cloud Infrastructure | Storage and transfer optimisation |
| 💻 Software Development | CI/CD build artifact management |
| 📋 Log Management | Long-term application log storage |
| 💾 Backup Systems | Lossless compression and integrity checks |
| 🌐 Edge Computing | Reducing data transfer volume |

### Potential Business Benefits

- Reduced storage requirements for compressible data.
- Lower data transfer volumes.
- More efficient backup workflows.
- Improved file integrity confidence.
- Better visibility into compression performance.

*Actual cost savings depend on data characteristics, infrastructure, and workload.*

---

## 🔐 Reliability & Security

DFC incorporates:

- SHA-256-based integrity checks.
- Temporary-file processing.
- Atomic output replacement in supported operations.
- Archive path-traversal protection.
- Unsafe archive-member restrictions.
- Extraction size and member-count limits.

These are useful safeguards, but a complete security audit would still be required for production-critical deployment.

---

## 🚀 Future Roadmap

The following are planned improvements, not implemented features:

- [ ] AWS S3 and Google Cloud Storage integration.
- [ ] AES-GCM encryption.
- [ ] Content-defined deduplication.
- [ ] Indexed random-access compression.
- [ ] Hardware acceleration.
- [ ] Advanced performance profiling.
- [ ] Expanded benchmark datasets.
- [ ] Improved archive download support.

---

## 💡 Project Scope

DFC integrates existing compression technologies into a unified content-aware compression workflow.

The engineering focus is on:

- Automated codec selection.
- Modular architecture.
- Streaming and parallel processing.
- Lossless decompression.
- Integrity verification.
- Performance monitoring.
- CLI, API, and dashboard integration.

DFC is a compression orchestration utility, not a newly invented compression algorithm.

---

## 👨‍💻 Author

<div align="center">

### Sai Devendra Banait

**CSE – Data Science Student**

[![GitHub](https://img.shields.io/badge/GitHub-saibanait--ux-181717?style=for-the-badge&logo=github)](https://github.com/saibanait-ux)

*Building practical technology solutions through Python, data science, and software development.*

</div>

---

## 🤝 Contributions

Suggestions, feedback, and contributions are welcome.

If you find an issue or have an idea for improving DFC, feel free to open an issue or submit a pull request.

---


### 🗜️ DYNAMIC FILE COMPRESSION UTILITY

**Smarter Compression. Efficient Data Management. Verified Results.**

⭐ If you find this project interesting, consider starring the repository!

</div>
