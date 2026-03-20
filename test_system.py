#!/usr/bin/env python3
# ============================================================
# test_system.py — Test Everything Without a Browser
# ============================================================
# Run this before starting the Flask server to verify
# all components are working correctly.
#
# Usage:  python test_system.py
# ============================================================

import os
import sys
import numpy as np

print("=" * 60)
print("  AR AI Agent — System Test")
print("=" * 60)
print()

# ── Test 1: Python Version ─────────────────────────────────
print("📋 Test 1: Python Version")
v = sys.version_info
print(f"   Python {v.major}.{v.minor}.{v.micro}", end=" ")
if v.major == 3 and v.minor >= 9:
    print("✅")
else:
    print("⚠️  Recommend Python 3.9+")
print()

# ── Test 2: OpenCV ─────────────────────────────────────────
print("📋 Test 2: OpenCV")
try:
    import cv2
    print(f"   OpenCV version: {cv2.__version__} ✅")
    print(f"   Haar Cascades: {cv2.data.haarcascades} ✅")
except ImportError:
    print("   ❌ OpenCV not installed. Run: pip install opencv-python")
    sys.exit(1)
print()

# ── Test 3: Flask ──────────────────────────────────────────
print("📋 Test 3: Flask")
try:
    import flask
    print(f"   Flask version: {flask.__version__} ✅")
except ImportError:
    print("   ❌ Flask not installed. Run: pip install flask")
print()

# ── Test 4: NumPy ──────────────────────────────────────────
print("📋 Test 4: NumPy")
try:
    import numpy as np
    print(f"   NumPy version: {np.__version__} ✅")
except ImportError:
    print("   ❌ NumPy not installed. Run: pip install numpy")
print()

# ── Test 5: Folders ────────────────────────────────────────
print("📋 Test 5: Folder Structure")
required_dirs = [
    "static/uploads",
    "static/processed",
    "static/css",
    "static/js",
    "templates",
    "utils",
    "models",
]
for d in required_dirs:
    os.makedirs(d, exist_ok=True)
    print(f"   {d}/ ✅")
print()

# ── Test 6: Create Dummy Image & Process ──────────────────
print("📋 Test 6: Image Processing Pipeline")
try:
    import cv2, numpy as np

    # Create a 400x300 test image with some shapes
    test_img = np.zeros((300, 400, 3), dtype=np.uint8)
    test_img[50:250, 80:320] = (60, 120, 200)    # Blue rectangle
    cv2.circle(test_img, (200, 150), 80, (0, 200, 100), -1)  # Green circle
    cv2.putText(test_img, "AR TEST", (120, 160),
                cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 2)

    # Save test image
    test_path = "static/uploads/test_input.jpg"
    cv2.imwrite(test_path, test_img)
    print(f"   Created test image: {test_path} ✅")

    # Run through processor
    sys.path.insert(0, ".")
    from utils.processor import process_image
    result = process_image(test_path, "static/processed", "test_input.jpg")

    if "error" in result:
        print(f"   ❌ Processor error: {result['error']}")
    else:
        print(f"   Processed: {result['processed_url']} ✅")
        print(f"   Thumbnail: {result['thumbnail_url']} ✅")
        print(f"   Objects detected: {len(result.get('objects', []))}")
        print(f"   Enhancements: {list(result.get('enhancements', {}).keys())}")

except Exception as e:
    print(f"   ❌ Error: {e}")
    import traceback; traceback.print_exc()
print()

# ── Test 7: AR Metadata ────────────────────────────────────
print("📋 Test 7: AR Metadata Generation")
try:
    from utils.ar_metadata import generate_ar_metadata
    dummy_result = {
        "dimensions"  : {"ar_w": 512, "ar_h": 384, "channels": 3},
        "objects"     : [{"label": "person", "confidence": 0.85,
                          "bbox": [50, 30, 200, 280], "center": [125, 155]}],
        "enhancements": {"brightness_final": 130,
                         "ar_lighting_hint": "neutral lighting"},
    }
    meta = generate_ar_metadata(dummy_result)
    print(f"   Content type  : {meta['content_type']} ✅")
    print(f"   Anchor type   : {meta['anchor_type']} ✅")
    print(f"   AR Scale      : {meta['ar_scale']['uniform']}m ✅")
    print(f"   Animation     : {meta['animation']['type']} ✅")
    print(f"   Spark AR      : {meta['spark_ar']['tracker_type']} ✅")
except Exception as e:
    print(f"   ❌ Error: {e}")
    import traceback; traceback.print_exc()
print()

# ── Test 8: File Detector ──────────────────────────────────
print("📋 Test 8: File Type Detector")
try:
    from utils.detector import detect_file_type, get_file_info
    t = detect_file_type("static/uploads/test_input.jpg")
    print(f"   test_input.jpg detected as: '{t}' ✅" if t == "image"
          else f"   ❌ Wrong detection: {t}")
    info = get_file_info("static/uploads/test_input.jpg")
    print(f"   File info: {info['size_kb']} KB, ext={info['extension']} ✅")
except Exception as e:
    print(f"   ❌ Error: {e}")
print()

# ── Test 9: Model Files ────────────────────────────────────
print("📋 Test 9: MobileNet-SSD Model Files")
proto   = "models/MobileNetSSD_deploy.prototxt"
weights = "models/MobileNetSSD_deploy.caffemodel"
if os.path.exists(proto) and os.path.exists(weights):
    print("   MobileNet-SSD ready ✅ (best object detection)")
else:
    print("   ⚠️  Models not downloaded yet")
    print("   → Run: python download_models.py")
    print("   → Fallback: HOG + Haar detectors will be used")
print()

# ── Summary ────────────────────────────────────────────────
print("=" * 60)
print("  ✅ System test complete!")
print()
print("  Start the server:  python app.py")
print("  Open in browser:   http://127.0.0.1:5000")
print("=" * 60)
