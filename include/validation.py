import json
import os
import pandas as pd
import great_expectations as gx
import great_expectations.expectations as gxe
from airflow.exceptions import AirflowFailException
from include.config import REPORT_DIR, NUM_FEATURES, CAT_FEATURE, LABEL

COLUMNS = ["customer_id", *NUM_FEATURES, CAT_FEATURE, LABEL]

def build_suite():
    exps = [
        gxe.ExpectTableColumnsToMatchSet(column_set=COLUMNS, exact_match=True),
        gxe.ExpectTableRowCountToBeBetween(min_value=1000, max_value=10_000_000),
        gxe.ExpectColumnValuesToBeUnique(column="customer_id"),
        gxe.ExpectColumnValuesToBeBetween(column="age", min_value=18, max_value=100),
        gxe.ExpectColumnValuesToBeBetween(column="tenure_months", min_value=0, max_value=120),
        gxe.ExpectColumnValuesToBeBetween(column="monthly_charges", min_value=0, max_value=500),
        gxe.ExpectColumnValuesToBeBetween(column="num_support_calls", min_value=0, max_value=50),
        gxe.ExpectColumnValuesToBeInSet(column=CAT_FEATURE, value_set=["monthly", "one_year", "two_year"]),
        gxe.ExpectColumnValuesToBeInSet(column=LABEL, value_set=[0, 1]),
        gxe.ExpectColumnMeanToBeBetween(column=LABEL, min_value=0.05, max_value=0.60),
    ]
    exps += [gxe.ExpectColumnValuesToNotBeNull(column=c) for c in COLUMNS]
    return gx.ExpectationSuite(name="churn_suite", expectations=exps)

def run_validation(df: pd.DataFrame):
    context = gx.get_context(mode="ephemeral")
    asset = context.data_sources.add_pandas("pd").add_dataframe_asset("churn")
    batch = (asset.add_batch_definition_whole_dataframe("whole")
             .get_batch(batch_parameters={"dataframe": df}))
    return batch.validate(build_suite())

def validate(parquet_path: str, run_id: str) -> str:
    df = pd.read_parquet(parquet_path)
    result = run_validation(df)
    d = result.to_json_dict()

    os.makedirs(REPORT_DIR, exist_ok=True)
    safe = run_id.replace(":", "_").replace("+", "_")
    report = os.path.join(REPORT_DIR, f"validation_{safe}.json")
    with open(report, "w") as f:
        json.dump(d, f, indent=2, default=str)

    failed = [(r["expectation_config"]["type"], r["expectation_config"]["kwargs"].get("column"))
              for r in d["results"] if not r["success"]]
    print(f"Succes={result.success} | {len(d['results'])} regles | {len(failed)} echecs : {failed}")
    if not result.success:
        # AirflowFailException : pas de retry, taches aval en upstream_failed
        raise AirflowFailException(f"Qualite KO ({len(failed)} regles). Rapport : {report}. Details : {failed}")
    return report
