"""
webcam_verify.py — Real-Time Webcam Face Verification
=====================================================
Multi-Factor Facial AuthN System

Opens the default webcam and performs live face verification against
registered embeddings in the embedding store.

Controls:
    v  — Capture frame & verify against all registered users
    q  — Quit

Usage:
    python webcam_verify.py
    python webcam_verify.py --threshold 0.70
    python webcam_verify.py --camera 1
"""

import os
import sys
import time
import argparse
from pathlib import Path

import cv2
import numpy as np
from numpy.linalg import norm

# ── Project root & env setup ──────────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

from dotenv import load_dotenv
load_dotenv(BASE_DIR / ".env")

from app.recognition import (
    preprocess_face,
    cosine_similarity,
    embedding_store,
    load_store,
    THRESHOLD,
)


# ── Helpers ───────────────────────────────────────────────────────────────────

def verify_against_all(frame_path: str, threshold: float) -> dict:
    """
    Compare a captured frame against every registered user.

    Returns:
        dict with best_match user_id, score, matched bool, and all_scores
    """
    emb = preprocess_face(frame_path)

    if emb is None:
        return {
            "best_match": None,
            "score": 0.0,
            "matched": False,
            "reason": "no face detected in frame",
            "all_scores": {},
        }

    all_scores = {}
    best_id = None
    best_score = -1.0

    for user_id, stored_emb in embedding_store.items():
        score = float(cosine_similarity(emb, stored_emb))
        all_scores[user_id] = round(score, 4)

        if score > best_score:
            best_score = score
            best_id = user_id

    matched = best_score >= threshold

    return {
        "best_match": best_id if matched else None,
        "score": round(best_score, 4),
        "matched": matched,
        "reason": "match found" if matched else "below threshold",
        "all_scores": all_scores,
    }


def draw_overlay(frame, result: dict, processing: bool = False):
    """
    Draw verification result overlay on the video frame.
    """
    h, w = frame.shape[:2]

    # Semi-transparent status bar at the bottom
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, h - 90), (w, h), (0, 0, 0), -1)
    cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)

    if processing:
        cv2.putText(
            frame, "Processing...", (20, h - 55),
            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2,
        )
        return

    if result is None:
        # Idle state
        cv2.putText(
            frame, "Press [V] to verify | [Q] to quit", (20, h - 55),
            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1,
        )
        cv2.putText(
            frame, f"Registered users: {len(embedding_store)}", (20, h - 25),
            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (150, 150, 150), 1,
        )
        return

    if result["matched"]:
        color = (0, 255, 0)  # Green
        label = f"MATCH: {result['best_match']}"
        score_text = f"Score: {result['score']:.4f}"
    elif result["reason"] == "no face detected in frame":
        color = (0, 165, 255)  # Orange
        label = "NO FACE DETECTED"
        score_text = "Ensure your face is visible"
    else:
        color = (0, 0, 255)  # Red
        label = "NO MATCH (Unknown person)"
        score_text = f"Best: {result['score']:.4f} (need >= {THRESHOLD})"

    cv2.putText(
        frame, label, (20, h - 55),
        cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2,
    )
    cv2.putText(
        frame, score_text, (20, h - 25),
        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1,
    )

    # Show all scores in top-right corner
    if result.get("all_scores"):
        y_offset = 30
        cv2.putText(
            frame, "All Scores:", (w - 250, y_offset),
            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1,
        )
        for uid, sc in sorted(
            result["all_scores"].items(), key=lambda x: -x[1]
        ):
            y_offset += 25
            sc_color = (0, 255, 0) if sc >= THRESHOLD else (0, 0, 255)
            cv2.putText(
                frame, f"{uid}: {sc:.4f}", (w - 250, y_offset),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, sc_color, 1,
            )


# ── Main Loop ─────────────────────────────────────────────────────────────────

def run_webcam(camera_id: int = 0, threshold: float = None):
    """
    Open webcam and run interactive verification loop.
    """
    if threshold is None:
        threshold = THRESHOLD

    # Load registered embeddings
    load_store()

    if len(embedding_store) == 0:
        print("=" * 50)
        print("ERROR: No registered users in embedding store!")
        print("Run datapipeline.py first to register face embeddings.")
        print("  python -m app.datapipeline")
        print("=" * 50)
        return

    print(f"\n{'=' * 50}")
    print(f"  FaceAuth Webcam Verification")
    print(f"  Registered users: {len(embedding_store)}")
    print(f"  Threshold: {threshold}")
    print(f"  Users: {', '.join(embedding_store.keys())}")
    print(f"{'=' * 50}")
    print(f"  Controls:")
    print(f"    [V] — Verify current frame")
    print(f"    [Q] — Quit")
    print(f"{'=' * 50}\n")

    cap = cv2.VideoCapture(camera_id)

    if not cap.isOpened():
        print(f"ERROR: Cannot open camera {camera_id}")
        print("Ensure your webcam is connected and not in use by another app.")
        return

    # Set resolution (if camera supports it)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    # Temp file for frame capture (DeepFace needs a file path)
    temp_frame_path = str(BASE_DIR / "outputs" / "_webcam_capture.jpg")
    os.makedirs(os.path.dirname(temp_frame_path), exist_ok=True)

    last_result = None
    result_timestamp = 0
    RESULT_DISPLAY_DURATION = 5.0  # Show result for 5 seconds

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                print("ERROR: Failed to read from camera")
                break

            # Clear result after display duration
            if (last_result is not None and
                    time.time() - result_timestamp > RESULT_DISPLAY_DURATION):
                last_result = None

            # Draw overlay
            draw_overlay(frame, last_result)

            cv2.imshow("FaceAuth - Webcam Verification", frame)

            key = cv2.waitKey(1) & 0xFF

            if key == ord("q") or key == ord("Q"):
                print("\nQuitting...")
                break

            elif key == ord("v") or key == ord("V"):
                # Show processing state
                draw_overlay(frame, None, processing=True)
                cv2.imshow("FaceAuth - Webcam Verification", frame)
                cv2.waitKey(1)

                # Save current frame for DeepFace processing
                cv2.imwrite(temp_frame_path, frame)

                print("\nVerifying...")
                result = verify_against_all(temp_frame_path, threshold)
                last_result = result
                result_timestamp = time.time()

                # Print to console
                if result["matched"]:
                    print(f"  ✓ MATCH: {result['best_match']} "
                          f"(score: {result['score']:.4f})")
                elif result["reason"] == "no face detected in frame":
                    print(f"  ✗ No face detected in frame")
                else:
                    print(f"  ✗ No match — best score: {result['score']:.4f}")

                if result["all_scores"]:
                    print(f"  All scores: {result['all_scores']}")

    finally:
        cap.release()
        cv2.destroyAllWindows()

        # Clean up temp file
        if os.path.exists(temp_frame_path):
            os.remove(temp_frame_path)


def main():
    parser = argparse.ArgumentParser(
        description="FaceAuth Webcam Verification — real-time face matching"
    )
    parser.add_argument(
        "--camera", type=int, default=0,
        help="Camera device index. Default: 0 (primary webcam)"
    )
    parser.add_argument(
        "--threshold", type=float, default=None,
        help=f"Match threshold. Default: {THRESHOLD} (from .env)"
    )
    args = parser.parse_args()

    run_webcam(camera_id=args.camera, threshold=args.threshold)


if __name__ == "__main__":
    main()
