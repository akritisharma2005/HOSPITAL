# utils/validators.py
import re
from datetime import datetime

class Validators:
    @staticmethod
    def validate_name(name):
        """Validate patient name"""
        if not name or len(name.strip()) < 2:
            return False, "Name must be at least 2 characters long"
        if not re.match(r'^[a-zA-Z\s]+$', name):
            return False, "Name can only contain letters and spaces"
        return True, "Valid"
    
    @staticmethod
    def validate_age(age):
        """Validate age"""
        try:
            age_int = int(age)
            if age_int < 0 or age_int > 150:
                return False, "Age must be between 0 and 150"
            return True, "Valid"
        except:
            return False, "Please enter a valid age"
    
    @staticmethod
    def validate_contact(contact):
        """Validate contact number"""
        if not contact or len(contact) < 10:
            return False, "Contact number must be at least 10 digits"
        if not re.match(r'^\d{10,15}$', contact):
            return False, "Contact number must contain only digits"
        return True, "Valid"
    
    @staticmethod
    def validate_email(email):
        """Validate email"""
        if email:
            pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
            if not re.match(pattern, email):
                return False, "Please enter a valid email address"
        return True, "Valid"
    
    @staticmethod
    def validate_price(price):
        """Validate price"""
        try:
            price_float = float(price) if price else 0
            if price_float < 0:
                return False, "Price cannot be negative"
            return True, "Valid"
        except:
            return False, "Please enter a valid price"
    
    @staticmethod
    def validate_date(date_str):
        """Validate date"""
        try:
            if date_str:
                datetime.strptime(date_str, '%Y-%m-%d')
            return True, "Valid"
        except:
            return False, "Please enter a valid date"

    @staticmethod
    def validate_pincode(pincode):
        """Validate pincode"""
        if pincode:
            if not re.match(r'^\d{6}$', pincode):
                return False, "Pincode must be 6 digits"
        return True, "Valid"