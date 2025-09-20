from pydantic import BaseModel, Field, EmailStr
from typing import Optional, Dict, Any, List
from enum import Enum
from datetime import datetime

class UserRole(str, Enum):
    STUDENT = "student"
    COUNSELOR = "counselor"
    ADMIN = "admin"

class StudentOutcome(str, Enum):
    DROPOUT = "Dropout"
    GRADUATE = "Graduate"
    ENROLLED = "Enrolled"

class RiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class SurveyType(str, Enum):
    WEEKLY_CHECKIN = "weekly_checkin"
    ACADEMIC_ASSESSMENT = "academic_assessment"
    MENTAL_HEALTH = "mental_health"
    FINANCIAL_STATUS = "financial_status"
    SOCIAL_ENGAGEMENT = "social_engagement"
    STRESS_EVALUATION = "stress_evaluation"

class NotificationPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"

# Original AI Prediction Schemas (for backward compatibility)
class StudentData(BaseModel):
    """Student data for AI prediction"""
    student_id: Optional[str] = Field(None, description="Student identifier")
    gender: str = Field(..., description="Student gender (M/F)")
    age: int = Field(..., description="Student age")
    scholarship: float = Field(..., description="Scholarship percentage (0-100)")
    work: int = Field(..., description="Working hours per week")
    activity: int = Field(..., description="Extracurricular activity participation (0-1)")
    partner: int = Field(..., description="Has partner (0-1)")
    salary: int = Field(..., description="Family salary level (1-5)")
    transport: int = Field(..., description="Transportation type (1-4)")
    accommodation: int = Field(..., description="Accommodation type (1-4)")
    mother_edu: int = Field(..., description="Mother's education level (1-5)")
    father_edu: int = Field(..., description="Father's education level (1-5)")
    siblings: int = Field(..., description="Number of siblings")
    parental_status: int = Field(..., description="Parental status (1-6)")
    mother_job: int = Field(..., description="Mother's job category (1-19)")
    father_job: int = Field(..., description="Father's job category (1-19)")
    weekly_study_hours: float = Field(..., description="Weekly study hours")
    reading: int = Field(..., description="Reading frequency (1-5)")
    notes: int = Field(..., description="Note-taking frequency (1-5)")
    listening_in_class: int = Field(..., description="Listening in class frequency (1-5)")
    discussion: int = Field(..., description="Class discussion participation (1-5)")
    flip_classroom: int = Field(..., description="Flipped classroom participation (1-5)")
    cumulative_grade: float = Field(..., description="Cumulative grade average")
    expected_cumulative_grade: float = Field(..., description="Expected grade average")
    course_id: int = Field(..., description="Course identifier")
    attendance: float = Field(..., description="Attendance percentage (0-1)")
    grade_1: Optional[float] = Field(None, description="First period grade")
    grade_2: Optional[float] = Field(None, description="Second period grade")
    grade_3: Optional[float] = Field(None, description="Third period grade")
    grade_4: Optional[float] = Field(None, description="Fourth period grade")
    grade_5: Optional[float] = Field(None, description="Fifth period grade")

class PredictionResult(BaseModel):
    """AI prediction result"""
    student_id: str = Field(..., description="Student identifier")
    predicted_outcome: StudentOutcome = Field(..., description="Predicted academic outcome")
    risk_level: RiskLevel = Field(..., description="Risk level classification")
    risk_score: float = Field(..., description="Risk score (0-1)", ge=0, le=1)
    confidence_score: float = Field(..., description="Prediction confidence (0-1)", ge=0, le=1)
    dropout_probability: float = Field(..., description="Dropout probability", ge=0, le=1)
    graduate_probability: float = Field(..., description="Graduation probability", ge=0, le=1)
    enrolled_probability: float = Field(..., description="Continued enrollment probability", ge=0, le=1)
    recommendations: List[str] = Field(default_factory=list, description="Personalized recommendations")
    prediction_date: datetime = Field(default_factory=datetime.utcnow, description="Prediction timestamp")
    model_version: str = Field(..., description="Model version used")

class BatchPredictionRequest(BaseModel):
    """Request for batch predictions"""
    students: List[StudentData] = Field(..., description="List of student data")
    include_recommendations: bool = Field(True, description="Include personalized recommendations")
    
