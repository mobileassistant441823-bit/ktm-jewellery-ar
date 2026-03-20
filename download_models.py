#!/usr/bin/env python3
# ============================================================
# download_models.py — Download AI Model Files
# ============================================================
# Run this ONCE to download the MobileNet-SSD model files
# for object detection. Total size: ~23MB
#
# Usage:  python download_models.py
# ============================================================

import os
import urllib.request

# Where to save model files
MODEL_DIR = "models"
os.makedirs(MODEL_DIR, exist_ok=True)

# MobileNet-SSD model files (Caffe format, works with OpenCV DNN)
MODELS = [
    {
        "name"    : "MobileNetSSD_deploy.prototxt",
        "url"     : "https://raw.githubusercontent.com/chuanqi305/MobileNet-SSD/master/deploy.prototxt",
        "size_mb" : 0.03,
    },
    {
        "name"    : "MobileNetSSD_deploy.caffemodel",
        "url"     : "https://drive.google.com/uc?export=download&id=0B3gersZ2cHIxRm5PMWRoTkdHdHc",
        "size_mb" : 22.1,
    },
]

# Alternative direct CDN links (use these if Google Drive fails)
ALTERNATIVE_URLS = {
    "MobileNetSSD_deploy.caffemodel":
        "https://github.com/djmv/MobilNet_SSD_opencv/raw/master/MobileNetSSD_deploy.caffemodel"
}

def download_file(url, dest_path, name):
    """Download a file with progress display."""
    if os.path.exists(dest_path):
        print(f"  ✓ Already exists: {name}")
        return True

    print(f"  ⬇ Downloading {name}...")
    try:
        def progress(count, block_size, total_size):
            if total_size > 0:
                pct = min(count * block_size / total_size * 100, 100)
                print(f"\r    Progress: {pct:.1f}%", end="", flush=True)

        urllib.request.urlretrieve(url, dest_path, reporthook=progress)
        print(f"\r  ✓ Saved: {dest_path}          ")
        return True

    except Exception as e:
        print(f"\n  ✗ Failed: {e}")
        if os.path.exists(dest_path):
            os.remove(dest_path)
        return False

def main():
    print("=" * 55)
    print("  AR AI Agent — Model Downloader")
    print("=" * 55)
    print()

    success_count = 0

    for model in MODELS:
        dest = os.path.join(MODEL_DIR, model["name"])
        print(f"📦 {model['name']} ({model['size_mb']}MB)")

        ok = download_file(model["url"], dest, model["name"])

        # Try alternative URL if primary fails
        if not ok and model["name"] in ALTERNATIVE_URLS:
            print(f"  ↩ Trying alternative URL...")
            ok = download_file(ALTERNATIVE_URLS[model["name"]], dest, model["name"])

        if ok:
            success_count += 1
        print()

    print("=" * 55)
    if success_count == len(MODELS):
        print("  ✅ All models ready! Object detection enabled.")
    else:
        print("  ⚠️  Some models failed. Will use fallback HOG detector.")
        print("     The app still works — HOG detects persons & faces.")
    print("=" * 55)
    print()
    print("Next step: python app.py")
    print()

if __name__ == "__main__":
    main()
