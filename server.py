# === server.py ===
from flask import Flask, request, jsonify, send_from_directory
import json, os, sqlite3
from datetime import datetime
from werkzeug.utils import secure_filename

app = Flask(__name__)

# === KONFIGURASI ===
DATA_DIR = "data"
DEPOSIT_FILE = os.path.join(DATA_DIR, "deposit.json")
WITHDRAW_FILE = os.path.join(DATA_DIR, "withdraw.json")
DB_FILE = os.path.join(DATA_DIR, "marline.db")
UPLOADS_DIR = "uploads"
ALLOWED_EXT = {"png", "jpg", "jpeg", "webp", "gif"}

os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(UPLOADS_DIR, exist_ok=True)

# === HELPER JSON ===
def read_json(path):
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except:
            return []

def write_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

# === HELPERS UTILITY ===
def allowed_file(filename):
    if not filename:
        return False
    ext = filename.rsplit(".", 1)[-1].lower()
    return ext in ALLOWED_EXT

# === SETUP DATABASE ===
def init_db():
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT,
        role TEXT DEFAULT 'user',
        saldo INTEGER DEFAULT 0,
        email TEXT,
        telp TEXT,
        bank TEXT,
        norek TEXT,
        nama_rekening TEXT,
        referal TEXT,
        last_login TEXT,
        login_count INTEGER DEFAULT 0
    )
    """)
    conn.commit()
    conn.close()

init_db()
if not os.path.exists(DEPOSIT_FILE):
    write_json(DEPOSIT_FILE, [])
if not os.path.exists(WITHDRAW_FILE):
    write_json(WITHDRAW_FILE, [])

# === ROUTES FRONTEND FILES ===
@app.route('/')
def index():
    return send_from_directory('.', 'login.html')

@app.route('/uploads/<path:filename>')
def uploaded_file(filename):
    return send_from_directory(UPLOADS_DIR, filename)

@app.route('/<path:path>')
def serve_file(path):
    return send_from_directory('.', path)

# === API: REGISTER ===
@app.route("/api/register", methods=["POST"])
def api_register():
    data = request.json or {}
    username = (data.get("username") or "").strip()
    password = (data.get("password") or "").strip()
    email = (data.get("email") or "").strip()
    telp = (data.get("telp") or "").strip()
    bank = (data.get("bank") or "").strip()
    norek = (data.get("norek") or "").strip()
    nama_rek = (data.get("nama_rekening") or "").strip()
    referal = (data.get("referal") or "").strip()

    if not username or not password or not bank or not norek or not nama_rek:
        return jsonify({"success": False, "msg": "Data tidak lengkap!"}), 400

    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM users WHERE username=?", (username,))
    if cur.fetchone():
        conn.close()
        return jsonify({"success": False, "msg": "Username sudah terdaftar!"}), 400

    cur.execute("""
        INSERT INTO users (username, password, role, saldo, email, telp, bank, norek, nama_rekening, referal)
        VALUES (?, ?, 'user', 0, ?, ?, ?, ?, ?, ?)
    """, (username, password, email, telp, bank, norek, nama_rek, referal))
    conn.commit()
    conn.close()

    return jsonify({"success": True, "msg": "Akun berhasil dibuat!"}), 200

# === API: LOGIN ===
@app.route("/api/login", methods=["POST"])
def api_login():
    data = request.json or {}
    username = (data.get("username") or "").strip()
    password = (data.get("password") or "").strip()

    if not username or not password:
        return jsonify({"success": False, "msg": "Data tidak lengkap!"}), 400

    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("SELECT username, role FROM users WHERE username=? AND password=?", (username, password))
    row = cur.fetchone()
    if not row:
        conn.close()
        return jsonify({"success": False, "msg": "Username atau password salah!"}), 401

    cur.execute("UPDATE users SET last_login=?, login_count=login_count+1 WHERE username=?",
                (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), username))
    conn.commit()
    conn.close()
    return jsonify({"success": True, "msg": "Login berhasil!", "username": row[0], "role": row[1]}), 200

# === DEPOSIT ===
@app.route("/deposit", methods=["POST"])
def deposit():
    username = (request.form.get("username") or "").strip()
    nominal_raw = request.form.get("nominal", "0")
    tujuan = (request.form.get("tujuan") or "DANA 083177...").strip()

    try:
        nominal = int(nominal_raw)
    except:
        nominal = 0

    if nominal < 10000:
        return jsonify({"success": False, "msg": "Minimal deposit Rp 10.000"}), 400

    if not username or nominal <= 0:
        return jsonify({"success": False, "msg": "Data tidak lengkap atau nominal tidak valid"}), 400

    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM users WHERE username=?", (username,))
    if not cur.fetchone():
        conn.close()
        return jsonify({"success": False, "msg": "User tidak ditemukan"}), 404
    conn.close()

    file_url = None
    if 'bukti' in request.files:
        f = request.files['bukti']
        if f and allowed_file(f.filename):
            filename = secure_filename(f.filename)
            ts = datetime.now().strftime("%Y%m%d%H%M%S")
            fname = f"{username}_{ts}_{filename}"
            savepath = os.path.join(UPLOADS_DIR, fname)
            f.save(savepath)
            file_url = f"/uploads/{fname}"
        else:
            return jsonify({"success": False, "msg": "File bukti tidak valid"}), 400

    deposits = read_json(DEPOSIT_FILE)
    deposits.append({
        "username": username,
        "nominal": nominal,
        "tujuan": tujuan,
        "bukti": file_url,
        "status": "pending",
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    })
    write_json(DEPOSIT_FILE, deposits)
    return jsonify({"success": True, "msg": "Deposit dikirim, menunggu konfirmasi admin."}), 200

# === DEPOSIT HISTORY ===
@app.route("/deposit/history/<username>", methods=["GET"])
def deposit_history(username):
    deposits = read_json(DEPOSIT_FILE)
    user_deposits = [d for d in deposits if d.get("username") == username]
    return jsonify(user_deposits)

# === ADMIN: DEPOSITS ===
@app.route("/admin/deposits", methods=["GET"])
def admin_deposits():
    return jsonify(read_json(DEPOSIT_FILE))

@app.route("/admin/confirm_deposit", methods=["POST"])
def admin_confirm_deposit():
    data = request.json or {}
    username = (data.get("username") or "").strip()
    try:
        nominal = int(data.get("nominal", 0))
    except:
        nominal = 0

    deposits = read_json(DEPOSIT_FILE)
    found = False
    for d in deposits:
        if d.get("username") == username and int(d.get("nominal", 0)) == nominal and d.get("status") == "pending":
            d["status"] = "berhasil"
            found = True
            break
    if not found:
        return jsonify({"success": False, "msg": "Deposit tidak ditemukan"}), 404

    write_json(DEPOSIT_FILE, deposits)
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("UPDATE users SET saldo = saldo + ? WHERE username=?", (nominal, username))
    conn.commit()
    conn.close()
    return jsonify({"success": True, "msg": "Deposit dikonfirmasi"}), 200

# === WITHDRAW ===
@app.route("/withdraw", methods=["POST"])
def withdraw_request():
    data = request.json or {}
    username = (data.get("username") or "").strip()
    try:
        nominal = int(data.get("nominal", 0))
    except:
        nominal = 0
    catatan = (data.get("catatan") or "").strip()

    if nominal < 50000:
        return jsonify({"success": False, "msg": "Minimal withdraw Rp 50.000"}), 400

    if not username or nominal <= 0:
        return jsonify({"success": False, "msg": "Data tidak lengkap atau nominal tidak valid"}), 400

    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("SELECT saldo FROM users WHERE username=?", (username,))
    row = cur.fetchone()
    if not row:
        conn.close()
        return jsonify({"success": False, "msg": "User tidak ditemukan"}), 404

    saldo = int(row[0] or 0)
    if saldo < nominal:
        conn.close()
        return jsonify({"success": False, "msg": "Saldo tidak cukup"}), 400
    conn.close()

    withdraws = read_json(WITHDRAW_FILE)
    withdraws.append({
        "username": username,
        "nominal": nominal,
        "catatan": catatan,
        "status": "pending",
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    })
    write_json(WITHDRAW_FILE, withdraws)
    return jsonify({"success": True, "msg": "Withdraw diajukan"}), 200

@app.route("/withdraw/history/<username>", methods=["GET"])
def withdraw_history(username):
    withdraws = read_json(WITHDRAW_FILE)
    user_withdraws = [w for w in withdraws if w.get("username") == username]
    return jsonify(user_withdraws)

@app.route("/admin/withdraws", methods=["GET"])
def admin_withdraws():
    return jsonify(read_json(WITHDRAW_FILE))

@app.route("/admin/confirm_withdraw", methods=["POST"])
def admin_confirm_withdraw():
    data = request.json or {}
    username = (data.get("username") or "").strip()
    try:
        nominal = int(data.get("nominal", 0))
    except:
        nominal = 0

    withdraws = read_json(WITHDRAW_FILE)
    found = False
    for w in withdraws:
        if w.get("username") == username and int(w.get("nominal", 0)) == nominal and w.get("status") == "pending":
            w["status"] = "berhasil"
            found = True
            break
    if not found:
        return jsonify({"success": False, "msg": "Withdraw tidak ditemukan"}), 404

    write_json(WITHDRAW_FILE, withdraws)
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("UPDATE users SET saldo = saldo - ? WHERE username=?", (nominal, username))
    conn.commit()
    conn.close()
    return jsonify({"success": True, "msg": "Withdraw disetujui"}), 200

@app.route("/admin/reject_withdraw", methods=["POST"])
def admin_reject_withdraw():
    data = request.json or {}
    username = (data.get("username") or "").strip()
    try:
        nominal = int(data.get("nominal", 0))
    except:
        nominal = 0

    withdraws = read_json(WITHDRAW_FILE)
    found = False
    for w in withdraws:
        if w.get("username") == username and int(w.get("nominal", 0)) == nominal and w.get("status") == "pending":
            w["status"] = "ditolak"
            found = True
            break
    if not found:
        return jsonify({"success": False, "msg": "Withdraw tidak ditemukan"}), 404

    write_json(WITHDRAW_FILE, withdraws)
    return jsonify({"success": True, "msg": "Withdraw ditolak"}), 200

# === ADMIN: USERS ===
@app.route("/admin/users", methods=["GET"])
def admin_users():
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("SELECT username, password, role, saldo, email, telp, bank, norek, nama_rekening, last_login, login_count FROM users")
    rows = cur.fetchall()
    data = [
        {"username": u, "password": p, "role": r, "saldo": s or 0, "email": e, "telp": t,
         "bank": b, "norek": nr, "nama_rekening": nrn, "last_login": ll, "login_count": lc or 0}
        for u, p, r, s, e, t, b, nr, nrn, ll, lc in rows
    ]
    conn.close()
    return jsonify(data)

@app.route("/admin/add_admin", methods=["POST"])
def admin_add_admin():
    data = request.json or {}
    username = (data.get("username") or "").strip()
    password = (data.get("password") or "").strip()
    if not username or not password:
        return jsonify({"success": False, "msg": "Data tidak lengkap!"}), 400
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM users WHERE username=?", (username,))
    if cur.fetchone():
        conn.close()
        return jsonify({"success": False, "msg": "Admin sudah ada!"}), 400
    cur.execute("INSERT INTO users (username, password, role, saldo) VALUES (?, ?, 'admin', 0)", (username, password))
    conn.commit()
    conn.close()
    return jsonify({"success": True, "msg": f"Admin '{username}' berhasil ditambahkan"}), 200

@app.route("/admin/delete_user", methods=["POST"])
def admin_delete_user():
    data = request.json or {}
    username = (data.get("username") or "").strip()
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("DELETE FROM users WHERE username=?", (username,))
    conn.commit()
    conn.close()
    return jsonify({"success": True, "msg": f"User '{username}' dihapus"}), 200

@app.route("/saldo/<username>", methods=["GET"])
def get_saldo(username):
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("SELECT saldo FROM users WHERE username=?", (username,))
    row = cur.fetchone()
    conn.close()
    saldo = int(row[0]) if row and row[0] is not None else 0
    return jsonify({"username": username, "saldo": saldo})

# === MAIN ===
if __name__ == "__main__":
    # AUTO CREATE ADMIN DEFAULT
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM users WHERE username='admin'")
    if not cur.fetchone():
        cur.execute("""
            INSERT INTO users (username, password, role, saldo)
            VALUES ('admin', 'admin1234', 'admin', 0)
        """)
        conn.commit()
        print("✅ Admin default dibuat: username=admin, password=admin1234")
    conn.close()

    app.run(host="0.0.0.0", port=8080, debug=True)
