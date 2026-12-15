# hospital/config.py
import os

class Config:
    # Database Configuration - APNA PASSWORD DALEIN
    DB_CONFIG = {
        'host': 'localhost',
        'user': 'root',
        'password': 'Akriti@05',  # ← YAHAN APNA MYSQL PASSWORD DALEIN
        'database': 'hospital'        # ← YAHAN 'hospital' kiya (hospital_db nahi)
    }
    
    # Application Settings
    APP_NAME = "MEDICARE MULTISPECIALITY HOSPITAL"
    APP_VERSION = "2.0.0"
    
    # Color Theme
    THEME = {
        'primary': '#2c3e50',
        'secondary': '#34495e',
        'accent': '#3498db',
        'success': '#27ae60',
        'warning': '#f39c12',
        'danger': '#e74c3c',
        'info': '#1abc9c',
        'light': '#ecf0f1',
        'dark': '#2c3e50',
        'white': '#ffffff',
        'gray': '#95a5a6',
        'sidebar': '#2c3e50',
        'header': '#2980b9'
    }
    
    # Paths
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    ASSETS_DIR = os.path.join(os.path.dirname(BASE_DIR), 'assets')  # Parent folder mein assets
    LOGO_PATH = os.path.join(ASSETS_DIR, 'logo.png')