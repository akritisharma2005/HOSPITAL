# utils/helpers.py
import random
import string
from datetime import datetime

class Helpers:
    @staticmethod
    def generate_patient_id(last_id):
        """Generate patient ID"""
        if last_id:
            new_id = int(last_id) + 1
        else:
            new_id = 1
        return f"PID{new_id:04d}"
    
    @staticmethod
    def format_currency(amount):
        """Format amount as currency"""
        return f"₹{float(amount):,.2f}"
    
    @staticmethod
    def get_current_date():
        """Get current date in YYYY-MM-DD format"""
        return datetime.now().strftime('%Y-%m-%d')
    
    @staticmethod
    def get_current_datetime():
        """Get current datetime"""
        return datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    @staticmethod
    def truncate_text(text, max_length=50):
        """Truncate text to max length"""
        if len(text) > max_length:
            return text[:max_length-3] + "..."
        return text
    
    @staticmethod
    def generate_reference_no():
        """Generate reference number"""
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        random_chars = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
        return f"REF{timestamp}{random_chars}"
    
    @staticmethod
    def calculate_age(dob):
        """Calculate age from date of birth"""
        try:
            birth_date = datetime.strptime(dob, '%Y-%m-%d')
            today = datetime.now()
            age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
            return age
        except:
            return 0

# Create an instance for convenience
helpers = Helpers()

# What to import when using 'from utils.helpers import *'
__all__ = ['Helpers', 'helpers']