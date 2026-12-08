# Dossier evidence : preuves d'execution

| Fichier | Origine | Scenario |
|---|---|---|
| validation_succes.json | rapport Great Expectations du run reussi | A |
| validation_echec.json | rapport Great Expectations du run echoue (4 regles en echec) | B |
| monitoring.json | rapport de monitoring de l'API | A |
| alerts.log | alerte ecrite par le callback d'echec | B |
| mlflow_runs.csv | export de l'experience churn_training (Download CSV dans MLflow) | A, C, D |

Generation automatique des quatre premiers fichiers :

    python scripts/collect_evidence.py
