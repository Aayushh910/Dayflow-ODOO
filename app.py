"""
Dayflow HRMS - Main Application File
Every workday, perfectly aligned.
"""
from flask import Flask
from flask_login import LoginManager
from config import Config
from models.user import db, User
from routes.auth import auth_bp
from routes.dashboard import dashboard_bp
from routes.attendance import attendance_bp
from routes.leave import leave_bp
from routes.payroll import payroll_bp
from routes.admin import admin_bp
import os

def create_app():
    """Application factory pattern"""
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Initialize extensions
    db.init_app(app)
    
    # Initialize Flask-Login
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'info'
    
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
    
    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(attendance_bp)
    app.register_blueprint(leave_bp)
    app.register_blueprint(payroll_bp)
    app.register_blueprint(admin_bp)
    
    # Create database tables
    with app.app_context():
        # Create all tables
        db.create_all()
        
        # Create default admin user if it doesn't exist
        if not User.query.filter_by(role='admin').first():
            admin = User(
                employee_id='ADMIN001',
                email='admin@dayflow.com',
                role='admin',
                first_name='Admin',
                last_name='User',
                is_active=True
            )
            admin.set_password('Admin@123')  # Default password
            db.session.add(admin)
            db.session.commit()
            print("Default admin user created:")
            print("Email: admin@dayflow.com")
            print("Password: Admin@123")
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)

