"""
Complete SETU System using CSV Data and Generated Credentials
FastAPI application with authentication, ML predictions, and student management
"""
import os
import logging
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta, timezone
from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import sqlite3
import bcrypt
import jwt
import pandas as pd
import numpy as np
import joblib
import json

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

app = FastAPI(title="SETU System - CSV Based", description="Student Early Tracking Unit with CSV data and ML predictions", version="2.0.0")
security = HTTPBearer()

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Constants
SECRET_KEY = "setu_csv_secret_key_2025"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
DATABASE_PATH = "setu_csv_system.db"
MODEL_PATH = "./models/setu_csv_model.joblib"
METADATA_PATH = "./models/setu_csv_metadata.json"
CREDENTIALS_FILE = "student_credentials.json"

# Pydantic Models
class UserLogin(BaseModel):
    email: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_info: Dict[str, Any]

class StudentInfo(BaseModel):
    student_id: str
    name: str
    email: str
    course: str
    grades_cgpa: float
    attendance_pct: float
    risk_level: Optional[str] = None

class RiskPrediction(BaseModel):
    student_id: str
    risk_level: str
    confidence: float
    recommendations: List[str]
    timestamp: datetime

# ML Model Class
class SETUMLPredictor:
    def __init__(self):
        self.model = None
        self.feature_columns = None
        self.metadata = None
        self.load_model()
    
    def load_model(self):
        """Load the trained ML model"""
        try:
            if os.path.exists(MODEL_PATH) and os.path.exists(METADATA_PATH):
                self.model = joblib.load(MODEL_PATH)
                with open(METADATA_PATH, 'r') as f:
                    self.metadata = json.load(f)
                self.feature_columns = self.metadata['feature_columns']
                logger.info(f"✅ ML Model loaded: {self.metadata.get('model_name', 'Unknown')}")
                logger.info(f"📊 Accuracy: {self.metadata.get('accuracy', 0):.4f}")
            else:
                logger.warning("⚠️ ML model files not found")
        except Exception as e:
            logger.error(f"❌ Error loading ML model: {str(e)}")
    
    def predict_student_risk(self, student_data: Dict[str, Any]) -> Dict[str, Any]:
        """Predict dropout risk for a student"""
        try:
            if not self.model:
                # Fallback prediction based on simple rules
                cgpa = float(student_data.get('grades_cgpa', 0))
                attendance = float(student_data.get('attendance_pct', 0))
                
                if cgpa < 6.0 or attendance < 70:
                    risk_level = "High Risk"
                    confidence = 0.75
                elif cgpa < 7.5 or attendance < 85:
                    risk_level = "Medium Risk" 
                    confidence = 0.65
                else:
                    risk_level = "Low Risk"
                    confidence = 0.80
                    
                recommendations = self.generate_recommendations(student_data, risk_level)
                
                return {
                    "risk_level": risk_level,
                    "confidence": confidence,
                    "recommendations": recommendations,
                    "timestamp": datetime.now()
                }
            
            # Create feature vector for ML model
            features = []
            for col in self.feature_columns:
                if col in student_data:
                    features.append(float(student_data[col]) if student_data[col] is not None else 0.5)
                else:
                    features.append(0.5)  # Default value
            
            features_array = np.array(features).reshape(1, -1)
            
            # Make prediction
            prediction = self.model.predict(features_array)[0]
            confidence = max(self.model.predict_proba(features_array)[0])
            
            recommendations = self.generate_recommendations(student_data, prediction)
            
            return {
                "risk_level": prediction,
                "confidence": float(confidence),
                "recommendations": recommendations,
                "timestamp": datetime.now()
            }
            
        except Exception as e:
            logger.error(f"❌ Error predicting risk: {str(e)}")
            # Fallback prediction
            return {
                "risk_level": "Medium Risk",
                "confidence": 0.60,
                "recommendations": ["Contact counselor for assessment"],
                "timestamp": datetime.now()
            }
    
    def generate_recommendations(self, student_data: dict, risk_level: str) -> List[str]:
        """Generate personalized recommendations"""
        recommendations = []
        
        # Academic performance recommendations
        cgpa = float(student_data.get('grades_cgpa', 0))
        if cgpa < 6.0:
            recommendations.append("📚 Schedule academic tutoring sessions")
            recommendations.append("👨‍🏫 Meet with faculty for academic support")
        
        # Attendance recommendations
        attendance = float(student_data.get('attendance_pct', 75))
        if attendance < 75.0:
            recommendations.append("🎯 Improve class attendance for better engagement")
        
        # Stress and engagement
        stress_level = int(student_data.get('stress_level', 3))
        if stress_level > 3:
            recommendations.append("🧘 Practice stress management techniques")
            recommendations.append("💭 Consider counseling services")
        
        # Financial support
        financial_hardship = int(student_data.get('financial_hardship', 2))
        if financial_hardship > 3:
            recommendations.append("💰 Explore financial aid options")
        
        # Risk-specific recommendations
        if risk_level == "High Risk":
            recommendations.append("🚨 Schedule immediate counselor meeting")
            recommendations.append("📋 Create detailed academic improvement plan")
        elif risk_level == "Medium Risk":
            recommendations.append("👥 Join peer study groups")
            recommendations.append("🎯 Set weekly academic goals")
        else:
            recommendations.append("✅ Continue excellent academic performance")
            recommendations.append("🌟 Consider mentoring other students")
        
        return recommendations[:5]

