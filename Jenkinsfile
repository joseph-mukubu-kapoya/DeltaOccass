// Jenkinsfile : les mêmes étapes que .github/workflows/ci.yml
pipeline {
    agent any

    options {
        timestamps()                // horodater le journal
        disableConcurrentBuilds()   // un seul build à la fois par branche
    }

    // Se lance à chaque push signalé par le webhook GitHub
    triggers { githubPush() }

    stages {
        stage('Installer') {
            steps {
                sh 'python3 -m venv venv'
                sh 'venv/bin/pip install -r requirements.txt -r requirements-dev.txt'
            }
        }
        stage('Entrainer') {
            steps {
                sh 'venv/bin/python ci/entrainer_ci.py'
            }
        }
        stage('Tests') {
            steps {
                sh 'venv/bin/pytest tests/test_ci.py -v --junitxml=rapport.xml'
            }
            post {
                // publier le rapport même si un test a échoué
                always { junit 'rapport.xml' }
            }
        }
        stage('Image Docker') {
            steps {
                // BUILD_TAG contient la branche : deux branches construites en même temps ne se gênent pas
                sh 'docker build -f docker/Dockerfile -t prix-voiture-api:$BUILD_TAG .'
                // Le conteneur doit répondre avant toute publication.
                // L'appel se fait depuis l'intérieur : Jenkins n'est pas sur le même réseau
                sh '''
                    NOM=test-$BUILD_TAG
                    trap 'docker rm -f $NOM > /dev/null' EXIT
                    docker run -d --name $NOM prix-voiture-api:$BUILD_TAG
                    for i in $(seq 30); do
                        if docker exec $NOM python -c "import urllib.request; print(urllib.request.urlopen('http://localhost:8000/health').read())" 2> /dev/null; then
                            exit 0
                        fi
                        sleep 2
                    done
                    docker logs $NOM
                    exit 1
                '''
            }
        }
        stage('Publier sur GHCR') {
            when { branch 'develop' }
            steps {
                // « github-pat » est enregistré dans Jenkins, jamais dans ce fichier
                withCredentials([usernamePassword(credentialsId: 'github-pat',
                                                  usernameVariable: 'GH_USER',
                                                  passwordVariable: 'GH_TOKEN')]) {
                    sh '''
                        echo "$GH_TOKEN" | docker login ghcr.io -u "$GH_USER" --password-stdin
                        IMAGE=ghcr.io/$(echo "$GH_USER" | tr A-Z a-z)/prix-voiture-api:jenkins-$BUILD_NUMBER
                        docker tag prix-voiture-api:$BUILD_TAG $IMAGE
                        docker push $IMAGE
                    '''
                }
            }
            post {
                always { sh 'docker logout ghcr.io' }
            }
        }
    }

    post {
        success { echo 'Pipeline terminé avec succès' }
        failure { echo "Pipeline en échec : ouvrez le journal de l'étape en rouge" }
    }
}
