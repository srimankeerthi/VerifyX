# 🚀 VerifyX – Secure Academic Certificate Verification

VerifyX is a web-based platform designed to **securely issue and verify academic certificates** using QR-based validation.
It eliminates manual verification and helps prevent fake or tampered certificates.

---

## 📸 Preview

> *(Add your screenshots in a folder like `/assets` and update paths below)*

![Home Page](assets/home.png)
![Admin Dashboard](assets/admin.png)
![Verification Page](assets/verify.png)

---

## 💡 Problem

Fake academic certificates and manual verification processes are:

* Time-consuming
* Error-prone
* Easy to manipulate

Institutions lack a **fast and reliable verification system**.

---

## ✅ Solution

VerifyX provides:

* QR-based certificate validation
* Admin-controlled certificate issuance
* Instant verification results

This ensures **authenticity, speed, and security**.

---

## 🚀 Features

* 🔐 Secure certificate issuance
* 📱 QR code-based verification
* 🧑‍💼 Admin dashboard
* 📄 Downloadable certificates
* ⚡ Fast and lightweight system
* 🗂 Organized backend workflow

---

## 🛠️ Tech Stack

* **Frontend:** HTML, CSS
* **Backend:** Python (Flask)
* **Database:** SQLite
* **Other Tools:** QR Code Generation

---

## 📂 Folder Structure

```
verifyx/
│── app.py
│── requirements.txt
│── templates/
│   ├── index.html
│   ├── admin.html
│   └── verify.html
│── static/
│── instance/
│── README.md
```

---

## ⚙️ Setup Instructions

### 1️⃣ Clone the repository

```bash
git clone https://github.com/your-username/VerifyX.git
cd VerifyX
```

### 2️⃣ Create virtual environment

```bash
python -m venv venv
venv\Scripts\activate   # Windows
```

### 3️⃣ Install dependencies

```bash
pip install -r requirements.txt
```

### 4️⃣ Run the application

```bash
python app.py
```

### 5️⃣ Open in browser

```
http://localhost:5000
```

---

## 🌐 Usage

1. Open the homepage
2. Upload or scan certificate QR
3. View verification result
4. Admin can login to issue/manage certificates

---

## 🔐 Admin Access

> ⚠️ Default credentials are for demo purposes only

* Username: `admin`
* Password: `admin123`

---

## 🔌 API Routes

| Method | Route               | Description          |
| ------ | ------------------- | -------------------- |
| POST   | /admin/login        | Admin login          |
| POST   | /admin/logout       | Admin logout         |
| GET    | /admin/dashboard    | Dashboard view       |
| POST   | /admin/issue        | Issue certificate    |
| GET    | /verify/<cert_id>   | Verify certificate   |
| GET    | /download/<cert_id> | Download certificate |

---

## 🗄️ Database Schema

| Field     | Type     | Description           |
| --------- | -------- | --------------------- |
| id        | String   | Unique certificate ID |
| name      | String   | Student name          |
| roll      | String   | Roll number           |
| course    | String   | Course name           |
| year      | String   | Academic year         |
| file_path | String   | Certificate file path |
| qr_path   | String   | QR code path          |
| issued_at | DateTime | Timestamp of issuance |
| file_type | String   | pdf / image           |

---

## 📚 What I Learned

* Backend development using Flask
* REST API design
* Database schema structuring
* Building real-world verification systems
* Project structuring and deployment basics

---

## 🔮 Future Improvements

* 🔑 Role-based authentication
* ☁️ Cloud deployment
* 🗃️ PostgreSQL integration
* 📊 Analytics dashboard
* 🔗 API-based verification system

---

## 🤝 Contributing

Contributions are welcome!
Feel free to fork this repo and improve it.

---

## 📌 Note

This project is built as part of my learning journey in backend development and system design.

---

## ⭐ Show Your Support

If you found this useful, consider giving it a ⭐ on GitHub!
