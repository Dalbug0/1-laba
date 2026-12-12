pipeline {
    agent any

    environment {
        PROJECT_NAME = 'lab2-vcs'
        PYTHON_VERSION = '3.11'
    }

    stages {
        stage('Checkout') {
            steps {
                echo "Клонирование проекта ${env.PROJECT_NAME}..."
                checkout scm
                sh 'ls -la'
            }
        }

        stage('Setup') {
            steps {
                echo 'Установка зависимостей...'
                sh '''
                    python3 -m pip install --upgrade pip
                    python3 -m pip install -r requirements.txt
                '''
            }
        }

        stage('Lint') {
            steps {
                echo 'Статический анализ...'
                sh '''
                    python3 -m pip install pylint flake8 mypy bandit
                    python3 -m pylint geocoding.py main.py logger.py coordinate_format.py logger_config.py --fail-under=7.0 || true
                    python3 -m flake8 geocoding.py main.py logger.py coordinate_format.py logger_config.py --max-line-length=100 || true
                    python3 -m mypy geocoding.py main.py logger.py coordinate_format.py logger_config.py || true
                    python3 -m bandit -r ./ -x ./.pytest_cache,./__pycache__,./.git,./.github -f json -o bandit_report.json || true
                '''
            }
            post {
                always {
                    archiveArtifacts artifacts: 'bandit_report.json,analysis_*.txt', allowEmptyArchive: true
                }
            }
        }

        stage('Test') {
            steps {
                echo 'Запуск тестов...'
                sh 'python3 -m pytest -q'
            }
        }

        stage('Archive') {
            steps {
                echo 'Сохранение артефакта...'
                sh '''
                    mkdir -p artifacts
                    echo "Build ${BUILD_NUMBER}" > artifacts/build.txt
                    echo "Project ${PROJECT_NAME}" >> artifacts/build.txt
                '''
                archiveArtifacts artifacts: 'artifacts/**', allowEmptyArchive: true
            }
        }
    }

    post {
        always {
            echo "Pipeline завершён. Номер сборки: ${env.BUILD_NUMBER}"
        }
        success {
            echo 'Все этапы прошли успешно!'
        }
        failure {
            echo 'Один из этапов завершился с ошибкой'
        }
    }
}
