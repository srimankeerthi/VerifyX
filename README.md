# VerifyX — Secure Academic Certificate Verification

A full-stack web application for QR Code Based Certificate Verification.

## Folder Structure

```
verifyx/
├── app.py                  # Main Flask application
├── requirements.txt        # Python dependencies
├── README.md
├── instance/
│   └── verifyx.db          # SQLite database (auto-created)
├── templates/
│   ├── index.html          # Landing page
│   ├── admin.html          # Admin portal
│   └── verify.html         # Verification page
└── static/
    ├── uploads/            # Certificate files (original + QR-embedded)
    └── qrcodes/            # Generated QR code images
```

## Setup Instructions

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the app
python app.py

# 3. Open browser
http://localhost:5000
```

## Default Admin Credentials
- Username: `admin`
- Password: `admin123`

## API Routes

| Method | Route | Description |
|--------|-------|-------------|
| POST | /api/admin/login | Admin login |
| POST | /api/admin/logout | Admin logout |
| GET | /api/admin/status | Check session |
| POST | /api/admin/issue | Issue new certificate |
| GET | /api/admin/certificates | List all certificates |
| GET | /api/verify/<cert_id> | Verify certificate |
| GET | /api/download/<cert_id> | Download certificate |

## Database Schema

Table: `certificates`

| Field | Type | Description |
|-------|------|-------------|
| id | String(50) PK | Unique cert ID (CERT-YEAR-XXXXXXXX) |
| name | String(100) | Student name |
| roll | String(50) | Roll number |
| course | String(100) | Course name |
| year | String(10) | Academic year |
| file_path | String(200) | Path to certificate with embedded QR |
| qr_path | String(200) | Path to QR code image |
| issued_at | DateTime | Timestamp of issuance |
| file_type | String(10) | pdf / jpg / png |

## Technology Stack

- **Backend**: Python Flask
- **Database**: SQLite (via Flask-SQLAlchemy)
- **QR Generation**: qrcode + Pillow
- **PDF Handling**: ReportLab + PyPDF2
- **Image Processing**: Pillow (PIL)
- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **QR Scanning**: jsQR library (browser camera)
