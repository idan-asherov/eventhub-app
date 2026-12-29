pipeline {
    agent any
    triggers { pollSCM('H/2 * * * *') }
    options {
        timeout(time: 15, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '20'))
    }
    environment {
        PY_IMAGE = 'python:3.12-slim'
        TRIVY_IMAGE = 'aquasec/trivy:0.58.0'
        AWS_REGION = 'eu-central-1'
        REGISTRY = '538379554611.dkr.ecr.eu-central-1.amazonaws.com'
        GITOPS_REPO = 'idan-asherov/eventhub-gitops'
    }
    stages {
        stage('Lint') {
            steps {
                sh 'scripts/ci-run.sh $PY_IMAGE . "pip install -q flake8 && flake8 api web scripts"'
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
        stage('Test backup') {
            steps {
                sh 'scripts/ci-run.sh $PY_IMAGE scripts "pip install -q pytest && python -m pytest -q"'
            }
        }
        stage('Build images') {
            steps {
                sh 'docker build -t $REGISTRY/eventhub-api:$GIT_COMMIT api'
                sh 'docker build -t $REGISTRY/eventhub-web:$GIT_COMMIT web'
            }
        }
        stage('Scan images') {
            steps {
                sh '''
                    for IMG in eventhub-api eventhub-web; do
                        echo "=== $IMG: report (HIGH and CRITICAL, informational) ==="
                        scripts/trivy-scan.sh $REGISTRY/$IMG:$GIT_COMMIT HIGH,CRITICAL 0
                        echo "=== $IMG: gate (CRITICAL stops the build) ==="
                        scripts/trivy-scan.sh $REGISTRY/$IMG:$GIT_COMMIT CRITICAL 10
                    done
                '''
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
        stage('Update GitOps') {
            when { expression { env.GIT_BRANCH == 'origin/main' } }
            steps {
                withCredentials([usernamePassword(credentialsId: 'github-gitops',
                        usernameVariable: 'GH_USER',
                        passwordVariable: 'GH_TOKEN')]) {
                    sh '''
                        set -e
                        SHORT=$(echo $GIT_COMMIT | cut -c1-7)
                        BRANCH="ci/tag-$SHORT"
                        WORK=$(mktemp -d)
                        trap 'rm -rf "$WORK"' EXIT
                        git clone "https://$GH_USER:$GH_TOKEN@github.com/$GITOPS_REPO.git" "$WORK"
                        OLD=$(grep '^API_TAG=' "$WORK/k8s/images.env" | cut -d= -f2 || true)
                        if [ -n "$OLD" ] && git cat-file -e "$OLD^{commit}" 2>/dev/null \
                                && git diff --quiet "$OLD" "$GIT_COMMIT" -- api web; then
                            echo "No change in api or web since $OLD, skipping GitOps update"
                            exit 0
                        fi
                        cd "$WORK"
                        git config user.name "jenkins-ci"
                        git config user.email "jenkins-ci@users.noreply.github.com"
                        git switch -c "$BRANCH"
                        printf 'API_TAG=%s\\nWEB_TAG=%s\\n' "$GIT_COMMIT" "$GIT_COMMIT" > k8s/images.env
                        if git diff --quiet; then
                            echo "Tags already up to date, nothing to do"
                            exit 0
                        fi
                        git commit -am "ci: deploy $SHORT"
                        git push origin "$BRANCH"
                        RESP=$(curl -sf -X POST \
                            -H "Authorization: Bearer $GH_TOKEN" \
                            -H "Accept: application/vnd.github+json" \
                            "https://api.github.com/repos/$GITOPS_REPO/pulls" \
                            -d "{\\"title\\":\\"ci: deploy $SHORT\\",\\"head\\":\\"$BRANCH\\",\\"base\\":\\"main\\",\\"body\\":\\"Automatic image tag update from Jenkins build $BUILD_NUMBER\\"}")
                        NUM=$(echo "$RESP" | grep -m1 '"number":' | tr -dc '0-9')
                        echo "Opened gitops PR number $NUM"
                        MERGED=no
                        for i in 1 2 3 4 5; do
                            CODE=$(curl -s -o /dev/null -w '%{http_code}' -X PUT \
                                -H "Authorization: Bearer $GH_TOKEN" \
                                -H "Accept: application/vnd.github+json" \
                                "https://api.github.com/repos/$GITOPS_REPO/pulls/$NUM/merge" \
                                -d '{"merge_method":"merge"}')
                            echo "Merge attempt $i: HTTP $CODE"
                            if [ "$CODE" = "200" ]; then
                                MERGED=yes
                                break
                            fi
                            sleep 5
                        done
                        if [ "$MERGED" != "yes" ]; then
                            echo "Auto-merge failed, PR number $NUM stays open"
                            exit 1
                        fi
                        curl -s -o /dev/null -X DELETE \
                            -H "Authorization: Bearer $GH_TOKEN" \
                            "https://api.github.com/repos/$GITOPS_REPO/git/refs/heads/$BRANCH" || true
                    '''
                }
            }
        }
    }
}
