pipeline {
    agent any
    triggers { pollSCM('H/2 * * * *') }
    options {
        timeout(time: 15, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '20'))
    }
    environment {
        PY_IMAGE = 'python:3.12-slim'
        AWS_REGION = 'eu-central-1'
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
        stage('Push to ECR') {
            when { expression { env.GIT_BRANCH == 'origin/main' } }
            steps {
                withCredentials([usernamePassword(credentialsId: 'aws-ecr-ci',
                        usernameVariable: 'AWS_ACCESS_KEY_ID',
                        passwordVariable: 'AWS_SECRET_ACCESS_KEY')]) {
                    sh '''
                        docker run --rm -e AWS_ACCESS_KEY_ID -e AWS_SECRET_ACCESS_KEY \
                            amazon/aws-cli ecr get-login-password --region $AWS_REGION \
                            | docker login --username AWS --password-stdin $REGISTRY
                    '''
                }
                sh 'docker push $REGISTRY/eventhub-api:$GIT_COMMIT'
                sh 'docker push $REGISTRY/eventhub-web:$GIT_COMMIT'
            }
            post {
                always { sh 'docker logout $REGISTRY || true' }
            }
        }
    }
}
