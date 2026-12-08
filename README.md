# Projet 7 : Cycle de Machine Learning automatisé
**Apache Airflow + Great Expectations + Spark MLlib + MLflow** : Module « Processus Décisionnel en Big Data »

Prédiction du churn client. Le pipeline charge les données, vérifie leur qualité, entraîne un modèle Spark MLlib, trace l'expérience dans MLflow, déploie le modèle sélectionné dans un service local FastAPI, puis le surveille.

## 1. Architecture

```
 data/incoming/*.csv ─► Airflow (Java + Spark local) ─► MLflow (tracking + registry)
                                  │                              │
                                  └──────── deploy ─────────► model-api (FastAPI, alias @champion)
```

| Service | URL | Rôle |
|---|---|---|
| Airflow | http://localhost:8080 (admin / admin) | Orchestration |
| MLflow | http://localhost:5000 | Tracking + Model Registry |
| model-api | http://localhost:8000/docs | Service de prédiction |

## 2. Prérequis
Docker (Compose v2), 6 Go de RAM alloués à Docker (4 Go minimum), Python 3 + numpy + pandas sur l'hôte (génération des données).

## 3. Installation
```bash
./setup.sh                     # génère churn_good.csv / churn_bad.csv + permissions
docker compose build
docker compose up -d
docker compose ps              # attendre que les services soient "running"
docker compose exec airflow-scheduler airflow dags list-import-errors   # doit être vide
```
Le premier build est long (image Airflow + Java + PySpark). `/health` de l'API renvoie 503 tant qu'aucun modèle n'est promu : c'est normal.

## 4. Le DAG `churn_ml_pipeline`
```
ingest_data ─► validate_data ─► train_model ─► deploy_model ─► monitor_model
```
| Tâche | Fichier | Rôle |
|---|---|---|
| ingest_data | `include/ingestion.py` | CSV → Parquet dans `data/staging/` (un fichier par run) |
| validate_data | `include/validation.py` | Great Expectations, rapport JSON dans `reports/` |
| train_model | `include/training.py` | Pipeline Spark MLlib (RandomForest) + MLflow Tracking |
| deploy_model | `include/deployment.py` | Promotion de l'alias `champion` si AUC meilleure, puis `POST /reload` |
| monitor_model | `include/monitoring.py` | Health check + prédiction test + latence, rapport JSON |

Le fichier à traiter se choisit au déclenchement : `--conf '{"data_file": "churn_good.csv"}'`. Planification : `@daily`.

## 5. Règles Great Expectations (17)
| Règle | Colonne |
|---|---|
| Colonnes exactement égales au schéma attendu | table |
| Nombre de lignes entre 1 000 et 10 000 000 | table |
| Unicité | customer_id |
| Valeurs entre 18 et 100 | age |
| Valeurs entre 0 et 120 | tenure_months |
| Valeurs entre 0 et 500 | monthly_charges |
| Valeurs entre 0 et 50 | num_support_calls |
| Valeurs dans {monthly, one_year, two_year} | contract_type |
| Valeurs dans {0, 1} | churn |
| Moyenne entre 0,05 et 0,60 | churn |
| Non nul (×7) | toutes les colonnes |

Le résultat de validation est écrit dans `reports/validation_<run_id>.json` et archivé comme artefact MLflow du run d'entraînement (`data_validation/`).

## 6. MLflow
- **Paramètres** : numTrees, maxDepth, seed, train_ratio, n_train, n_test
- **Métriques** : auc, accuracy, f1
- **Artefacts** : modèle Spark (`model/`), rapport de validation GX (`data_validation/`)
- **Tags** : airflow_run_id, chemin des données, framework
- **Registry** : modèle `churn_model`. L'alias `champion` désigne la version servie.
- **Règle de sélection** : le candidat est promu uniquement si son AUC est strictement supérieure à celle du champion actuel.

## 7. Déploiement
Service local FastAPI (`api/app.py`) qui charge `models:/churn_model@champion` :
- `GET /health` : statut et version du modèle
- `POST /predict` : liste de dictionnaires (clients)
- `POST /reload` : recharge le champion (appelé par `deploy_model`)

```bash
curl http://localhost:8000/health
curl -X POST localhost:8000/predict -H 'Content-Type: application/json' \
  -d '[{"customer_id":1,"age":40,"tenure_months":5,"monthly_charges":95,"num_support_calls":6,"contract_type":"monthly"}]'
```

## 8. Monitoring et signalement des échecs
- `monitor_model` : service disponible, prédiction valide (0 ou 1), latence < 10 s → `reports/monitoring_<run_id>.json`.
- `on_failure_callback` (`include/alerts.py`) : toute tâche en échec ajoute une ligne à `logs/alerts.log`. Un webhook Slack/Teams peut y être branché (ligne commentée).

## 9. Gestion des erreurs et relance
| Situation | Mécanisme | Effet |
|---|---|---|
| Qualité des données KO | `AirflowFailException` dans `validate_data` | **Aucun retry**, `train_model` / `deploy_model` / `monitor_model` passent en `upstream_failed`, alerte |
| Fichier absent | `AirflowFailException` dans `ingest_data` | Échec immédiat |
| Panne technique (Spark, réseau, MLflow) | `retries=2`, délai 1 min | Nouvelle tentative automatique |
| Candidat moins bon que le champion | `deploy_model` renvoie `not_promoted` | Le champion reste en service |
| Service API KO | `AirflowFailException` dans `monitor_model` | Alerte |

