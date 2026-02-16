"""
Leave Management Routes
"""
from flask import Blueprint, request, jsonify, render_template, redirect, url_for, flash
from flask_login import login_required, current_user
from models.user import db, User
from models.leave import Leave
from models.attendance import Attendance
from datetime import datetime, date, timedelta

leave_bp = Blueprint('leave', __name__)

@leave_bp.route('/employee/leave', methods=['GET'])
@login_required
def employee_leave():
    """Employee leave management"""
    if current_user.role == 'admin':
        return redirect(url_for('leave.admin_leave'))
    return render_template('employee/leave.html')

@leave_bp.route('/employee/leave/apply', methods=['POST'])
@login_required
def apply_leave():
    """Apply for leave"""
    if current_user.role == 'admin':
        return jsonify({'success': False, 'message': 'Use admin endpoint'}), 403
    
    try:
        data = request.get_json() if request.is_json else request.form
        
        leave_type = data.get('leave_type', '').strip()
        start_date_str = data.get('start_date', '')
        end_date_str = data.get('end_date', '')
        reason = data.get('reason', '').strip()
        
        # Validation
        if not leave_type or leave_type not in ['Paid', 'Sick', 'Unpaid']:
            return jsonify({'success': False, 'message': 'Invalid leave type'}), 400
        
        if not start_date_str or not end_date_str:
            return jsonify({'success': False, 'message': 'Start and end dates are required'}), 400
        
        try:
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
            end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
        except ValueError:
            return jsonify({'success': False, 'message': 'Invalid date format'}), 400
        
        if end_date < start_date:
            return jsonify({'success': False, 'message': 'End date must be after start date'}), 400
        
        if start_date < date.today():
            return jsonify({'success': False, 'message': 'Cannot apply leave for past dates'}), 400
        
        # Calculate days
        days_requested = (end_date - start_date).days + 1
        
        # Check for overlapping leave requests
        overlapping = Leave.query.filter(
            Leave.user_id == current_user.id,
            Leave.status.in_(['pending', 'approved']),
            Leave.start_date <= end_date,
            Leave.end_date >= start_date
        ).first()
        
        if overlapping:
            return jsonify({'success': False, 'message': 'You have an overlapping leave request'}), 400
        
        # Create leave request
        leave = Leave(
            user_id=current_user.id,
            leave_type=leave_type,
            start_date=start_date,
            end_date=end_date,
            days_requested=days_requested,
            reason=reason,
            status='pending'
        )
        
        db.session.add(leave)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Leave request submitted successfully',
            'leave_id': leave.id
        }), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

@leave_bp.route('/employee/leave/history', methods=['GET'])
@login_required
def leave_history():
    """Get leave history"""
    if current_user.role == 'admin':
        return jsonify({'success': False, 'message': 'Use admin endpoint'}), 403
    
    try:
        leaves = Leave.query.filter_by(user_id=current_user.id).order_by(
            Leave.created_at.desc()
        ).all()
        
        return jsonify({
            'success': True,
            'data': [{
                'id': l.id,
                'leave_type': l.leave_type,
                'start_date': l.start_date.isoformat(),
                'end_date': l.end_date.isoformat(),
                'days_requested': l.days_requested,
                'reason': l.reason,
                'status': l.status,
                'admin_comment': l.admin_comment,
                'reviewed_at': l.reviewed_at.isoformat() if l.reviewed_at else None,
                'created_at': l.created_at.strftime('%Y-%m-%d %H:%M:%S')
            } for l in leaves]
        }), 200
    
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@leave_bp.route('/admin/leave', methods=['GET'])
@login_required
def admin_leave():
    """Admin leave management"""
    if current_user.role != 'admin':
        flash('Access denied', 'danger')
        return redirect(url_for('leave.employee_leave'))
    return render_template('admin/leave_approvals.html')

@leave_bp.route('/admin/leave/all', methods=['GET'])
@login_required
def get_all_leaves():
    """Get all leave requests"""
    if current_user.role != 'admin':
        return jsonify({'success': False, 'message': 'Access denied'}), 403
    
    try:
        status_filter = request.args.get('status', 'all')
        
        query = Leave.query
        
        if status_filter != 'all':
            query = query.filter_by(status=status_filter)
        
        leaves = query.order_by(Leave.created_at.desc()).all()
        
        return jsonify({
            'success': True,
            'data': [{
                'id': l.id,
                'employee_id': l.user.employee_id,
                'employee_name': l.user.get_full_name(),
                'leave_type': l.leave_type,
                'start_date': l.start_date.isoformat(),
                'end_date': l.end_date.isoformat(),
                'days_requested': l.days_requested,
                'reason': l.reason,
                'status': l.status,
                'admin_comment': l.admin_comment,
                'reviewed_at': l.reviewed_at.isoformat() if l.reviewed_at else None,
                'created_at': l.created_at.strftime('%Y-%m-%d %H:%M:%S')
            } for l in leaves]
        }), 200
    
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@leave_bp.route('/admin/leave/approve', methods=['POST'])
@login_required
def approve_leave():
    """Approve or reject leave request"""
    if current_user.role != 'admin':
        return jsonify({'success': False, 'message': 'Access denied'}), 403
    
    try:
        data = request.get_json()
        leave_id = data.get('leave_id')
        action = data.get('action')  # 'approve' or 'reject'
        comment = data.get('comment', '').strip()
        
        if action not in ['approve', 'reject']:
            return jsonify({'success': False, 'message': 'Invalid action'}), 400
        
        leave = Leave.query.get_or_404(leave_id)
        
        if leave.status != 'pending':
            return jsonify({'success': False, 'message': 'Leave request already processed'}), 400
        
        # Update leave status
        leave.status = 'approved' if action == 'approve' else 'rejected'
        leave.admin_comment = comment
        leave.reviewed_by = current_user.id
        leave.reviewed_at = datetime.now()
        
        # If approved, mark attendance as leave
        if action == 'approve':
            current_date = leave.start_date
            while current_date <= leave.end_date:
                attendance = Attendance.query.filter_by(
                    user_id=leave.user_id,
                    date=current_date
                ).first()
                
                if not attendance:
                    attendance = Attendance(
                        user_id=leave.user_id,
                        date=current_date,
                        status='leave'
                    )
                    db.session.add(attendance)
                else:
                    attendance.status = 'leave'
                
                current_date += timedelta(days=1)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'Leave request {action}d successfully'
        }), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

