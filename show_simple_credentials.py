"""
Display All Simple Student Credentials
Shows all student emails with easy-to-remember passwords
"""
import json
import os

def show_simple_credentials():
    print("🔐 ALL STUDENT SIMPLE CREDENTIALS")
    print("=" * 70)
    
    if not os.path.exists('student_credentials.json'):
        print("❌ Credentials file not found!")
        return
    
    try:
        with open('student_credentials.json', 'r') as f:
            credentials = json.load(f)
        
        print(f"📊 Total Students: {len(credentials)}")
        print("\n📋 COMPLETE LOGIN LIST (SIMPLE PASSWORDS):")
        print("-" * 70)
        print("ID  | Email                     | Password    | Student Name")
        print("-" * 70)
        
        for cred in credentials:
            sid = str(cred['student_id'] + 1).ljust(3)  # Display as 1, 2, 3...
            email = str(cred['email']).ljust(25)
            password = str(cred['password']).ljust(11)
            name = str(cred['student_name'])
            
            print(f"{sid} | {email} | {password} | {name}")
        
        print("-" * 70)
        print(f"✅ All {len(credentials)} students have SIMPLE passwords")
        
        print("\n🔑 PASSWORD PATTERN:")
        print("   • Student 1: pass123")
        print("   • Student 2: pass124")
        print("   • Student 3: pass125")
        print("   • ... and so on")
        
        print("\n👨‍🏫 COUNSELOR LOGIN:")
        print("   • Email: counselor@setu.edu")
        print("   • Password: counselor123")
        
        print("\n🚀 TO START THE SYSTEM:")
        print("   1. Run: python main_csv_system.py")
        print("   2. Visit: http://localhost:8000")
        print("   3. Login with any email/password above")
        
        print("\n💡 EASY TO REMEMBER:")
        print("   • All passwords follow: pass + (122 + student_number)")
        print("   • Example: Student 5 = pass127")
        
    except Exception as e:
        print(f"❌ Error reading credentials: {str(e)}")

if __name__ == "__main__":
    show_simple_credentials()