# Guide d'execution : commandes dans l'ordre

Toutes les commandes se tapent dans le terminal de VS Code (Terminal, New Terminal),
a la racine du dossier projet7. Sous Mac/Linux, remplacer `python` par `python3` si besoin.

## Partie 1. Environnement virtuel et donnees

Windows (PowerShell) :

    python -m venv .venv
    .venv\Scripts\Activate.ps1

Mac / Linux :

    python3 -m venv .venv
    source .venv/bin/activate

Puis :

    pip install numpy pandas
    python scripts/generate_data.py

Mac / Linux uniquement (permissions des dossiers montes dans Docker) :

    chmod -R 777 data reports logs

## Partie 2. Demarrer Docker (Docker Desktop doit etre ouvert)

    docker compose build
    docker compose up -d
    docker compose ps
    docker compose exec airflow-scheduler airflow dags list-import-errors

Attendre 2 a 3 minutes. Interfaces :

- Airflow  : http://localhost:8080  (admin / admin)
- MLflow   : http://localhost:5000
- API      : http://localhost:8000/docs

## Partie 3. Scenarios (captures a prendre, voir screenshots/README.md)

Scenario A (donnees valides) : Airflow, bouton Play, Trigger DAG w/ config, data_file = churn_good.csv
Scenario B (anomalie)        : meme chose avec churn_bad.csv
Scenario C (relance)         : churn_good.csv
Scenario D (non promu)       : churn_good.csv une fois de plus

Equivalent en ligne de commande (Mac, Linux, Git Bash) :

    docker compose exec airflow-scheduler airflow dags trigger churn_ml_pipeline --conf '{"data_file": "churn_good.csv"}'

PowerShell :

    docker compose exec airflow-scheduler airflow dags trigger churn_ml_pipeline --conf "{\"data_file\": \"churn_bad.csv\"}"

## Partie 4. Collecter les preuves

    python scripts/collect_evidence.py

Puis copier l'export MLflow (Download CSV) dans evidence/mlflow_runs.csv
et les captures dans screenshots/ (noms dans screenshots/README.md).

## Partie 5. GitHub

Creer le depot sur github.com (New repository, nom projet7-ml-pipeline, SANS README ni .gitignore),
puis :

    git config --global user.name "Votre Nom"
    git config --global user.email "votre@email.com"
    git init
    git branch -M main
    git remote add origin https://github.com/VOTRE_COMPTE/projet7-ml-pipeline.git

Commits du code (a faire avant ou apres les scenarios) :

    git add .gitignore data/staging/.gitkeep reports/.gitkeep logs/.gitkeep docs/.gitkeep
    git commit -m "chore: structure du projet et gitignore"

    git add scripts/generate_data.py data/incoming
    git commit -m "feat(data): generation des jeux de donnees valide et corrompu"

    git add Dockerfile docker-compose.yml requirements.txt setup.sh
    git commit -m "build(docker): environnement Airflow, MLflow et API avec Docker Compose"

    git add include/__init__.py include/config.py include/alerts.py
    git commit -m "feat(config): configuration commune et alertes d'echec"

    git add include/ingestion.py
    git commit -m "feat(ingestion): tache d'ingestion CSV vers Parquet"

    git add include/validation.py
    git commit -m "feat(quality): controle qualite Great Expectations avec 17 regles"

    git add include/training.py
    git commit -m "feat(training): entrainement Spark MLlib et tracking MLflow"

    git add include/deployment.py api
    git commit -m "feat(deploy): promotion du champion et service FastAPI"

    git add include/monitoring.py
    git commit -m "feat(monitoring): controle de sante et de latence du service"

    git add dags
    git commit -m "feat(dag): DAG churn_ml_pipeline avec dependances et gestion d'echec"

    git add README.md GUIDE_EXECUTION.md scripts/collect_evidence.py
    git commit -m "docs: README et guide d'execution"

Commits des preuves (apres les scenarios et collect_evidence.py) :

    git add screenshots/03_* screenshots/04_* screenshots/05* screenshots/06_* screenshots/07* evidence/validation_succes.json evidence/monitoring.json evidence/mlflow_runs.csv
    git commit -m "test: preuves du scenario A (execution reussie)"

    git add screenshots/08_* screenshots/09_* screenshots/10* screenshots/11_* evidence/validation_echec.json evidence/alerts.log
    git commit -m "test: preuves du scenario B (anomalie detectee, entrainement bloque)"

    git add screenshots/12_* screenshots/13_* screenshots/01_* screenshots/02_*
    git commit -m "test: preuves des scenarios C et D et de l'installation"

    git add screenshots/README.md evidence/README.md evidence/.gitkeep
    git commit -m "docs: description des preuves"

    git add docs
    git commit -m "docs: rapport final"

Envoi :

    git push -u origin main

A l'invite d'authentification, une fenetre de navigateur s'ouvre : connectez-vous a GitHub.
(Sinon : creez un Personal Access Token dans GitHub, Settings, Developer settings,
et utilisez-le comme mot de passe.)

## Partie 6. Arret

    docker compose stop       # pause
    docker compose down       # supprime les conteneurs
    docker compose down -v    # remise a zero complete
