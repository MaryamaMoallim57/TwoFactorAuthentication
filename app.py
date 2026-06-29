"""
===============================================================================================
TWO-FACTOR AUTHENTICATION DEMO USING OTP
Flask Web Application with Username/Password and OTP Verification
===============================================================================================

PROJECT: Information Security Course - Two-Factor Authentication Demo
COURSE: Information Security
SUBMISSION DEADLINE: 27 June 2026

FEATURES:
    - User Registration with username and password
    - User Login with credential verification
    - OTP (One-Time Password) generation and display
    - OTP verification for secure authentication
    - Session management and logout functionality
    - Professional dark golden/red themed UI
    - Responsive, centered login card design
    - All HTML embedded in Python (render_template_string)
    - Security best practices implementation

COLOR THEME: Dark Golden (#D4AF37, #FFA500) with Dark Red (#8B0000, #DC143C)
FRAMEWORK: Flask (Python Web Framework)
DATABASE: SQLite (temporary user storage)
===============================================================================================
"""

# ========== REQUIRED IMPORTS ==========
from flask import Flask, render_template_string, request, session, redirect, url_for, flash
from jinja2 import DictLoader
from flask import render_template_string
import random
import string
import sqlite3
import os
from functools import wraps
from datetime import datetime

# ========== FLASK APPLICATION SETUP ==========
app = Flask(__name__)
app.secret_key = 'your_secret_key_2024_security_demo'  # Secret key for session management

# ========== DATABASE SETUP ==========
# SQLite database for storing user credentials (temporary storage for demo)
DATABASE = 'users.db'

def init_database():
    """
    Initialize SQLite database with users table
    Stores: username, password (in real app, use hashing!)
    """
    if not os.path.exists(DATABASE):
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        
        # Create users table with proper schema
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
        print("✓ Database initialized successfully!")

# ========== OTP GENERATION FUNCTION ==========
def generate_otp():
    """
    Generate a secure random 6-digit OTP (One-Time Password)
    
    SECURITY NOTE: Uses Python's random module for demo purposes.
    In production, use: secrets.randbelow(1000000) for cryptographically secure random
    
    Returns:
        str: 6-digit OTP code (e.g., "123456")
    """
    # Generate random 6-digit OTP
    otp = ''.join(random.choices(string.digits, k=6))
    return otp

# ========== DATABASE OPERATIONS FUNCTIONS ==========
def get_db_connection():
    """
    Create and return a SQLite database connection
    
    Returns:
        sqlite3.Connection: Database connection object
    """
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def user_exists(username):
    """
    Check if a user already exists in the database
    
    Args:
        username (str): Username to check
        
    Returns:
        bool: True if user exists, False otherwise
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
    user = cursor.fetchone()
    conn.close()
    return user is not None

def register_user(username, password):
    """
    Register a new user by storing username and password in database
    
    SECURITY WARNING: This demo stores passwords in plain text!
    In production, use: werkzeug.security.generate_password_hash()
    
    Args:
        username (str): New username
        password (str): User password
        
    Returns:
        bool: True if registration successful, False if username already exists
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('INSERT INTO users (username, password) VALUES (?, ?)',
                      (username, password))
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        return False

