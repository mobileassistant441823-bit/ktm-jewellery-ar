# app.py — Multiple Upload + QR Download + 360 Jewel AR
import os, json, time, ssl
from flask import Flask, render_template, request, jsonify, send_from_directory, send_file
from werkzeug.utils import secure_filename
from utils.detector     import detect_file_type
from utils.processor    import process_image, process_video
from utils.ar_metadata  import generate_ar_metadata
from utils.bg_remover   import remove_background
from utils.qr_generator import generate_qr, get_local_ip
import cv2

app = Flask(__name__)
UPLOAD_FOLDER    = os.path.join("static","uploads")
PROCESSED_FOLDER = os.path.join("static","processed")
AR_PAGES_FOLDER  = os.path.join("static","ar_pages")
app.config["UPLOAD_FOLDER"]      = UPLOAD_FOLDER
app.config["PROCESSED_FOLDER"]   = PROCESSED_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 100 * 1024 * 1024  # 100MB for multiple files
ALLOWED = {"png","jpg","jpeg","webp","mp4","mov","avi"}

def allowed(f): return "." in f and f.rsplit(".",1)[1].lower() in ALLOWED

@app.route("/")
def index(): return render_template("index.html")

# ── Single process (used internally) ─────────────────
def process_one(file_storage, timestamp_prefix):
    filename   = secure_filename(file_storage.filename)
    base_name  = f"{timestamp_prefix}_{filename}"
    upload_path= os.path.join(UPLOAD_FOLDER, base_name)
    file_storage.save(upload_path)

    ft     = detect_file_type(upload_path)
    result = process_image(upload_path, PROCESSED_FOLDER, base_name) if ft=="image" \
             else process_video(upload_path, PROCESSED_FOLDER, base_name)
    if "error" in result: return None, result["error"]

    ar_png = _create_ar_png(upload_path, PROCESSED_FOLDER, base_name)
    result["ar_png_url"] = ar_png
    ar_meta   = generate_ar_metadata(result)
    session_id= f"{timestamp_prefix}_{filename.rsplit('.',1)[0]}"
    _save_ar_session(session_id, result, ar_meta, ar_png, base_name, filename)

    ip     = get_local_ip()
    ar_url = f"https://{ip}:5000/ar/{session_id}"
    qr_path= os.path.join(PROCESSED_FOLDER, f"qr_{session_id}.png")
    qr_b64 = generate_qr(ar_url, qr_path)

    label = filename.rsplit(".",1)[0].replace("_"," ").replace("-"," ").title()[:40]
    return {
        "success"       : True,
        "filename"      : filename,
        "label"         : label,
        "file_type"     : ft,
        "original"      : f"/static/uploads/{base_name}",
        "processed"     : result.get("processed_url"),
        "ar_png"        : ar_png,
        "thumbnail"     : result.get("thumbnail_url"),
        "dimensions"    : result.get("dimensions"),
        "objects"       : result.get("objects",[]),
        "ar_metadata"   : ar_meta,
        "ar_session"    : session_id,
        "ar_url"        : ar_url,
        "qr_code_b64"   : qr_b64,
        "qr_image_url"  : f"/static/processed/qr_{session_id}.png",
        "qr_download_url": f"/download/qr/{session_id}",
    }, None

# ── Batch process route ───────────────────────────────
@app.route("/process", methods=["POST"])
def process():
    files = request.files.getlist("file")  # multiple files
    if not files or all(f.filename=="" for f in files):
        return jsonify({"error":"No files uploaded"}), 400

    ts      = str(int(time.time()))
    results = []
    errors  = []

    for f in files:
        if f.filename=="" or not allowed(f.filename):
            errors.append(f"Skipped: {f.filename}")
            continue
        data, err = process_one(f, ts)
        if err: errors.append(f"{f.filename}: {err}")
        else:   results.append(data)

    return jsonify({"results": results, "errors": errors, "count": len(results)})

