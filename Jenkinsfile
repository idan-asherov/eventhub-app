pipeline {
    agent any
    triggers { pollSCM('H/2 * * * *') }
    options {
        timeout(time: 15, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '20'))
    }
    environment {
        PY_IMAGE = 'python:3.12-slim'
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
    }
}