class BatchPredictionResult(BaseModel):
    """Result of batch predictions"""
    predictions: List[PredictionResult] = Field(..., description="Individual predictions")
    total_students: int = Field(..., description="Total number of students processed")
    high_risk_count: int = Field(..., description="Number of high-risk students identified")
    processing_time: datetime = Field(default_factory=datetime.utcnow, description="Processing timestamp")
    summary_statistics: Optional[Dict[str, Any]] = Field(None, description="Summary statistics")

class ModelPerformance(BaseModel):
    """Model performance metrics"""
    accuracy: float = Field(..., description="Model accuracy", ge=0, le=1)
    precision: float = Field(..., description="Model precision", ge=0, le=1)
    recall: float = Field(..., description="Model recall", ge=0, le=1)
    f1_score: float = Field(..., description="F1 score", ge=0, le=1)
    training_samples: int = Field(..., description="Number of training samples")
    validation_samples: int = Field(..., description="Number of validation samples")
    feature_count: int = Field(..., description="Number of features used")
    model_version: str = Field(..., description="Model version")
    last_updated: datetime = Field(..., description="Last update timestamp")
    cross_validation_scores: List[float] = Field(default_factory=list, description="Cross-validation scores")

# User Authentication Schemas
class UserRegistration(BaseModel):
    """User registration schema"""
    email: EmailStr = Field(..., description="User email address")
    password: str = Field(..., min_length=8, description="Password (min 8 characters)")
    full_name: str = Field(..., description="User's full name")
    role: UserRole = Field(..., description="User role")
    phone: Optional[str] = Field(None, description="Phone number")
    
class StudentRegistration(UserRegistration):
    """Student-specific registration"""
    student_id: str = Field(..., description="Student ID")
    course: str = Field(..., description="Course/Program name")
    enrollment_year: int = Field(..., description="Year of enrollment")
    department: Optional[str] = Field(None, description="Department")
    year_of_study: Optional[int] = Field(None, description="Current year of study")
    
class CounselorRegistration(UserRegistration):
    """Counselor-specific registration"""
    employee_id: str = Field(..., description="Employee/Counselor ID")
    specialization: List[str] = Field(default_factory=list, description="Areas of specialization")
    department: Optional[str] = Field(None, description="Department")
    max_students: Optional[int] = Field(50, description="Maximum students to handle")

class UserLogin(BaseModel):
    """User login schema"""
    email: EmailStr = Field(..., description="User email")
    password: str = Field(..., description="User password")

class UserProfile(BaseModel):
    """User profile information"""
    id: int = Field(..., description="User ID")
    email: str = Field(..., description="Email address")
    full_name: str = Field(..., description="Full name")
    role: UserRole = Field(..., description="User role")
    is_active: bool = Field(True, description="Account status")
    created_at: datetime = Field(..., description="Account creation date")
    last_login: Optional[datetime] = Field(None, description="Last login timestamp")

class StudentProfile(UserProfile):
    """Extended student profile"""
    student_id: str = Field(..., description="Student ID")
    course: str = Field(..., description="Course name")
    enrollment_year: int = Field(..., description="Enrollment year")
    current_risk_level: Optional[RiskLevel] = Field(None, description="Current risk assessment")
    assigned_counselor: Optional[int] = Field(None, description="Assigned counselor ID")
    total_surveys_completed: int = Field(0, description="Total surveys completed")
    last_assessment_date: Optional[datetime] = Field(None, description="Last assessment date")

class CounselorProfile(UserProfile):
    """Extended counselor profile"""
    employee_id: str = Field(..., description="Employee ID")
    specialization: List[str] = Field(default_factory=list, description="Specialization areas")
    assigned_students: List[int] = Field(default_factory=list, description="Assigned student IDs")
    max_students: int = Field(50, description="Maximum student capacity")

# Survey and Assessment Schemas
class SurveyQuestion(BaseModel):
    """Individual survey question"""
    id: str = Field(..., description="Question ID")
    question_text: str = Field(..., description="Question text")
    question_type: str = Field(..., description="Question type (multiple_choice, scale, text)")
    options: Optional[List[str]] = Field(None, description="Options for multiple choice")
    scale_min: Optional[int] = Field(None, description="Minimum scale value")
    scale_max: Optional[int] = Field(None, description="Maximum scale value")
    required: bool = Field(True, description="Is question required")

