# Captures d'ecran : noms de fichiers

| Fichier | Contenu | Scenario |
|---|---|---|
| 01_docker_ps.png | docker compose ps, 5 services demarres | Installation |
| 02_airflow_graph_dag.png | graphe du DAG (5 taches) | Installation |
| 03_scenario_A_graph_vert.png | 5 taches vertes (success) | A |
| 04_scenario_A_log_validation.png | Succes=True, 17 regles, 0 echecs | A |
| 05a_mlflow_run_params_metrics.png | parametres et metriques du run | A |
| 05b_mlflow_run_artifacts.png | artefacts model/ et data_validation/ | A |
| 06_mlflow_registry_champion.png | churn_model v1, alias champion | A |
| 07a_api_health.png | GET /health | A |
| 07b_api_predict.png | POST /predict, code 200 | A |
| 08_scenario_B_graph_rouge.png | validate_data rouge, suivantes upstream_failed | B |
| 09_scenario_B_log_validation.png | Succes=False, 4 echecs | B |
| 10a_alerts_log.png | contenu de alerts.log | B |
| 10b_reports_dossier.png | dossier reports et rapport JSON en echec | B |
| 11b_mlflow_avant_scenario_B.png | MLflow avant B : 2 runs | B |
| 11_mlflow_sans_nouveau_run.png | MLflow apres B : toujours 2 runs | B |
| 11c_api_health_apres_B.png | /health apres B : model_version 1 | B |
| 12_scenario_C_graph_vert.png | relance reussie, 5 taches vertes | C |
| 13_scenario_D_non_promu.png | log deploy_model : Candidat NON promu | D |
| 14_mlflow_run_v3_metriques.png | candidat v3, memes metriques que le champion | D |

churn_training_runs.csv : export des runs de l'experience MLflow churn_training.
