#!/bin/bash
# SETU GitHub Upload Script
# Run these commands in your terminal

echo "🚀 SETU GitHub Repository Setup"
echo "================================"

# Step 1: Initialize Git Repository
echo "📁 Initializing git repository..."
git init

# Step 2: Add all files to staging
echo "📋 Adding files to git staging..."
git add .

# Step 3: Check what will be committed
echo "🔍 Files ready for commit:"
git status

# Step 4: Make initial commit
echo "💾 Creating initial commit..."
git commit -m "🚀 Initial commit: Complete SETU student wellness monitoring system

✅ Features:
- FastAPI backend with JWT authentication  
- AI/ML stress prediction (94.12% accuracy)
- 167+ student accounts with simple passwords
- Counselor analytics dashboard
- SQLite database with student wellness data
- Production-ready REST API endpoints

🎯 Ready for deployment and frontend integration

📊 System includes:
- Main server (main_csv_system.py)
- ML training pipeline (csv_ml_trainer.py) 
- Student credentials with simple passwords
- Complete database with 168 users
- Trained ML model with 94.12% accuracy
- Comprehensive documentation

🔧 Tech Stack: FastAPI, SQLite, Scikit-learn, JWT, bcrypt"

echo "✅ Initial commit created!"
echo ""
echo "🌐 Next steps:"
echo "1. Create repository on GitHub: https://github.com/new"
echo "2. Name it: SETU" 
echo "3. Add this description:"
echo "   'AI-powered student wellness monitoring system with stress prediction and counselor analytics'"
echo ""
echo "4. Then run:"
echo "   git remote add origin https://github.com/YOUR_USERNAME/SETU.git"
echo "   git branch -M main"
echo "   git push -u origin main"
echo ""
echo "Replace YOUR_USERNAME with your actual GitHub username!"