from flask import Flask, render_template, request, jsonify, send_file, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
import qrcode
import uuid
import os
import io
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
import PyPDF2
import base64
from datetime import datetime
from functools import wraps

import os

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'verifyx-secret-key-2026')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///verifyx.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static', 'uploads')
app.config['QR_FOLDER']     = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static', 'qrcodes')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['QR_FOLDER'],     exist_ok=True)

db = SQLAlchemy(app)
ALLOWED_EXTENSIONS = {'pdf', 'jpg', 'jpeg', 'png'}

# ── Models ────────────────────────────────────────────────────────────────────
class Admin(db.Model):
    id            = db.Column(db.Integer, primary_key=True)
    username      = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)

class Certificate(db.Model):
    id        = db.Column(db.String(50),  primary_key=True)
    name      = db.Column(db.String(100), nullable=False)
    roll      = db.Column(db.String(50),  nullable=False)
    course    = db.Column(db.String(100), nullable=False)
    year      = db.Column(db.String(10),  nullable=False)
    file_path = db.Column(db.String(500))
    qr_path   = db.Column(db.String(500))
    issued_at = db.Column(db.DateTime, default=datetime.utcnow)
    file_type = db.Column(db.String(10))

# ── Helpers ───────────────────────────────────────────────────────────────────
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def generate_cert_id():
    return f"CERT-{datetime.now().year}-{str(uuid.uuid4()).upper()[:8]}"

def generate_qr(cert_id):
    qr = qrcode.QRCode(version=1, error_correction=qrcode.constants.ERROR_CORRECT_H, box_size=10, border=2)
    qr.add_data(cert_id)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#0ea5e9", back_color="white")
    path = os.path.join(app.config['QR_FOLDER'], f"{cert_id}.png")
    img.save(path)
    return path

def embed_qr_jpg(cert_path, qr_path, output_path):
    cert = Image.open(cert_path).convert("RGBA")
    qr   = Image.open(qr_path).convert("RGBA")
    cw, ch = cert.size
    sz = max(min(int(cw * 0.18), int(ch * 0.18), 200), 80)
    qr = qr.resize((sz, sz), Image.LANCZOS)
    cert.paste(qr, (cw - sz - 20, ch - sz - 20), qr)
    cert.convert("RGB").save(output_path, quality=95)

def embed_qr_pdf(cert_path, qr_path, output_path):
    # Save a clean RGB version of QR for reportlab
    tmp = os.path.join(app.config['QR_FOLDER'], '_tmp_overlay.png')
    Image.open(qr_path).convert("RGB").save(tmp)

    packet = io.BytesIO()
    c = canvas.Canvas(packet, pagesize=A4)
    w, h = A4
    # reportlab needs forward slashes even on Windows
    c.drawImage(tmp.replace('\\', '/'), w - 130, 20, width=110, height=110)
    c.save()
    packet.seek(0)

    try:
        overlay  = PyPDF2.PdfReader(packet)
        original = PyPDF2.PdfReader(cert_path)
        writer   = PyPDF2.PdfWriter()
        for i, page in enumerate(original.pages):
            if i == 0:
                page.merge_page(overlay.pages[0])
            writer.add_page(page)
        with open(output_path, 'wb') as f:
            writer.write(f)
    finally:
        try: os.remove(tmp)
        except: pass

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'admin_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        return f(*args, **kwargs)
    return decorated

# ── Routes ────────────────────────────────────────────────────────────────────
@app.route('/')
def index():      return render_template('index.html')

@app.route('/admin')
def admin_page(): return render_template('admin.html')

@app.route('/verify')
def verify_page():return render_template('verify.html')

@app.route('/api/admin/login', methods=['POST'])
def admin_login():
    data  = request.get_json()
    admin = Admin.query.filter_by(username=data.get('username','').strip()).first()
    if admin and check_password_hash(admin.password_hash, data.get('password','')):
        session['admin_id'] = admin.id
        return jsonify({'success': True})
    return jsonify({'success': False, 'message': 'Invalid credentials'}), 401

@app.route('/api/admin/logout', methods=['POST'])
def admin_logout():
    session.pop('admin_id', None)
    return jsonify({'success': True})

