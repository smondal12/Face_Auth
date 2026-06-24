"""
datapipeline.py — Image Preprocessing & Batch Embedding Registration Pipeline
==============================================================================
Multi-Factor Facial AuthN System

Pipeline Stages:
  1. Image Discovery & Validation
  2. Aspect-Ratio-Preserving Resize (longest edge → 640px, LANCZOS)
  3. Batch Embedding Extraction (ArcFace + RetinaFace via DeepFace)
  4. Embedding Aggregation & Registration (mean + L2-normalize per user)
  5. Report Generation (console summary + JSON report)

Usage:
    python -m app.datapipeline
    python -m app.datapipeline --max-dim 800 --quality 90
    python -m app.datapipeline --dry-run
"""

import os
import sys
import json
import time
import argparse
import logging
from pathlib import Path
from datetime import datetime

import cv2
import numpy as np
from numpy.linalg import norm
from PIL import Image

# ── Project root & env setup ──────────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from dotenv import load_dotenv
load_dotenv(BASE_DIR / ".env")

from app.recognition import preprocess_face, embedding_store, save_store

# ── Logging ───────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s │ %(levelname)-7s │ %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("datapipeline")

# ── Constants ─────────────────────────────────────────────────────────────────
VALID_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}

# Profile directories: maps user_id → path to images folder
PROFILE_DIRS = {
    "profile1": BASE_DIR / "profile1" / "PicForDataset",
    "profile2": BASE_DIR / "profile2" / "Photos",
    "profile3": BASE_DIR / "profile3" / "PROJECT PHOTO",
}

PROCESSED_DIR = BASE_DIR / "processed"
OUTPUTS_DIR   = BASE_DIR / "outputs"


# ══════════════════════════════════════════════════════════════════════════════
# STAGE 1: Image Discovery & Validation
# ══════════════════════════════════════════════════════════════════════════════

def discover_images(profile_dirs: dict) -> dict:
    """
    Scan profile directories and collect valid image paths per user.

    Returns:
        dict: {user_id: [list of Path objects]}
    """
    log.info("=" * 60)
    log.info("STAGE 1: Image Discovery & Validation")
    log.info("=" * 60)

    discovered = {}
    total = 0

    for user_id, img_dir in profile_dirs.items():
        img_dir = Path(img_dir)

        if not img_dir.exists():
            log.warning(f"  ✗ Directory not found: {img_dir}")
            discovered[user_id] = []
            continue

        images = []
        for f in sorted(img_dir.iterdir()):
            if f.is_file() and f.suffix.lower() in VALID_EXTENSIONS:
                images.append(f)

        discovered[user_id] = images
        total += len(images)
        log.info(f"  ✓ {user_id}: {len(images)} images found in {img_dir.name}/")

    log.info(f"  ── Total: {total} images across {len(discovered)} profiles")
    return discovered


# ══════════════════════════════════════════════════════════════════════════════
# STAGE 2: Aspect-Ratio-Preserving Resize
# ══════════════════════════════════════════════════════════════════════════════

def resize_image(src_path: Path, dst_path: Path, max_dim: int = 640,
                 quality: int = 95) -> dict:
    """
    Resize a single image so its longest edge is max_dim pixels.
    Preserves aspect ratio. Uses LANCZOS interpolation for quality.

    Args:
        src_path:  Path to source image
        dst_path:  Path to save resized image
        max_dim:   Maximum dimension for longest edge
        quality:   JPEG output quality (1-100)

    Returns:
        dict with original_size, new_size, skipped (bool)
    """
    try:
        img = Image.open(src_path)
        orig_w, orig_h = img.size
        longest = max(orig_w, orig_h)

        # Skip if already within bounds
        if longest <= max_dim:
            img.save(dst_path, "JPEG", quality=quality)
            return {
                "original_size": (orig_w, orig_h),
                "new_size": (orig_w, orig_h),
                "skipped": True,
                "error": None,
            }

        # Calculate new dimensions preserving aspect ratio
        scale = max_dim / longest
        new_w = int(orig_w * scale)
        new_h = int(orig_h * scale)

        # Resize with LANCZOS (high-quality downsampling)
        img_resized = img.resize((new_w, new_h), Image.LANCZOS)

        # Convert to RGB if necessary (handles RGBA, P mode, etc.)
        if img_resized.mode != "RGB":
            img_resized = img_resized.convert("RGB")

        dst_path.parent.mkdir(parents=True, exist_ok=True)
        img_resized.save(dst_path, "JPEG", quality=quality)

        return {
            "original_size": (orig_w, orig_h),
            "new_size": (new_w, new_h),
            "skipped": False,
            "error": None,
        }

    except Exception as e:
        return {
            "original_size": None,
            "new_size": None,
            "skipped": False,
            "error": str(e),
        }


