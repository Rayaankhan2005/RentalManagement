from flask import Flask, render_template, g, request, redirect, url_for, session, flash, jsonify, Response
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import sqlite3
import os
import uuid
import datetime
import random
import csv
import io
import json

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'estate-ledger-dev-key-change-in-production')
DATABASE = 'rental.db'

from itsdangerous import URLSafeTimedSerializer
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import threading

SMTP_SERVER = os.environ.get('SMTP_SERVER', 'smtp.gmail.com')
SMTP_PORT = int(os.environ.get('SMTP_PORT', 587))
SMTP_USERNAME = os.environ.get('SMTP_USERNAME', 'estateledgerdemo@gmail.com')
SMTP_PASSWORD = os.environ.get('SMTP_PASSWORD', 'yoursmtppassword')

def send_email_async(to_email, subject, body_html):
    def send():
        try:
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = f"Estate Ledger <{SMTP_USERNAME}>"
            msg['To'] = to_email
            part = MIMEText(body_html, 'html')
            msg.attach(part)
            server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
            server.starttls()
            server.login(SMTP_USERNAME, SMTP_PASSWORD)
            server.sendmail(SMTP_USERNAME, to_email, msg.as_string())
            server.quit()
        except Exception as e:
            print(f"Error sending email: {e}")
    threading.Thread(target=send).start()

s_serializer = URLSafeTimedSerializer(app.secret_key)

