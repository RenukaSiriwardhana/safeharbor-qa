import sqlite3
import os
from datetime import datetime, date
from flask import Flask, request, render_template, redirect, url_for, session, flash, jsonify
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "safeharbor-dev-secret-key-2024"
app.config['MAX_CONTENT_LENGTH'] = 2 * 1024 * 1024  # 2MB

UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

DATABASE = 'safeharbor.db'

# ==================== DATABASE ====================
def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.executescript('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT DEFAULT 'customer',
            failed_attempts INTEGER DEFAULT 0,
            locked INTEGER DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS policies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            policy_number TEXT UNIQUE NOT NULL,
            age INTEGER NOT NULL,
            coverage INTEGER NOT NULL,
            premium REAL NOT NULL,
            start_date TEXT NOT NULL,
            end_date TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS claims (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            policy_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            incident_date TEXT NOT NULL,
            amount REAL NOT NULL,
            description TEXT,
            file_path TEXT,
            status TEXT DEFAULT 'submitted',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (policy_id) REFERENCES policies(id),
            FOREIGN KEY (user_id) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS audit_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            action TEXT NOT NULL,
            entity_type TEXT,
            entity_id INTEGER,
            details TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
    ''')

    # Default users
    conn.execute("INSERT OR IGNORE INTO users (id, username, password, role) VALUES (1, 'admin', 'admin123', 'admin')")
    conn.execute("INSERT OR IGNORE INTO users (id, username, password, role) VALUES (2, 'customer1', 'pass123', 'customer')")
    conn.execute("INSERT OR IGNORE INTO users (id, username, password, role) VALUES (3, 'customer2', 'pass123', 'customer')")
    conn.commit()
    conn.close()

def log_audit(user_id, action, entity_type, entity_id, details=""):
    conn = get_db()
    conn.execute(
        "INSERT INTO audit_log (user_id, action, entity_type, entity_id, details) VALUES (?, ?, ?, ?, ?)",
        (user_id, action, entity_type, entity_id, details)
    )
    conn.commit()
    conn.close()

# ==================== BUSINESS LOGIC ====================
BASE_RATE = 100.0

def get_age_factor(age):
    # BUG #1 (intentional): age 31 boundary — should be 1.3 for 31-50 band
    if age <= 31:
        return 1.0
    elif age <= 50:
        return 1.3
    else:
        return 1.6

def get_coverage_factor(coverage):
    if coverage == 10000:
        return 1.0
    elif coverage == 50000:
        return 1.5
    elif coverage == 100000:
        return 2.0
    return None

def calculate_premium(age, coverage):
    age_factor = get_age_factor(age)
    coverage_factor = get_coverage_factor(coverage)
    if age_factor is None or coverage_factor is None:
        return None
    return round(BASE_RATE * age_factor * coverage_factor, 2)

# ==================== ROUTES ====================
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        conn = get_db()
        user = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        conn.close()

        if not user:
            flash('Invalid credentials', 'error')
            return render_template('login.html')

        # BUG #2 (intentional): lock check missing — locked users can still login
        if user['password'] == password:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            # Reset failed attempts on success
            conn = get_db()
            conn.execute("UPDATE users SET failed_attempts = 0 WHERE id = ?", (user['id'],))
            conn.commit()
            conn.close()
            return redirect(url_for('dashboard'))
        else:
            # BUG #3 (intentional): failed attempts never increment
            flash('Invalid credentials', 'error')
            return render_template('login.html')

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    conn = get_db()
    policies = conn.execute("SELECT * FROM policies WHERE user_id = ?", (session['user_id'],)).fetchall()
    claims = conn.execute("SELECT * FROM claims WHERE user_id = ?", (session['user_id'],)).fetchall()
    conn.close()
    return render_template('dashboard.html', policies=policies, claims=claims)

@app.route('/quote', methods=['GET', 'POST'])
def quote():
    if request.method == 'POST':
        try:
            age = int(request.form.get('age', 0))
            coverage = int(request.form.get('coverage', 0))
        except ValueError:
            flash('Invalid input', 'error')
            return render_template('quote.html')

        # R1: age 18-70
        if age < 18 or age > 70:
            flash('Age must be between 18 and 70', 'error')
            return render_template('quote.html')

        # R3: coverage options
        if coverage not in [10000, 50000, 100000]:
            flash('Invalid coverage option', 'error')
            return render_template('quote.html')

        premium = calculate_premium(age, coverage)
        return render_template('quote.html', premium=premium, age=age, coverage=coverage)

    return render_template('quote.html')

@app.route('/buy', methods=['POST'])
def buy():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    age = int(request.form.get('age', 0))
    coverage = int(request.form.get('coverage', 0))

    if age < 18 or age > 70:
        flash('Age must be between 18 and 70', 'error')
        return redirect(url_for('quote'))

    if coverage not in [10000, 50000, 100000]:
        flash('Invalid coverage option', 'error')
        return redirect(url_for('quote'))

    premium = calculate_premium(age, coverage)
    if premium is None:
        flash('Unable to calculate premium', 'error')
        return redirect(url_for('quote'))

    policy_number = f"SH-{datetime.now().strftime('%Y%m%d%H%M%S')}-{session['user_id']}"
    start_date = date.today().isoformat()
    end_date = date(date.today().year + 1, date.today().month, date.today().day).isoformat()

    conn = get_db()
    cursor = conn.execute(
        "INSERT INTO policies (user_id, policy_number, age, coverage, premium, start_date, end_date) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (session['user_id'], policy_number, age, coverage, premium, start_date, end_date)
    )
    policy_id = cursor.lastrowid
    conn.commit()
    conn.close()

    log_audit(session['user_id'], 'POLICY_PURCHASE', 'policy', policy_id, f"premium={premium}")

    flash(f'Policy {policy_number} purchased! Premium: ${premium}', 'success')
    return redirect(url_for('dashboard'))

@app.route('/claim', methods=['GET', 'POST'])
def claim():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        try:
            policy_id = int(request.form.get('policy_id', 0))
            incident_date = request.form.get('incident_date', '')
            amount = float(request.form.get('amount', 0))
        except ValueError:
            flash('Invalid input', 'error')
            return render_template('claim.html')

        description = request.form.get('description', '')
        file = request.files.get('file')

        # BUG #4 (intentional): amount validation missing negative check
        if amount == 0:
            flash('Amount must be positive', 'error')
            return render_template('claim.html')

        if not file or not file.filename:
            flash('PDF file required', 'error')
            return render_template('claim.html')

        if not file.filename.lower().endswith('.pdf'):
            flash('Only PDF files allowed', 'error')
            return render_template('claim.html')

        # Check incident date not in future
        try:
            inc_date = datetime.strptime(incident_date, '%Y-%m-%d').date()
        except ValueError:
            flash('Invalid incident date', 'error')
            return render_template('claim.html')

        if inc_date > date.today():
            flash('Incident date cannot be in the future', 'error')
            return render_template('claim.html')

        # BUG #5 (intentional): policy ownership not checked
        conn = get_db()
        policy = conn.execute("SELECT * FROM policies WHERE id = ?", (policy_id,)).fetchone()
        if not policy:
            conn.close()
            flash('Policy not found', 'error')
            return render_template('claim.html')

        # Check amount vs coverage (bug: uses >= instead of >)
        if amount >= policy['coverage']:
            conn.close()
            flash('Amount exceeds coverage', 'error')
            return render_template('claim.html')

        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        conn.execute(
            "INSERT INTO claims (policy_id, user_id, incident_date, amount, description, file_path, status) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (policy_id, session['user_id'], incident_date, amount, description, filepath, 'submitted')
        )
        claim_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
        conn.commit()
        conn.close()

        log_audit(session['user_id'], 'CLAIM_SUBMITTED', 'claim', claim_id, f"amount={amount}")

        # R5: claims above 5000 need approval
        if amount > 5000:
            flash('Claim submitted. Requires admin approval.', 'success')
        else:
            flash('Claim submitted.', 'success')
        return redirect(url_for('dashboard'))

    conn = get_db()
    policies = conn.execute("SELECT * FROM policies WHERE user_id = ?", (session['user_id'],)).fetchall()
    conn.close()
    return render_template('claim.html', policies=policies)

@app.route('/claim/<int:claim_id>')
def claim_status(claim_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    conn = get_db()
    # BUG #6 (intentional): no ownership check — any logged-in user can view any claim
    claim = conn.execute("SELECT * FROM claims WHERE id = ?", (claim_id,)).fetchone()
    conn.close()
    if not claim:
        flash('Claim not found', 'error')
        return redirect(url_for('dashboard'))
    return render_template('claim_status.html', claim=claim)

@app.route('/admin/claims')
def admin_claims():
    if 'user_id' not in session or session.get('role') != 'admin':
        return redirect(url_for('login'))
    conn = get_db()
    claims = conn.execute("SELECT * FROM claims ORDER BY created_at DESC").fetchall()
    conn.close()
    return render_template('admin_claims.html', claims=claims)

@app.route('/admin/claim/<int:claim_id>/<action>', methods=['POST'])
def admin_claim_action(claim_id, action):
    if 'user_id' not in session or session.get('role') != 'admin':
        return redirect(url_for('login'))
    if action not in ['approve', 'reject']:
        flash('Invalid action', 'error')
        return redirect(url_for('admin_claims'))
    new_status = 'approved' if action == 'approve' else 'rejected'
    conn = get_db()
    conn.execute("UPDATE claims SET status = ? WHERE id = ?", (new_status, claim_id))
    conn.commit()
    conn.close()
    log_audit(session['user_id'], f'CLAIM_{action.upper()}', 'claim', claim_id)
    flash(f'Claim {new_status}', 'success')
    return redirect(url_for('admin_claims'))

# ==================== AI ASSISTANT ====================
@app.route('/ask-harbor', methods=['GET', 'POST'])
def ask_harbor_page():
    answer = None
    question = None
    if request.method == 'POST':
        question = request.form.get('question', '').strip()
        if question:
            from harbor_ai import ask_harbor
            answer = ask_harbor(question)
    return render_template('ask_harbor.html', answer=answer, question=question)

# ==================== REST API ====================
@app.route('/api/quote', methods=['POST'])
def api_quote():
    data = request.get_json(silent=True) or {}
    try:
        age = int(data.get('age', 0))
        coverage = int(data.get('coverage', 0))
    except (ValueError, TypeError):
        return jsonify({'error': 'Invalid input'}), 400

    if age < 18 or age > 70:
        return jsonify({'error': 'Age must be between 18 and 70'}), 400
    if coverage not in [10000, 50000, 100000]:
        return jsonify({'error': 'Invalid coverage option'}), 400

    premium = calculate_premium(age, coverage)
    return jsonify({'age': age, 'coverage': coverage, 'premium': premium})

@app.route('/api/policies', methods=['GET'])
def api_policies():
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    conn = get_db()
    policies = conn.execute("SELECT * FROM policies WHERE user_id = ?", (session['user_id'],)).fetchall()
    conn.close()
    return jsonify([dict(p) for p in policies])

@app.route('/api/policies/<int:policy_id>', methods=['GET'])
def api_policy_detail(policy_id):
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    conn = get_db()
    # BUG #7 (intentional): no ownership check — returns any user's policy
    policy = conn.execute("SELECT * FROM policies WHERE id = ?", (policy_id,)).fetchone()
    conn.close()
    if not policy:
        return jsonify({'error': 'Not found'}), 404
    return jsonify(dict(policy))

@app.route('/api/claims', methods=['POST'])
def api_claim():
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    data = request.get_json(silent=True) or {}
    try:
        policy_id = int(data.get('policy_id', 0))
        amount = float(data.get('amount', 0))
    except (ValueError, TypeError):
        return jsonify({'error': 'Invalid input'}), 400
    # BUG #8 (intentional): negative amount accepted via API
    conn = get_db()
    cursor = conn.execute(
        "INSERT INTO claims (policy_id, user_id, incident_date, amount, description, status) VALUES (?, ?, ?, ?, ?, 'submitted')",
        (policy_id, session['user_id'], data.get('incident_date', ''), amount, data.get('description', ''))
    )
    claim_id = cursor.lastrowid
    conn.commit()
    conn.close()
    log_audit(session['user_id'], 'CLAIM_SUBMITTED_API', 'claim', claim_id, f"amount={amount}")
    return jsonify({'claim_id': claim_id, 'status': 'submitted'}), 201

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)