def verify_user(username, password):
    """
    Verify user login credentials
    
    Args:
        username (str): Username to verify
        password (str): Password to verify
        
    Returns:
        bool: True if credentials are correct, False otherwise
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM users WHERE username = ? AND password = ?',
                  (username, password))
    user = cursor.fetchone()
    conn.close()
    return user is not None

# ========== SESSION DECORATOR FUNCTIONS ==========
def login_required(f):
    """
    Decorator to require user login for protected routes
    Redirects to login page if user is not authenticated
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'username' not in session:
            flash('Please log in first!', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# ========== HTML TEMPLATES (EMBEDDED IN PYTHON) ==========
# Modern, responsive HTML/CSS with dark golden and red theme

BASE_TEMPLATE = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{% block title %}Two-Factor Authentication Demo{% endblock %}</title>
    <style>
        /* ========== GLOBAL STYLES ========== */
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #1a1a1a 0%, #2d1f2f 50%, #1f2d2d 100%);
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            color: #fff;
            position: relative;
            overflow-x: hidden;
        }

        /* ========== ANIMATED BACKGROUND ========== */
        body::before {
            content: '';
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: 
                radial-gradient(circle at 20% 50%, rgba(212, 175, 55, 0.1) 0%, transparent 50%),
                radial-gradient(circle at 80% 80%, rgba(220, 20, 60, 0.1) 0%, transparent 50%),
                radial-gradient(circle at 40% 20%, rgba(139, 0, 0, 0.05) 0%, transparent 50%);
            pointer-events: none;
            z-index: -1;
        }

        /* ========== CONTAINER ========== */
        .container {
            width: 100%;
            max-width: 450px;
            padding: 20px;
            z-index: 1;
        }

        /* ========== CARD DESIGN ========== */
        .card {
            background: rgba(20, 20, 30, 0.95);
            border: 2px solid #D4AF37;
            border-radius: 15px;
            padding: 40px;
            box-shadow: 
                0 8px 32px rgba(212, 175, 55, 0.2),
                0 0 20px rgba(220, 20, 60, 0.1),
                inset 0 1px 1px rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(10px);
            animation: slideIn 0.5s ease-out;
        }

        @keyframes slideIn {
            from {
                opacity: 0;
                transform: translateY(20px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }

        /* ========== HEADER SECTION ========== */
        .header {
            text-align: center;
            margin-bottom: 35px;
            border-bottom: 2px solid #D4AF37;
            padding-bottom: 20px;
        }

        .header h1 {
            color: #D4AF37;
            font-size: 28px;
            margin-bottom: 10px;
            text-shadow: 0 0 20px rgba(212, 175, 55, 0.3);
        }

        .header p {
            color: #FFA500;
            font-size: 14px;
            letter-spacing: 1px;
        }

        .lock-icon {
            font-size: 40px;
            margin-bottom: 10px;
            display: inline-block;
        }

        /* ========== FORM ELEMENTS ========== */
        .form-group {
            margin-bottom: 25px;
        }

        .form-group label {
            display: block;
            margin-bottom: 8px;
            color: #D4AF37;
            font-weight: 600;
            font-size: 14px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }

        .form-group input {
            width: 100%;
            padding: 12px 15px;
            background: rgba(255, 255, 255, 0.05);
            border: 2px solid #D4AF37;
            border-radius: 8px;
            color: #fff;
            font-size: 16px;
            transition: all 0.3s ease;
        }

        .form-group input:focus {
            outline: none;
            background: rgba(212, 175, 55, 0.1);
            border-color: #FFA500;
            box-shadow: 0 0 10px rgba(212, 175, 55, 0.3);
        }

        .form-group input::placeholder {
            color: rgba(255, 255, 255, 0.5);
        }

        /* ========== BUTTONS ========== */
        .btn {
            width: 100%;
            padding: 12px;
            background: linear-gradient(135deg, #D4AF37 0%, #FFA500 100%);
            color: #000;
            border: none;
            border-radius: 8px;
            font-size: 16px;
            font-weight: bold;
            cursor: pointer;
            transition: all 0.3s ease;
            text-transform: uppercase;
            letter-spacing: 1px;
            box-shadow: 0 4px 15px rgba(212, 175, 55, 0.3);
        }

        .btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(212, 175, 55, 0.5);
        }

        .btn:active {
            transform: translateY(0);
        }

        .btn-danger {
            background: linear-gradient(135deg, #DC143C 0%, #8B0000 100%);
            color: #fff;
            box-shadow: 0 4px 15px rgba(220, 20, 60, 0.3);
        }

        .btn-danger:hover {
            box-shadow: 0 6px 20px rgba(220, 20, 60, 0.5);
        }

        .btn-secondary {
            background: linear-gradient(135deg, #666 0%, #444 100%);
            color: #fff;
            margin-top: 10px;
        }

        /* ========== LINKS ========== */
        .link-section {
            text-align: center;
            margin-top: 25px;
            padding-top: 25px;
            border-top: 1px solid rgba(212, 175, 55, 0.3);
        }

        .link-section a {
            color: #D4AF37;
            text-decoration: none;
            font-weight: 600;
            transition: all 0.3s ease;
        }

        .link-section a:hover {
            color: #FFA500;
            text-shadow: 0 0 10px rgba(212, 175, 55, 0.5);
        }

        /* ========== ALERTS ========== */
        .alert {
            padding: 15px;
            border-radius: 8px;
            margin-bottom: 20px;
            animation: slideIn 0.3s ease-out;
        }

        .alert-success {
            background: rgba(40, 167, 69, 0.2);
            border: 2px solid #28a745;
            color: #90EE90;
        }

        .alert-danger {
            background: rgba(220, 20, 60, 0.2);
            border: 2px solid #DC143C;
            color: #FF6B6B;
        }

        .alert-warning {
            background: rgba(255, 165, 0, 0.2);
            border: 2px solid #FFA500;
            color: #FFD700;
        }

        /* ========== STATUS BOX (For OTP Display) ========== */
        .status-box {
            background: rgba(212, 175, 55, 0.1);
            border: 2px dashed #D4AF37;
            border-radius: 8px;
            padding: 20px;
            text-align: center;
            margin-bottom: 20px;
        }

        .status-box .status-label {
            color: #D4AF37;
            font-size: 12px;
            text-transform: uppercase;
            margin-bottom: 10px;
            letter-spacing: 1px;
        }

        .status-box .status-value {
            color: #FFA500;
            font-size: 24px;
            font-weight: bold;
            letter-spacing: 2px;
        }

        /* ========== WELCOME MESSAGE ========== */
        .welcome {
            text-align: center;
            margin-bottom: 30px;
        }

        .welcome h2 {
            color: #D4AF37;
            margin-bottom: 15px;
            font-size: 24px;
        }

        .welcome p {
            color: #CCC;
            margin-bottom: 10px;
        }

        /* ========== RESPONSIVE DESIGN ========== */
        @media (max-width: 600px) {
            .card {
                padding: 25px;
                border-radius: 10px;
            }

            .header h1 {
                font-size: 24px;
            }

            .header {
                padding-bottom: 15px;
                margin-bottom: 25px;
            }

            .form-group {
                margin-bottom: 20px;
            }
        }

        /* ========== ANIMATIONS ========== */
        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.7; }
        }

        .pulse {
            animation: pulse 2s infinite;
        }

        /* ========== SECURITY INFO ========== */
        .security-info {
            background: rgba(212, 175, 55, 0.05);
            border-left: 4px solid #D4AF37;
            padding: 15px;
            margin-top: 20px;
            border-radius: 4px;
            font-size: 12px;
            color: #AAA;
            line-height: 1.6;
        }

        .security-info strong {
            color: #D4AF37;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="card">
            {% with messages = get_flashed_messages(with_categories=true) %}
                {% if messages %}
                    {% for category, message in messages %}
                        <div class="alert alert-{{ category }}">
                            {{ message }}
                        </div>
                    {% endfor %}
                {% endif %}
            {% endwith %}
            
            {% block content %}{% endblock %}
        </div>
    </div>
</body>
</html>
'''

# ========== REGISTRATION PAGE TEMPLATE ==========
REGISTER_TEMPLATE = '''
{% extends "base.html" %}

{% block title %}Register - Two-Factor Authentication{% endblock %}

{% block content %}
<div class="header">
    <div class="lock-icon">🔐</div>
    <h1>Create Account</h1>
    <p>Secure Registration</p>
</div>

<form method="POST">
    <div class="form-group">
        <label for="username">Username</label>
        <input 
            type="text" 
            id="username" 
            name="username" 
            placeholder="Choose a username"
            required
            minlength="3"
            maxlength="20"
        >
    </div>

    <div class="form-group">
        <label for="password">Password</label>
        <input 
            type="password" 
            id="password" 
            name="password" 
            placeholder="Enter a strong password"
            required
            minlength="6"
        >
    </div>

    <div class="form-group">
        <label for="confirm_password">Confirm Password</label>
        <input 
            type="password" 
            id="confirm_password" 
            name="confirm_password" 
            placeholder="Confirm your password"
            required
        >
    </div>

    <button type="submit" class="btn">Register Account</button>

    <div class="security-info">
        <strong>🔒 Security Note:</strong> Your account will be protected with a secure Two-Factor Authentication system using OTP verification.
    </div>
</form>

<div class="link-section">
    Already have an account? <a href="{{ url_for('login') }}">Sign In Here</a>
</div>
{% endblock %}
'''

# ========== LOGIN PAGE TEMPLATE ==========
LOGIN_TEMPLATE = '''
{% extends "base.html" %}

{% block title %}Login - Two-Factor Authentication{% endblock %}

{% block content %}
<div class="header">
    <div class="lock-icon">🔑</div>
    <h1>Sign In</h1>
    <p>Enter Your Credentials</p>
</div>

<form method="POST">
    <div class="form-group">
        <label for="username">Username</label>
        <input 
            type="text" 
            id="username" 
            name="username" 
            placeholder="Enter your username"
            required
        >
    </div>

    <div class="form-group">
        <label for="password">Password</label>
        <input 
            type="password" 
            id="password" 
            name="password" 
            placeholder="Enter your password"
            required
        >
    </div>

    <button type="submit" class="btn">Continue to OTP</button>

    <div class="security-info">
        <strong>ℹ️ Next Step:</strong> After login, you'll receive a One-Time Password (OTP) for secure verification.
    </div>
</form>

<div class="link-section">
    Don't have an account? <a href="{{ url_for('register') }}">Create One Now</a>
</div>
{% endblock %}
'''

# ========== OTP VERIFICATION PAGE TEMPLATE ==========
OTP_TEMPLATE = '''
{% extends "base.html" %}

{% block title %}Verify OTP - Two-Factor Authentication{% endblock %}

{% block content %}
<div class="header">
    <div class="lock-icon">✓</div>
    <h1>Verify OTP</h1>
    <p>Two-Factor Authentication</p>
</div>

<div class="welcome">
    <p><strong>{{ username }}</strong></p>
    <p style="font-size: 13px; color: #AAA;">Your One-Time Password has been generated</p>
</div>

<div class="status-box">
    <div class="status-label">📱 Check Your Console</div>
    <div class="status-label" style="color: #FFA500; margin-top: 10px;">
        Your OTP is displayed in the terminal/console
    </div>
</div>

<form method="POST">
    <div class="form-group">
        <label for="otp">Enter OTP Code (6 digits)</label>
        <input 
            type="text" 
            id="otp" 
            name="otp" 
            placeholder="000000"
            required
            maxlength="6"
            pattern="[0-9]{6}"
            autocomplete="off"
        >
    </div>

    <button type="submit" class="btn">Verify & Login</button>
</form>

<div class="security-info">
    <strong>🔐 What is OTP?</strong><br>
    An One-Time Password (OTP) is a temporary security code that changes every time you log in. 
    This adds an extra layer of protection to your account, even if someone knows your password.
</div>

<div class="link-section">
    <a href="{{ url_for('login') }}">← Back to Login</a>
</div>
{% endblock %}
'''

# ========== DASHBOARD/HOME PAGE TEMPLATE ==========
DASHBOARD_TEMPLATE = '''
{% extends "base.html" %}

{% block title %}Dashboard - Two-Factor Authentication{% endblock %}

{% block content %}
<div class="header">
    <div class="lock-icon">🎯</div>
    <h1>Authentication Successful</h1>
    <p>Secure Dashboard</p>
</div>

<div class="welcome">
    <h2>Welcome, {{ username }}! 👋</h2>
    <p>You have successfully logged in with Two-Factor Authentication</p>
</div>

<div class="status-box">
    <div class="status-label">✓ Login Status</div>
    <div class="status-value" style="color: #90EE90;">Authenticated</div>
</div>

<div class="security-info" style="background: rgba(40, 167, 69, 0.1); border-left-color: #28a745;">
    <strong>✓ Security Verified:</strong><br>
    Your login has been verified through:<br>
    1️⃣ Username & Password Authentication<br>
    2️⃣ One-Time Password (OTP) Verification<br><br>
    This two-factor approach provides robust protection against unauthorized access.
</div>

<div style="margin-top: 30px;">
    <button onclick="document.getElementById('logoutForm').submit();" class="btn btn-danger">
        Logout
    </button>
    <form id="logoutForm" method="POST" action="{{ url_for('logout') }}" style="display: none;"></form>
</div>

<div class="link-section">
    Session started at: <span style="color: #FFA500;">{{ session_time }}</span>
</div>
{% endblock %}
'''
app.jinja_loader = DictLoader({
    'base.html': BASE_TEMPLATE
})

# ========== FLASK ROUTES ==========

@app.route('/')
def index():
    """
    HOME ROUTE: Redirect to login or dashboard based on session
    """
    if 'username' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    """
    REGISTRATION ROUTE: Handle user registration
    
    GET: Display registration form
    POST: Process registration with validation
    """
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        confirm_password = request.form.get('confirm_password', '').strip()

        # ===== VALIDATION =====
        if not username or not password:
            flash('Username and password are required!', 'danger')
            return render_template_string(REGISTER_TEMPLATE, base_template=BASE_TEMPLATE)

        if len(username) < 3:
            flash('Username must be at least 3 characters long!', 'danger')
            return render_template_string(REGISTER_TEMPLATE, base_template=BASE_TEMPLATE)

        if len(password) < 6:
            flash('Password must be at least 6 characters long!', 'danger')
            return render_template_string(REGISTER_TEMPLATE, base_template=BASE_TEMPLATE)

        if password != confirm_password:
            flash('Passwords do not match!', 'danger')
            return render_template_string(REGISTER_TEMPLATE, base_template=BASE_TEMPLATE)

        # ===== CHECK IF USER EXISTS =====
        if user_exists(username):
            flash('Username already exists! Choose a different one.', 'danger')
            return render_template_string(REGISTER_TEMPLATE, base_template=BASE_TEMPLATE)

        # ===== REGISTER NEW USER =====
        if register_user(username, password):
            flash(f'✓ Registration successful! Welcome, {username}! Now log in with your credentials.', 'success')
            print(f"\n[REGISTRATION] New user registered: {username}")
            return redirect(url_for('login'))
        else:
            flash('Registration failed. Please try again.', 'danger')

    return render_template_string(REGISTER_TEMPLATE, base_template=BASE_TEMPLATE)

@app.route('/login', methods=['GET', 'POST'])
def login():
    """
    LOGIN ROUTE: Handle user login
    
    GET: Display login form
    POST: Verify credentials and generate OTP
    """
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()

        # ===== VALIDATION =====
        if not username or not password:
            flash('Username and password are required!', 'danger')
            return render_template_string(LOGIN_TEMPLATE, base_template=BASE_TEMPLATE)

        # ===== VERIFY CREDENTIALS =====
        if verify_user(username, password):
            # ===== GENERATE OTP =====
            otp = generate_otp()
            
            # Store OTP in session (with username)
            session['temp_username'] = username
            session['otp'] = otp
            
            # DISPLAY OTP IN TERMINAL (For demo purposes)
            print(f"\n" + "="*60)
            print(f"[OTP GENERATED] User: {username}")
            print(f"[OTP CODE] {otp}")
            print(f"[TIMESTAMP] {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"[INSTRUCTION] Enter this code on the OTP verification page")
            print("="*60 + "\n")
            
            flash(f'✓ Login successful! Check the terminal for your OTP code.', 'success')
            return redirect(url_for('verify_otp'))
        else:
            flash('Invalid username or password!', 'danger')
            print(f"\n[LOGIN FAILED] Attempted login with username: {username}")

    return render_template_string(LOGIN_TEMPLATE, base_template=BASE_TEMPLATE)

@app.route('/verify-otp', methods=['GET', 'POST'])
def verify_otp():
    """
    OTP VERIFICATION ROUTE: Handle OTP verification
    
    GET: Display OTP verification form
    POST: Verify OTP and complete authentication
    """
    # ===== CHECK IF USER IS IN LOGIN PROCESS =====
    if 'temp_username' not in session or 'otp' not in session:
        flash('Please log in first!', 'warning')
        return redirect(url_for('login'))

    if request.method == 'POST':
        entered_otp = request.form.get('otp', '').strip()
        correct_otp = session.get('otp')
        username = session.get('temp_username')

        # ===== VALIDATE OTP =====
        if not entered_otp:
            flash('Please enter the OTP code!', 'danger')
            return render_template_string(
                OTP_TEMPLATE, 
                base_template=BASE_TEMPLATE,
                username=username
            )

        if entered_otp == correct_otp:
            # ===== OTP VERIFIED - LOGIN SUCCESSFUL =====
            session['username'] = username
            
            # Clear temporary OTP data
            session.pop('temp_username', None)
            session.pop('otp', None)
            
            flash(f'✓ OTP verified successfully! Welcome {username}!', 'success')
            print(f"\n[OTP VERIFIED] User: {username} - Successfully authenticated")
            print(f"[TIMESTAMP] {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            
            return redirect(url_for('dashboard'))
        else:
            # ===== WRONG OTP =====
            flash(f'✗ Invalid OTP! You entered: {entered_otp}. Please try again.', 'danger')
            print(f"\n[OTP FAILED] User: {username} - Wrong OTP entered: {entered_otp}")
            
            return render_template_string(
                OTP_TEMPLATE, 
                base_template=BASE_TEMPLATE,
                username=username
            )

    username = session.get('temp_username')
    return render_template_string(
        OTP_TEMPLATE, 
        base_template=BASE_TEMPLATE,
        username=username
    )

@app.route('/dashboard')
@login_required
def dashboard():
    """
    DASHBOARD ROUTE: Display dashboard after successful authentication
    Only accessible to logged-in users
    """
    username = session.get('username')
    session_time = datetime.now().strftime('%H:%M:%S')
    
    return render_template_string(
        DASHBOARD_TEMPLATE, 
        base_template=BASE_TEMPLATE,
        username=username,
        session_time=session_time
    )

@app.route('/logout', methods=['POST'])
@login_required
def logout():
    """
    LOGOUT ROUTE: Clear user session and redirect to login
    """
    username = session.get('username')
    session.clear()
    
    print(f"\n[LOGOUT] User: {username} - Session terminated")
    flash('✓ You have been logged out successfully!', 'success')
    
    return redirect(url_for('login'))

# ========== ERROR HANDLERS ==========

@app.errorhandler(404)
def page_not_found(error):
    """Handle 404 errors"""
    return render_template_string('''
        {% extends "base.html" %}
        {% block title %}Page Not Found{% endblock %}
        {% block content %}
        <div class="header">
            <div class="lock-icon">⚠️</div>
            <h1>404 - Page Not Found</h1>
        </div>
        <p style="text-align: center; margin: 20px 0; color: #FFA500;">
            The page you're looking for doesn't exist.
        </p>
        <a href="{{ url_for('index') }}" class="btn" style="display: inline-block; text-align: center; text-decoration: none;">
            Return to Home
        </a>
        {% endblock %}
    ''', base_template=BASE_TEMPLATE), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return render_template_string('''
        {% extends "base.html" %}
        {% block title %}Server Error{% endblock %}
        {% block content %}
        <div class="header">
            <div class="lock-icon">⚠️</div>
            <h1>500 - Server Error</h1>
        </div>
        <p style="text-align: center; margin: 20px 0; color: #FF6B6B;">
            Something went wrong. Please try again later.
        </p>
        {% endblock %}
    ''', base_template=BASE_TEMPLATE), 500

# ========== TEMPLATE FUNCTION FOR RENDERING ==========

def custom_render_template_string(template_string, **context):
    """
    Render template string with context
    Adds base_template to context for inheritance
    """
    from jinja2 import Template
    template = Template(template_string)
    return template.render(**context)

# ========== APPLICATION INITIALIZATION ==========

if __name__ == '__main__':
    # Initialize database on startup
    init_database()
    
    # ===== APPLICATION INFO =====
    print("\n" + "="*70)
    print("TWO-FACTOR AUTHENTICATION DEMO USING OTP")
    print("="*70)
    print("✓ Flask Application Starting...")
    print("✓ Database: SQLite (users.db)")
    print("✓ Theme: Dark Golden & Red")
    print("✓ Security: Username/Password + OTP Verification")
    print("-"*70)
    print("FEATURES:")
    print("  • User Registration with validation")
    print("  • Secure Login with credentials verification")
    print("  • OTP Generation (6-digit random code)")
    print("  • OTP Verification for two-factor authentication")
    print("  • Session management and logout")
    print("  • Professional dark-themed UI")
    print("  • Responsive design for all devices")
    print("-"*70)
    print("SECURITY IMPLEMENTATION:")
    print("  • Password validation (minimum 6 characters)")
    print("  • Username uniqueness enforcement")
    print("  • Session-based authentication")
    print("  • OTP mismatch rejection")
    print("  • Secure logout with session clearing")
    print("-"*70)
    print("⚠️  IMPORTANT NOTES:")
    print("  • OTP is displayed in terminal console for demo purposes")
    print("  • Passwords are stored as plain text (use hashing in production)")
    print("  • This is a demonstration application for educational purposes")
    print("="*70 + "\n")
    
    # Run Flask development server
    # Set debug=False in production environment
    app.run(
        host='127.0.0.1',
        port=5000,
        debug=True,  # Enable auto-reload on code changes
        use_reloader=True
    )