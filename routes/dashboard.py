"""
Dashboard Routes
"""
from flask import Blueprint, render_template, redirect, url_for, flash, jsonify, request
from flask_login import login_required, current_user
from models.user import User, db
from models.attendance import Attendance
from models.leave import Leave
from models.payroll import Payroll
from datetime import datetime, date, timedelta
from sqlalchemy import func

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/')
def index():
    """Redirect to appropriate dashboard"""
    if current_user.is_authenticated:
        if current_user.role == 'admin':
            return redirect(url_for('dashboard.admin_dashboard'))
        return redirect(url_for('dashboard.employee_dashboard'))
    return redirect(url_for('auth.login'))

@dashboard_bp.route('/employee/dashboard')
@login_required
def employee_dashboard():
    """Employee dashboard"""
    if current_user.role == 'admin':
        return redirect(url_for('dashboard.admin_dashboard'))
    
    today = date.today()
    
    # Today's attendance
    today_attendance = Attendance.query.filter_by(
        user_id=current_user.id,
        date=today
    ).first()
    
    # Recent attendance (last 7 days)
    recent_attendances = Attendance.query.filter(
        Attendance.user_id == current_user.id,
        Attendance.date >= today - timedelta(days=7)
    ).order_by(Attendance.date.desc()).limit(7).all()
    
    # Pending leave requests
    pending_leaves = Leave.query.filter_by(
        user_id=current_user.id,
        status='pending'
    ).count()
    
    # This month's payroll
    current_month_payroll = Payroll.query.filter_by(
        user_id=current_user.id,
        month=datetime.now().month,
        year=datetime.now().year
    ).first()
    
    # Statistics
    this_month_attendance = Attendance.query.filter(
        Attendance.user_id == current_user.id,
        func.strftime('%Y-%m', Attendance.date) == today.strftime('%Y-%m'),
        Attendance.status == 'present'
    ).count()
    
    return render_template('employee/dashboard.html',
                         today_attendance=today_attendance,
                         recent_attendances=recent_attendances,
                         pending_leaves=pending_leaves,
                         current_month_payroll=current_month_payroll,
                         this_month_attendance=this_month_attendance)

@dashboard_bp.route('/admin/dashboard')
@login_required
def admin_dashboard():
    """Admin dashboard"""
    if current_user.role != 'admin':
        flash('Access denied', 'danger')
        return redirect(url_for('dashboard.employee_dashboard'))
    
    today = date.today()
    
    # Statistics
    total_employees = User.query.filter_by(role='employee', is_active=True).count()
    
    # Today's attendance
    today_present = Attendance.query.filter_by(date=today, status='present').count()
    today_absent = Attendance.query.filter_by(date=today, status='absent').count()
    
    # Pending leave requests
    pending_leaves = Leave.query.filter_by(status='pending').count()
    
    # Recent leave requests
    recent_leaves = Leave.query.order_by(Leave.created_at.desc()).limit(10).all()
    
    # This month's payroll status
    payroll_pending = Payroll.query.filter_by(
        month=datetime.now().month,
        year=datetime.now().year,
        status='pending'
    ).count()
    
    return render_template('admin/dashboard.html',
                         total_employees=total_employees,
                         today_present=today_present,
                         today_absent=today_absent,
                         pending_leaves=pending_leaves,
                         recent_leaves=recent_leaves,
                         payroll_pending=payroll_pending)

@dashboard_bp.route('/employee/profile', methods=['GET'])
@login_required
def employee_profile():
    """Employee profile page"""
    if current_user.role == 'admin':
        return redirect(url_for('admin.employees'))
    return render_template('employee/profile.html')

@dashboard_bp.route('/employee/profile/update', methods=['POST'])
@login_required
def update_employee_profile():
    """Update employee profile (limited fields)"""
    if current_user.role == 'admin':
        return jsonify({'success': False, 'message': 'Use admin endpoint'}), 403
    
    try:
        data = request.get_json() if request.is_json else request.form
        
        # Employees can only update limited fields
        if 'phone' in data:
            current_user.phone = data.get('phone', '').strip()
        if 'address' in data:
            current_user.address = data.get('address', '').strip()
        
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Profile updated successfully'}), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

