<p align="center">
  <img src="https://img.shields.io/badge/Azure-Blob%20Storage-0078D4?style=for-the-badge&logo=microsoftazure&logoColor=white" alt="Azure Blob Storage" />
  <img src="https://img.shields.io/badge/Azure-Speech%20Services-0078D4?style=for-the-badge&logo=microsoftazure&logoColor=white" alt="Azure Speech" />
  <img src="https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/Flask-2.0-000000?style=for-the-badge&logo=flask&logoColor=white" alt="Flask" />
  <img src="https://img.shields.io/badge/Gemini-2.0%20Flash-8E75B2?style=for-the-badge&logo=googlegemini&logoColor=white" alt="Gemini" />
</p>

<h1 align="center">🎙️ Audio Analytics Pipeline</h1>

<p align="center">
  <strong>CSR327 CA-2: Advanced Data Pipeline and Transformation Using Azure</strong>
</p>
<p align="center">
  An end-to-end automated pipeline for transcribing, analyzing, and extracting insights from audio recordings using Azure Cloud Services and Generative AI.
</p>

---

## 🎯 Objective

This project implements a complete **Audio Analytics Pipeline** that:

1.  **Ingests** audio files (WAV, MP3) via a web interface.
2.  **Transcribes** speech to text using **Azure Cognitive Services**.
3.  **Analyzes** the transcript using **Google Gemini 2.0** for sentiment, key topics, and summaries.
4.  **Caches** results in Azure Blob Storage to optimize performance and reduce API costs.
5.  **Visualizes** insights on a modern, responsive web dashboard.

---

## 🚀 How to Run

### Prerequisites

*   Python 3.11+
*   An Azure Account with:
    *   A **Storage Account** (with containers: `audio-files`, `transcripts`, `results`)
    *   An **Azure Speech Services** resource
*   A **Google AI Studio** API Key for Gemini

### Setup Steps

```bash
# 1. Clone the repository
git clone https://github.com/your-repo/audio-analytics-pipeline.git
cd audio-analytics-pipeline

# 2. Create a virtual environment
python -m venv venv
.\venv\Scripts\activate  # On Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment variables
# Create a .env file in the root directory with the following:
# AZURE_CONN_STRING="your_azure_storage_connection_string"
# AZURE_SPEECH_KEY="your_azure_speech_key"
# AZURE_REGION="your_azure_region"
# GEMINI_API_KEY="your_gemini_api_key"

# 5. Run the application
python app.py
```

### Access the Dashboard

Open your browser and navigate to: **`http://127.0.0.1:5000`**

---

## ⚙️ Architecture Overview

![alt text](image.png)

## 📁 Repository Structure

```
Azure Project/
├── 📄 app.py                   # Main Flask application & API endpoints
├── 📄 upload_audio.py          # Background service: uploads local audio to Azure Blob
├── 📄 transcribe_audio.py      # Background service: transcribes audio from Azure
├── 📄 sentiment.py             # Gemini integration for sentiment & topic analysis
├── 📄 result_service.py        # Caching layer for results (Azure Blob)
├── 📄 requirements.txt         # Python dependencies
├── 📄 .env.example             # Sample environment variable template
├── 📄 project_report.md        # Detailed project report
│
├── 📂 templates/
│   └── 📄 index.html           # Frontend HTML template
│
├── 📂 static/
│   ├── 📄 style.css            # Glassmorphism styling & animations
│   └── 📄 script.js            # Frontend logic (AJAX, polling, UI updates)
│
├── 📂 docs/
│   └── 📄 weekly_log.md        # Weekly progress logs
│
└── 📂 calls_audio/             # Local folder for audio file uploads (auto-synced to Azure)
```

---

## ✨ Key Features

| Feature | Description |
| :--- | :--- |
| **Drag & Drop Upload** | Intuitive file upload with visual feedback. |
| **Real-Time Processing** | Long-polling for seamless status updates. |
| **Sentiment Analysis** | Scores and labels (Positive/Negative/Neutral). |
| **Topic Extraction** | Automatically identifies key discussion points. |
| **Executive Summary** | AI-generated call summary. |
| **Result Caching** | Avoids redundant API calls for repeated files. |
| **Glassmorphism UI** | Modern, premium dashboard aesthetics. |

---

## 👥 Team

| Name | Contribution |
| :--- | :--- |
| Mehtab Singh | Transcription Audio with PII Redaction (transcribe_audio.py) |
| Uttam Khatri | Uploading Audio from local folder to Azure Container (upload_audio.py) |
| Sakshi Verma | Sentiment Analysis and Caching result in Azure Container (sentiment.py) |
| Tarun Phogat | Testing , Documentation and Full Integration with Main Frontend (app.py) |

---

## 📜 License

This project is for academic purposes under the course **CSR327**.

---

<p align="center">
  Made with ❤️ using Azure & Gemini
</p>