class SurveyTemplate(BaseModel):
    """Survey template schema"""
    id: str = Field(..., description="Survey template ID")
    title: str = Field(..., description="Survey title")
    description: str = Field(..., description="Survey description")
    survey_type: SurveyType = Field(..., description="Type of survey")
    questions: List[SurveyQuestion] = Field(..., description="List of questions")
    estimated_time: int = Field(..., description="Estimated completion time in minutes")
    frequency: Optional[str] = Field(None, description="How often this survey should be taken")

class SurveyResponse(BaseModel):
    """Individual survey response"""
    question_id: str = Field(..., description="Question ID")
    answer: Any = Field(..., description="Answer value")
    confidence: Optional[float] = Field(None, description="Response confidence (0-1)")

class SurveySubmission(BaseModel):
    """Complete survey submission"""
    student_id: int = Field(..., description="Student ID")
    survey_template_id: str = Field(..., description="Survey template ID")
    responses: List[SurveyResponse] = Field(..., description="List of responses")
    submission_date: Optional[datetime] = Field(None, description="Submission timestamp")
    completion_time: Optional[int] = Field(None, description="Time taken in minutes")

class SurveyAnalysis(BaseModel):
    """Survey analysis results"""
    submission_id: int = Field(..., description="Submission ID")
    risk_indicators: Dict[str, float] = Field(..., description="Risk indicator scores")
    recommendations: List[str] = Field(..., description="Generated recommendations")
    priority_areas: List[str] = Field(..., description="Areas needing attention")
    follow_up_required: bool = Field(False, description="Whether follow-up is needed")
    counselor_alert: bool = Field(False, description="Whether to alert counselor")

# Dashboard and Tracking Schemas
class StudentDashboardData(BaseModel):
    """Student dashboard data"""
    profile: StudentProfile = Field(..., description="Student profile")
    current_risk_level: RiskLevel = Field(..., description="Current risk level")
    risk_trend: str = Field(..., description="Risk trend (improving/stable/declining)")
    pending_surveys: List[SurveyTemplate] = Field(..., description="Pending surveys")
    recent_assessments: List[Dict] = Field(..., description="Recent assessment results")
    recommendations: List[str] = Field(..., description="Current recommendations")
    progress_metrics: Dict[str, Any] = Field(..., description="Progress tracking metrics")
    upcoming_appointments: List[Dict] = Field(default_factory=list, description="Upcoming counselor meetings")

class CounselorDashboardData(BaseModel):
    """Enhanced counselor dashboard"""
    profile: CounselorProfile = Field(..., description="Counselor profile")
    assigned_students: List[StudentProfile] = Field(..., description="Assigned students")
    high_risk_students: List[StudentProfile] = Field(..., description="High-risk students")
    pending_reviews: List[Dict] = Field(..., description="Students needing review")
    recent_surveys: List[Dict] = Field(..., description="Recent survey submissions")
    success_metrics: Dict[str, Any] = Field(..., description="Success tracking metrics")
    upcoming_appointments: List[Dict] = Field(default_factory=list, description="Scheduled appointments")
    system_alerts: List[Dict] = Field(default_factory=list, description="System-generated alerts")

# Notification and Communication Schemas
class NotificationCreate(BaseModel):
    """Create new notification"""
    recipient_id: int = Field(..., description="Recipient user ID")
    title: str = Field(..., description="Notification title")
    message: str = Field(..., description="Notification message")
    priority: NotificationPriority = Field(NotificationPriority.MEDIUM, description="Priority level")
    notification_type: str = Field(..., description="Type of notification")
    action_required: bool = Field(False, description="Whether action is required")
    action_url: Optional[str] = Field(None, description="Action URL if applicable")

class Notification(BaseModel):
    """Notification schema"""
    id: int = Field(..., description="Notification ID")
    recipient_id: int = Field(..., description="Recipient ID")
    title: str = Field(..., description="Title")
    message: str = Field(..., description="Message")
    priority: NotificationPriority = Field(..., description="Priority")
    is_read: bool = Field(False, description="Read status")
    created_at: datetime = Field(..., description="Creation timestamp")
    read_at: Optional[datetime] = Field(None, description="Read timestamp")

class AppointmentRequest(BaseModel):
    """Appointment request schema"""
    student_id: int = Field(..., description="Student ID")
    counselor_id: int = Field(..., description="Counselor ID")
    preferred_date: datetime = Field(..., description="Preferred appointment date")
    reason: str = Field(..., description="Reason for appointment")
    urgency: NotificationPriority = Field(NotificationPriority.MEDIUM, description="Urgency level")
    notes: Optional[str] = Field(None, description="Additional notes")

