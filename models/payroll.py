"""
Payroll Model
"""
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

# Import db from user module
from models.user import db

class Payroll(db.Model):
    """Payroll model for salary management"""
    __tablename__ = 'payrolls'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    base_salary = db.Column(db.Float, nullable=False, default=0.0)
    allowances = db.Column(db.Float, default=0.0)
    deductions = db.Column(db.Float, default=0.0)
    bonus = db.Column(db.Float, default=0.0)
    tax = db.Column(db.Float, default=0.0)
    net_salary = db.Column(db.Float, nullable=False, default=0.0)
    month = db.Column(db.Integer, nullable=False)  # 1-12
    year = db.Column(db.Integer, nullable=False)
    payment_date = db.Column(db.Date, nullable=True)
    status = db.Column(db.String(20), default='pending')  # pending, paid
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Unique constraint: one payroll per user per month/year
    __table_args__ = (db.UniqueConstraint('user_id', 'month', 'year', name='unique_user_month_year'),)
    
    def calculate_net_salary(self):
        """Calculate net salary"""
        self.net_salary = self.base_salary + self.allowances + self.bonus - self.deductions - self.tax
        return self.net_salary
    
    def __repr__(self):
        return f'<Payroll {self.user_id} - {self.month}/{self.year}>'

