"""
Authentication Routes
"""
from flask import Blueprint, request, jsonify, render_template, redirect, url_for, flash, session
from flask_login import login_user, logout_user, login_required, current_user
from models.user import db, User
from datetime import datetime
import re

auth_bp = Blueprint('auth', __name__)

def validate_password(password):
    """Validate password strength"""
    if len(password) < 8:
        return False, "Password must be at least 8 characters long"
    if not re.search(r'[A-Z]', password):
        return False, "Password must contain at least one uppercase letter"
    if not re.search(r'[a-z]', password):
        return False, "Password must contain at least one lowercase letter"
    if not re.search(r'\d', password):
        return False, "Password must contain at least one digit"
    return True, ""

def validate_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    if request.method == 'GET':
        return render_template('auth/register.html')
    
    try:
        data = request.get_json() if request.is_json else request.form
        employee_id = data.get('employee_id', '').strip()
        email = data.get('email', '').strip().lower()
        password = data.get('password', '')
        role = data.get('role', 'employee').lower()
        
        # Validation
        if not employee_id:
            return jsonify({'success': False, 'message': 'Employee ID is required'}), 400
        
        if not email or not validate_email(email):
            return jsonify({'success': False, 'message': 'Valid email is required'}), 400
        
        if not password:
            return jsonify({'success': False, 'message': 'Password is required'}), 400
        
        is_valid, message = validate_password(password)
        if not is_valid:
            return jsonify({'success': False, 'message': message}), 400
        
        if role not in ['employee', 'admin']:
            role = 'employee'
        
        # Check if user exists
        if User.query.filter_by(employee_id=employee_id).first():
            return jsonify({'success': False, 'message': 'Employee ID already exists'}), 400
        
        if User.query.filter_by(email=email).first():
            return jsonify({'success': False, 'message': 'Email already registered'}), 400
        
        # Create user
        user = User(
            employee_id=employee_id,
            email=email,
            role=role
        )
        user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        
        if request.is_json:
            return jsonify({'success': True, 'message': 'Registration successful. Please login.'}), 201
        else:
            flash('Registration successful. Please login.', 'success')
            return redirect(url_for('auth.login'))
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if request.method == 'GET':
        if current_user.is_authenticated:
            if current_user.role == 'admin':
                return redirect(url_for('dashboard.admin_dashboard'))
            return redirect(url_for('dashboard.employee_dashboard'))
        return render_template('auth/login.html')
    
    try:
        data = request.get_json() if request.is_json else request.form
        email = data.get('email', '').strip().lower()
        password = data.get('password', '')
        
        if not email or not password:
            return jsonify({'success': False, 'message': 'Email and password are required'}), 400
        
        user = User.query.filter_by(email=email).first()
        
        if not user or not user.check_password(password):
            return jsonify({'success': False, 'message': 'Invalid email or password'}), 401
        
        if not user.is_active:
            return jsonify({'success': False, 'message': 'Account is inactive'}), 403
        
        login_user(user, remember=True)
        
        response_data = {
            'success': True,
            'message': 'Login successful',
            'redirect': url_for('dashboard.admin_dashboard' if user.role == 'admin' else 'dashboard.employee_dashboard')
        }
        
        if request.is_json:
            return jsonify(response_data), 200
        else:
            flash('Login successful', 'success')
            return redirect(response_data['redirect'])
    
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@auth_bp.route('/logout')
@login_required
def logout():
    """User logout"""
    logout_user()
    flash('You have been logged out', 'info')
    return redirect(url_for('auth.login'))