class Appointment(BaseModel):
    """Appointment schema"""
    id: int = Field(..., description="Appointment ID")
    student_id: int = Field(..., description="Student ID")
    counselor_id: int = Field(..., description="Counselor ID")
    scheduled_date: datetime = Field(..., description="Scheduled date and time")
    status: str = Field(..., description="Appointment status")
    reason: str = Field(..., description="Reason for appointment")
    notes: Optional[str] = Field(None, description="Appointment notes")
    outcome: Optional[str] = Field(None, description="Appointment outcome")

class StudentDataSchema(BaseModel):
    """Real SETU student data schema matching the exact 30-column dataset structure"""
    
    # Student Identification
    student_id: str = Field(..., description="Unique student identifier")
    student_name: Optional[str] = Field(None, description="Student's full name")
    course: Optional[str] = Field(None, description="Course/program name")
    enrollment_year: Optional[int] = Field(None, description="Year of enrollment")
    current_year_sem: Optional[str] = Field(None, description="Current year and semester")
    
    # Academic Performance
    grades_cgpa: Optional[float] = Field(None, description="Cumulative Grade Point Average")
    attendance_pct: Optional[float] = Field(None, description="Attendance percentage")
    assignments_submitted: Optional[int] = Field(None, description="Number of assignments submitted")
    
    # Behavioral Indicators
    procrastination: Optional[str] = Field(None, description="Procrastination level (Low/Medium/High)")
    clubs: Optional[int] = Field(None, description="Number of clubs/organizations joined")
    library_visits: Optional[int] = Field(None, description="Library visits per month")
    digital_resources: Optional[str] = Field(None, description="Digital resource usage level")
    campus_events: Optional[int] = Field(None, description="Campus events attended")
    
    # Financial Status
    fee_status: Optional[str] = Field(None, description="Fee payment status (Paid/Pending/Overdue)")
    scholarship_applied: Optional[str] = Field(None, description="Scholarship application status (Yes/No)")
    financial_aid: Optional[str] = Field(None, description="Financial aid received (Yes/No)")
    financial_hardship: Optional[str] = Field(None, description="Financial hardship level (Low/Medium/High)")
    
    # Psychological & Social Factors
    stress_level: Optional[str] = Field(None, description="Student stress level (Low/Medium/High/Critical)")
    academic_motivation: Optional[str] = Field(None, description="Academic motivation level (Low/Medium/High)")
    mental_health_resource_use: Optional[str] = Field(None, description="Mental health resource usage (Yes/No)")
    seek_counselling_help: Optional[str] = Field(None, description="Seeking counseling help (Yes/No)")
    
    # Skills & Confidence
    tech_skills: Optional[str] = Field(None, description="Technology skills level (Low/Medium/High)")
    internship_done: Optional[str] = Field(None, description="Internship completed (Yes/No)")
    confidence_leadership: Optional[str] = Field(None, description="Leadership confidence (Low/Medium/High)")
    confidence_teamwork: Optional[str] = Field(None, description="Teamwork confidence (Low/Medium/High)")
    confidence_communication: Optional[str] = Field(None, description="Communication confidence (Low/Medium/High)")
    confidence_problem_solving: Optional[str] = Field(None, description="Problem solving confidence (Low/Medium/High)")
    
    # Career & Background
    target_industry: Optional[str] = Field(None, description="Target industry for career")
    first_gen_student: Optional[str] = Field(None, description="First generation college student (Yes/No)")
    preferred_help: Optional[str] = Field(None, description="Preferred type of help/support")
    
    class Config:
        json_schema_extra = {
            "example": {
                "student_id": "STU2024001",
                "student_name": "John Doe",
                "course": "Computer Science",
                "enrollment_year": 2024,
                "current_year_sem": "2nd Year, 1st Sem",
                "grades_cgpa": 7.5,
                "attendance_pct": 85.0,
                "assignments_submitted": 8,
                "procrastination": "Medium",
                "clubs": 2,
                "library_visits": 12,
                "digital_resources": "High",
                "campus_events": 5,
                "fee_status": "Paid",
                "scholarship_applied": "Yes",
                "financial_aid": "No",
                "financial_hardship": "Low",
                "stress_level": "Medium",
                "academic_motivation": "High",
                "mental_health_resource_use": "No",
                "seek_counselling_help": "No",
                "tech_skills": "High",
                "internship_done": "No",
                "confidence_leadership": "Medium",
                "confidence_teamwork": "High",
                "confidence_communication": "Medium",
                "confidence_problem_solving": "High",
                "target_industry": "Technology",
                "first_gen_student": "No",
                "preferred_help": "Academic Support"
            }
        }