def batch_resize(discovered: dict, max_dim: int = 640,
                 quality: int = 95) -> dict:
    """
    Resize all discovered images. Save to processed/{user_id}/.

    Returns:
        dict: {user_id: [list of (processed_path, resize_info)]}
    """
    log.info("")
    log.info("=" * 60)
    log.info(f"STAGE 2: Aspect-Ratio-Preserving Resize (max_dim={max_dim}px)")
    log.info("=" * 60)

    processed = {}

    for user_id, img_paths in discovered.items():
        user_out_dir = PROCESSED_DIR / user_id
        user_out_dir.mkdir(parents=True, exist_ok=True)

        user_results = []
        resized_count = 0
        skipped_count = 0
        error_count = 0

        for img_path in img_paths:
            # Normalize filename: replace spaces/special chars for safety
            safe_name = img_path.stem.replace(" ", "_") + ".jpg"
            dst_path = user_out_dir / safe_name

            info = resize_image(img_path, dst_path, max_dim, quality)

            if info["error"]:
                error_count += 1
                log.warning(f"    ✗ Resize failed: {img_path.name} — {info['error']}")
            elif info["skipped"]:
                skipped_count += 1
            else:
                resized_count += 1

            user_results.append((dst_path, info))

        processed[user_id] = user_results
        log.info(
            f"  ✓ {user_id}: {resized_count} resized, "
            f"{skipped_count} already ≤{max_dim}px, "
            f"{error_count} errors"
        )

    return processed


# ══════════════════════════════════════════════════════════════════════════════
# STAGE 3: Batch Embedding Extraction
# ══════════════════════════════════════════════════════════════════════════════

def extract_embeddings(processed: dict) -> dict:
    """
    Run ArcFace + RetinaFace embedding extraction on all processed images.

    Returns:
        dict: {user_id: {"embeddings": [np.array], "failed": [filenames]}}
    """
    log.info("")
    log.info("=" * 60)
    log.info("STAGE 3: Batch Embedding Extraction (ArcFace + RetinaFace)")
    log.info("=" * 60)

    results = {}

    for user_id, file_infos in processed.items():
        embeddings = []
        failed = []

        valid_files = [
            (p, info) for p, info in file_infos
            if info["error"] is None
        ]

        log.info(f"  Processing {user_id}: {len(valid_files)} images...")

        for i, (img_path, _) in enumerate(valid_files, 1):
            try:
                emb = preprocess_face(str(img_path))
                if emb is not None:
                    embeddings.append(emb)
                    if i % 10 == 0 or i == len(valid_files):
                        log.info(
                            f"    [{i}/{len(valid_files)}] "
                            f"✓ {len(embeddings)} extracted so far"
                        )
                else:
                    failed.append(img_path.name)
                    log.debug(f"    ✗ No face detected: {img_path.name}")
            except Exception as e:
                failed.append(img_path.name)
                log.debug(f"    ✗ Extraction error: {img_path.name} — {e}")

        results[user_id] = {
            "embeddings": embeddings,
            "failed": failed,
        }
        log.info(
            f"  ✓ {user_id}: {len(embeddings)} embeddings extracted, "
            f"{len(failed)} failed"
        )

    return results


# ══════════════════════════════════════════════════════════════════════════════
# STAGE 4: Embedding Aggregation & Registration
# ══════════════════════════════════════════════════════════════════════════════

def aggregate_and_register(extraction_results: dict) -> dict:
    """
    For each user, compute the mean embedding across all successful
    extractions, L2-normalize it, and register into the embedding store.

    The averaged + normalized embedding acts as a robust centroid that is
    more tolerant to pose/lighting/expression variation than any single image.

    Returns:
        dict: {user_id: {"embedding_shape": tuple, "num_sources": int}}
    """
    log.info("")
    log.info("=" * 60)
    log.info("STAGE 4: Embedding Aggregation & Registration")
    log.info("=" * 60)

    registration_report = {}

    for user_id, data in extraction_results.items():
        emb_list = data["embeddings"]

        if len(emb_list) == 0:
            log.warning(f"  ✗ {user_id}: No valid embeddings — skipping registration")
            registration_report[user_id] = {
                "embedding_shape": None,
                "num_sources": 0,
                "registered": False,
            }
            continue

        # Stack all embeddings into matrix: (N, 512)
        emb_matrix = np.stack(emb_list, axis=0)

        # Compute mean across all images
        mean_emb = np.mean(emb_matrix, axis=0)

        # L2-normalize the mean embedding (critical for cosine similarity)
        mean_emb = mean_emb / norm(mean_emb)

        # Register into the embedding store (overwrites if exists)
        embedding_store[user_id] = mean_emb

        registration_report[user_id] = {
            "embedding_shape": mean_emb.shape,
            "num_sources": len(emb_list),
            "registered": True,
        }
        log.info(
            f"  ✓ {user_id}: Registered centroid embedding from "
            f"{len(emb_list)} images — shape {mean_emb.shape}"
        )

    # Save the entire store to disk
    save_store()
    log.info(f"  ── Embedding store saved: {len(embedding_store)} users total")

    return registration_report