**Pourquoi une erreur de qualité ne déclenche pas d'entraînement** : `train_model` dépend directement de `validate_data` avec la règle de déclenchement par défaut `all_success`. Si la validation échoue, l'entraînement n'est jamais planifié. Comme l'exception de qualité désactive les retries, on ne relance pas non plus une validation qui échouerait à nouveau.

**Relancer** :
1. Corriger la source (ou fournir un nouveau fichier dans `data/incoming/`).
2. Soit déclencher un nouveau run : `airflow dags trigger churn_ml_pipeline --conf '{"data_file": "<fichier>"}'`.
3. Soit, dans l'UI, *Clear* sur `validate_data` du run échoué (les tâches aval repartent automatiquement). Si la source a changé, relancer aussi `ingest_data`.

Idempotence : les fichiers staging et rapports sont nommés par `run_id`.

## 10. TP : scénarios à exécuter
Remplacer `<id>` par l'identifiant du DAG run quand nécessaire. Déposer les captures dans `screenshots/`.

### Scénario A : exécution réussie
```bash
docker compose exec airflow-scheduler airflow dags trigger churn_ml_pipeline --conf '{"data_file": "churn_good.csv"}'
```
Attendu :
- 5 tâches vertes dans la vue *Graph*.
- Log de `validate_data` : `Succes=True | 17 regles | 0 echecs`.
- `reports/validation_*.json` et `reports/monitoring_*.json` créés.
- MLflow : run avec params, métriques (auc, accuracy, f1), artefacts ; onglet *Models* : `churn_model` v1 avec alias `champion`.
- `curl /health` répond 200 avec `model_version: 1`, `/predict` retourne une prédiction.

### Scénario B : anomalie détectée
```bash
docker compose exec airflow-scheduler airflow dags trigger churn_ml_pipeline --conf '{"data_file": "churn_bad.csv"}'
```
Anomalies injectées : 8 % de `monthly_charges` manquants, 50 âges égaux à -5, 100 `contract_type = "unknown"`, 21 `customer_id` dupliqués.

Attendu :
- `ingest_data` vert, `validate_data` rouge (échec sans retry).
- `train_model`, `deploy_model`, `monitor_model` en `upstream_failed`.
- Le log de validate liste les règles en échec : unicité de customer_id, plage de age, non-nullité de monthly_charges, domaine de contract_type.
- `logs/alerts.log` contient l'alerte.
- **Aucun nouveau run** dans MLflow, l'API sert toujours le même champion.

```bash
cat logs/alerts.log
ls reports/
```

### Scénario C : relance après correction
Relancer avec `churn_good.csv` (commande du scénario A) ou *Clear* sur `validate_data` après correction de la source. Le pipeline passe au vert.

### Scénario D (bonus) : non-promotion
Relancer avec `churn_good.csv` une seconde fois : AUC identique, `deploy_model` affiche « Candidat NON promu », la version servie reste inchangée.

## 11. Preuves à fournir
Voir `screenshots/` : graphe vert (A), graphe rouge + upstream_failed (B), logs de validation (A et B), `alerts.log`, runs MLflow (params / métriques / artefacts), Model Registry, réponses `/health` et `/predict`. Export MLflow possible : `docker compose exec mlflow mlflow experiments csv -x <experiment_id>` ou depuis l'UI (*Download CSV*).

## 12. Dépannage
- **Spark manque de mémoire** : réduire `numTrees` dans `include/training.py`, augmenter la RAM de Docker.
- **Erreurs de permissions sur data/ reports/ logs/** : relancer `./setup.sh`.
- **Modification du code de `api/`** : `docker compose restart model-api`.
- **Conflit de dépendances au build** : ajuster les versions dans `requirements.txt`.
- **Tout arrêter / remettre à zéro** : `docker compose down -v`.

## 13. Limites et améliorations
Alertes Slack/e-mail, dashboard Grafana, détection de dérive des données, CI/CD, stockage des artefacts sur S3/MinIO, validation en ligne des requêtes de l'API.

## 14. Structure
```
dags/churn_ml_pipeline.py   DAG Airflow
include/                    config, ingestion, validation (GX), training (MLlib+MLflow), deployment, monitoring, alerts
api/app.py                  Service FastAPI
scripts/generate_data.py    Jeux de données (valide + corrompu)
docker-compose.yml, Dockerfile, requirements.txt, setup.sh
```

## 15. Execution pas a pas et preuves

- Commandes dans l'ordre : voir `GUIDE_EXECUTION.md`.
- Captures d'ecran : dossier `screenshots/` (noms listes dans `screenshots/README.md`).
- Preuves automatiques : `python scripts/collect_evidence.py` copie dans `evidence/` le rapport de validation
  reussi, le rapport echoue, le rapport de monitoring et le journal des alertes.
- Rapport final : dossier `docs/`.