class PredictRequest(BaseModel):
    """Request schema for dropout prediction"""
    student_id: Optional[int] = Field(None, description="Student ID")
    features: Optional[Dict[str, Any]] = Field(None, description="Student features for prediction")
    student_data: Optional[StudentDataSchema] = Field(None, description="Complete student data")

class PredictionResponse(BaseModel):
    """Response schema for predictions"""
    student_id: Optional[int] = Field(None)
    dropout_probability: float = Field(..., description="Probability of dropout (0-1)")
    risk_level: RiskLevel = Field(..., description="Risk categorization")
    confidence: float = Field(..., description="Model confidence (0-1)")
    key_risk_factors: List[str] = Field(default_factory=list, description="Top risk factors")
    recommendations: List[str] = Field(default_factory=list, description="Intervention recommendations")
    timeline_prediction: Optional[int] = Field(None, description="Predicted months until potential dropout")

class TrainRequest(BaseModel):
    """Request schema for model training"""
    test_size: float = Field(0.2, ge=0.1, le=0.5, description="Test set proportion")
    random_state: int = Field(42, description="Random state for reproducibility")
    epochs: int = Field(100, ge=10, le=1000, description="Training epochs")
    batch_size: int = Field(32, ge=8, le=128, description="Batch size")

class TrainingResponse(BaseModel):
    """Response schema for training results"""
    success: bool = Field(..., description="Training success status")
    model_version: str = Field(..., description="Model version identifier")
    accuracy: float = Field(..., description="Model accuracy")
    precision: float = Field(..., description="Model precision")
    recall: float = Field(..., description="Model recall")
    f1_score: float = Field(..., description="F1 score")
    auc_roc: float = Field(..., description="AUC-ROC score")
    training_time: float = Field(..., description="Training time in seconds")
    message: str = Field(..., description="Training result message")

class StudentTimelineEntry(BaseModel):
    """Individual timeline entry for student progress"""
    timestamp: str = Field(..., description="Entry timestamp")
    risk_level: RiskLevel = Field(..., description="Risk level at this point")
    key_metrics: Dict[str, float] = Field(..., description="Key performance metrics")
    interventions_applied: List[str] = Field(default_factory=list, description="Applied interventions")
    notes: Optional[str] = Field(None, description="Additional notes")

class StudentTimeline(BaseModel):
    """Complete student timeline response"""
    student_id: int = Field(..., description="Student identifier")
    current_risk_level: RiskLevel = Field(..., description="Current risk assessment")
    timeline: List[StudentTimelineEntry] = Field(..., description="Historical timeline")
    trend: str = Field(..., description="Risk trend (improving/stable/deteriorating)")
    next_review_date: str = Field(..., description="Next scheduled review")

class InterventionRequest(BaseModel):
    """Request for personalized interventions"""
    student_id: int = Field(..., description="Student identifier")
    intervention_type: str = Field(..., description="Type of intervention")
    priority: str = Field(..., description="Intervention priority")
    scheduled_date: Optional[str] = Field(None, description="Scheduled intervention date")

class CounselorDashboardData(BaseModel):
    """Data structure for counselor dashboard"""
    total_students: int = Field(..., description="Total students under supervision")
    high_risk_students: int = Field(..., description="Number of high-risk students")
    recent_interventions: int = Field(..., description="Recent interventions count")
    success_rate: float = Field(..., description="Intervention success rate")
    students_by_risk: Dict[str, int] = Field(..., description="Students grouped by risk level")
    trending_risk_factors: List[str] = Field(..., description="Most common risk factors")

class ChatbotMessage(BaseModel):
    """Schema for Dost chatbot interactions"""
    message: str = Field(..., description="User message")
    student_id: Optional[int] = Field(None, description="Student identifier")
    sentiment: Optional[str] = Field(None, description="Message sentiment")
    emotional_indicators: Optional[List[str]] = Field(None, description="Detected emotional indicators")

