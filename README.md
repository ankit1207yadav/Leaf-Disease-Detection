# Leaf Disease Detection System

[![Python](https://img.shields.io/badge/Python-3.8+-3776AB.svg?style=flat&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.116.1-009688.svg?style=flat&logo=fastapi)](https://fastapi.tiangolo.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-FF4B4B.svg?style=flat&logo=streamlit)](https://streamlit.io/)
[![Groq AI](https://img.shields.io/badge/Groq-AI%20Powered-orange.svg?style=flat)](https://groq.com/)
[![License](https://img.shields.io/badge/License-MIT-blue.svg?style=flat)](LICENSE)

An asynchronous, AI-powered agricultural diagnostic system featuring a dual-interface architecture: a FastAPI backend REST service and an interactive Streamlit web interface. The system leverages state-of-the-art vision-language models (VLMs) via the Groq API to analyze plant foliage images, identify diseases, evaluate severity levels, and recommend actionable, evidence-based treatment protocols.

---

## System Architecture

The workflow details the communication flow from the user interface down to the AI inference provider:

```mermaid
sequenceDiagram
    actor User
    participant Frontend as Streamlit App (main.py)
    participant Backend as FastAPI Server (app.py)
    participant Engine as Detector Engine (Leaf Disease/main.py)
    participant LLM as Groq API (Llama Vision)

    User->>Frontend: Upload leaf image
    Frontend->>Backend: HTTP POST /disease-detection-file (Multipart/Form-Data)
    Backend->>Backend: Read file bytes into memory
    Backend->>Engine: Call convert_image_to_base64_and_test()
    Engine->>LLM: Analyze base64 image (Vision Prompt)
    LLM-->>Engine: Structured JSON Response
    Engine-->>Backend: Parse & validate response (dataclass mapping)
    Backend-->>Frontend: HTTP 200 OK (JSON response)
    Frontend->>User: Display diagnostic results & treatment protocols
```

---

## Key Features

- **Vision-Language Inference**: Performs multimodal analysis of leaf images using Meta Llama Vision models via Groq API, optimizing inference latency to under 3 seconds.
- **Asynchronous API Endpoint**: High-throughput REST API built on FastAPI, supporting file uploads directly in-memory to eliminate disk I/O overhead.
- **Image Validation Guardrails**: Prompt-level classifier validation that checks if the uploaded image contains plant leaves/vegetation, immediately rejecting non-plant images (e.g. humans, animals, objects) with contextual errors.
- **Comprehensive Diagnostic Output**: Outputs structured data including detection status, disease taxonomy (fungal, bacterial, viral, pest, nutrient deficiency), severity assessment (mild, moderate, severe), causal factor analysis, and actionable treatments.
- **Modular Code Design**: Implemented with Python dataclasses, decoupled logic patterns, and environmental configuration mapping to allow seamless model selection and tuning.

---

## Tech Stack & Libraries

- **Language**: Python 3.8+
- **Backend API**: FastAPI, Uvicorn, Python-Multipart
- **Frontend Dashboard**: Streamlit, Requests
- **Core AI Inference**: Groq SDK, python-dotenv
- **Image Processing**: Pillow (PIL)

---

## Project Structure

```
├── .env.example            # Template for environment configuration
├── .gitignore              # Git ignored file list
├── .streamlit/             # Streamlit configuration directory
├── app.py                  # FastAPI REST API implementation
├── main.py                 # Streamlit frontend dashboard application
├── requirements.txt        # Managed Python package dependencies
├── test_api.py             # Integration test suite for the REST API
├── utils.py                # Image conversion and preprocessing utilities
├── vercel.json             # Vercel serverless deployment specification
└── Leaf Disease/           # Core AI modules
    ├── config.py           # Dataclass-based application configuration loader
    └── main.py             # LeafDiseaseDetector implementation and prompts
```

---

## Getting Started

### Prerequisites

- Python 3.8 or higher
- Groq API Key ([Obtain from Groq Console](https://console.groq.com/))

### Installation

1. Clone the repository and navigate to the project directory:
   ```bash
   git clone https://github.com/shukur-alom/leaf-diseases-detect.git
   cd leaf-diseases-detect/Front
   ```
2. Create and activate a Python virtual environment:
   ```bash
   python -m venv venv
   # Windows PowerShell
   .\venv\Scripts\Activate.ps1
   # Linux/macOS
   source venv/bin/activate
   ```
3. Install required packages:
   ```bash
   pip install -r requirements.txt
   ```

### Configuration

Create a `.env` file in the project root folder:
```env
# Required API Key
GROQ_API_KEY=your_groq_api_key_here

# Optional Configurations
MODEL_NAME=meta-llama/llama-4-scout-17b-16e-instruct
MODEL_TEMPERATURE=0.3
MAX_COMPLETION_TOKENS=1024
LOG_LEVEL=INFO
```

---

## Running the Application

### Option 1: Full-Stack Mode (FastAPI Backend + Streamlit Frontend)

Start both services concurrently to run the complete local environment.

1. **Start the FastAPI server**:
   ```bash
   uvicorn app:app --host 127.0.0.1 --port 8000
   ```
2. **Start the Streamlit application** (in a separate terminal):
   ```bash
   streamlit run main.py --server.port 8501 --server.address 127.0.0.1
   ```
3. Open `http://127.0.0.1:8501` in your browser. Configure the **Backend API URL** in the sidebar to point to `http://localhost:8000`.

### Option 2: Streamlit Only (Direct Vercel API Mode)

You can run only the Streamlit application and configure it to connect directly to the production API hosted on Vercel:
```bash
streamlit run main.py --server.port 8501 --server.address 127.0.0.1
```
In the Streamlit sidebar settings, input the production API URL: `http://leaf-diseases-detect.vercel.app`.

---

## API Reference

### POST `/disease-detection-file`

Uploads an image file for vision-based disease diagnosis.

- **Content-Type**: `multipart/form-data`
- **Request Body**:
  - `file`: Binary Image File (JPEG, PNG, WebP, BMP, TIFF)

#### Response Example (200 OK)

```json
{
  "disease_detected": true,
  "disease_name": "Brown Spot Disease",
  "disease_type": "fungal",
  "severity": "moderate",
  "confidence": 87.3,
  "symptoms": [
    "Circular brown spots with yellow halos on leaf surface"
  ],
  "possible_causes": [
    "High humidity and prolonged leaf wetness"
  ],
  "treatment": [
    "Apply copper-based fungicide spray",
    "Prune infected foliage to improve air circulation"
  ],
  "analysis_timestamp": "2026-07-11T11:21:57.028Z"
}
```

### GET `/`

Health check endpoint. Returns API metadata.

#### Response Example (200 OK)

```json
{
  "message": "Leaf Disease Detection API",
  "version": "1.0.0",
  "endpoints": {
    "disease_detection_file": "/disease-detection-file (POST, file upload)"
  }
}
```

---

## Testing & Quality Control

### Run Automated Tests

To verify endpoint connectivity and basic image processing utility functions:
```bash
python test_api.py
```

### Development Standards

- **Code Style**: Compliance with PEP 8 (formatted using `black` and `isort`).
- **Static Analysis**: Configured type annotations throughout Python files.
- **Stateless Architecture**: The API design is completely stateless, enabling horizontal scaling under high throughput.

---

## Reference Dataset

The diagnostic validation and classification boundaries for the detector engine were verified using:
- **Dataset**: [New Plant Diseases Dataset (Kaggle)](https://www.kaggle.com/datasets/vipoooool/new-plant-diseases-dataset)
- **Scale**: 87k+ images covering 38 distinct class labels of healthy and diseased crop foliage.

---

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for more details.