# Initialize ML Predictor
ml_predictor = SETUMLPredictor()

# Database Functions
def get_db_connection():
    """Get database connection"""
    return sqlite3.connect(DATABASE_PATH)

def verify_database():
    """Verify database exists and has data"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM users")
        user_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM students")
        student_count = cursor.fetchone()[0]
        conn.close()
        
        logger.info(f"📊 Database verified: {user_count} users, {student_count} students")
        return user_count > 0 and student_count > 0
    except Exception as e:
        logger.error(f"❌ Database verification error: {str(e)}")
        return False

# Authentication Functions
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        token = credentials.credentials
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        role: str = payload.get("role")
        student_id: str = payload.get("student_id")
        if email is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        return {"email": email, "role": role, "student_id": student_id}
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

def require_counselor(current_user: dict = Depends(verify_token)):
    if current_user["role"] != "counselor":
        raise HTTPException(status_code=403, detail="Counselor access required")
    return current_user

# API Endpoints

@app.on_event("startup")
async def startup_event():
    """Initialize system on startup"""
    logger.info("🚀 Starting SETU CSV System...")
    
    if not verify_database():
        logger.warning("⚠️ Database not found or empty. Please run csv_credential_system.py first!")
    else:
        logger.info("✅ Database verified and ready")
    
    logger.info("🎉 SETU CSV System started successfully!")

@app.get("/")
async def root():
    """Root endpoint with system information"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT COUNT(*) FROM users")
        total_users = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM students")
        total_students = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM users WHERE role = 'counselor'")
        total_counselors = cursor.fetchone()[0]
    except:
        total_users = total_students = total_counselors = 0
    
    conn.close()
    
    return {
        "message": "SETU System - CSV Based with Generated Credentials",
        "version": "2.0.0",
        "status": "active",
        "data_source": "Dataset.csv",
        "statistics": {
            "total_users": total_users,
            "total_students": total_students,
            "total_counselors": total_counselors
        },
        "features": [
            "CSV-based student data",
            "Generated email/password authentication",
            "ML-based risk prediction",
            "Personalized recommendations",
            "Dashboard analytics"
        ],
        "ml_model": {
            "available": ml_predictor.model is not None,
            "type": ml_predictor.metadata.get("model_name") if ml_predictor.metadata else "Fallback Rules",
            "accuracy": ml_predictor.metadata.get("accuracy") if ml_predictor.metadata else "N/A"
        },
        "authentication": {
            "counselor_login": "counselor@setu.edu / counselor123",
            "student_login": "Check student_credentials.json file"
        }
    }