# ── AR viewer ─────────────────────────────────────────
@app.route("/ar/<path:session_id>")
def ar_viewer(session_id):
    sf = os.path.join(AR_PAGES_FOLDER, f"{session_id}.json")
    if not os.path.exists(sf): return "Session not found.", 404
    with open(sf) as f: session = json.load(f)
    ip    = get_local_ip()
    iurl  = f"https://{ip}:5000{session['ar_png_url']}"
    scale = session.get("ar_scale",{})
    sx, sy= float(scale.get("x",1.0)), float(scale.get("y",0.75))
    mx    = max(sx,sy,0.001)
    sx,sy = round(sx*2.0/mx,3), round(sy*2.0/mx,3)
    return render_template("ar_viewer.html",
        label=session.get("label","AR Object"),
        image_url=iurl, scale_x=sx, scale_y=sy,
        scale_ref=float(scale.get("reference_m",1.5)))

# ── QR Download route ─────────────────────────────────
@app.route("/download/qr/<path:session_id>")
def download_qr(session_id):
    qr_path = os.path.join(PROCESSED_FOLDER, f"qr_{session_id}.png")
    if not os.path.exists(qr_path): return "QR not found", 404
    label = session_id.split("_",1)[1] if "_" in session_id else session_id
    return send_file(qr_path, mimetype="image/png",
                     as_attachment=True,
                     download_name=f"AR_QR_{label}.png")

# ── Helpers ───────────────────────────────────────────
def _create_ar_png(inp, out_folder, base_name):
    try:
        img = cv2.imread(inp)
        if img is None: return f"/static/uploads/{base_name}"
        rgba = remove_background(img)
        name = f"ar_transparent_{base_name.rsplit('.',1)[0]}.png"
        cv2.imwrite(os.path.join(out_folder, name), rgba)
        return f"/static/processed/{name}"
    except Exception as e:
        print(f"[BgRemove] {e}")
        return f"/static/uploads/{base_name}"

def _save_ar_session(sid, result, ar_meta, ar_png, base_name, orig):
    os.makedirs(AR_PAGES_FOLDER, exist_ok=True)
    label = orig.rsplit(".",1)[0].replace("_"," ").replace("-"," ").title()
    data = {
        "session_id": sid, "label": label[:40],
        "ar_png_url": ar_png, "ar_scale": ar_meta.get("ar_scale",{}),
        "anchor_type": ar_meta.get("anchor_type","image_target"),
        "content_type": ar_meta.get("content_type","object"),
        "dimensions": result.get("dimensions",{}), "objects": result.get("objects",[]),
    }
    with open(os.path.join(AR_PAGES_FOLDER, f"{sid}.json"),"w") as f:
        json.dump(data, f, indent=2)

def create_ssl():
    c,k = "cert.pem","key.pem"
    if os.path.exists(c) and os.path.exists(k): return c,k
    try:
        from cryptography import x509
        from cryptography.x509.oid import NameOID
        from cryptography.hazmat.primitives import hashes, serialization
        from cryptography.hazmat.primitives.asymmetric import rsa
        import datetime, ipaddress
        ip = get_local_ip()
        key= rsa.generate_private_key(public_exponent=65537, key_size=2048)
        sub= x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, ip)])
        cert=(x509.CertificateBuilder().subject_name(sub).issuer_name(sub)
              .public_key(key.public_key()).serial_number(x509.random_serial_number())
              .not_valid_before(datetime.datetime.utcnow())
              .not_valid_after(datetime.datetime.utcnow()+datetime.timedelta(days=365))
              .add_extension(x509.SubjectAlternativeName([
                  x509.IPAddress(ipaddress.IPv4Address(ip)),
                  x509.DNSName("localhost")]),critical=False)
              .sign(key, hashes.SHA256()))
        with open(k,"wb") as f: f.write(key.private_bytes(serialization.Encoding.PEM,serialization.PrivateFormat.TraditionalOpenSSL,serialization.NoEncryption()))
        with open(c,"wb") as f: f.write(cert.public_bytes(serialization.Encoding.PEM))
        return c,k
    except: return "adhoc",None

if __name__=="__main__":
    for d in [UPLOAD_FOLDER,PROCESSED_FOLDER,AR_PAGES_FOLDER]: os.makedirs(d,exist_ok=True)
    ip=get_local_ip(); cert,key=create_ssl()
    ssl_ctx=(cert,key) if cert!="adhoc" else "adhoc"
    print(f"\n{'='*55}\n  AR Jewel Studio\n  Desktop: https://127.0.0.1:5000\n  Mobile : https://{ip}:5000\n{'='*55}\n")
    app.run(debug=True, host="0.0.0.0", port=5000, ssl_context=ssl_ctx)
