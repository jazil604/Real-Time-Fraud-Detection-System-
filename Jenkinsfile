pipeline {
    agent any

    stages {
        stage('Install Dependencies') {
            steps {
                sh 'python3 -m venv .venv'
                sh '.venv/bin/python -m pip install --upgrade pip'
                sh '.venv/bin/python -m pip install -r requirements.txt'
            }
        }

        stage('Train and Test') {
            steps {
                sh '.venv/bin/python train.py'
                sh '.venv/bin/python -c "from app import app; print(app.title)"'
            }
        }

        stage('Build Docker Image') {
            steps {
                sh 'docker build -t fraud-detection-api:1.0 .'
            }
        }
    }
}
