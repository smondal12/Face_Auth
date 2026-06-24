# FaceAuth

FaceAuth is a Full-Stack Facial Authentication Application that integrates advanced AI face recognition, a robust backend API, and a frontend interface. It enables users to perform real-time facial recognition and verification.

## 🏗️ Project Architecture

This project is structured to combine three distinct layers into one cohesive repository:

### 1. 🧠 AI / Machine Learning Portion
Handles the core facial recognition logic, image processing, and liveness detection.
- **Engine**: DeepFace, RetinaFace
- **Computer Vision**: OpenCV (`opencv-python`)
- **Machine Learning**: TensorFlow, NumPy
- **Location**: `app/recognition.py`, `app/datapipeline.py`, `app/liveness.py`, `models/`

### 2. ⚙️ Backend Portion
Serves the AI models through a fast, asynchronous RESTful API.
- **Framework**: FastAPI
- **Web Server**: Uvicorn
- **Location**: `app/main.py`

### 3. 🖥️ Frontend Portion
Provides the user interface to interact with the backend API.
- **Tech Stack**: HTML, CSS, Vanilla JavaScript
- **Location**: `app/static/` (and templates if applicable)

## 📁 Repository Structure
```text
FaceAuth/
│
├── app/                  # Main Application Code
│   ├── main.py           # Backend: FastAPI Entry Point
│   ├── recognition.py    # AI: Face Recognition Logic
│   ├── datapipeline.py   # AI: Data processing & embedding logic
│   ├── liveness.py       # AI: Anti-spoofing/Liveness detection
│   └── static/           # Frontend: CSS, JS, and HTML files
│
├── models/               # AI: Pre-trained model weights
├── embeddings/           # AI: Stored vector embeddings for faces
├── webcam_verify.py      # Standalone testing script for local webcam
├── requirements.txt      # Project dependencies
└── README.md
```

## 🚀 Getting Started

### Prerequisites
- Python 3.10 or higher
- A working webcam for real-time local verification

### Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/smondal12/Face_Auth.git
   cd Face_Auth
   ```

2. Create and activate a virtual environment:
   ```bash
   # On Windows
   python -m venv venv
   venv\Scripts\activate
   ```

3. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Create a `.env` file in the root directory and configure any necessary environment variables.

### Usage

**1. Run the Full-Stack Application:**
To launch the FastAPI backend and serve the frontend web interface:
```bash
uvicorn app.main:app --reload
```
Once running, open your browser and navigate to `http://localhost:8000` to interact with the web interface. You can view the API documentation at `http://localhost:8000/docs`.

**2. Run the Local AI Testing Script:**
To launch the standalone AI testing script using your local webcam:
```bash
python webcam_verify.py
```

## ✨ Features
- **Integrated Full-Stack Design**: Seamlessly connects a frontend UI with a powerful AI backend.
- **Advanced AI**: Fast and reliable facial verification using DeepFace.
- **Scalable Backend**: Built on FastAPI for high performance and easy scaling.
- **Local Testing**: Standalone webcam script for quick algorithm testing.
