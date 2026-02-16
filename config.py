"""
Configuration file for Dayflow HRMS
"""
import os
from pathlib import Path

# Get the base directory
basedir = Path(__file__).parent.absolute()

# Create database directory if it doesn't exist
database_dir = basedir / 'database'
database_dir.mkdir(exist_ok=True)

class Config:
    """Base configuration"""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dayflow-hrms-secret-key-2024'
    
    # Use absolute path for SQLite database
    database_path = database_dir / 'dayflow.db'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or f'sqlite:///{database_path}'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = 'static/uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