@app.post("/login", response_model=Token)
async def login(user: UserLogin):
    """Login user with email and password"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Get user from database
        cursor.execute("""
            SELECT u.email, u.password_hash, u.role, u.student_id, u.full_name,
                   s.grades_cgpa, s.attendance_pct, s.course
            FROM users u 
            LEFT JOIN students s ON u.student_id = s.student_id 
            WHERE u.email = ?
        """, (user.email,))
        result = cursor.fetchone()
        conn.close()
        
        if not result:
            raise HTTPException(status_code=401, detail="Invalid credentials")
        
        email, password_hash, role, student_id, full_name, cgpa, attendance, course = result
        
        # Verify password
        if not bcrypt.checkpw(user.password.encode('utf-8'), password_hash.encode('utf-8')):
            raise HTTPException(status_code=401, detail="Invalid credentials")
        
        # Create access token
        access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = create_access_token(
            data={"sub": email, "role": role, "student_id": student_id}, 
            expires_delta=access_token_expires
        )
        
        # User info
        user_info = {
            "email": email,
            "role": role,
            "student_id": student_id,
            "full_name": full_name,
            "course": course,
            "cgpa": cgpa,
            "attendance": attendance
        }
        
        logger.info(f"✅ User logged in: {email} ({role})")
        return {
            "access_token": access_token, 
            "token_type": "bearer",
            "user_info": user_info
        }
        
    except Exception as e:
        logger.error(f"❌ Login error: {str(e)}")
        raise HTTPException(status_code=500, detail="Login failed")

@app.get("/profile")
async def get_profile(current_user: dict = Depends(verify_token)):
    """Get current user profile"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        if current_user["role"] == "student":
            cursor.execute("""
                SELECT s.student_id, s.student_name, s.email, s.course, s.enrollment_year,
                       s.grades_cgpa, s.attendance_pct, s.current_year_sem
                FROM students s WHERE s.student_id = ?
            """, (current_user["student_id"],))
            result = cursor.fetchone()
            
            if result:
                return {
                    "role": "student",
                    "student_id": result[0],
                    "name": result[1],
                    "email": result[2],
                    "course": result[3],
                    "enrollment_year": result[4],
                    "cgpa": result[5],
                    "attendance": result[6],
                    "current_semester": result[7]
                }
        else:
            return {
                "role": "counselor",
                "email": current_user["email"],
                "student_id": current_user["student_id"]
            }
        
        conn.close()
        
    except Exception as e:
        logger.error(f"❌ Profile error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get profile")

@app.get("/students")
async def get_all_students(current_user: dict = Depends(require_counselor)):
    """Get all students (counselor only)"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT student_id, student_name, email, course, enrollment_year,
                   grades_cgpa, attendance_pct, current_year_sem
            FROM students ORDER BY student_name
        """)
        
        students = []
        for row in cursor.fetchall():
            students.append({
                "student_id": row[0],
                "name": row[1],
                "email": row[2],
                "course": row[3],
                "enrollment_year": row[4],
                "cgpa": row[5],
                "attendance": row[6],
                "semester": row[7]
            })
        
        conn.close()
        logger.info(f"📊 Retrieved {len(students)} students")
        return {"students": students, "total": len(students)}
        
    except Exception as e:
        logger.error(f"❌ Error retrieving students: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to retrieve students")

@app.get("/students/{student_id}")
async def get_student(student_id: str, current_user: dict = Depends(verify_token)):
    """Get specific student data"""
    try:
        # Check authorization
        if current_user["role"] != "counselor" and current_user["student_id"] != student_id:
            raise HTTPException(status_code=403, detail="Access denied")
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM students WHERE student_id = ?", (student_id,))
        row = cursor.fetchone()
        
        if not row:
            raise HTTPException(status_code=404, detail="Student not found")
        
        # Convert to dictionary
        columns = [desc[0] for desc in cursor.description]
        student_data = dict(zip(columns, row))
        
        conn.close()
        logger.info(f"📊 Retrieved student data: {student_id}")
        return student_data
        
    except Exception as e:
        logger.error(f"❌ Error retrieving student: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to retrieve student")

@app.post("/students/{student_id}/predict", response_model=RiskPrediction)
async def predict_student_risk(student_id: str, current_user: dict = Depends(verify_token)):
    """Predict dropout risk for a student"""
    try:
        # Check authorization
        if current_user["role"] != "counselor" and current_user["student_id"] != student_id:
            raise HTTPException(status_code=403, detail="Access denied")
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM students WHERE student_id = ?", (student_id,))
        row = cursor.fetchone()
        
        if not row:
            raise HTTPException(status_code=404, detail="Student not found")
        
        # Convert to dictionary
        columns = [desc[0] for desc in cursor.description]
        student_data = dict(zip(columns, row))
        
        # Make prediction
        prediction_result = ml_predictor.predict_student_risk(student_data)
        prediction_result["student_id"] = student_id
        
        # Save prediction to database
        cursor.execute('''
            INSERT INTO predictions (student_id, risk_level, confidence, recommendations)
            VALUES (?, ?, ?, ?)
        ''', (
            student_id,
            prediction_result["risk_level"],
            prediction_result["confidence"],
            json.dumps(prediction_result["recommendations"])
        ))
        conn.commit()
        conn.close()
        
        logger.info(f"🔮 Prediction made for {student_id}: {prediction_result['risk_level']}")
        return prediction_result
        
    except Exception as e:
        logger.error(f"❌ Error making prediction: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to make prediction")

