from fastapi import FastAPI, HTTPException, BackgroundTasks, Depends
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Union
import logging
import asyncio
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
import os
from dotenv import load_dotenv

# Import local modules
from schemas import (
    StudentDataSchema, PredictionResponse, PredictionRequest, BatchPredictionRequest,
    StudentTimeline, CounselorDashboardData, SystemHealthResponse, InterventionResponse,
    FeatureImportanceResponse, ModelTrainingResponse, NudgeResponse, RiskAssessmentResponse,
    DashboardStats, StudentProfile, TrainRequest, PredictRequest
)
from ml import train_and_save, predict_dropout, get_feature_importance, model_health_check, load_table_as_df, predict_from_features
from supabase_client import supabase

# Import authentication system
from simple_auth import auth_manager, UserRegistration, UserLogin, AuthResponse, get_current_user, get_current_student

load_dotenv()
TABLE_NAME = os.getenv("TABLE_NAME", "dataset")
TARGET_COLUMN = os.getenv("TARGET_COLUMN", "target")

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# FastAPI app initialization
app = FastAPI(
    title="SETU - AI-Powered Student Dropout Prediction System",
    description="Advanced AI system for predicting student dropout risks with comprehensive counseling and intervention capabilities",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Enable CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/", response_class=HTMLResponse)
async def root():
    """Enhanced welcome page with system overview"""
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>SETU - AI-Powered Student Dropout Prediction System</title>
        <style>
            body { 
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                max-width: 1200px; margin: 0 auto; padding: 20px; 
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white; min-height: 100vh;
            }
            .container { 
                background: rgba(255,255,255,0.1); 
                padding: 30px; border-radius: 15px; 
                backdrop-filter: blur(10px);
                box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.37);
            }
            h1 { text-align: center; margin-bottom: 30px; font-size: 2.5em; }
            .feature-grid { 
                display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); 
                gap: 20px; margin: 30px 0; 
            }
            .feature-card { 
                background: rgba(255,255,255,0.1); padding: 20px; 
                border-radius: 10px; border: 1px solid rgba(255,255,255,0.2);
            }
            .endpoint-list { 
                background: rgba(255,255,255,0.1); padding: 20px; 
                border-radius: 10px; margin: 20px 0;
            }
            .endpoint { 
                margin: 10px 0; padding: 10px; 
                background: rgba(255,255,255,0.1); border-radius: 5px;
            }
            a { color: #ffeb3b; text-decoration: none; }
            a:hover { text-decoration: underline; }
            .stats { display: flex; justify-content: space-around; margin: 20px 0; }
            .stat { text-align: center; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🎓 SETU System</h1>
            <p style="text-align: center; font-size: 1.2em; margin-bottom: 30px;">
                <strong>S</strong>tudent <strong>E</strong>ngagement & <strong>T</strong>imely <strong>U</strong>pliftment
                <br><em>AI-Based Dropout Prediction & Counseling System</em>
            </p>
            
            <div class="stats">
                <div class="stat">
                    <h3>🧠 AI Models</h3>
                    <p>LSTM + Random Forest</p>
                </div>
                <div class="stat">
                    <h3>📊 Features</h3>
                    <p>36-Column Analysis</p>
                </div>
                <div class="stat">
                    <h3>🤖 Chatbot</h3>
                    <p>Rasa-Powered "Dost"</p>
                </div>
            </div>
            
            <div class="feature-grid">
                <div class="feature-card">
                    <h3>🔮 Predictive Analytics</h3>
                    <p>Advanced LSTM model with attention mechanism for accurate dropout prediction using comprehensive student data analysis.</p>
                </div>
                <div class="feature-card">
                    <h3>📈 Student Timeline</h3>
                    <p>Visual timeline tracking academic progress, risk factors, and intervention history for personalized support.</p>
                </div>
                <div class="feature-card">
                    <h3>💬 AI Counselor "Dost"</h3>
                    <p>24/7 conversational AI providing emotional support, academic guidance, and crisis intervention.</p>
                </div>
                <div class="feature-card">
                    <h3>🎯 Smart Nudges</h3>
                    <p>Proactive intervention system with personalized notifications and engagement strategies.</p>
                </div>
            </div>
            
            <div class="endpoint-list">
                <h3>📋 Available API Endpoints:</h3>
                <div class="endpoint"><strong>GET /</strong> - System overview (this page)</div>
                <div class="endpoint"><strong>GET /health</strong> - System health check</div>
                <div class="endpoint"><strong>POST /predict</strong> - Single student dropout prediction</div>
                <div class="endpoint"><strong>POST /predict/batch</strong> - Batch predictions</div>
                <div class="endpoint"><strong>POST /train</strong> - Train AI models</div>
                <div class="endpoint"><strong>GET /student/timeline/{student_id}</strong> - Student timeline</div>
                <div class="endpoint"><strong>GET /dashboard/counselor</strong> - Counselor dashboard data</div>
                <div class="endpoint"><strong>POST /interventions</strong> - Record interventions</div>
                <div class="endpoint"><strong>GET /nudges/{student_id}</strong> - Generate smart nudges</div>
                <div class="endpoint"><strong>GET /feature-importance</strong> - Model insights</div>
                <div class="endpoint"><strong>GET /columns</strong> - Get data columns (legacy)</div>
                <div class="endpoint"><strong>GET /data</strong> - List data (legacy)</div>
            </div>
            
            <p style="text-align: center; margin-top: 30px;">
                <a href="/docs">📖 Interactive API Documentation</a> | 
                <a href="/redoc">📋 Detailed API Reference</a>
            </p>
            
            <div style="text-align: center; margin-top: 30px; font-size: 0.9em; opacity: 0.8;">
                <p>🏆 Smart India Hackathon Project | Built with FastAPI, PyTorch, and Rasa</p>
                <p>Empowering education through AI-driven insights and personalized support</p>
            </div>
        </div>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)

# ===============================
# AUTHENTICATION ENDPOINTS
# ===============================

@app.post("/auth/register", response_model=dict, tags=["Authentication"])
def register_student(registration: UserRegistration):
    """Register a new student account"""
    return auth_manager.register_student(registration)

@app.post("/auth/login", response_model=AuthResponse, tags=["Authentication"])
def login_student(login: UserLogin):
    """Login with email and password"""
    return auth_manager.login_student(login)

@app.get("/auth/profile", tags=["Authentication"])
def get_profile(current_user: dict = Depends(get_current_user)):
    """Get current user profile (requires authentication)"""
    return {"user": current_user}

@app.put("/auth/profile", tags=["Authentication"])
def update_profile(
    update_data: dict,
    current_user: dict = Depends(get_current_student)
):
    """Update student profile data"""
    return auth_manager.update_student_data(current_user['id'], update_data)

# ===============================
# STUDENT FEATURES (Authentication Required)
# ===============================

@app.get("/student/dashboard", tags=["Student Dashboard"])
def get_student_dashboard(current_user: dict = Depends(get_current_student)):
    """Get personalized student dashboard"""
    try:
        # Get student's prediction history and risk analysis
        student_data = {
            "student_info": current_user,
            "risk_level": current_user.get('current_risk_level', 'low'),
            "predictions_count": current_user.get('predictions_count', 0),
            "last_assessment": current_user.get('last_assessment_date'),
            "recommendations": []
        }
        
        # Add recommendations based on risk level
        risk_level = current_user.get('current_risk_level', 'low')
        if risk_level == 'high':
            student_data["recommendations"] = [
                "Schedule a meeting with your academic advisor",
                "Join study groups for challenging subjects",
                "Utilize campus tutoring resources"
            ]
        elif risk_level == 'medium':
            student_data["recommendations"] = [
                "Monitor your attendance closely",
                "Complete assignments on time",
                "Seek help for difficult topics early"
            ]
        else:
            student_data["recommendations"] = [
                "Keep up the excellent work!",
                "Consider helping classmates who are struggling",
                "Explore advanced coursework opportunities"
            ]
        
        return student_data
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Dashboard error: {str(e)}")

@app.post("/student/predict-my-risk", tags=["Student Predictions"])
def predict_my_risk(current_user: dict = Depends(get_current_student)):
    """Get dropout risk prediction for current student"""
    try:
        # Extract features from current user data for prediction
        student_features = {
            'age': current_user.get('age', 20),
            'gender': current_user.get('gender', 'M'),
            'course': current_user.get('course', 'Computer Science'),
            'year_of_study': current_user.get('year_of_study', 2),
            'previous_marks': current_user.get('previous_marks', 75.0),
            # Add other features as needed
        }
        
        # Make prediction (you may need to adapt this based on your model)
        prediction_result = predict_from_features(student_features)
        
        # Update student's risk level in database
        risk_level = 'high' if prediction_result > 0.7 else 'medium' if prediction_result > 0.3 else 'low'
        
        auth_manager.update_student_data(current_user['id'], {
            'current_risk_level': risk_level,
            'last_assessment_date': datetime.now().isoformat(),
            'predictions_count': current_user.get('predictions_count', 0) + 1
        })
        
        return {
            "student_id": current_user['id'],
            "risk_score": float(prediction_result),
            "risk_level": risk_level,
            "assessment_date": datetime.now().isoformat(),
            "recommendations": get_recommendations_for_risk_level(risk_level)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")

def get_recommendations_for_risk_level(risk_level: str) -> List[str]:
    """Get recommendations based on risk level"""
    recommendations = {
        'low': [
            "Excellent! Keep maintaining your current study habits",
            "Consider mentoring other students",
            "Explore advanced learning opportunities"
        ],
        'medium': [
            "Focus on improving attendance and participation",
            "Seek additional academic support if needed",
            "Create a structured study schedule"
        ],
        'high': [
            "Schedule immediate meeting with academic counselor",
            "Join study groups and tutoring sessions",
            "Address any personal challenges affecting studies"
        ]
    }
    return recommendations.get(risk_level, [])

# Legacy endpoints (backwards compatibility)
@app.get("/columns")
def get_columns():
    """Get expected data columns (legacy endpoint)"""
    df = load_table_as_df(limit=1)
    return {"columns": list(df.columns)}

@app.get("/data")
def list_data(limit: int = 50):
    """List data (legacy endpoint)"""
    df = load_table_as_df(limit=limit)
    return {"rows": df.to_dict(orient="records")}

@app.get("/data/{row_id}")
def get_row(row_id: int):
    """Get specific row (legacy endpoint)"""
    df = load_table_as_df()
    if "student_id" in df.columns:
        row = df[df["student_id"] == row_id]
        if row.empty:
            raise HTTPException(status_code=404, detail="Row not found")
        return {"row": row.iloc[0].to_dict()}
    else:
        try:
            return {"row": df.iloc[row_id].to_dict()}
        except Exception:
            raise HTTPException(status_code=404, detail="Row not found")

@app.post("/train")
def train_model_legacy(req: TrainRequest = None):
    """Train model (legacy and new endpoint)"""
    req = req or TrainRequest()
    try:
        if hasattr(req, 'epochs'):
            # New training with LSTM
            result = train_and_save(
                test_size=req.test_size, 
                random_state=req.random_state,
                epochs=getattr(req, 'epochs', 50),
                batch_size=getattr(req, 'batch_size', 32)
            )
        else:
            # Legacy training
            result = train_and_save(test_size=req.test_size, random_state=req.random_state)
        return {"status": "trained", "details": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/predict")
def predict_legacy(req: PredictRequest):
    """Predict (legacy endpoint with fallback to new prediction)"""
    if req.id is None and req.features is None:
        raise HTTPException(status_code=400, detail="Provide either id or features.")
    
    df = load_table_as_df()
    if req.id is not None:
        if "student_id" in df.columns:
            row = df[df["student_id"] == req.id]
            if row.empty:
                raise HTTPException(status_code=404, detail="Row not found")
            features = row.drop(columns=[TARGET_COLUMN], errors="ignore").iloc[0].to_dict()
        else:
            features = df.drop(columns=[TARGET_COLUMN], errors="ignore").iloc[req.id].to_dict()
    else:
        features = req.features
    
    try:
        # Try new prediction method first
        try:
            result = predict_dropout(features)
            # Convert to legacy format
            return {
                "probability": result["dropout_probability"],
                "predicted": 1 if result["dropout_probability"] > 0.5 else 0,
                "risk_level": result["risk_level"],
                "model_used": result["model_used"]
            }
        except:
            # Fallback to old method
            return predict_from_features(features)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Model not trained yet. Call /train first.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health", response_model=SystemHealthResponse)
async def health_check():
    """Comprehensive system health check"""
    try:
        # Check model health
        model_status = model_health_check()
        
        # Check database connection
        db_status = True
        try:
            test_query = supabase.table("dataset").select("count").limit(1).execute()
            db_status = True
        except Exception as e:
            logger.error(f"Database health check failed: {e}")
            db_status = False
        
        # Overall system status
        overall_status = "healthy" if (
            model_status["lstm_model_loaded"] or model_status["fallback_model_loaded"]
        ) and db_status else "unhealthy"
        
        return SystemHealthResponse(
            status=overall_status,
            model_status=model_status,
            database_connected=db_status,
            timestamp=datetime.now(),
            version="2.0.0"
        )
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(status_code=500, detail=f"Health check failed: {str(e)}")

@app.post("/predict/single", response_model=PredictionResponse)
async def predict_single_student(request: PredictionRequest):
    """Predict dropout probability for a single student"""
    try:
        # Convert request to dictionary for ML function
        student_data = request.student_data.dict()
        
        # Get prediction
        prediction = predict_dropout(student_data, use_lstm=request.use_lstm)
        
        # Create comprehensive response
        response = PredictionResponse(
            student_id=request.student_id,
            dropout_probability=prediction["dropout_probability"],
            risk_level=prediction["risk_level"],
            confidence=prediction["confidence"],
            model_used=prediction["model_used"],
            factors=_analyze_risk_factors(student_data, prediction),
            recommendations=_generate_recommendations(prediction["risk_level"]),
            prediction_timestamp=datetime.now()
        )
        
        # Log prediction
        logger.info(f"Prediction for student {request.student_id}: {prediction['risk_level']} risk ({prediction['dropout_probability']:.3f})")
        
        return response
        
    except Exception as e:
        logger.error(f"Prediction failed: {e}")
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")

@app.post("/predict/batch")
async def predict_batch_students(request: BatchPredictionRequest):
    """Batch prediction for multiple students"""
    try:
        results = []
        
        for student_data in request.students:
            try:
                # Convert to dictionary for ML function
                data_dict = student_data.student_data.dict()
                
                # Get prediction
                prediction = predict_dropout(data_dict, use_lstm=request.use_lstm)
                
                # Create response
                result = PredictionResponse(
                    student_id=student_data.student_id,
                    dropout_probability=prediction["dropout_probability"],
                    risk_level=prediction["risk_level"],
                    confidence=prediction["confidence"],
                    model_used=prediction["model_used"],
                    factors=_analyze_risk_factors(data_dict, prediction),
                    recommendations=_generate_recommendations(prediction["risk_level"]),
                    prediction_timestamp=datetime.now()
                )
                results.append(result)
                
            except Exception as e:
                logger.warning(f"Failed to predict for student {student_data.student_id}: {e}")
                # Add error result
                error_result = PredictionResponse(
                    student_id=student_data.student_id,
                    dropout_probability=0.5,
                    risk_level="unknown",
                    confidence=0.0,
                    model_used="error",
                    factors=[],
                    recommendations=[],
                    prediction_timestamp=datetime.now(),
                    error=str(e)
                )
                results.append(error_result)
        
        # Summary statistics
        summary = {
            "total_predictions": len(results),
            "high_risk_count": len([r for r in results if r.risk_level in ["critical", "high"]]),
            "successful_predictions": len([r for r in results if r.risk_level != "unknown"]),
            "batch_timestamp": datetime.now()
        }
        
        return {"predictions": results, "summary": summary}
        
    except Exception as e:
        logger.error(f"Batch prediction failed: {e}")
        raise HTTPException(status_code=500, detail=f"Batch prediction failed: {str(e)}")

# Helper functions
def _analyze_risk_factors(student_data: Dict, prediction: Dict) -> List[str]:
    """Analyze key risk factors contributing to prediction"""
    factors = []
    
    # Academic performance factors
    if student_data.get("curricular_units_1st_sem_grade", 0) < 10:
        factors.append("Poor 1st semester performance")
    if student_data.get("curricular_units_2nd_sem_grade", 0) < 10:
        factors.append("Poor 2nd semester performance")
    
    # Economic factors
    if student_data.get("scholarship_holder", 0) == 0 and student_data.get("tuition_fees_up_to_date", 0) == 0:
        factors.append("Financial difficulties")
    
    # Demographic factors
    if student_data.get("age_at_enrollment", 25) > 25:
        factors.append("Non-traditional age student")
    
    # Add more sophisticated factor analysis here
    return factors[:5]  # Return top 5 factors

def _generate_recommendations(risk_level: str) -> List[str]:
    """Generate recommendations based on risk level"""
    recommendations = {
        "critical": [
            "Immediate counselor intervention required",
            "Schedule emergency academic support session",
            "Contact family/guardian",
            "Develop intensive remediation plan",
            "Consider temporary course load reduction"
        ],
        "high": [
            "Schedule counseling session within 48 hours",
            "Assign academic mentor",
            "Enroll in study skills workshop",
            "Monitor weekly progress",
            "Provide financial aid counseling if needed"
        ],
        "medium": [
            "Monthly check-in with advisor",
            "Recommend peer study groups",
            "Provide time management resources",
            "Monitor academic progress"
        ],
        "low": [
            "Continue regular academic support",
            "Encourage participation in extracurricular activities",
            "Provide career guidance resources"
        ]
    }
    return recommendations.get(risk_level, ["Continue monitoring"])

@app.get("/student/timeline/{student_id}", response_model=StudentTimeline)
async def get_student_timeline(student_id: str):
    """Get comprehensive student timeline with risk progression"""
    try:
        # In a real implementation, this would fetch from database
        # For now, we'll create a mock timeline
        timeline = _generate_student_timeline(student_id)
        return timeline
        
    except Exception as e:
        logger.error(f"Timeline generation failed: {e}")
        raise HTTPException(status_code=404, detail=f"Student timeline not found: {str(e)}")

@app.get("/dashboard/counselor", response_model=CounselorDashboardData)
async def get_counselor_dashboard():
    """Get comprehensive counselor dashboard data"""
    try:
        # Generate dashboard data (mock implementation)
        dashboard_data = _generate_counselor_dashboard()
        return dashboard_data
        
    except Exception as e:
        logger.error(f"Dashboard generation failed: {e}")
        raise HTTPException(status_code=500, detail=f"Dashboard generation failed: {str(e)}")

@app.post("/interventions")
async def record_intervention(intervention: InterventionResponse):
    """Record counselor intervention"""
    try:
        # In production, save to database
        logger.info(f"Recording intervention for student {intervention.student_id}")
        
        # Mock save operation
        return {
            "success": True,
            "message": "Intervention recorded successfully",
            "intervention_id": f"INT_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "timestamp": datetime.now()
        }
        
    except Exception as e:
        logger.error(f"Intervention recording failed: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to record intervention: {str(e)}")

@app.get("/nudges/{student_id}", response_model=NudgeResponse)
async def generate_nudges(student_id: str, risk_level: Optional[str] = None):
    """Generate personalized nudges for student"""
    try:
        nudges = _generate_personalized_nudges(student_id, risk_level)
        return nudges
        
    except Exception as e:
        logger.error(f"Nudge generation failed: {e}")
        raise HTTPException(status_code=500, detail=f"Nudge generation failed: {str(e)}")

@app.get("/feature-importance", response_model=FeatureImportanceResponse)
async def get_model_feature_importance():
    """Get feature importance from trained models"""
    try:
        importance = get_feature_importance()
        
        if not importance:
            return FeatureImportanceResponse(
                feature_importance={},
                message="No trained models available for feature importance analysis",
                timestamp=datetime.now()
            )
        
        return FeatureImportanceResponse(
            feature_importance=importance,
            top_features=list(importance.keys())[:10],
            message="Feature importance retrieved successfully",
            timestamp=datetime.now()
        )
        
    except Exception as e:
        logger.error(f"Feature importance failed: {e}")
        raise HTTPException(status_code=500, detail=f"Feature importance failed: {str(e)}")

@app.get("/risk-assessment/{student_id}", response_model=RiskAssessmentResponse)
async def comprehensive_risk_assessment(student_id: str):
    """Comprehensive risk assessment with detailed analysis"""
    try:
        assessment = _generate_risk_assessment(student_id)
        return assessment
        
    except Exception as e:
        logger.error(f"Risk assessment failed: {e}")
        raise HTTPException(status_code=500, detail=f"Risk assessment failed: {str(e)}")

def _generate_student_timeline(student_id: str) -> StudentTimeline:
    """Generate mock student timeline (replace with database query)"""
    # Mock timeline data
    return StudentTimeline(
        student_id=student_id,
        enrollment_date=datetime.now() - timedelta(days=365),
        timeline_events=[
            {
                "date": datetime.now() - timedelta(days=300),
                "event_type": "enrollment",
                "description": "Student enrolled in program",
                "risk_score": 0.3
            },
            {
                "date": datetime.now() - timedelta(days=200),
                "event_type": "academic",
                "description": "First semester grades below average",
                "risk_score": 0.6
            },
            {
                "date": datetime.now() - timedelta(days=100),
                "event_type": "intervention",
                "description": "Academic counseling session",
                "risk_score": 0.5
            }
        ],
        current_risk_score=0.4,
        risk_trend="decreasing",
        interventions_count=2,
        last_updated=datetime.now()
    )

def _generate_counselor_dashboard() -> CounselorDashboardData:
    """Generate mock counselor dashboard data"""
    return CounselorDashboardData(
        total_students=450,
        high_risk_students=23,
        critical_risk_students=5,
        recent_interventions=8,
        pending_reviews=12,
        stats=DashboardStats(
            predictions_today=45,
            accuracy_rate=0.87,
            interventions_this_week=15,
            success_rate=0.73
        ),
        high_risk_profiles=[
            StudentProfile(
                student_id="STU001",
                name="Student A",
                risk_score=0.85,
                last_interaction=datetime.now() - timedelta(days=2),
                status="needs_immediate_attention"
            )
        ],
        timestamp=datetime.now()
    )

def _generate_personalized_nudges(student_id: str, risk_level: Optional[str]) -> NudgeResponse:
    """Generate personalized nudges based on student profile"""
    risk_level = risk_level or "medium"
    
    nudge_templates = {
        "critical": [
            "Hi! I noticed you might need some extra support. Your counselor is available today - would you like to schedule a chat?",
            "Remember, everyone learns differently. Let's find the study approach that works best for you! 📚"
        ],
        "high": [
            "You're doing great, but I think you could benefit from some study tips! Check out our resources.",
            "Your next assignment is due soon. Need help organizing your schedule? I'm here to help! ⏰"
        ],
        "medium": [
            "Great progress this week! Keep up the momentum with your studies. 🌟",
            "Have you tried joining a study group? It's a great way to stay motivated!"
        ],
        "low": [
            "You're on the right track! Consider exploring some advanced topics in your field.",
            "Your academic performance is solid! Maybe it's time to think about internship opportunities? 🚀"
        ]
    }
    
    import random
    selected_nudges = random.sample(nudge_templates[risk_level], min(2, len(nudge_templates[risk_level])))
    
    return NudgeResponse(
        student_id=student_id,
        nudges=selected_nudges,
        urgency_level=risk_level,
        delivery_time=datetime.now() + timedelta(hours=2),
        personalized_factors=["academic_performance", "engagement_level"],
        timestamp=datetime.now()
    )

def _generate_risk_assessment(student_id: str) -> RiskAssessmentResponse:
    """Generate comprehensive risk assessment"""
    return RiskAssessmentResponse(
        student_id=student_id,
        overall_risk_score=0.65,
        risk_category="medium",
        contributing_factors=[
            {"factor": "Academic Performance", "weight": 0.35, "score": 0.7},
            {"factor": "Financial Status", "weight": 0.25, "score": 0.6},
            {"factor": "Social Integration", "weight": 0.20, "score": 0.5},
            {"factor": "Mental Health", "weight": 0.20, "score": 0.8}
        ],
        protective_factors=["Strong family support", "Regular class attendance"],
        intervention_history=2,
        predicted_outcome="at_risk",
        confidence_interval={"lower": 0.55, "upper": 0.75},
        assessment_timestamp=datetime.now()
    )
