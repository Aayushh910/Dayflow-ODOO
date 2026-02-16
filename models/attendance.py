"""
Attendance Model
"""
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

# Import db from user module
from models.user import db

class Attendance(db.Model):
    """Attendance model for tracking check-in/check-out"""
    __tablename__ = 'attendances'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    check_in_time = db.Column(db.DateTime, nullable=True)
    check_out_time = db.Column(db.DateTime, nullable=True)
    status = db.Column(db.String(20), nullable=False, default='present')  # present, absent, half-day, leave
    hours_worked = db.Column(db.Float, default=0.0)
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Unique constraint: one attendance record per user per date
    __table_args__ = (db.UniqueConstraint('user_id', 'date', name='unique_user_date'),)
    
    def calculate_hours(self):
        """Calculate hours worked"""
        if self.check_in_time and self.check_out_time:
            delta = self.check_out_time - self.check_in_time
            self.hours_worked = round(delta.total_seconds() / 3600, 2)
        return self.hours_worked
    
    def __repr__(self):
        return f'<Attendance {self.user_id} - {self.date}>'

