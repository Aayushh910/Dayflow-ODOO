"""
Attendance Routes
"""
from flask import Blueprint, request, jsonify, render_template, redirect, url_for, flash
from flask_login import login_required, current_user
from models.user import db, User
from models.attendance import Attendance
from datetime import datetime, date, timedelta
from sqlalchemy import func, and_

attendance_bp = Blueprint('attendance', __name__)

@attendance_bp.route('/employee/attendance', methods=['GET'])
@login_required
def employee_attendance():
    """Employee attendance view"""
    if current_user.role == 'admin':
        return redirect(url_for('attendance.admin_attendance'))
    return render_template('employee/attendance.html')

@attendance_bp.route('/employee/attendance/check-in', methods=['POST'])
@login_required
def check_in():
    """Employee check-in"""
    if current_user.role == 'admin':
        return jsonify({'success': False, 'message': 'Admins cannot check in'}), 403
    
    try:
        today = date.today()
        
        # Check if already checked in today
        attendance = Attendance.query.filter_by(
            user_id=current_user.id,
            date=today
        ).first()
        
        if attendance and attendance.check_in_time:
            return jsonify({'success': False, 'message': 'Already checked in today'}), 400
        
        # Create or update attendance
        if not attendance:
            attendance = Attendance(
                user_id=current_user.id,
                date=today,
                status='present'
            )
            db.session.add(attendance)
        
        attendance.check_in_time = datetime.now()
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Checked in successfully',
            'check_in_time': attendance.check_in_time.strftime('%Y-%m-%d %H:%M:%S')
        }), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

@attendance_bp.route('/employee/attendance/check-out', methods=['POST'])
@login_required
def check_out():
    """Employee check-out"""
    if current_user.role == 'admin':
        return jsonify({'success': False, 'message': 'Admins cannot check out'}), 403
    
    try:
        today = date.today()
        
        attendance = Attendance.query.filter_by(
            user_id=current_user.id,
            date=today
        ).first()
        
        if not attendance or not attendance.check_in_time:
            return jsonify({'success': False, 'message': 'Please check in first'}), 400
        
        if attendance.check_out_time:
            return jsonify({'success': False, 'message': 'Already checked out today'}), 400
        
        attendance.check_out_time = datetime.now()
        attendance.calculate_hours()
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Checked out successfully',
            'check_out_time': attendance.check_out_time.strftime('%Y-%m-%d %H:%M:%S'),
            'hours_worked': attendance.hours_worked
        }), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

@attendance_bp.route('/employee/attendance/history', methods=['GET'])
@login_required
def attendance_history():
    """Get attendance history"""
    if current_user.role == 'admin':
        return jsonify({'success': False, 'message': 'Use admin endpoint'}), 403
    
    try:
        period = request.args.get('period', 'week')  # week or month
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 30, type=int)
        
        query = Attendance.query.filter_by(user_id=current_user.id)
        
        if period == 'week':
            start_date = date.today() - timedelta(days=7)
            query = query.filter(Attendance.date >= start_date)
        elif period == 'month':
            start_date = date.today().replace(day=1)
            query = query.filter(Attendance.date >= start_date)
        
        attendances = query.order_by(Attendance.date.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'success': True,
            'data': [{
                'id': a.id,
                'date': a.date.isoformat(),
                'check_in_time': a.check_in_time.strftime('%H:%M:%S') if a.check_in_time else None,
                'check_out_time': a.check_out_time.strftime('%H:%M:%S') if a.check_out_time else None,
                'status': a.status,
                'hours_worked': a.hours_worked
            } for a in attendances.items],
            'total': attendances.total,
            'pages': attendances.pages,
            'current_page': page
        }), 200
    
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@attendance_bp.route('/admin/attendance', methods=['GET'])
@login_required
def admin_attendance():
    """Admin attendance management"""
    if current_user.role != 'admin':
        flash('Access denied', 'danger')
        return redirect(url_for('attendance.employee_attendance'))
    return render_template('admin/attendance.html')

@attendance_bp.route('/admin/attendance/all', methods=['GET'])
@login_required
def get_all_attendance():
    """Get all employees' attendance"""
    if current_user.role != 'admin':
        return jsonify({'success': False, 'message': 'Access denied'}), 403
    
    try:
        selected_date = request.args.get('date', date.today().isoformat())
        selected_user_id = request.args.get('user_id', type=int)
        
        query = Attendance.query.filter_by(date=selected_date)
        
        if selected_user_id:
            query = query.filter_by(user_id=selected_user_id)
        else:
            # Get all employees
            query = query.join(User).filter(User.role == 'employee')
        
        attendances = query.all()
        
        return jsonify({
            'success': True,
            'data': [{
                'id': a.id,
                'employee_id': a.user.employee_id,
                'employee_name': a.user.get_full_name(),
                'check_in_time': a.check_in_time.strftime('%H:%M:%S') if a.check_in_time else None,
                'check_out_time': a.check_out_time.strftime('%H:%M:%S') if a.check_out_time else None,
                'status': a.status,
                'hours_worked': a.hours_worked,
                'notes': a.notes
            } for a in attendances]
        }), 200
    
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@attendance_bp.route('/admin/attendance/update', methods=['POST'])
@login_required
def update_attendance():
    """Admin update attendance"""
    if current_user.role != 'admin':
        return jsonify({'success': False, 'message': 'Access denied'}), 403
    
    try:
        data = request.get_json()
        attendance_id = data.get('attendance_id')
        status = data.get('status')
        notes = data.get('notes', '').strip()
        
        attendance = Attendance.query.get_or_404(attendance_id)
        
        if status and status in ['present', 'absent', 'half-day', 'leave']:
            attendance.status = status
        
        if notes:
            attendance.notes = notes
        
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Attendance updated successfully'}), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

