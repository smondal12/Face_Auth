from fastapi import FastAPI, Form, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import json
import os
import shutil
from pathlib import Path

# Project specific imports
from app.recognition import verify_user, load_store, embedding_store

# Initialize FastAPI App
app = FastAPI(title="FaceAuth Multi-Factor System")

# Add CORS just in case
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = Path(__file__).resolve().parent

# Mount the static directory to serve CSS and JS
static_dir = BASE_DIR / "static"
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

# Load embeddings on startup
@app.on_event("startup")
def startup_event():
    load_store()

# Serve the HTML UI at the root
@app.get("/")
def serve_ui():
    index_path = static_dir / "index.html"
    return FileResponse(str(index_path))

# The Core Login Endpoint
@app.post("/api/login")
async def login(
    username: str = Form(...),
    password: str = Form(...),
    image: UploadFile = File(...)
):
    users_file = BASE_DIR / "users.json"
    
    if not users_file.exists():
        return JSONResponse(status_code=500, content={"status": "error", "message": "users.json not found"})
        
    with open(users_file, "r") as f:
        users = json.load(f)

    # 1. Validate Username
    if username not in users:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Access Denied: Invalid username or password."})

    user_data = users[username]

    # 2. Validate Password
    if user_data["password"] != password:
        return JSONResponse(status_code=401, content={"status": "error", "message": "Access Denied: Invalid username or password."})

    # 3. Valid Credentials! Now verify the face against the mapped profile_id
    profile_id = user_data["profile_id"]

    # Save uploaded image to temp file for DeepFace processing
    temp_dir = BASE_DIR.parent / "outputs"
    temp_dir.mkdir(exist_ok=True)
    temp_image_path = temp_dir / f"temp_login_{username}.jpg"
    
    try:
        with open(temp_image_path, "wb") as buffer:
            shutil.copyfileobj(image.file, buffer)
            
        # Run face verification
        verification_result = verify_user(profile_id, str(temp_image_path))
        
        if verification_result["matched"]:
            return JSONResponse(status_code=200, content={
                "status": "success", 
                "message": f"Welcome {username}! Multi-factor authentication successful.",
                "score": verification_result["score"]
            })
        elif verification_result.get("reason") == "face not detected":
            return JSONResponse(status_code=400, content={
                "status": "error", 
                "message": "Access Denied: No face detected in the image."
            })
        else:
            return JSONResponse(status_code=401, content={
                "status": "error", 
                "message": f"Access Denied: Face does not match registered profile for {username}. Score: {verification_result['score']}"
            })
            
    except Exception as e:
        return JSONResponse(status_code=500, content={"status": "error", "message": f"Server error during processing: {str(e)}"})
    finally:
        # Clean up temp file
        if temp_image_path.exists():
            os.remove(temp_image_path)