@app.template_filter('rupee')
def rupee_format(value):
    try:
        parts = f"{value:.2f}".split('.') if isinstance(value, float) or '.' in str(value) else [str(int(value))]
        integer_part = parts[0]
        decimal_part = f".{parts[1]}" if len(parts) > 1 else ""
        
        if len(integer_part) > 3:
            result = integer_part[-3:]
            integer_part = integer_part[:-3]
            while len(integer_part) > 0:
                result = integer_part[-2:] + "," + result
                integer_part = integer_part[:-2]
        else:
            result = integer_part
            
        return '₹' + result + decimal_part
    except:
        return '₹' + str(value)

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        if session.get('role', '').lower() != 'admin':
            flash('Access denied. Admin privileges required.', 'error')
            return redirect(url_for('tenant_dashboard'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        db = get_db()
        user = db.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()
        
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['role'] = user['role']
            session['name'] = user['name']
            if user['role'].lower() == 'tenant':
                tenant = db.execute('SELECT id, property_id FROM tenants WHERE user_id = ?', (user['id'],)).fetchone()
                if not tenant:
                    # In case of manual tenant addition where email mapping is off by admin but matched later
                    # Or legacy data migration fallback
                    tenant = db.execute('SELECT id, property_id FROM tenants WHERE name = ? AND user_id IS NULL', (user['name'],)).fetchone()
                    if tenant:
                        db.execute('UPDATE tenants SET user_id = ? WHERE id = ?', (user['id'], tenant['id']))
                        db.commit()
                    else:
                        return render_template('login.html', error="Tenant record not found for this user.")
                session['tenant_id'] = tenant['id']
                if not tenant['property_id']:
                    return redirect(url_for('explore'))
                return redirect(url_for('tenant_dashboard'))
            return redirect(url_for('dashboard'))
        else:
            return render_template('login.html', error="Invalid email or password.")
            
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        role = request.form.get('role', 'Admin')
        
        if not name or not email or not password:
            return render_template('register.html', error="All fields are required.")
        if len(password) < 6:
            return render_template('register.html', error="Password must be at least 6 characters.")
            
        hashed_password = generate_password_hash(password)
        db = get_db()
        
        try:
            db.execute('INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, ?)', 
                       (name, email, hashed_password, role))
            user_id = db.execute('SELECT last_insert_rowid()').fetchone()[0]
            if role.lower() == 'tenant':
                db.execute('INSERT INTO tenants (user_id, name, status) VALUES (?, ?, ?)', (user_id, name, 'Pending Application'))
                db.commit()
                tenant = db.execute('SELECT id FROM tenants WHERE user_id = ?', (user_id,)).fetchone()
                session['user_id'] = user_id
                session['role'] = role
                session['name'] = name
                session['tenant_id'] = tenant['id']
                welcome_body = f"<h2>Welcome to Estate Ledger, {name}!</h2><p>Browse available properties and apply directly from your portal.</p>"
                send_email_async(email, "Welcome to Estate Ledger!", welcome_body)
                flash('Welcome! Browse available properties and apply for one below.', 'success')
                return redirect(url_for('explore'))
            else:
                db.commit()
                welcome_body = f"<h2>Welcome to Estate Ledger, {name}!</h2><p>Your admin account is ready. Log in to get started.</p>"
                send_email_async(email, "Welcome to Estate Ledger!", welcome_body)
                flash('Registration successful! Please log in.', 'success')
                return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            return render_template('register.html', error="Email already exists.")
            
    return render_template('register.html')

@app.route('/forgot_password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form.get('email')
        db = get_db()
        user = db.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()
        if user:
            token = s_serializer.dumps(email, salt='reset-password')
            reset_url = url_for('reset_password', token=token, _external=True)
            
            reset_body = f"""
            <h2>Password Reset Request</h2>
            <p>We received a request to reset your password for your Estate Ledger account.</p>
            <p>Click the secure link below to proceed:</p>
            <a href="{reset_url}">Reset My Password</a>
            <p>If you did not request this, please ignore this email.</p>
            """
            send_email_async(email, "Estate Ledger - Password Reset", reset_body)
            
            return render_template('forgot_password.html', success="A password reset link has been sent to your email!")
        else:
            return render_template('forgot_password.html', error="If that email is registered, a reset link will be sent.")
    return render_template('forgot_password.html')

@app.route('/reset_password', methods=['GET', 'POST'])
def reset_password():
    token = request.args.get('token') or request.form.get('token')
    if not token:
        return redirect(url_for('login'))
        
    try:
        email = s_serializer.loads(token, salt='reset-password', max_age=3600)
    except:
        return render_template('reset_password.html', error="The password reset link is invalid or has expired.")
        
    if request.method == 'POST':
        password = request.form.get('password')
        confirm = request.form.get('confirm')
        
        if password != confirm:
            return render_template('reset_password.html', token=token, email=email, error="Passwords do not match.")
        if len(password) < 6:
            return render_template('reset_password.html', token=token, email=email, error="Password must be at least 6 characters.")
            
        db = get_db()
        db.execute('UPDATE users SET password = ? WHERE email = ?', (generate_password_hash(password), email))
        db.commit()
        
        flash('Password reset successfully. Please login.', 'success')
        return redirect(url_for('login'))
        
    return render_template('reset_password.html', token=token, email=email)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

def init_db():
    with app.app_context():
        db = get_db()
        cursor = db.cursor()
        
        # Create tables
        cursor.execute('''CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT UNIQUE,
            password TEXT,
            role TEXT
        )''')
        
        cursor.execute('''CREATE TABLE IF NOT EXISTS notification_settings (
            user_id INTEGER,
            setting_key TEXT,
            enabled INTEGER,
            PRIMARY KEY (user_id, setting_key)
        )''')
        
        cursor.execute('''CREATE TABLE IF NOT EXISTS properties (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            address TEXT,
            units INTEGER,
            monthly_income INTEGER,
            status TEXT,
            type TEXT,
            image_url TEXT,
            occupancy_rate INTEGER
        )''')
        
        cursor.execute('''CREATE TABLE IF NOT EXISTS tenants (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            name TEXT,
            property_id INTEGER,
            unit TEXT,
            lease_start TEXT,
            lease_end TEXT,
            lease_term TEXT,
            monthly_rent INTEGER,
            status TEXT,
            image_url TEXT,
            payment_method TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (property_id) REFERENCES properties (id)
        )''')

        cursor.execute('''CREATE TABLE IF NOT EXISTS activities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            type TEXT,
            title TEXT,
            subtitle TEXT,
            amount INTEGER,
            time_ago TEXT,
            status TEXT
        )''')
        
        cursor.execute('''CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tenant_id INTEGER,
            month TEXT,
            date TEXT,
            trans_id TEXT,
            amount INTEGER,
            status TEXT,
            FOREIGN KEY (tenant_id) REFERENCES tenants (id)
        )''')

        cursor.execute('''CREATE TABLE IF NOT EXISTS maintenance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tenant_id INTEGER,
            property_id INTEGER,
            issue TEXT,
            status TEXT,
            date_submitted TEXT,
            FOREIGN KEY(tenant_id) REFERENCES tenants(id),
            FOREIGN KEY(property_id) REFERENCES properties(id)
        )''')

        cursor.execute('''CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tenant_id INTEGER,
            title TEXT,
            type TEXT,
            url TEXT,
            uploaded_at TEXT,
            FOREIGN KEY(tenant_id) REFERENCES tenants(id)
        )''')
        
        cursor.execute('''CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            property_id INTEGER,
            move_in_date TEXT,
            lease_term TEXT,
            message TEXT,
            status TEXT,
            FOREIGN KEY(user_id) REFERENCES users(id),
            FOREIGN KEY(property_id) REFERENCES properties(id)
        )''')

        db.commit()

        # Standardize old statuses to match new logic
        cursor.execute("UPDATE properties SET status = 'vacant' WHERE status = 'Available'")
        cursor.execute("UPDATE properties SET status = 'occupied' WHERE status = 'Full Occupancy'")
        db.commit()

@app.route('/')
def index():
    if 'user_id' in session:
        if session.get('role', '').lower() == 'admin':
            return redirect(url_for('dashboard'))
        return redirect(url_for('tenant_dashboard'))
    return render_template('index.html')

@app.route('/dashboard')
@login_required
def dashboard():
    db = get_db()
    properties = db.execute('SELECT * FROM properties LIMIT 3').fetchall()
    activities = db.execute('SELECT * FROM activities ORDER BY id DESC LIMIT 5').fetchall()
    
    total_properties = db.execute('SELECT COUNT(*) FROM properties').fetchone()[0]
    # Only count active tenants (those with a valid property assignment)
    total_tenants = db.execute(
        'SELECT COUNT(*) FROM tenants WHERE property_id IS NOT NULL'
    ).fetchone()[0]
    total_units_row = db.execute('SELECT SUM(units) FROM properties').fetchone()
    total_units = total_units_row[0] if total_units_row and total_units_row[0] else 0
    # Occupancy rate = active tenants / total available units (unit-level accuracy)
    occupied_properties = db.execute(
        "SELECT COUNT(*) FROM properties WHERE status = 'occupied'"
    ).fetchone()[0]
    occupancy_rate = int((total_tenants / total_units * 100)) if total_units > 0 else 0
    
    # Time-period filtering for revenue
    period = request.args.get('period', 'month').lower()
    all_transactions = db.execute('SELECT amount, date FROM transactions').fetchall()
    
    total_revenue = 0
    now = datetime.datetime.now()
    
    # Find the latest recorded date to anchor period calculations
    valid_dates = []
    for t in all_transactions:
        try:
            valid_dates.append(datetime.datetime.strptime(t['date'], "%b %d, %Y"))
        except ValueError:
            pass
            
    latest_date = max(valid_dates) if valid_dates else now
    
    for t in all_transactions:
        try:
            t_date = datetime.datetime.strptime(t['date'], "%b %d, %Y")
            delta_days = (latest_date - t_date).days
            
            if period == 'month' and delta_days <= 30:
                total_revenue += t['amount']
            elif period == 'quarter' and delta_days <= 90:
                total_revenue += t['amount']
            elif period == 'year' and delta_days <= 365:
                total_revenue += t['amount']
            elif period == 'all':
                total_revenue += t['amount']
        except ValueError:
            if period == 'all':
                total_revenue += t['amount']
                
    if period not in ['month', 'quarter', 'year', 'all']:
        total_revenue = sum(t['amount'] for t in all_transactions)

    # Chart data: revenue by last 6 months
    revenue_labels = []
    revenue_data = []
    for i in range(5, -1, -1):
        mo = now.month - i
        yr = now.year
        if mo <= 0:
            mo += 12
            yr -= 1
        revenue_labels.append(datetime.date(yr, mo, 1).strftime("%b '%y"))
        month_total = 0
        for t in all_transactions:
            try:
                td = datetime.datetime.strptime(t['date'], "%b %d, %Y")
                if td.month == mo and td.year == yr:
                    month_total += t['amount']
            except ValueError:
                pass
        revenue_data.append(month_total)

    # Chart data: property status breakdown
    occupied_count = occupied_properties
    vacant_count = total_properties - occupied_count

    # Lease expiry warnings: tenants whose lease ends within 30 days
    today_str = datetime.date.today().isoformat()
    cutoff_str = (datetime.date.today() + datetime.timedelta(days=30)).isoformat()
    expiring_leases = db.execute('''
        SELECT t.name, t.lease_end, t.unit, p.name as property_name
        FROM tenants t
        LEFT JOIN properties p ON t.property_id = p.id
        WHERE t.lease_end IS NOT NULL AND t.lease_end != ''
          AND t.lease_end >= ? AND t.lease_end <= ?
        ORDER BY t.lease_end ASC
    ''', (today_str, cutoff_str)).fetchall()

    return render_template('dashboard.html',
                           properties=properties,
                           activities=activities,
                           total_properties=total_properties,
                           total_tenants=total_tenants,
                           total_units=total_units,
                           occupancy_rate=occupancy_rate,
                           total_revenue=total_revenue,
                           period=period,
                           revenue_labels=json.dumps(revenue_labels),
                           revenue_data=json.dumps(revenue_data),
                           occupied_count=occupied_count,
                           vacant_count=vacant_count,
                           expiring_leases=expiring_leases)

@app.route('/properties')
@admin_required
def properties():
    db = get_db()
    per_page = 10
    page = max(1, request.args.get('page', 1, type=int))
    total = db.execute('SELECT COUNT(*) FROM properties').fetchone()[0]
    total_pages = max(1, (total + per_page - 1) // per_page)
    page = min(page, total_pages)
    offset = (page - 1) * per_page
    prop_list = db.execute('SELECT * FROM properties ORDER BY name LIMIT ? OFFSET ?', (per_page, offset)).fetchall()
    return render_template('properties.html', properties=prop_list,
                           page=page, total_pages=total_pages, total=total)

from flask import request, redirect, url_for

DEFAULT_PROPERTY_IMAGE = "https://images.unsplash.com/photo-1570129477492-45c003edd2be?w=800&auto=format&fit=crop"

@app.route('/add_property', methods=['POST'])
@admin_required
def add_property():
    name = request.form.get('name', '').strip()
    address = request.form.get('address', '').strip()
    units = request.form.get('units', '').strip()
    status = request.form.get('status', 'vacant')
    if status == 'Available': status = 'vacant'
    if status == 'Full Occupancy': status = 'occupied'

    monthly_income = request.form.get('monthly_income', '').strip()
    prop_type = request.form.get('type', '').strip()
    image_url = request.form.get('image_url', '').strip() or DEFAULT_PROPERTY_IMAGE
    occupancy_rate = 100 if status == 'occupied' else 0

    redirect_to = request.form.get('redirect_to', 'properties')
    if not name or not address:
        flash('Property name and address are required.', 'error')
        return redirect(url_for(redirect_to if redirect_to == 'settings' else 'properties'))

    db = get_db()
    db.execute('''INSERT INTO properties
                  (name, address, units, monthly_income, status, type, image_url, occupancy_rate)
                  VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
               (name, address, units, monthly_income, status, prop_type, image_url, occupancy_rate))
    db.commit()
    flash(f'Property "{name}" added successfully.', 'success')
    return redirect(url_for(redirect_to if redirect_to == 'settings' else 'properties'))

@app.route('/edit_property/<int:id>', methods=['POST'])
@admin_required
def edit_property(id):
    name = request.form.get('name', '').strip()
    address = request.form.get('address', '').strip()
    units = request.form.get('units')
    status = request.form.get('status')
    if status == 'Available': status = 'vacant'
    if status == 'Full Occupancy': status = 'occupied'

    monthly_income = request.form.get('monthly_income')
    prop_type = request.form.get('type')
    occupancy_rate = request.form.get('occupancy_rate', 100)
    image_url = request.form.get('image_url', '').strip() or DEFAULT_PROPERTY_IMAGE

    db = get_db()
    redirect_to = request.form.get('redirect_to', 'properties')
    db.execute('''UPDATE properties
                  SET name=?, address=?, units=?, monthly_income=?, status=?, type=?, occupancy_rate=?, image_url=?
                  WHERE id=?''',
               (name, address, units, monthly_income, status, prop_type, occupancy_rate, image_url, id))
    db.commit()
    flash(f'Property "{name}" updated successfully.', 'success')
    return redirect(url_for(redirect_to if redirect_to == 'settings' else 'properties'))

@app.route('/delete_property/<int:id>', methods=['POST'])
@admin_required
def delete_property(id):
    db = get_db()
    prop = db.execute('SELECT name FROM properties WHERE id = ?', (id,)).fetchone()
    redirect_to = request.form.get('redirect_to', 'properties')
    db.execute('DELETE FROM properties WHERE id = ?', (id,))
    db.commit()
    flash(f'Property "{prop["name"] if prop else ""}" deleted.', 'success')
    return redirect(url_for(redirect_to if redirect_to == 'settings' else 'properties'))

@app.route('/tenants')
@admin_required
def tenants():
    db = get_db()
    # LEFT JOIN so tenants still appear even if their property record is missing
    tenant_list = db.execute('''
        SELECT t.*, COALESCE(p.name, 'Unknown Property') as property_name
        FROM tenants t
        LEFT JOIN properties p ON t.property_id = p.id
        ORDER BY t.id DESC
    ''').fetchall()
    # Fetch available properties dynamically from database where status = "vacant".
    properties = db.execute('''
        SELECT id, name, status FROM properties WHERE status = 'vacant' ORDER BY name
    ''').fetchall()
    total_monthly_rent = sum(t['monthly_rent'] for t in tenant_list if t['monthly_rent']) if tenant_list else 0
    return render_template('tenants.html', tenants=tenant_list, properties=properties, total_monthly_rent=total_monthly_rent)

@app.route('/add_tenant', methods=['POST'])
@admin_required
def add_tenant():
    name = request.form.get('name')
    property_id = request.form.get('property_id')
    unit = request.form.get('unit')
    lease_start = request.form.get('lease_start')
    lease_end = request.form.get('lease_end')
    lease_term = request.form.get('lease_term')
    monthly_rent = request.form.get('monthly_rent')
    status = request.form.get('status', 'On-Time')
    payment_method = request.form.get('payment_method')
    
    db = get_db()
    
    # --- Validation: ensure the target property exists and is not already occupied ---
    if not property_id:
        flash('Please select a property for this tenant.', 'error')
        return redirect(url_for('tenants'))
    
    target_prop = db.execute('SELECT id, name, status FROM properties WHERE id = ?', (property_id,)).fetchone()
    if not target_prop:
        flash('Selected property does not exist. Please choose a valid property.', 'error')
        return redirect(url_for('tenants'))
    
    if target_prop['status'] == 'occupied':
        flash(f'Property "{target_prop["name"]}" is already occupied. Please select an available property.', 'error')
        return redirect(url_for('tenants'))
    
    # --- Insert tenant record without dummy image link ---
    db.execute('''INSERT INTO tenants 
                  (name, property_id, unit, lease_start, lease_end, lease_term, monthly_rent, status, payment_method) 
                  VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''', 
               (name, property_id, unit, lease_start, lease_end, lease_term, monthly_rent, status, payment_method))
    
    # --- Auto-update property status to occupied ---
    db.execute(
        "UPDATE properties SET status = 'occupied', occupancy_rate = 100 WHERE id = ?",
        (property_id,)
    )
    print(f"DEBUG Backend: Assigned tenant {name} to property ID {property_id} (status updated to 'occupied').")
    
    db.execute('''INSERT INTO activities (type, title, subtitle, amount, time_ago, status) VALUES (?, ?, ?, ?, ?, ?)''',
               ('lease', 'New Lease Signed', f"{name} ({unit})", 0, 'Just now', 'Active'))
    db.commit()
    flash(f'Tenant "{name}" added and assigned to {target_prop["name"]}.', 'success')
    return redirect(url_for('tenants'))

@app.route('/edit_tenant/<int:id>', methods=['POST'])
@admin_required
def edit_tenant(id):
    name = request.form.get('name')
    new_property_id = request.form.get('property_id')
    unit = request.form.get('unit')
    lease_start = request.form.get('lease_start')
    lease_end = request.form.get('lease_end')
    lease_term = request.form.get('lease_term')
    monthly_rent = request.form.get('monthly_rent')
    status = request.form.get('status')
    payment_method = request.form.get('payment_method')
    
    db = get_db()
    
    # Fetch current tenant to detect if property assignment is changing
    current = db.execute('SELECT property_id FROM tenants WHERE id = ?', (id,)).fetchone()
    old_property_id = str(current['property_id']) if current and current['property_id'] else None
    
    # Only process property status changes if the property actually changed
    if new_property_id and old_property_id != str(new_property_id):
        # Validate the new property is not already occupied
        new_prop = db.execute('SELECT id, name, status FROM properties WHERE id = ?', (new_property_id,)).fetchone()
        if not new_prop:
            flash('Selected property does not exist.', 'error')
            return redirect(url_for('tenants'))
        if new_prop['status'] == 'occupied':
            flash(f'Property "{new_prop["name"]}" is already occupied. Choose an available property.', 'error')
            return redirect(url_for('tenants'))
        
        # Release the old property back to vacant
        if old_property_id:
            db.execute(
                "UPDATE properties SET status = 'vacant', occupancy_rate = 0 WHERE id = ?",
                (old_property_id,)
            )
            print(f"DEBUG Backend: Released old property ID {old_property_id} (status updated to 'vacant').")
        
        # Mark the new property as occupied
        db.execute(
            "UPDATE properties SET status = 'occupied', occupancy_rate = 100 WHERE id = ?",
            (new_property_id,)
        )
        print(f"DEBUG Backend: Assigned new property ID {new_property_id} (status updated to 'occupied').")
    
    db.execute('''UPDATE tenants
                  SET name=?, property_id=?, unit=?, lease_start=?, lease_end=?, lease_term=?, monthly_rent=?, status=?, payment_method=?
                  WHERE id=?''',
               (name, new_property_id, unit, lease_start, lease_end, lease_term, monthly_rent, status, payment_method, id))
    db.commit()
    flash(f'Tenant "{name}" updated successfully.', 'success')
    return redirect(url_for('tenants'))

@app.route('/delete_tenant/<int:id>', methods=['POST'])
@admin_required
def delete_tenant(id):
    db = get_db()
    
    # Fetch property_id before deleting so we can release the property
    tenant = db.execute('SELECT property_id, name FROM tenants WHERE id = ?', (id,)).fetchone()
    
    db.execute('DELETE FROM tenants WHERE id = ?', (id,))

    if tenant and tenant['property_id']:
        db.execute(
            "UPDATE properties SET status = 'vacant', occupancy_rate = 0 WHERE id = ?",
            (tenant['property_id'],)
        )

    db.commit()
    tenant_name = tenant['name'] if tenant else 'Tenant'
    flash(f'"{tenant_name}" removed and property released to vacant.', 'success')
    return redirect(url_for('tenants'))

@app.route('/tenant/<int:id>')
@admin_required
def profile(id):
    db = get_db()
    tenant = db.execute('''SELECT t.*, COALESCE(p.name, 'No Property') as property_name
                           FROM tenants t LEFT JOIN properties p ON t.property_id = p.id
                           WHERE t.id = ?''', (id,)).fetchone()
    if tenant is None:
        flash('Tenant not found.', 'error')
        return redirect(url_for('tenants'))
        
    transactions = db.execute('SELECT * FROM transactions WHERE tenant_id = ? ORDER BY id DESC', (tenant['id'],)).fetchall()
    maintenance_tickets = db.execute('SELECT * FROM maintenance WHERE tenant_id = ? ORDER BY id DESC', (tenant['id'],)).fetchall()
    documents = db.execute('SELECT * FROM documents WHERE tenant_id = ? ORDER BY id DESC', (tenant['id'],)).fetchall()
    return render_template('profile.html', tenant=tenant, transactions=transactions, maintenance_tickets=maintenance_tickets, documents=documents)

import os
from werkzeug.utils import secure_filename

@app.route('/upload_document/<int:tenant_id>', methods=['POST'])
@login_required
def upload_document(tenant_id):
    if session.get('role') != 'Admin':
        return redirect(url_for('dashboard'))
    ALLOWED_EXTENSIONS = {'pdf', 'jpg', 'jpeg', 'png', 'doc', 'docx'}
    MAX_FILE_BYTES = 5 * 1024 * 1024  # 5 MB

    file = request.files.get('file')
    title = request.form.get('title', 'Lease Document').strip() or 'Lease Document'

    if not file or not file.filename:
        flash('No file selected.', 'error')
        return redirect(url_for('profile', id=tenant_id))

    ext = file.filename.rsplit('.', 1)[-1].lower() if '.' in file.filename else ''
    if ext not in ALLOWED_EXTENSIONS:
        flash(f'File type ".{ext}" is not allowed. Please upload PDF, JPG, PNG, DOC, or DOCX.', 'error')
        return redirect(url_for('profile', id=tenant_id))

    file.seek(0, os.SEEK_END)
    size = file.tell()
    file.seek(0)
    if size > MAX_FILE_BYTES:
        flash('File is too large. Maximum allowed size is 5 MB.', 'error')
        return redirect(url_for('profile', id=tenant_id))

    safe_name = secure_filename(file.filename)
    unique_filename = f"{uuid.uuid4().hex}_{safe_name}"
    upload_path = os.path.join('static', 'uploads')
    os.makedirs(upload_path, exist_ok=True)
    file.save(os.path.join(upload_path, unique_filename))
    url = f'/static/uploads/{unique_filename}'

    db = get_db()
    db.execute('''INSERT INTO documents (tenant_id, title, type, url, uploaded_at) VALUES (?, ?, ?, ?, ?)''',
               (tenant_id, title, ext, url, datetime.datetime.now().strftime("%Y-%m-%d")))
    db.commit()
    flash('Document uploaded successfully.', 'success')
    return redirect(url_for('profile', id=tenant_id))

@app.route('/delete_document/<int:id>', methods=['POST'])
@login_required
def delete_document(id):
    if session.get('role') != 'Admin':
        return redirect(url_for('dashboard'))
    db = get_db()
    doc = db.execute('SELECT tenant_id FROM documents WHERE id = ?', (id,)).fetchone()
    if doc:
        db.execute('DELETE FROM documents WHERE id = ?', (id,))
        db.commit()
        flash('Document deleted successfully.', 'success')
        return redirect(url_for('profile', id=doc['tenant_id']))
    return redirect(url_for('tenants'))

import datetime
import random

@app.route('/financials')
@admin_required
def financials():
    db = get_db()
    total_revenue = db.execute('SELECT COALESCE(SUM(amount), 0) FROM transactions').fetchone()[0]
    transactions = db.execute('''SELECT trx.*, COALESCE(t.name, 'Deleted Tenant') as tenant_name, t.image_url as tenant_image
                               FROM transactions trx LEFT JOIN tenants t ON trx.tenant_id = t.id
                               ORDER BY trx.id DESC''').fetchall()
    tenants = db.execute('SELECT id, name FROM tenants').fetchall()
    return render_template('financials.html', transactions=transactions, total_revenue=total_revenue, tenants=tenants)

@app.route('/log_payment', methods=['POST'])
@admin_required
def log_payment():
    tenant_id = request.form.get('tenant_id')
    amount = request.form.get('amount')
    month = request.form.get('month')
    date = datetime.datetime.now().strftime("%b %d, %Y")
    trans_id = f"#{random.randint(10000, 99999)}"
    status = 'Paid'
    
    db = get_db()
    db.execute('''INSERT INTO transactions 
                  (tenant_id, month, date, trans_id, amount, status) 
                  VALUES (?, ?, ?, ?, ?, ?)''', 
               (tenant_id, month, date, trans_id, amount, status))
    tenant = db.execute('SELECT name, property_id, unit FROM tenants WHERE id = ?', (tenant_id,)).fetchone()
    if tenant:
        prop = db.execute('SELECT name FROM properties WHERE id = ?', (tenant['property_id'],)).fetchone()
        subtitle = f"{tenant['unit']} — {prop['name']}" if prop else tenant['unit']
        db.execute('''INSERT INTO activities (type, title, subtitle, amount, time_ago, status) VALUES (?, ?, ?, ?, ?, ?)''',
                   ('payment', 'Rent Payment Received', subtitle, amount, 'Just now', 'Paid'))
    db.commit()
    flash('Payment logged successfully.', 'success')
    return redirect(url_for('financials'))

@app.route('/edit_payment/<int:id>', methods=['POST'])
@login_required
def edit_payment(id):
    if session.get('role') != 'Admin':
        return redirect(url_for('dashboard'))
    amount = request.form.get('amount')
    month = request.form.get('month')
    db = get_db()
    db.execute('UPDATE transactions SET amount = ?, month = ? WHERE id = ?', (amount, month, id))
    db.commit()
    flash('Payment updated successfully.', 'success')
    return redirect(url_for('financials'))

@app.route('/delete_payment/<int:id>', methods=['POST'])
@login_required
def delete_payment(id):
    if session.get('role') != 'Admin':
        return redirect(url_for('dashboard'))
    db = get_db()
    db.execute('DELETE FROM transactions WHERE id = ?', (id,))
    db.commit()
    flash('Payment deleted successfully.', 'success')
    return redirect(url_for('financials'))

@app.route('/maintenance')
@admin_required
def maintenance():
    db = get_db()
    tickets = db.execute('''
        SELECT m.*,
               COALESCE(t.name, 'Deleted Tenant') as tenant_name,
               t.image_url as tenant_image,
               COALESCE(p.name, 'Deleted Property') as property_name,
               t.unit
        FROM maintenance m
        LEFT JOIN tenants t ON m.tenant_id = t.id
        LEFT JOIN properties p ON m.property_id = p.id
        ORDER BY m.id DESC
    ''').fetchall()
    tenants = db.execute('SELECT id, name FROM tenants').fetchall()
    return render_template('maintenance.html', tickets=tickets, tenants=tenants)

@app.route('/add_maintenance', methods=['POST'])
@admin_required
def add_maintenance():
    tenant_id = request.form.get('tenant_id')
    issue = request.form.get('issue', '').strip()
    status = request.form.get('status', 'Open')
    date_submitted = datetime.datetime.now().strftime("%b %d, %Y")

    if not issue:
        flash('Issue description is required.', 'error')
        return redirect(url_for('maintenance'))

    db = get_db()
    tenant = db.execute('SELECT property_id FROM tenants WHERE id = ?', (tenant_id,)).fetchone()
    if tenant:
        db.execute('''INSERT INTO maintenance
                      (tenant_id, property_id, issue, status, date_submitted)
                      VALUES (?, ?, ?, ?, ?)''',
                   (tenant_id, tenant['property_id'], issue, status, date_submitted))
        db.commit()
        flash('Maintenance ticket created successfully.', 'success')
    else:
        flash('Tenant not found.', 'error')
    return redirect(url_for('maintenance'))

@app.route('/update_maintenance/<int:id>', methods=['POST'])
@login_required
def update_maintenance(id):
    status = request.form.get('status')
    db = get_db()
    db.execute('UPDATE maintenance SET status = ? WHERE id = ?', (status, id))
    db.commit()
    return redirect(request.referrer or url_for('maintenance'))

@app.route('/edit_maintenance/<int:id>', methods=['POST'])
@login_required
def edit_maintenance(id):
    if session.get('role') != 'Admin':
        return redirect(url_for('dashboard'))
    issue = request.form.get('issue')
    status = request.form.get('status')
    db = get_db()
    db.execute('UPDATE maintenance SET issue = ?, status = ? WHERE id = ?', (issue, status, id))
    db.commit()
    flash('Maintenance ticket updated successfully.', 'success')
    return redirect(url_for('maintenance'))

@app.route('/delete_maintenance/<int:id>', methods=['POST'])
@login_required
def delete_maintenance(id):
    if session.get('role') != 'Admin':
        return redirect(url_for('dashboard'))
    db = get_db()
    db.execute('DELETE FROM maintenance WHERE id = ?', (id,))
    db.commit()
    flash('Maintenance ticket deleted successfully.', 'success')
    return redirect(url_for('maintenance'))

@app.route('/settings')
@login_required
def settings():
    db = get_db()
    notif_rows = db.execute('SELECT setting_key, enabled FROM notification_settings WHERE user_id = ?', (session['user_id'],)).fetchall()
    user_notifs = {r['setting_key'] for r in notif_rows if r['enabled']}
    if session.get('role', '').lower() == 'tenant':
        tenant_id = session.get('tenant_id')
        tenant = None
        if tenant_id:
            tenant = db.execute('SELECT t.*, p.name as property_name, p.address FROM tenants t LEFT JOIN properties p ON t.property_id = p.id WHERE t.id = ?', (tenant_id,)).fetchone()
        return render_template('tenant_settings.html', tenant=tenant, user_notifs=user_notifs)
    prop_list = db.execute('SELECT * FROM properties ORDER BY name').fetchall()
    return render_template('settings.html', user_notifs=user_notifs, properties=prop_list)

@app.route('/update_profile', methods=['POST'])
@login_required
def update_profile():
    first = request.form.get('first_name', '').strip()
    last  = request.form.get('last_name', '').strip()
    name  = f"{first} {last}".strip() or first or last
    if not name:
        flash('Name cannot be empty.', 'error')
        return redirect(url_for('settings'))
    db = get_db()
    db.execute('UPDATE users SET name = ? WHERE id = ?', (name, session['user_id']))
    if session.get('role', '').lower() == 'tenant' and session.get('tenant_id'):
        db.execute('UPDATE tenants SET name = ? WHERE id = ?', (name, session['tenant_id']))
    db.commit()
    session['name'] = name
    flash('Profile updated successfully!', 'success')
    return redirect(url_for('settings'))

@app.route('/update_notifications', methods=['POST'])
@login_required
def update_notifications():
    db = get_db()
    keys = ['rent_alerts', 'lease_reminders', 'maintenance_updates', 'monthly_reports']
    for key in keys:
        enabled = 1 if request.form.get(key) == 'on' else 0
        db.execute('''INSERT INTO notification_settings (user_id, setting_key, enabled)
                      VALUES (?, ?, ?)
                      ON CONFLICT(user_id, setting_key) DO UPDATE SET enabled = excluded.enabled''',
                   (session['user_id'], key, enabled))
    db.commit()
    flash('Notification preferences saved.', 'success')
    return redirect(url_for('settings'))

@app.route('/change_password', methods=['POST'])
@login_required
def change_password():
    current  = request.form.get('current_password', '')
    new_pw   = request.form.get('new_password', '')
    confirm  = request.form.get('confirm_password', '')
    db = get_db()
    user = db.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],)).fetchone()
    if not check_password_hash(user['password'], current):
        flash('Current password is incorrect.', 'error')
        return redirect(url_for('settings'))
    if new_pw != confirm:
        flash('New passwords do not match.', 'error')
        return redirect(url_for('settings'))
    if len(new_pw) < 6:
        flash('Password must be at least 6 characters.', 'error')
        return redirect(url_for('settings'))
    db.execute('UPDATE users SET password = ? WHERE id = ?', (generate_password_hash(new_pw), session['user_id']))
    db.commit()
    flash('Password changed successfully!', 'success')
    return redirect(url_for('settings'))

@app.route('/delete_account', methods=['POST'])
@login_required
def delete_account():
    db = get_db()
    user_id = session['user_id']
    role = session.get('role', '').lower()

    if role == 'tenant':
        tenant = db.execute('SELECT * FROM tenants WHERE user_id = ?', (user_id,)).fetchone()
        if tenant and tenant['property_id']:
            db.execute("UPDATE properties SET status = 'vacant' WHERE id = ?", (tenant['property_id'],))
        db.execute('DELETE FROM tenants WHERE user_id = ?', (user_id,))
        db.execute('DELETE FROM applications WHERE user_id = ?', (user_id,))

    db.execute('DELETE FROM notification_settings WHERE user_id = ?', (user_id,))
    db.execute('DELETE FROM users WHERE id = ?', (user_id,))
    db.commit()
    session.clear()
    flash('Your account has been permanently deleted.', 'success')
    return redirect(url_for('index'))

@app.route('/export_csv')
@admin_required
def export_csv():
    db = get_db()
    tenants = db.execute('''
        SELECT t.name, u.email, t.unit, t.lease_start, t.lease_end,
               t.monthly_rent, p.name as property_name, p.address
        FROM tenants t
        LEFT JOIN users u ON t.user_id = u.id
        LEFT JOIN properties p ON t.property_id = p.id
        ORDER BY t.name
    ''').fetchall()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Name', 'Email', 'Unit', 'Lease Start', 'Lease End',
                     'Monthly Rent (INR)', 'Property', 'Address'])
    for t in tenants:
        writer.writerow([t['name'], t['email'] or '', t['unit'] or '',
                         t['lease_start'] or '', t['lease_end'] or '',
                         t['monthly_rent'], t['property_name'] or '', t['address'] or ''])

    output.seek(0)
    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={'Content-Disposition': 'attachment; filename=estate_ledger_tenants.csv'}
    )

@app.route('/tenant_dashboard')
@login_required
def tenant_dashboard():
    if session.get('role', '').lower() != 'tenant':
        return redirect(url_for('dashboard'))
    db = get_db()
    tenant_id = session.get('tenant_id')
    tenant = db.execute(
        'SELECT t.*, p.name as property_name, p.address FROM tenants t LEFT JOIN properties p ON t.property_id = p.id WHERE t.id = ?',
        (tenant_id,)).fetchone()
    transactions = db.execute('SELECT * FROM transactions WHERE tenant_id = ? ORDER BY id DESC LIMIT 3', (tenant_id,)).fetchall()
    pending_application = None
    if not tenant or not tenant['property_id']:
        pending_application = db.execute(
            '''SELECT a.*, p.name as property_name, p.address
               FROM applications a LEFT JOIN properties p ON a.property_id = p.id
               WHERE a.user_id = ? AND a.status = 'Pending'
               ORDER BY a.id DESC LIMIT 1''',
            (session['user_id'],)).fetchone()
    return render_template('tenant_dashboard.html', tenant=tenant, transactions=transactions,
                           pending_application=pending_application)

@app.route('/tenant_payments')
@login_required
def tenant_payments():
    if session.get('role', '').lower() != 'tenant':
        return redirect(url_for('dashboard'))
    db = get_db()
    tenant_id = session.get('tenant_id')
    tenant = db.execute('SELECT * FROM tenants WHERE id = ?', (tenant_id,)).fetchone()
    transactions = db.execute('SELECT * FROM transactions WHERE tenant_id = ? ORDER BY id DESC', (tenant_id,)).fetchall()
    current_year = datetime.date.today().year
    total_paid_ytd = db.execute(
        "SELECT COALESCE(SUM(amount), 0) FROM transactions WHERE tenant_id = ? AND status = 'Paid' AND strftime('%Y', date) = ?",
        (tenant_id, str(current_year))).fetchone()[0]
    total_paid_all = db.execute(
        "SELECT COALESCE(SUM(amount), 0) FROM transactions WHERE tenant_id = ? AND status = 'Paid'",
        (tenant_id,)).fetchone()[0]
    return render_template('tenant_payments.html', transactions=transactions, tenant=tenant,
                           total_paid=total_paid_ytd, total_paid_all=total_paid_all, current_year=current_year)

@app.route('/tenant_profile')
@login_required
def tenant_profile():
    if session.get('role', '').lower() != 'tenant':
        return redirect(url_for('dashboard'))
    db = get_db()
    tenant_id = session.get('tenant_id')
    tenant = db.execute('SELECT t.*, p.name as property_name, p.address as property_address FROM tenants t LEFT JOIN properties p ON t.property_id = p.id WHERE t.id = ?', (tenant_id,)).fetchone()
    documents = db.execute('SELECT * FROM documents WHERE tenant_id = ? ORDER BY id DESC', (tenant_id,)).fetchall()

    # Real account standing: check if current month has a paid transaction
    now = datetime.date.today()
    current_month_label = now.strftime("%B %Y")
    month_paid = db.execute(
        "SELECT COUNT(*) FROM transactions WHERE tenant_id = ? AND month = ? AND status = 'Paid'",
        (tenant_id, current_month_label)).fetchone()[0]
    total_paid_ever = db.execute(
        "SELECT COALESCE(SUM(amount), 0) FROM transactions WHERE tenant_id = ? AND status = 'Paid'",
        (tenant_id,)).fetchone()[0]
    outstanding = 0 if month_paid else (tenant['monthly_rent'] if tenant and tenant['monthly_rent'] else 0)

    return render_template('tenant_profile.html', tenant=tenant, documents=documents,
                           outstanding=outstanding, month_paid=month_paid,
                           current_month=current_month_label, total_paid_ever=total_paid_ever)

@app.route('/tenant_maintenance')
@login_required
def tenant_maintenance():
    if session.get('role', '').lower() != 'tenant':
        return redirect(url_for('dashboard'))
    db = get_db()
    tenant_id = session.get('tenant_id')
    tenant = db.execute('SELECT * FROM tenants WHERE id = ?', (tenant_id,)).fetchone()
    tickets = db.execute('SELECT * FROM maintenance WHERE tenant_id = ? ORDER BY id DESC', (tenant_id,)).fetchall()
    return render_template('tenant_maintenance.html', tickets=tickets, tenant=tenant)

@app.route('/add_maintenance_tenant', methods=['POST'])
@login_required
def add_maintenance_tenant():
    if session.get('role', '').lower() != 'tenant':
        return redirect(url_for('dashboard'))
    tenant_id = session.get('tenant_id')
    issue = request.form.get('issue')
    status = 'Open'
    date_submitted = datetime.datetime.now().strftime("%b %d, %Y")
    
    db = get_db()
    tenant = db.execute('SELECT property_id, unit FROM tenants WHERE id = ?', (tenant_id,)).fetchone()
    if tenant:
        db.execute('INSERT INTO maintenance (tenant_id, property_id, issue, status, date_submitted) VALUES (?, ?, ?, ?, ?)', 
                   (tenant_id, tenant['property_id'], issue, status, date_submitted))
        
        prop = db.execute('SELECT name FROM properties WHERE id = ?', (tenant['property_id'],)).fetchone()
        subtitle = f"{tenant['unit']} — {prop['name']}" if prop else tenant['unit']
        db.execute('INSERT INTO activities (type, title, subtitle, amount, time_ago, status) VALUES (?, ?, ?, ?, ?, ?)',
                   ('maintenance', 'Maintenance Request', subtitle, 0, 'Just now', 'Urgent'))
        
        db.commit()
    return redirect(url_for('tenant_maintenance'))

@app.route('/tenant_mock_payment', methods=['POST'])
@login_required
def tenant_mock_payment():
    if session.get('role', '').lower() != 'tenant':
        return jsonify({'error': 'Unauthorized'}), 403
    
    tenant_id = session.get('tenant_id')
    db = get_db()
    tenant = db.execute('SELECT * FROM tenants WHERE id = ?', (tenant_id,)).fetchone()
    if tenant:
        month_str = datetime.datetime.now().strftime('%B %Y')
        trans_id = 'TXN-' + str(random.randint(100000, 999999))
        date_str = datetime.datetime.now().strftime('%b %d, %Y')
        amount = tenant['monthly_rent']
        
        db.execute('INSERT INTO transactions (tenant_id, trans_id, date, month, amount, status) VALUES (?, ?, ?, ?, ?, ?)',
                   (tenant_id, trans_id, date_str, month_str, amount, 'Paid'))
        
        prop = db.execute('SELECT name FROM properties WHERE id = ?', (tenant['property_id'],)).fetchone()
        subtitle = f"{tenant['name']} — {prop['name'] if prop else 'Unit ' + str(tenant['unit'])}"
        db.execute('INSERT INTO activities (type, title, subtitle, amount, time_ago, status) VALUES (?, ?, ?, ?, ?, ?)',
                   ('payment', 'Rent Payment Received', subtitle, amount, 'Just now', 'Completed'))
        db.commit()
    
    return jsonify({'success': True})

@app.route('/explore')
@login_required
def explore():
    if session.get('role', '').lower() != 'tenant':
        return redirect(url_for('dashboard'))
        
    db = get_db()
    tenant = db.execute('SELECT property_id FROM tenants WHERE id = ?', (session['tenant_id'],)).fetchone()
    if tenant and tenant['property_id']:
        return redirect(url_for('tenant_dashboard'))
        
    properties = db.execute(
        "SELECT * FROM properties ORDER BY CASE WHEN status='vacant' THEN 0 ELSE 1 END, name"
    ).fetchall()
    return render_template('tenant_explore.html', properties=properties)

@app.route('/apply/<int:property_id>', methods=['GET', 'POST'])
@login_required
def apply(property_id):
    if session.get('role', '').lower() != 'tenant':
        return redirect(url_for('dashboard'))
    
    db = get_db()
    prop = db.execute('SELECT * FROM properties WHERE id = ?', (property_id,)).fetchone()
    
    if request.method == 'POST':
        move_in = request.form.get('move_in')
        term = request.form.get('term')
        message = request.form.get('message')
        
        db.execute('INSERT INTO applications (user_id, property_id, move_in_date, lease_term, message, status) VALUES (?, ?, ?, ?, ?, ?)', 
                  (session['user_id'], property_id, move_in, term, message, 'Pending'))
        db.commit()
        flash('Application submitted successfully! Please wait for owner approval.', 'success')
        return redirect(url_for('explore'))
        
    return render_template('apply.html', prop=prop)

@app.route('/applications')
@login_required
def applications():
    if session.get('role', '').lower() == 'tenant':
        return redirect(url_for('tenant_dashboard'))
        
    db = get_db()
    apps = db.execute('''
        SELECT a.*, u.name as applicant_name, p.name as property_name, p.monthly_income 
        FROM applications a 
        JOIN users u ON a.user_id = u.id 
        JOIN properties p ON a.property_id = p.id
        WHERE a.status = 'Pending'
        ORDER BY a.id DESC
    ''').fetchall()
    
    return render_template('applications.html', applications=apps)

@app.route('/approve_application/<int:app_id>', methods=['POST'])
@admin_required
def approve_application(app_id):
    db = get_db()
    application = db.execute('SELECT * FROM applications WHERE id = ?', (app_id,)).fetchone()
    if not application:
        flash('Application not found.', 'error')
        return redirect(url_for('applications'))

    # 1. Update application status
    db.execute("UPDATE applications SET status = 'Approved' WHERE id = ?", (app_id,))

    # 2. Find tenant by user_id (not name — avoids wrong-tenant bug when names match)
    tenant = db.execute('SELECT id FROM tenants WHERE user_id = ?', (application['user_id'],)).fetchone()
    if tenant:
        db.execute('''UPDATE tenants
                      SET property_id = ?, lease_start = ?, lease_term = ?,
                          monthly_rent = (SELECT monthly_income FROM properties WHERE id = ?),
                          status = 'On-Time'
                      WHERE id = ?''',
                   (application['property_id'], application['move_in_date'],
                    application['lease_term'] + ' months', application['property_id'], tenant['id']))

    # 3. Mark property as occupied
    db.execute("UPDATE properties SET status = 'occupied', occupancy_rate = 100 WHERE id = ?",
               (application['property_id'],))

    db.commit()
    flash('Application approved! Tenant has been assigned to the property.', 'success')
    return redirect(url_for('applications'))

@app.route('/reject_application/<int:app_id>', methods=['POST'])
@admin_required
def reject_application(app_id):
    db = get_db()
    db.execute("UPDATE applications SET status = 'Rejected' WHERE id = ?", (app_id,))
    db.commit()
    flash('Application rejected.', 'success')
    return redirect(url_for('applications'))

@app.route('/admin/users')
@admin_required
def admin_users():
    db = get_db()
    users = db.execute('SELECT * FROM users ORDER BY id DESC').fetchall()
    return render_template('admin_users.html', users=users)

@app.route('/admin/delete_user/<int:user_id>', methods=['POST'])
@admin_required
def delete_user(user_id):
        
    if user_id == session.get('user_id'):
        flash('You cannot delete your own account.', 'error')
        return redirect(url_for('admin_users'))

    db = get_db()
    
    # Clean up associated tenant
    tenant = db.execute('SELECT id, property_id FROM tenants WHERE user_id = ?', (user_id,)).fetchone()
    if tenant:
        if tenant['property_id']:
            db.execute("UPDATE properties SET status = 'vacant', occupancy_rate = 0 WHERE id = ?", (tenant['property_id'],))
        db.execute('DELETE FROM tenants WHERE id = ?', (tenant['id'],))
        
    db.execute('DELETE FROM users WHERE id = ?', (user_id,))
    db.commit()
    flash('User and associated data deleted successfully.', 'success')
    return redirect(url_for('admin_users'))

@app.route('/tenant_applications')
@login_required
def tenant_applications():
    if session.get('role', '').lower() != 'tenant':
        return redirect(url_for('dashboard'))
    db = get_db()
    apps = db.execute('''
        SELECT a.*, p.name as property_name, p.address, p.monthly_income
        FROM applications a
        JOIN properties p ON a.property_id = p.id
        WHERE a.user_id = ?
        ORDER BY a.id DESC
    ''', (session['user_id'],)).fetchall()
    return render_template('tenant_applications.html', applications=apps)

@app.route('/presentation')
def presentation():
    return render_template('presentation.html')

if __name__ == '__main__':
    if not os.path.exists(DATABASE):
        init_db()
    app.run(debug=True, port=3000)
