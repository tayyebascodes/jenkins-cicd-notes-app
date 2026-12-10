pipeline {
    agent any

    triggers { githubPush() }   // fired by the GitHub webhook

    environment {
        NETWORK   = 'notes-net'
        DB_NAME   = 'notesdb'
        DB_USER   = 'notes_user'
        DB_PASS   = 'notes_pass'
        APP_IMAGE = 'notes-app:latest'
        TEST_IMAGE = 'notes-selenium:latest'
        EMAIL_TO  = 'tayyebausman15@gmail.com'
    }

    stages {
        stage('Checkout') {
            steps { checkout scm }
        }

        stage('Code Linting') {
            steps {
                sh '''
                    mkdir -p reports
                    docker run --rm -v "$PWD":/src -w /src python:3.11-slim sh -c "
                        pip install -q flake8 &&
                        flake8 app.py tests --max-line-length=120 --count --statistics > reports/flake8.txt || true
                        flake8 app.py tests --select=E9,F63,F7,F82 --show-source
                    "
                    echo "---- Lint report ----"
                    cat reports/flake8.txt
                '''
            }
            post { always { archiveArtifacts artifacts: 'reports/flake8.txt', allowEmptyArchive: true } }
        }

        stage('Code Build') {
            steps {
                sh '''
                    docker run --rm -v "$PWD":/src -w /src python:3.11-slim sh -c "
                        pip install -r requirements.txt &&
                        python -m compileall app.py
                    "
                '''
            }
        }

        stage('Containerized Deployment') {
            steps {
                sh '''
                    docker network create $NETWORK 2>/dev/null || true
                    docker rm -f notes-app notes-db 2>/dev/null || true

                    docker build -t $APP_IMAGE .

                    docker run -d --name notes-db --network $NETWORK \
                        -e MYSQL_ROOT_PASSWORD=rootpass -e MYSQL_DATABASE=$DB_NAME \
                        -e MYSQL_USER=$DB_USER -e MYSQL_PASSWORD=$DB_PASS \
                        mysql:8.0

                    echo "Waiting for MySQL..."
                    for i in $(seq 1 40); do
                        docker exec notes-db mysqladmin ping -h 127.0.0.1 -u$DB_USER -p$DB_PASS --silent && break
                        sleep 3
                    done

                    docker run -d --name notes-app --network $NETWORK -p 5000:5000 \
                        -e DB_HOST=notes-db -e DB_NAME=$DB_NAME \
                        -e DB_USER=$DB_USER -e DB_PASSWORD=$DB_PASS \
                        $APP_IMAGE

                    echo "Verifying app on port 5000..."
                    for i in $(seq 1 30); do
                        curl -sf http://localhost:5000/health && exit 0
                        sleep 2
                    done
                    docker logs notes-app
                    exit 1
                '''
            }
        }

        stage('Containerized Selenium Testing') {
            steps {
                sh '''
                    mkdir -p reports
                    docker build -t $TEST_IMAGE tests/
                    docker run --rm --network $NETWORK \
                        --user $(id -u):$(id -g) -e HOME=/tmp \
                        -e APP_URL=http://notes-app:5000 \
                        -v "$PWD/reports":/reports \
                        $TEST_IMAGE
                '''
            }
            post {
                always {
                    junit allowEmptyResults: true, testResults: 'reports/report.xml'
                    archiveArtifacts artifacts: 'reports/report.xml', allowEmptyArchive: true
                }
            }
        }
    }

    post {
        always {
            emailext(
                to: "${EMAIL_TO}",
                subject: "Jenkins Build #${env.BUILD_NUMBER} - ${currentBuild.currentResult}",
                body: """Build Number: ${env.BUILD_NUMBER}
Status: ${currentBuild.currentResult}
Build URL: ${env.BUILD_URL}

The Selenium JUnit report (report.xml) is attached.""",
                attachmentsPattern: 'reports/report.xml'
            )
        }
    }
}
