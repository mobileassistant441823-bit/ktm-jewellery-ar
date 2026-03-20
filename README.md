# 🥽 AR + AI Agent System
### Upload → AI Process → Augmented Reality Ready

A complete free system that takes any image or video, processes it with AI (OpenCV),
and outputs an AR-ready asset with full metadata for Spark AR, Unity+Vuforia, or Instagram filters.

---

## 📁 Folder Structure

```
ar_ai_agent/
│
├── app.py                    ← Flask server (main entry point)
├── requirements.txt          ← Python dependencies
├── download_models.py        ← Download AI model weights
├── test_system.py            ← Test everything before running
├── render.yaml               ← Free deployment on Render.com
│
├── utils/
│   ├── __init__.py
│   ├── detector.py           ← Detect image vs video
│   ├── detector_obj.py       ← Object detection (MobileNet/HOG/Haar)
│   ├── processor.py          ← OpenCV image & video processing
│   ├── enhancer.py           ← CLAHE, sharpen, denoise, saturation
│   └── ar_metadata.py        ← Generate AR scale/anchor/lighting hints
│
├── models/
│   ├── MobileNetSSD_deploy.prototxt      ← (download with script)
│   └── MobileNetSSD_deploy.caffemodel   ← (download with script)
│
├── templates/
│   └── index.html            ← Main web interface
│
└── static/
    ├── css/style.css         ← Styling
    ├── js/main.js            ← Frontend logic
    ├── uploads/              ← Incoming files (auto-created)
    └── processed/            ← AR-ready outputs (auto-created)
```

---

## ⚡ Quick Setup (5 Steps)

### Step 1 — Install Python 3.9+
Download from https://python.org/downloads

### Step 2 — Install Dependencies
```bash
cd ar_ai_agent
pip install -r requirements.txt
```

### Step 3 — Download AI Models (Optional, ~23MB)
```bash
python download_models.py
```
> Skip this step to use the free built-in HOG/Haar detectors instead.

### Step 4 — Test Everything
```bash
python test_system.py
```
All tests should show ✅

### Step 5 — Run the Server
```bash
python app.py
```
Open **http://127.0.0.1:5000** in your browser 🎉

---

## 🧪 How to Use

1. Open `http://127.0.0.1:5000` in your browser
2. Drag & drop an image (JPG/PNG/WEBP) or video (MP4/MOV)
3. Click **Process with AI**
4. Wait ~3-5 seconds for processing
5. View the Before/After comparison
6. Check detected objects and AR metadata
7. Download the AR-ready file
8. Follow the AR Integration Guide on the page

---

## 🤖 AI Features

| Feature | Method | Requires Download? |
|---|---|---|
| Image Resizing | OpenCV | ❌ No |
| Contrast Enhancement | CLAHE | ❌ No |
| Sharpening | Unsharp Mask | ❌ No |
| Denoising | fastNlMeans | ❌ No |
| Face Detection | Haar Cascades | ❌ No |
| Person Detection | HOG+SVM | ❌ No |
| Object Detection (20 classes) | MobileNet-SSD | ✅ ~23MB |
| Background Removal (basic) | GrabCut | ❌ No |

---

## 🌐 Free Deployment Options

### Option A: Render.com (Recommended)
1. Push code to GitHub
2. Go to https://render.com → New Web Service
3. Connect your GitHub repo
4. It auto-detects `render.yaml`
5. Free tier: 750 hours/month, sleeps after 15 min inactivity

### Option B: Replit
1. Go to https://replit.com → Create Repl → Python
2. Upload all files
3. In Shell: `pip install -r requirements.txt`
4. Change `app.run(host="0.0.0.0", port=8080)` in app.py
5. Click Run — Replit gives you a public URL

### Option C: Railway.app
1. Connect GitHub repo at https://railway.app
2. Add environment: `PORT=8080`
3. Deploy — free $5 credit monthly

---

## 📱 AR Integration Guide

### Meta Spark AR (Instagram Filters)
1. Download Spark AR Studio (free) from sparkar.facebook.com
2. New Project → Choose tracker (Face / Plane / Image)
3. Import your AR-ready PNG as texture
4. Add Plane object → assign texture as material
5. Add animation via Patch Editor
6. Export → Submit to Meta Spark AR Hub
7. Review takes 3-10 days → live on Instagram!

### Unity + Vuforia (Android/iOS App)
1. Install Unity 2022 LTS
2. Install AR Foundation package
3. Register at developer.vuforia.com (free license)
4. Upload processed image as Image Target
5. Download Vuforia Unity package
6. Place AR content as child of ImageTarget
7. Build → Android APK or iOS IPA

---

## 🔮 Future Improvements

- [ ] Real-time webcam AR preview in browser (WebAR)
- [ ] YOLO v8 for better object detection (80 classes)
- [ ] rembg for professional background removal
- [ ] 3D model generation from single image (TripoSR)
- [ ] AR marker generation (QR-code style targets)
- [ ] Batch processing of multiple files
- [ ] User accounts & processing history
- [ ] WebXR viewer for browser-based AR preview

---

## 🆓 Completely Free Stack

| Component | Tool | Cost |
|---|---|---|
| Backend | Python + Flask | Free |
| CV Processing | OpenCV | Free |
| Object Detection | MobileNet-SSD / HOG | Free |
| Frontend | HTML/CSS/JS | Free |
| Hosting | Render / Replit | Free tier |
| AR (mobile) | Spark AR Studio | Free |
| AR (app) | Unity + Vuforia | Free tier |
| Instagram Filter | Meta Spark Hub | Free |