# ══════════════════════════════════════════════════════════════════════════════
# STAGE 5: Report Generation
# ══════════════════════════════════════════════════════════════════════════════

def generate_report(
    discovered: dict,
    processed: dict,
    extraction_results: dict,
    registration_report: dict,
    elapsed: float,
) -> dict:
    """
    Print a summary table and save a JSON report to outputs/.
    """
    log.info("")
    log.info("=" * 60)
    log.info("STAGE 5: Pipeline Report")
    log.info("=" * 60)

    report = {
        "timestamp": datetime.now().isoformat(),
        "elapsed_seconds": round(elapsed, 2),
        "profiles": {},
    }

    # Header
    log.info("")
    log.info(f"  {'User ID':<12} {'Found':>6} {'Resized':>8} {'Embedded':>9} "
             f"{'Failed':>7} {'Registered':>11}")
    log.info(f"  {'─' * 12} {'─' * 6} {'─' * 8} {'─' * 9} {'─' * 7} {'─' * 11}")

    for user_id in discovered:
        n_found = len(discovered[user_id])
        n_resized = len([
            r for _, r in processed.get(user_id, [])
            if r["error"] is None
        ])
        ext = extraction_results.get(user_id, {})
        n_embedded = len(ext.get("embeddings", []))
        n_failed = len(ext.get("failed", []))
        reg = registration_report.get(user_id, {})
        registered = "✓" if reg.get("registered") else "✗"

        log.info(
            f"  {user_id:<12} {n_found:>6} {n_resized:>8} {n_embedded:>9} "
            f"{n_failed:>7} {registered:>11}"
        )

        report["profiles"][user_id] = {
            "images_found": n_found,
            "images_resized": n_resized,
            "embeddings_extracted": n_embedded,
            "embeddings_failed": n_failed,
            "failed_filenames": ext.get("failed", []),
            "registered": reg.get("registered", False),
            "num_source_embeddings": reg.get("num_sources", 0),
        }

    log.info("")
    log.info(f"  ⏱  Total time: {elapsed:.1f}s")

    # Save JSON report
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    report_path = OUTPUTS_DIR / "pipeline_report.json"
    with open(report_path, "w") as f:
        json.dump(report, f, indent=2)
    log.info(f"  📄 Report saved: {report_path}")

    return report


# ══════════════════════════════════════════════════════════════════════════════
# MAIN ENTRY POINT
# ══════════════════════════════════════════════════════════════════════════════

def run_pipeline(max_dim: int = 640, quality: int = 95, dry_run: bool = False):
    """
    Execute the full data pipeline: discover → resize → embed → register → report.
    """
    log.info("")
    log.info("╔══════════════════════════════════════════════════════════╗")
    log.info("║   FaceAuth Data Pipeline — Batch Preprocessing Engine  ║")
    log.info("╚══════════════════════════════════════════════════════════╝")
    log.info("")

    t_start = time.time()

    # Stage 1
    discovered = discover_images(PROFILE_DIRS)

    if dry_run:
        log.info("")
        log.info("DRY RUN — stopping after discovery. No files modified.")
        return

    # Stage 2
    processed = batch_resize(discovered, max_dim=max_dim, quality=quality)

    # Stage 3
    extraction_results = extract_embeddings(processed)

    # Stage 4
    registration_report = aggregate_and_register(extraction_results)

    # Stage 5
    elapsed = time.time() - t_start
    generate_report(
        discovered, processed, extraction_results,
        registration_report, elapsed
    )

    log.info("")
    log.info("Pipeline complete ✓")
    log.info("")


def main():
    parser = argparse.ArgumentParser(
        description="FaceAuth Data Pipeline — preprocess images & register embeddings"
    )
    parser.add_argument(
        "--max-dim", type=int, default=640,
        help="Maximum dimension (longest edge) for resized images. Default: 640"
    )
    parser.add_argument(
        "--quality", type=int, default=95,
        help="JPEG output quality (1-100). Default: 95"
    )
    parser.add_argument(
        "--dry-run", action="store_true",
        help="Only discover images, don't process or register."
    )
    args = parser.parse_args()

    run_pipeline(
        max_dim=args.max_dim,
        quality=args.quality,
        dry_run=args.dry_run,
    )


if __name__ == "__main__":
    main()
