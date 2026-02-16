"""
Admin Management Routes
"""
from flask import Blueprint, request, jsonify, render_template, redirect, url_for, flash
from flask_login import login_required, current_user
from models.user import db, User
from datetime import datetime

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/admin/employees', methods=['GET'])
@login_required
def employees():
    """Admin employee management"""
    if current_user.role != 'admin':
        flash('Access denied', 'danger')
        return redirect(url_for('dashboard.employee_dashboard'))
    return render_template('admin/employees.html')

@admin_bp.route('/admin/employees/all', methods=['GET'])
@login_required
def get_all_employees():
    """Get all employees"""
    if current_user.role != 'admin':
        return jsonify({'success': False, 'message': 'Access denied'}), 403
    
    try:
        employees = User.query.filter_by(role='employee', is_active=True).all()
        
        return jsonify({
            'success': True,
            'data': [{
                'id': e.id,
                'employee_id': e.employee_id,
                'email': e.email,
                'first_name': e.first_name,
                'last_name': e.last_name,
                'full_name': e.get_full_name(),
                'phone': e.phone,
                'department': e.department,
                'position': e.position,
                'hire_date': e.hire_date.isoformat() if e.hire_date else None,
                'employment_type': e.employment_type,
                'is_active': e.is_active
            } for e in employees]
        }), 200
    
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@admin_bp.route('/admin/employees/<int:user_id>', methods=['GET'])
@login_required
def get_employee(user_id):
    """Get single employee details"""
    if current_user.role != 'admin':
        return jsonify({'success': False, 'message': 'Access denied'}), 403
    
    try:
        employee = User.query.get_or_404(user_id)
        
        if employee.role != 'employee':
            return jsonify({'success': False, 'message': 'Not an employee'}), 400
        
        return jsonify({
            'success': True,
            'data': {
                'id': employee.id,
                'employee_id': employee.employee_id,
                'email': employee.email,
                'first_name': employee.first_name,
                'last_name': employee.last_name,
                'phone': employee.phone,
                'address': employee.address,
                'date_of_birth': employee.date_of_birth.isoformat() if employee.date_of_birth else None,
                'department': employee.department,
                'position': employee.position,
                'hire_date': employee.hire_date.isoformat() if employee.hire_date else None,
                'employment_type': employee.employment_type,
                'profile_image': employee.profile_image,
                'is_active': employee.is_active
            }
        }), 200
    
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@admin_bp.route('/admin/employees/<int:user_id>/update', methods=['POST'])
@login_required
def update_employee(user_id):
    """Update employee profile (admin)"""
    if current_user.role != 'admin':
        return jsonify({'success': False, 'message': 'Access denied'}), 403
    
    try:
        employee = User.query.get_or_404(user_id)
        
        if employee.role != 'employee':
            return jsonify({'success': False, 'message': 'Not an employee'}), 400
        
        data = request.get_json()
        
        # Update all fields
        if 'first_name' in data:
            employee.first_name = data.get('first_name', '').strip()
        if 'last_name' in data:
            employee.last_name = data.get('last_name', '').strip()
        if 'email' in data:
            new_email = data.get('email', '').strip().lower()
            if new_email != employee.email:
                if User.query.filter_by(email=new_email).first():
                    return jsonify({'success': False, 'message': 'Email already exists'}), 400
                employee.email = new_email
        if 'phone' in data:
            employee.phone = data.get('phone', '').strip()
        if 'address' in data:
            employee.address = data.get('address', '').strip()
        if 'department' in data:
            employee.department = data.get('department', '').strip()
        if 'position' in data:
            employee.position = data.get('position', '').strip()
        if 'employment_type' in data:
            employee.employment_type = data.get('employment_type', '').strip()
        if 'date_of_birth' in data and data.get('date_of_birth'):
            try:
                employee.date_of_birth = datetime.strptime(data.get('date_of_birth'), '%Y-%m-%d').date()
            except ValueError:
                pass
        if 'hire_date' in data and data.get('hire_date'):
            try:
                employee.hire_date = datetime.strptime(data.get('hire_date'), '%Y-%m-%d').date()
            except ValueError:
                pass
        if 'is_active' in data:
            employee.is_active = bool(data.get('is_active'))
        
        employee.updated_at = datetime.now()
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Employee updated successfully'}), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

