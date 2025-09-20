"""
Complete ML Training System for SETU using CSV Data
Train models directly with Dataset.csv and create Supabase-compatible predictions
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
import joblib
import os
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class SETUMLSystem:
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.feature_columns = None
        self.model_metadata = {}
        
        # Ensure models directory exists
        os.makedirs("./models", exist_ok=True)
    
    def load_and_preprocess_data(self):
        """Load CSV data and preprocess for ML training"""
        try:
            logger.info("📊 Loading Dataset.csv...")
            
            # Load the data
            df = pd.read_csv('Dataset.csv')
            logger.info(f"✅ Loaded {df.shape[0]} rows, {df.shape[1]} columns")
            
            # Display data info
            logger.info(f"📋 Columns: {list(df.columns)}")
            
            # Create target variable based on academic performance
            logger.info("🎯 Creating target variable based on academic performance...")
            
            def determine_dropout_risk(row):
                """Determine dropout risk based on multiple factors"""
                risk_score = 0
                
                # Academic factors
                try:
                    cgpa = float(row.get('grades_cgpa', 0))
                    if cgpa < 6.0:
                        risk_score += 3
                    elif cgpa < 7.0:
                        risk_score += 1
                except:
                    risk_score += 2
                
                # Attendance
                try:
                    attendance = float(row.get('attendance_pct', 100))
                    if attendance < 75:
                        risk_score += 3
                    elif attendance < 85:
                        risk_score += 1
                except:
                    risk_score += 1
                
                # Stress and motivation
                try:
                    stress = int(row.get('stress_level', 1))
                    if stress >= 4:
                        risk_score += 2
                    elif stress >= 3:
                        risk_score += 1
                except:
                    pass
                
                try:
                    motivation = int(row.get('academic_motivation', 5))
                    if motivation <= 2:
                        risk_score += 2
                    elif motivation <= 3:
                        risk_score += 1
                except:
                    pass
                
                # Financial factors
                try:
                    hardship = int(row.get('financial_hardship', 0))
                    if hardship >= 1:
                        risk_score += 1
                except:
                    pass
                
                # Determine risk level
                if risk_score >= 5:
                    return 'High Risk'
                elif risk_score >= 3:
                    return 'Medium Risk'
                else:
                    return 'Low Risk'
            
            # Apply risk calculation
            df['dropout_risk'] = df.apply(determine_dropout_risk, axis=1)
            
            # Display risk distribution
            risk_counts = df['dropout_risk'].value_counts()
            logger.info(f"🎯 Target distribution: {risk_counts.to_dict()}")
            
            # Prepare features (exclude non-feature columns)
            feature_cols = [col for col in df.columns if col not in ['student_id', 'student_name', 'dropout_risk']]
            
            X = df[feature_cols].copy()
            y = df['dropout_risk'].copy()
            
            # Handle missing values
            logger.info("🧹 Cleaning data...")
            
            # Numeric columns
            numeric_cols = X.select_dtypes(include=[np.number]).columns
            for col in numeric_cols:
                X[col] = X[col].fillna(X[col].median())
            
            # Categorical columns - encode them
            categorical_cols = X.select_dtypes(include=['object']).columns
            
            for col in categorical_cols:
                # Fill missing values
                X[col] = X[col].fillna('Unknown')
                
                # Label encode
                le = LabelEncoder()
                X[col] = le.fit_transform(X[col].astype(str))
                self.label_encoders[col] = le
            
            # Store feature columns
            self.feature_columns = list(X.columns)
            
            logger.info(f"✅ Preprocessing complete:")
            logger.info(f"   Features: {len(self.feature_columns)}")
            logger.info(f"   Samples: {len(X)}")
            logger.info(f"   Target classes: {list(y.unique())}")
            
            return X, y
            
        except Exception as e:
            logger.error(f"❌ Error in data preprocessing: {e}")
            return None, None
    
    def train_models(self, X, y):
        """Train multiple ML models and select the best one"""
        try:
            logger.info("🚀 Training multiple ML models...")
            
            # Split the data
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42, stratify=y
            )
            
            logger.info(f"📊 Training set: {X_train.shape}")
            logger.info(f"📊 Test set: {X_test.shape}")
            
            # Define models to test
            models = {
                'RandomForest': RandomForestClassifier(
                    n_estimators=100,
                    max_depth=10,
                    min_samples_split=5,
                    random_state=42
                ),
                'GradientBoosting': GradientBoostingClassifier(
                    n_estimators=100,
                    learning_rate=0.1,
                    max_depth=6,
                    random_state=42
                ),
                'LogisticRegression': LogisticRegression(
                    max_iter=1000,
                    random_state=42
                )
            }
            
            best_model = None
            best_score = 0
            best_model_name = ""
            model_results = {}
            
            # Scale features for Logistic Regression
            X_train_scaled = self.scaler.fit_transform(X_train)
            X_test_scaled = self.scaler.transform(X_test)
            
            # Train and evaluate each model
            for name, model in models.items():
                logger.info(f"🔧 Training {name}...")
                
                # Use scaled data for LogisticRegression
                if name == 'LogisticRegression':
                    model.fit(X_train_scaled, y_train)
                    y_pred = model.predict(X_test_scaled)
                else:
                    model.fit(X_train, y_train)
                    y_pred = model.predict(X_test)
                
                # Calculate accuracy
                accuracy = accuracy_score(y_test, y_pred)
                
                # Store results
                model_results[name] = {
                    'model': model,
                    'accuracy': accuracy,
                    'classification_report': classification_report(y_test, y_pred, output_dict=True),
                    'predictions': y_pred.tolist(),
                    'actual': y_test.tolist()
                }
                
                logger.info(f"✅ {name} Accuracy: {accuracy:.4f}")
                
                # Update best model
                if accuracy > best_score:
                    best_score = accuracy
                    best_model = model
                    best_model_name = name
            
            # Set the best model
            self.model = best_model
            
            # Store metadata
            self.model_metadata = {
                'model_name': best_model_name,
                'accuracy': best_score,
                'feature_columns': self.feature_columns,
                'label_encoders': {k: list(v.classes_) for k, v in self.label_encoders.items()},
                'training_date': datetime.now().isoformat(),
                'data_shape': X.shape,
                'target_classes': list(y.unique()),
                'model_performance': {name: results['accuracy'] for name, results in model_results.items()}
            }
            
            logger.info(f"🏆 Best model: {best_model_name} with accuracy: {best_score:.4f}")
            
            # Show detailed performance
            best_results = model_results[best_model_name]
            logger.info(f"📊 Detailed Performance ({best_model_name}):")
            
            for class_name, metrics in best_results['classification_report'].items():
                if isinstance(metrics, dict):
                    logger.info(f"   {class_name}: Precision={metrics.get('precision', 0):.3f}, "
                              f"Recall={metrics.get('recall', 0):.3f}, "
                              f"F1={metrics.get('f1-score', 0):.3f}")
            
            return model_results
            
        except Exception as e:
            logger.error(f"❌ Error training models: {e}")
            return None
    
    def save_model(self):
        """Save the trained model and metadata"""
        try:
            if self.model is None:
                logger.error("❌ No trained model to save")
                return False
            
            model_path = "./models/setu_csv_model.joblib"
            
            # Prepare model package
            model_package = {
                'model': self.model,
                'scaler': self.scaler,
                'label_encoders': self.label_encoders,
                'feature_columns': self.feature_columns,
                'metadata': self.model_metadata
            }
            
            # Save the model package
            joblib.dump(model_package, model_path)
            logger.info(f"💾 Model saved successfully to {model_path}")
            
            # Save metadata separately
            import json
            metadata_path = "./models/setu_csv_metadata.json"
            with open(metadata_path, 'w') as f:
                json.dump(self.model_metadata, f, indent=2)
            
            logger.info(f"📄 Metadata saved to {metadata_path}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Error saving model: {e}")
            return False
    
    def load_model(self):
        """Load a previously trained model"""
        try:
            model_path = "./models/setu_csv_model.joblib"
            
            if not os.path.exists(model_path):
                logger.error(f"❌ Model file not found: {model_path}")
                return False
            
            # Load the model package
            model_package = joblib.load(model_path)
            
            self.model = model_package['model']
            self.scaler = model_package['scaler']
            self.label_encoders = model_package['label_encoders']
            self.feature_columns = model_package['feature_columns']
            self.model_metadata = model_package['metadata']
            
            logger.info(f"✅ Model loaded successfully")
            logger.info(f"📊 Model: {self.model_metadata.get('model_name', 'Unknown')}")
            logger.info(f"🎯 Accuracy: {self.model_metadata.get('accuracy', 0):.4f}")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Error loading model: {e}")
            return False
    
    def predict(self, student_data):
        """Make predictions using the trained model"""
        try:
            if self.model is None:
                logger.error("❌ No model loaded for prediction")
                return None
            
            # Ensure data is DataFrame
            if isinstance(student_data, dict):
                df = pd.DataFrame([student_data])
            elif isinstance(student_data, pd.DataFrame):
                df = student_data.copy()
            else:
                logger.error("❌ Data must be dict or DataFrame")
                return None
            
            # Prepare features to match training data
            X = pd.DataFrame()
            
            for col in self.feature_columns:
                if col in df.columns:
                    X[col] = df[col]
                else:
                    # Fill missing columns with default values
                    X[col] = 0 if col in ['student_id'] else 'Unknown'
            
            # Apply same preprocessing as training
            # Handle categorical columns
            for col, encoder in self.label_encoders.items():
                if col in X.columns:
                    # Handle unseen categories
                    def safe_transform(val):
                        if val in encoder.classes_:
                            return encoder.transform([val])[0]
                        else:
                            return encoder.transform([encoder.classes_[0]])[0]  # Default to first class
                    
                    X[col] = X[col].astype(str).apply(safe_transform)
            
            # Make prediction
            model_name = self.model_metadata.get('model_name', '')
            
            if model_name == 'LogisticRegression':
                X_scaled = self.scaler.transform(X)
                predictions = self.model.predict(X_scaled)
                probabilities = self.model.predict_proba(X_scaled)
            else:
                predictions = self.model.predict(X)
                probabilities = self.model.predict_proba(X)
            
            # Prepare results
            results = []
            for i in range(len(predictions)):
                result = {
                    'prediction': predictions[i],
                    'probabilities': {
                        class_name: float(prob) 
                        for class_name, prob in zip(self.model.classes_, probabilities[i])
                    },
                    'confidence': float(np.max(probabilities[i])),
                    'risk_level': predictions[i],
                    'recommendations': self._get_recommendations(predictions[i], student_data if isinstance(student_data, dict) else student_data.iloc[i].to_dict())
                }
                results.append(result)
            
            return results[0] if len(results) == 1 else results
            
        except Exception as e:
            logger.error(f"❌ Error making prediction: {e}")
            return {'error': str(e)}
    
    def _get_recommendations(self, risk_level, student_data):
        """Generate recommendations based on risk level and student data"""
        recommendations = []
        
        if risk_level == 'High Risk':
            recommendations.extend([
                "🚨 Immediate counseling session recommended",
                "📚 Academic support program enrollment",
                "💰 Financial aid consultation if needed"
            ])
        elif risk_level == 'Medium Risk':
            recommendations.extend([
                "👥 Peer study group participation",
                "🎯 Regular progress monitoring"
            ])
        else:
            recommendations.append("✅ Continue current performance, consider leadership roles")
        
        # Specific recommendations based on data
        try:
            if student_data.get('attendance_pct', 100) < 85:
                recommendations.append("📅 Attendance improvement plan")
            
            if int(student_data.get('stress_level', 1)) >= 4:
                recommendations.append("🧘 Stress management counseling")
            
            if int(student_data.get('academic_motivation', 5)) <= 2:
                recommendations.append("🎯 Academic motivation support")
        except:
            pass
        
        return recommendations
    
    def train_complete_system(self):
        """Complete training pipeline"""
        logger.info("🚀 STARTING COMPLETE ML TRAINING PIPELINE")
        logger.info("=" * 60)
        
        # Load and preprocess data
        X, y = self.load_and_preprocess_data()
        if X is None or y is None:
            return False
        
        # Train models
        results = self.train_models(X, y)
        if results is None:
            return False
        
        # Save model
        if self.save_model():
            logger.info("🎉 TRAINING PIPELINE COMPLETED SUCCESSFULLY!")
            return True
        else:
            return False

def main():
    """Main function to train the complete system"""
    
    print("🔥 SETU ML TRAINING SYSTEM")
    print("=" * 50)
    print("Training ML models with Dataset.csv")
    print("=" * 50)
    
    # Initialize system
    ml_system = SETUMLSystem()
    
    # Train the complete system
    success = ml_system.train_complete_system()
    
    if success:
        print("\n🎊 SUCCESS: ML Model Training Complete!")
        print(f"📊 Model Details:")
        print(f"   • Model: {ml_system.model_metadata['model_name']}")
        print(f"   • Accuracy: {ml_system.model_metadata['accuracy']:.4f}")
        print(f"   • Features: {len(ml_system.feature_columns)}")
        print(f"   • Target Classes: {ml_system.model_metadata['target_classes']}")
        
        # Test with sample prediction
        print(f"\n🧪 Testing prediction system...")
        
        # Load original data for sample
        df = pd.read_csv('Dataset.csv')
        sample_student = df.iloc[0].to_dict()
        
        prediction = ml_system.predict(sample_student)
        if prediction and 'error' not in prediction:
            print(f"✅ Sample Prediction Successful!")
            print(f"   Student: {sample_student.get('student_name', 'Unknown')}")
            print(f"   Risk Level: {prediction['risk_level']}")
            print(f"   Confidence: {prediction['confidence']:.3f}")
            print(f"   Recommendations: {prediction['recommendations'][:2]}")
        
    else:
        print("\n❌ Training failed!")
    
    return success

if __name__ == "__main__":
    main()