@app.get("/students/{student_id}/predictions")
async def get_student_predictions(student_id: str, current_user: dict = Depends(verify_token)):
    """Get prediction history for a student"""
    try:
        # Check authorization
        if current_user["role"] != "counselor" and current_user["student_id"] != student_id:
            raise HTTPException(status_code=403, detail="Access denied")
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT risk_level, confidence, recommendations, created_at
            FROM predictions WHERE student_id = ?
            ORDER BY created_at DESC
        ''', (student_id,))
        
        predictions = []
        for row in cursor.fetchall():
            predictions.append({
                "risk_level": row[0],
                "confidence": row[1],
                "recommendations": json.loads(row[2]) if row[2] else [],
                "timestamp": row[3]
            })
        
        conn.close()
        return {"predictions": predictions, "total": len(predictions)}
        
    except Exception as e:
        logger.error(f"❌ Error retrieving predictions: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to retrieve predictions")

@app.get("/dashboard/stats")
async def get_dashboard_stats(current_user: dict = Depends(require_counselor)):
    """Get dashboard statistics (counselor only)"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Total students
        cursor.execute("SELECT COUNT(*) FROM students")
        total_students = cursor.fetchone()[0]
        
        # Risk distribution from recent predictions
        cursor.execute('''
            SELECT risk_level, COUNT(*) 
            FROM predictions 
            WHERE created_at >= datetime('now', '-30 days')
            GROUP BY risk_level
        ''')
        risk_distribution = dict(cursor.fetchall())
        
        # Average CGPA
        cursor.execute("SELECT AVG(grades_cgpa) FROM students WHERE grades_cgpa > 0")
        avg_cgpa = cursor.fetchone()[0] or 0
        
        # Average attendance
        cursor.execute("SELECT AVG(attendance_pct) FROM students WHERE attendance_pct > 0")
        avg_attendance = cursor.fetchone()[0] or 0
        
        # Course distribution
        cursor.execute("SELECT course, COUNT(*) FROM students GROUP BY course")
        course_distribution = dict(cursor.fetchall())
        
        conn.close()
        
        stats = {
            "total_students": total_students,
            "risk_distribution": risk_distribution,
            "avg_cgpa": round(avg_cgpa, 2),
            "avg_attendance": round(avg_attendance, 2),
            "course_distribution": course_distribution,
            "ml_model_accuracy": ml_predictor.metadata.get("accuracy", 0) if ml_predictor.metadata else 0,
            "data_source": "Dataset.csv"
        }
        
        logger.info("📊 Dashboard stats retrieved")
        return stats
        
    except Exception as e:
        logger.error(f"❌ Error retrieving dashboard stats: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to retrieve dashboard stats")

@app.get("/credentials/sample")
async def get_sample_credentials(current_user: dict = Depends(require_counselor)):
    """Get sample student credentials (counselor only)"""
    try:
        if os.path.exists(CREDENTIALS_FILE):
            with open(CREDENTIALS_FILE, 'r') as f:
                all_credentials = json.load(f)
            
            # Return first 20 credentials as sample
            sample_credentials = all_credentials[:20]
            
            return {
                "sample_credentials": sample_credentials,
                "total_credentials": len(all_credentials),
                "counselor_login": {
                    "email": "counselor@setu.edu",
                    "password": "counselor123"
                }
            }
        else:
            raise HTTPException(status_code=404, detail="Credentials file not found")
            
    except Exception as e:
        logger.error(f"❌ Error retrieving credentials: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to retrieve credentials")

if __name__ == "__main__":
    import uvicorn
    logger.info("🚀 Starting SETU CSV System...")
    uvicorn.run(app, host="0.0.0.0", port=8000)