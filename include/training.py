import mlflow
import mlflow.spark
from pyspark.sql import SparkSession
from pyspark.sql.functions import col
from pyspark.ml import Pipeline
from pyspark.ml.feature import StringIndexer, OneHotEncoder, VectorAssembler
from pyspark.ml.classification import RandomForestClassifier
from pyspark.ml.evaluation import BinaryClassificationEvaluator, MulticlassClassificationEvaluator
from include.config import (MLFLOW_URI, EXPERIMENT, MODEL_NAME, LABEL, NUM_FEATURES, CAT_FEATURE)

PARAMS = {"numTrees": 100, "maxDepth": 6, "seed": 42, "train_ratio": 0.8}

def train(parquet_path: str, report_path: str, run_id: str) -> dict:
    spark = (SparkSession.builder.master("local[2]").appName("churn_train")
             .config("spark.driver.memory", "1g").getOrCreate())
    try:
        df = spark.read.parquet(parquet_path).withColumn(LABEL, col(LABEL).cast("double"))
        r = PARAMS["train_ratio"]
        train_df, test_df = df.randomSplit([r, 1 - r], seed=PARAMS["seed"])

        pipe = Pipeline(stages=[
            StringIndexer(inputCol=CAT_FEATURE, outputCol="contract_idx", handleInvalid="keep"),
            OneHotEncoder(inputCols=["contract_idx"], outputCols=["contract_vec"]),
            VectorAssembler(inputCols=NUM_FEATURES + ["contract_vec"], outputCol="features"),
            RandomForestClassifier(labelCol=LABEL, featuresCol="features",
                                   numTrees=PARAMS["numTrees"], maxDepth=PARAMS["maxDepth"],
                                   seed=PARAMS["seed"]),
        ])

        mlflow.set_tracking_uri(MLFLOW_URI)
        mlflow.set_experiment(EXPERIMENT)
        with mlflow.start_run(run_name=f"airflow_{run_id}") as run:
            mlflow.set_tags({"airflow_run_id": run_id, "data": parquet_path, "framework": "spark-mllib"})
            mlflow.log_params({**PARAMS, "n_train": train_df.count(), "n_test": test_df.count()})

            model = pipe.fit(train_df)
            pred = model.transform(test_df)
            auc = BinaryClassificationEvaluator(labelCol=LABEL, metricName="areaUnderROC").evaluate(pred)
            acc = MulticlassClassificationEvaluator(labelCol=LABEL, metricName="accuracy").evaluate(pred)
            f1 = MulticlassClassificationEvaluator(labelCol=LABEL, metricName="f1").evaluate(pred)
            mlflow.log_metrics({"auc": auc, "accuracy": acc, "f1": f1})

            mlflow.log_artifact(report_path, artifact_path="data_validation")  # rapport GX
            info = mlflow.spark.log_model(model, "model", registered_model_name=MODEL_NAME)
            print(f"AUC={auc:.4f} ACC={acc:.4f} F1={f1:.4f} | run={run.info.run_id}")
            return {"mlflow_run_id": run.info.run_id,
                    "version": info.registered_model_version, "auc": auc}
    finally:
        spark.stop()
