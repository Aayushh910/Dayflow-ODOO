"""
Payroll Routes
"""
from flask import Blueprint, request, jsonify, render_template, redirect, url_for, flash
from flask_login import login_required, current_user
from models.user import db, User
from models.payroll import Payroll
from datetime import datetime

payroll_bp = Blueprint('payroll', __name__)

@payroll_bp.route('/employee/payroll', methods=['GET'])
@login_required
def employee_payroll():
    """Employee payroll view (read-only)"""
    if current_user.role == 'admin':
        return redirect(url_for('payroll.admin_payroll'))
    return render_template('employee/payroll.html')

@payroll_bp.route('/employee/payroll/history', methods=['GET'])
@login_required
def payroll_history():
    """Get employee payroll history"""
    if current_user.role == 'admin':
        return jsonify({'success': False, 'message': 'Use admin endpoint'}), 403
    
    try:
        payrolls = Payroll.query.filter_by(user_id=current_user.id).order_by(
            Payroll.year.desc(), Payroll.month.desc()
        ).all()
        
        return jsonify({
            'success': True,
            'data': [{
                'id': p.id,
                'month': p.month,
                'year': p.year,
                'base_salary': p.base_salary,
                'allowances': p.allowances,
                'deductions': p.deductions,
                'bonus': p.bonus,
                'tax': p.tax,
                'net_salary': p.net_salary,
                'status': p.status,
                'payment_date': p.payment_date.isoformat() if p.payment_date else None,
                'notes': p.notes
            } for p in payrolls]
        }), 200
    
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@payroll_bp.route('/admin/payroll', methods=['GET'])
@login_required
def admin_payroll():
    """Admin payroll management"""
    if current_user.role != 'admin':
        flash('Access denied', 'danger')
        return redirect(url_for('payroll.employee_payroll'))
    return render_template('admin/payroll.html')

@payroll_bp.route('/admin/payroll/all', methods=['GET'])
@login_required
def get_all_payrolls():
    """Get all payrolls"""
    if current_user.role != 'admin':
        return jsonify({'success': False, 'message': 'Access denied'}), 403
    
    try:
        user_id = request.args.get('user_id', type=int)
        month = request.args.get('month', type=int)
        year = request.args.get('year', type=int)
        
        query = Payroll.query
        
        if user_id:
            query = query.filter_by(user_id=user_id)
        if month:
            query = query.filter_by(month=month)
        if year:
            query = query.filter_by(year=year)
        
        payrolls = query.order_by(Payroll.year.desc(), Payroll.month.desc()).all()
        
        return jsonify({
            'success': True,
            'data': [{
                'id': p.id,
                'employee_id': p.user.employee_id,
                'employee_name': p.user.get_full_name(),
                'month': p.month,
                'year': p.year,
                'base_salary': p.base_salary,
                'allowances': p.allowances,
                'deductions': p.deductions,
                'bonus': p.bonus,
                'tax': p.tax,
                'net_salary': p.net_salary,
                'status': p.status,
                'payment_date': p.payment_date.isoformat() if p.payment_date else None,
                'notes': p.notes
            } for p in payrolls]
        }), 200
    
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@payroll_bp.route('/admin/payroll/create', methods=['POST'])
@login_required
def create_payroll():
    """Create or update payroll"""
    if current_user.role != 'admin':
        return jsonify({'success': False, 'message': 'Access denied'}), 403
    
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        month = data.get('month')
        year = data.get('year')
        base_salary = float(data.get('base_salary', 0))
        allowances = float(data.get('allowances', 0))
        deductions = float(data.get('deductions', 0))
        bonus = float(data.get('bonus', 0))
        tax = float(data.get('tax', 0))
        notes = data.get('notes', '').strip()
        
        if not user_id or not month or not year:
            return jsonify({'success': False, 'message': 'User ID, month, and year are required'}), 400
        
        # Check if payroll exists
        payroll = Payroll.query.filter_by(
            user_id=user_id,
            month=month,
            year=year
        ).first()
        
        if not payroll:
            payroll = Payroll(
                user_id=user_id,
                month=month,
                year=year
            )
            db.session.add(payroll)
        
        payroll.base_salary = base_salary
        payroll.allowances = allowances
        payroll.deductions = deductions
        payroll.bonus = bonus
        payroll.tax = tax
        payroll.notes = notes
        payroll.calculate_net_salary()
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Payroll updated successfully',
            'payroll_id': payroll.id,
            'net_salary': payroll.net_salary
        }), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

@payroll_bp.route('/admin/payroll/update-status', methods=['POST'])
@login_required
def update_payroll_status():
    """Update payroll payment status"""
    if current_user.role != 'admin':
        return jsonify({'success': False, 'message': 'Access denied'}), 403
    
    try:
        data = request.get_json()
        payroll_id = data.get('payroll_id')
        status = data.get('status')
        payment_date = data.get('payment_date')
        
        payroll = Payroll.query.get_or_404(payroll_id)
        
        if status and status in ['pending', 'paid']:
            payroll.status = status
        
        if payment_date:
            try:
                payroll.payment_date = datetime.strptime(payment_date, '%Y-%m-%d').date()
            except ValueError:
                return jsonify({'success': False, 'message': 'Invalid date format'}), 400
        
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Payroll status updated successfully'}), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

