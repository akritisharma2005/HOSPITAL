# hospital/database.py
import mysql.connector
from mysql.connector import Error
from config import Config

class Database:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.connection = None
        return cls._instance
    
    def connect(self):
        """Create database connection"""
        try:
            if not self.connection or not self.connection.is_connected():
                self.connection = mysql.connector.connect(**Config.DB_CONFIG)
                print("✅ Database connected successfully!")
            return self.connection
        except Error as e:
            print(f"❌ Error connecting to database: {e}")
            return None
    
    def close(self):
        """Close database connection"""
        if self.connection and self.connection.is_connected():
            self.connection.close()
            print("Database connection closed")
    
    def execute_query(self, query, params=None):
        """Execute query and return results"""
        conn = self.connect()
        if not conn:
            return None
        
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(query, params or ())
            if query.strip().upper().startswith('SELECT'):
                result = cursor.fetchall()
            else:
                conn.commit()
                result = cursor.lastrowid
            return result
        except Error as e:
            print(f"❌ Query error: {e}")
            print(f"Query: {query}")
            print(f"Params: {params}")
            conn.rollback()
            return None
        finally:
            cursor.close()
    
    def get_patients(self, limit=50):
        """Get all patients"""
        query = """
        SELECT id, patient_name, age, gender, contact, 
               doctor_name, total_amount, issue_date, blood_group
        FROM patients 
        ORDER BY id DESC 
        LIMIT %s
        """
        return self.execute_query(query, (limit,))
    
    def get_patient_by_id(self, patient_id):
        """Get patient by ID"""
        query = "SELECT * FROM patients WHERE id = %s"
        return self.execute_query(query, (patient_id,))
    
    def get_patient_medicines(self, patient_id):
        """Get medicines for a patient"""
        query = """
        SELECT medicine_name, dose, frequency, duration, price 
        FROM medicines 
        WHERE patient_id = %s
        """
        return self.execute_query(query, (patient_id,))
    
    def save_patient(self, data):
        """Save new patient - Fixed for your database structure"""
        query = """
        INSERT INTO patients (
            patient_name, age, gender, country_code, contact,
            address, tablet_name, ref_no, dose, no_tablets,
            lot_no, issue_date, exp_date, daily_dose,
            side_effect, diagnosis, frequency, duration,
            doctor_name, doctor_reg, total_amount,
            blood_group, created_date
        ) VALUES (
            %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
            %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
            %s, %s
        )
        """
        return self.execute_query(query, data)
    
    def save_medicine(self, patient_id, medicine_data):
        """Save medicine for patient"""
        query = """
        INSERT INTO medicines (
            patient_id, medicine_name, dose, frequency, duration, price
        ) VALUES (%s, %s, %s, %s, %s, %s)
        """
        return self.execute_query(query, (patient_id, *medicine_data))
    
    def update_patient(self, patient_id, data):
        """Update patient details"""
        query = """
        UPDATE patients 
        SET patient_name=%s, age=%s, gender=%s, country_code=%s,
            contact=%s, address=%s, tablet_name=%s, ref_no=%s,
            dose=%s, no_tablets=%s, lot_no=%s, issue_date=%s,
            exp_date=%s, daily_dose=%s, side_effect=%s, diagnosis=%s,
            frequency=%s, duration=%s, doctor_name=%s, doctor_reg=%s,
            total_amount=%s, blood_group=%s
        WHERE id=%s
        """
        return self.execute_query(query, (*data, patient_id))
    
    def delete_patient(self, patient_id):
        """Delete patient and related medicines - FIXED VERSION"""
        conn = None
        cursor = None
        try:
            conn = self.connect()
            if not conn:
                print("❌ Database connection failed")
                return False
                
            cursor = conn.cursor()
            
            # First delete medicines (due to foreign key constraint)
            cursor.execute("DELETE FROM medicines WHERE patient_id = %s", (patient_id,))
            medicines_deleted = cursor.rowcount
            print(f"✅ Deleted {medicines_deleted} medicines for patient ID: {patient_id}")
            
            # Then delete patient
            cursor.execute("DELETE FROM patients WHERE id = %s", (patient_id,))
            patient_deleted = cursor.rowcount
            
            if patient_deleted > 0:
                conn.commit()
                print(f"✅ Deleted patient ID: {patient_id}")
                return True
            else:
                conn.rollback()
                print(f"❌ No patient found with ID: {patient_id}")
                return False
                
        except Error as e:
            if conn:
                conn.rollback()
            print(f"❌ Error deleting patient: {e}")
            return False
        finally:
            if cursor:
                cursor.close()
    
    def search_patients(self, search_term):
        """Search patients by name or ID"""
        query = """
        SELECT id, patient_name, age, gender, contact, 
               doctor_name, total_amount, issue_date, blood_group
        FROM patients 
        WHERE patient_name LIKE %s OR id LIKE %s
        ORDER BY id DESC
        """
        search_pattern = f"%{search_term}%"
        return self.execute_query(query, (search_pattern, search_pattern))
    
    def get_statistics(self):
        """Get dashboard statistics"""
        stats = {}
        
        try:
            # Total patients
            result = self.execute_query("SELECT COUNT(*) as count FROM patients")
            stats['total_patients'] = result[0]['count'] if result else 0
            
            # Total revenue
            result = self.execute_query("SELECT SUM(total_amount) as total FROM patients")
            stats['total_revenue'] = float(result[0]['total']) if result and result[0]['total'] else 0
            
            # Pending bills
            result = self.execute_query("SELECT COUNT(*) as count FROM patients WHERE total_amount > 0")
            stats['pending_bills'] = result[0]['count'] if result else 0
            
            # Today's patients
            from datetime import date
            today = date.today().strftime('%Y-%m-%d')
            query = "SELECT COUNT(*) as count FROM patients WHERE issue_date = %s"
            result = self.execute_query(query, (today,))
            stats['today_patients'] = result[0]['count'] if result else 0
            
        except Exception as e:
            print(f"Error in get_statistics: {e}")
            stats = {
                'total_patients': 0,
                'total_revenue': 0,
                'pending_bills': 0,
                'today_patients': 0
            }
        
        return stats

# Create singleton instance - YEH LINE SIRF EK BAAR HONI CHAHIYE
db = Database()