@app.route('/api/admin/status')
def admin_status():
    return jsonify({'logged_in': 'admin_id' in session})

@app.route('/api/admin/issue', methods=['POST'])
@login_required
def issue_certificate():
    try:
        name   = request.form.get('name',   '').strip()
        roll   = request.form.get('roll',   '').strip()
        course = request.form.get('course', '').strip()
        year   = request.form.get('year',   '').strip()

        if not all([name, roll, course, year]):
            return jsonify({'success': False, 'message': 'All fields are required'}), 400

        cert_id = generate_cert_id()
        qr_path = generate_qr(cert_id)

        file_path = None
        file_type = None

        if 'certificate' in request.files:
            file = request.files['certificate']
            if file and file.filename and allowed_file(file.filename):
                ext  = file.filename.rsplit('.', 1)[1].lower()
                file_type = ext
                orig = os.path.join(app.config['UPLOAD_FOLDER'], secure_filename(f"{cert_id}_original.{ext}"))
                out  = os.path.join(app.config['UPLOAD_FOLDER'], secure_filename(f"{cert_id}_final.{ext}"))
                file.save(orig)
                try:
                    if ext in ('jpg', 'jpeg', 'png'):
                        embed_qr_jpg(orig, qr_path, out)
                    elif ext == 'pdf':
                        embed_qr_pdf(orig, qr_path, out)
                    file_path = out
                except Exception as e:
                    print(f"[WARN] embed failed: {e}")
                    file_path = orig  # use original as fallback

        cert = Certificate(id=cert_id, name=name, roll=roll, course=course,
                           year=year, file_path=file_path, qr_path=qr_path, file_type=file_type)
        db.session.add(cert)
        db.session.commit()

        with open(qr_path, 'rb') as f:
            qr_b64 = base64.b64encode(f.read()).decode()

        return jsonify({'success': True, 'cert_id': cert_id, 'qr_base64': qr_b64})

    except Exception as e:
        import traceback; traceback.print_exc()
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/admin/certificates')
@login_required
def list_certificates():
    certs = Certificate.query.order_by(Certificate.issued_at.desc()).all()
    return jsonify([{'id':c.id,'name':c.name,'roll':c.roll,'course':c.course,
                     'year':c.year,'issued_at':c.issued_at.strftime('%Y-%m-%d %H:%M'),
                     'has_file':c.file_path is not None} for c in certs])

@app.route('/api/verify/<path:cert_id>')
def verify_certificate(cert_id):
    cert = db.session.get(Certificate, cert_id.strip())
    if cert:
        qr_b64 = file_b64 = None
        if cert.qr_path   and os.path.exists(cert.qr_path):
            qr_b64   = base64.b64encode(open(cert.qr_path,'rb').read()).decode()
        if cert.file_path and os.path.exists(cert.file_path):
            file_b64 = base64.b64encode(open(cert.file_path,'rb').read()).decode()
        return jsonify({'valid':True,'id':cert.id,'name':cert.name,'roll':cert.roll,
                        'course':cert.course,'year':cert.year,
                        'issued_at':cert.issued_at.strftime('%d %B %Y, %H:%M'),
                        'qr_base64':qr_b64,'file_base64':file_b64,'file_type':cert.file_type})
    return jsonify({'valid': False, 'message': 'Certificate not found in database'})

@app.route('/api/download/<path:cert_id>')
def download_certificate(cert_id):
    cert = db.session.get(Certificate, cert_id)
    if cert and cert.file_path and os.path.exists(cert.file_path):
        return send_file(cert.file_path, as_attachment=True,
                         download_name=f"certificate_{cert_id}.{cert.file_type}")
    return jsonify({'error': 'File not found'}), 404

# ── Init ──────────────────────────────────────────────────────────────────────
with app.app_context():
    db.create_all()
    # Remove any old 'admin' account
    old = Admin.query.filter_by(username='admin').first()
    if old:
        db.session.delete(old); db.session.commit()
    # Create Hashini account
    if not Admin.query.filter_by(username='Hashini').first():
        db.session.add(Admin(username='Hashini', password_hash=generate_password_hash('12345')))
        db.session.commit()
        print("Admin ready → Hashini / 12345")

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)), debug=False)
