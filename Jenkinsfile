pipeline {
    agent any
    triggers { pollSCM('H/2 * * * *') }
    options {
        timeout(time: 15, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '20'))
    }
    environment {
        PY_IMAGE = 'python:3.12-slim'
        REGISTRY = '538379554611.dkr.ecr.eu-central-1.amazonaws.com'
    }
    stages {
        stage('Lint') {
            steps {
                sh 'scripts/ci-run.sh $PY_IMAGE . "pip install -q flake8 && flake8 api web"'
            }
        }
        stage('Test api') {
            steps {
                sh 'scripts/ci-run.sh $PY_IMAGE api "pip install -q -r requirements-dev.txt && python -m pytest -q"'
            }
        }
        stage('Test web') {
            steps {
                sh 'scripts/ci-run.sh $PY_IMAGE web "pip install -q -r requirements-dev.txt && python -m pytest -q"'
            }
        }
        stage('Build images') {
            steps {
                sh 'docker build -t $REGISTRY/eventhub-api:$GIT_COMMIT api'
                sh 'docker build -t $REGISTRY/eventhub-web:$GIT_COMMIT web'
            }
        }
    }
}
