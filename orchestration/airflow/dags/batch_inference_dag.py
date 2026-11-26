"""Airflow DAG orchestrating dbt -> Feast -> MLflow/pandas Batch Inference via KubernetesPodOperator."""

from datetime import datetime, timedelta

from airflow import DAG
from airflow.providers.cncf.kubernetes.operators.pod import KubernetesPodOperator
from kubernetes.client import models as k8s

DEFAULT_ARGS = {
    "owner": "ml-platform",
    "depends_on_past": False,
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
    "execution_timeout": timedelta(hours=1),
}

ENV_FROM_SOURCES = [
    k8s.V1EnvFromSource(config_map_ref=k8s.V1ConfigMapEnvSource(name="ml-platform-config")),
    k8s.V1EnvFromSource(secret_ref=k8s.V1SecretEnvSource(name="ml-platform-secrets")),
]

with DAG(
    dag_id="lakehouse_batch_inference",
    default_args=DEFAULT_ARGS,
    description="Run dbt features on Trino, materialize Feast, and score batch inference",
    schedule="0 2 * * *",
    start_date=datetime(2026, 1, 1),
    catchup=False,
    max_active_runs=1,
    tags=["lakehouse", "feast", "mlflow", "inference"],
) as dag:

    run_dbt_features = KubernetesPodOperator(
        task_id="dbt_build_customer_features",
        name="dbt-build-features",
        namespace="ml-platform",
        image="ghcr.io/company/dbt-trino:1.8.2",
        cmds=["dbt", "build", "--select", "stg_transactions+"],
        env_from=ENV_FROM_SOURCES,
        is_delete_operator_pod=True,
        get_logs=True,
    )

    feast_materialize = KubernetesPodOperator(
        task_id="feast_materialize_incremental",
        name="feast-materialize",
        namespace="ml-platform",
        image="ghcr.io/company/feast-runner:0.40.1",
        cmds=["feast", "materialize-incremental", "{{ data_interval_end.isoformat() }}"],
        env_from=ENV_FROM_SOURCES,
        is_delete_operator_pod=True,
        get_logs=True,
    )

    train_churn_model = KubernetesPodOperator(
        task_id="train_churn_lgbm_model",
        name="train-churn-lgbm",
        namespace="ml-platform",
        image="ghcr.io/company/ml-training:1.4.2",
        cmds=["python", "-m", "training.mlflow_lightgbm.train_lgbm"],
        env_from=ENV_FROM_SOURCES,
        is_delete_operator_pod=True,
        get_logs=True,
    )

    pandas_batch_inference = KubernetesPodOperator(
        task_id="pandas_batch_inference",
        name="pandas-batch-inference",
        namespace="ml-platform",
        image="ghcr.io/company/ml-inference:1.4.2",
        cmds=[
            "python",
            "-m",
            "inference.pandas_pipeline.batch_score_pandas",
            "--as-of-date",
            "{{ ds }}",
        ],
        env_from=ENV_FROM_SOURCES,
        is_delete_operator_pod=True,
        get_logs=True,
    )

    run_dbt_features >> feast_materialize >> train_churn_model >> pandas_batch_inference