class ChatbotResponse(BaseModel):
    """Response from Dost chatbot"""
    response: str = Field(..., description="Chatbot response")
    intent: str = Field(..., description="Detected intent")
    confidence: float = Field(..., description="Intent confidence")
    suggested_actions: Optional[List[str]] = Field(None, description="Suggested follow-up actions")
    escalate_to_counselor: bool = Field(False, description="Whether to escalate to human counselor")

class BulkPredictionRequest(BaseModel):
    """Request for batch predictions"""
    student_ids: Optional[List[int]] = Field(None, description="List of student IDs")
    filters: Optional[Dict[str, Any]] = Field(None, description="Filters for student selection")
    include_timeline: bool = Field(False, description="Include timeline data")

class SystemHealthResponse(BaseModel):
    """System health and status response"""
    status: str = Field(..., description="System status")
    model_loaded: bool = Field(..., description="Model loading status")
    database_connected: bool = Field(..., description="Database connection status")
    last_training: Optional[str] = Field(None, description="Last model training timestamp")
    total_predictions_today: int = Field(..., description="Predictions made today")
    avg_response_time: float = Field(..., description="Average response time in ms")

# Additional schemas for compatibility with main.py
class PredictionRequest(BaseModel):
    """Alias for PredictRequest for backward compatibility"""
    student_id: Optional[int] = Field(None, description="Student ID")
    features: Optional[Dict[str, Any]] = Field(None, description="Student features for prediction")
    student_data: Optional[StudentDataSchema] = Field(None, description="Complete student data")

class BatchPredictionRequest(BaseModel):
    """Request for batch predictions - alias for BulkPredictionRequest"""
    student_ids: Optional[List[int]] = Field(None, description="List of student IDs")
    filters: Optional[Dict[str, Any]] = Field(None, description="Filters for student selection")
    include_timeline: bool = Field(False, description="Include timeline data")

class InterventionResponse(BaseModel):
    """Response for intervention requests"""
    success: bool = Field(..., description="Intervention success status")
    intervention_id: str = Field(..., description="Intervention identifier")
    scheduled_date: str = Field(..., description="Scheduled date")
    message: str = Field(..., description="Response message")

class FeatureImportanceResponse(BaseModel):
    """Response with feature importance data"""
    features: Dict[str, float] = Field(..., description="Feature importance scores")
    model_version: str = Field(..., description="Model version")
    top_features: List[str] = Field(..., description="Top important features")

class ModelTrainingResponse(BaseModel):
    """Response from model training - alias for TrainingResponse"""
    success: bool = Field(..., description="Training success status")
    model_version: str = Field(..., description="Model version identifier")
    accuracy: float = Field(..., description="Model accuracy")
    precision: float = Field(..., description="Model precision")
    recall: float = Field(..., description="Model recall")
    f1_score: float = Field(..., description="F1 score")
    auc_roc: float = Field(..., description="AUC-ROC score")
    training_time: float = Field(..., description="Training time in seconds")
    message: str = Field(..., description="Training result message")

class NudgeResponse(BaseModel):
    """Response for nudge/notification requests"""
    success: bool = Field(..., description="Nudge success status")
    nudge_id: str = Field(..., description="Nudge identifier")
    delivery_method: str = Field(..., description="Delivery method used")
    message: str = Field(..., description="Response message")

class RiskAssessmentResponse(BaseModel):
    """Detailed risk assessment response"""
    student_id: int = Field(..., description="Student identifier")
    overall_risk: RiskLevel = Field(..., description="Overall risk level")
    risk_factors: Dict[str, float] = Field(..., description="Individual risk factor scores")
    protective_factors: List[str] = Field(..., description="Protective factors identified")
    assessment_date: str = Field(..., description="Assessment date")

class DashboardStats(BaseModel):
    """Statistics for dashboard display"""
    total_students: int = Field(..., description="Total number of students")
    at_risk_count: int = Field(..., description="Number of at-risk students")
    interventions_active: int = Field(..., description="Active interventions")
    success_rate: float = Field(..., description="Overall success rate")
    monthly_trends: Dict[str, int] = Field(..., description="Monthly trend data")

class StudentProfile(BaseModel):
    """Complete student profile information"""
    student_id: int = Field(..., description="Student identifier")
    personal_info: StudentDataSchema = Field(..., description="Personal and academic information")
    risk_assessment: RiskAssessmentResponse = Field(..., description="Current risk assessment")
    timeline: StudentTimeline = Field(..., description="Historical timeline")
    active_interventions: List[str] = Field(..., description="Currently active interventions")
