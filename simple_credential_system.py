"""
Simple Password CSV Credential System
Generates easy-to-remember passwords for all students
"""
import sqlite3
import json
import pandas as pd
import bcrypt
import os

class SimpleCredentialSystem:
    def __init__(self):
        self.db_path = 'setu_csv_system.db'
        self.csv_path = 'Dataset.csv'
        self.credentials_file = 'student_credentials.json'
        
    def generate_simple_password(self, student_id):
        """Generate simple password like 'pass123', 'pass124', etc."""
        return f"pass{student_id + 123}"
    
    def create_database(self):
        """Create database with users and students tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Drop existing tables to recreate with new passwords
        cursor.execute("DROP TABLE IF EXISTS users")
        cursor.execute("DROP TABLE IF EXISTS students")
        
        # Create users table
        cursor.execute("""
            CREATE TABLE users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'student',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create students table
        cursor.execute("""
            CREATE TABLE students (
                student_id INTEGER PRIMARY KEY,
                student_name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                course TEXT,
                academic_pressure REAL,
                study_satisfaction REAL,
                sleep_quality REAL,
                physical_activity REAL,
                gpa REAL,
                stress_level TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        conn.commit()
        conn.close()
        print("✅ Database created successfully")
    
    def load_and_process_csv(self):
        """Load CSV data and generate simple credentials"""
        try:
            df = pd.read_csv(self.csv_path)
            print(f"📊 Loaded {len(df)} records from CSV")
            
            credentials = []
            
            for index, row in df.iterrows():
                student_id = index
                student_name = f"Student_{index + 1}"
                
                # Generate simple email and password
                email = f"student{index + 1}@setu.edu"
                simple_password = self.generate_simple_password(index)
                
                credential = {
                    'student_id': student_id,
                    'student_name': student_name,
                    'email': email,
                    'password': simple_password,
                    'course': str(row.get('Course', 'BTech CSE')),
                    'academic_pressure': float(row.get('Academic Pressure', 0)),
                    'study_satisfaction': float(row.get('Study Satisfaction', 0)),
                    'sleep_quality': float(row.get('Sleep Quality', 0)),
                    'physical_activity': float(row.get('Physical Activity', 0)),
                    'gpa': float(row.get('GPA', 0)),
                    'stress_level': str(row.get('Stress Level', 'Medium'))
                }
                
                credentials.append(credential)
            
            return credentials
            
        except Exception as e:
            print(f"❌ Error processing CSV: {str(e)}")
            return []
    
    def save_credentials_to_database(self, credentials):
        """Save credentials to database with hashed passwords"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Add counselor account first
            counselor_password = "counselor123"
            counselor_hash = bcrypt.hashpw(counselor_password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
            
            cursor.execute("""
                INSERT INTO users (email, password_hash, role) 
                VALUES (?, ?, ?)
            """, ("counselor@setu.edu", counselor_hash, "counselor"))
            
            # Add all students
            for cred in credentials:
                # Hash the simple password
                password_hash = bcrypt.hashpw(cred['password'].encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
                
                # Insert into users table
                cursor.execute("""
                    INSERT INTO users (email, password_hash, role) 
                    VALUES (?, ?, ?)
                """, (cred['email'], password_hash, "student"))
                
                # Insert into students table
                cursor.execute("""
                    INSERT INTO students (
                        student_id, student_name, email, course, 
                        academic_pressure, study_satisfaction, sleep_quality,
                        physical_activity, gpa, stress_level
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    cred['student_id'], cred['student_name'], cred['email'], cred['course'],
                    cred['academic_pressure'], cred['study_satisfaction'], cred['sleep_quality'],
                    cred['physical_activity'], cred['gpa'], cred['stress_level']
                ))
            
            conn.commit()
            print(f"✅ Saved {len(credentials)} student credentials to database")
            
        except Exception as e:
            print(f"❌ Database error: {str(e)}")
            conn.rollback()
        finally:
            conn.close()
    
    def save_credentials_to_file(self, credentials):
        """Save credentials to JSON file for reference"""
        try:
            with open(self.credentials_file, 'w') as f:
                json.dump(credentials, f, indent=2)
            print(f"✅ Credentials saved to {self.credentials_file}")
        except Exception as e:
            print(f"❌ Error saving credentials file: {str(e)}")
    
    def generate_all_credentials(self):
        """Main function to generate all credentials with simple passwords"""
        print("🔐 GENERATING SIMPLE STUDENT CREDENTIALS")
        print("=" * 50)
        
        # Create database
        self.create_database()
        
        # Load CSV and generate credentials
        credentials = self.load_and_process_csv()
        
        if not credentials:
            print("❌ No credentials generated")
            return
        
        # Save to database
        self.save_credentials_to_database(credentials)
        
        # Save to file
        self.save_credentials_to_file(credentials)
        
        # Show sample credentials
        print("\n📋 SAMPLE SIMPLE CREDENTIALS:")
        print("-" * 60)
        print("Email                    | Password")
        print("-" * 60)
        
        for i in range(min(10, len(credentials))):
            cred = credentials[i]
            print(f"{cred['email']:<24} | {cred['password']}")
        
        if len(credentials) > 10:
            print(f"... and {len(credentials) - 10} more students")
        
        print("-" * 60)
        print(f"✅ All {len(credentials)} students now have simple passwords!")
        print("📝 Password pattern: pass123, pass124, pass125, etc.")
        print("\n👨‍🏫 Counselor: counselor@setu.edu / counselor123")

def main():
    system = SimpleCredentialSystem()
    system.generate_all_credentials()

if __name__ == "__main__":
    main()