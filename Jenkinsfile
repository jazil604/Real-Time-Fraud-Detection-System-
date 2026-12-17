pipeline {
    agent any
    stages {
        stage('Install Dependencies') {
            steps { bat 'python -m pip install -r requirements.txt' }
        }
        stage('Train and Test') {
            steps {
                bat 'python train.py'
                bat 'python -c "from app import app; print(app.title)"'
            }
        }
        stage('Build Docker Image') {
            steps { bat 'docker build -t fraud-detection-api:1.0 .' }
        }
    }
}
