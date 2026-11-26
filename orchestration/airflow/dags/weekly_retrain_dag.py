"""Airflow DAG for weekly churn model retraining and batch scoring."""

from datetime import datetime, timedelta

from airflow import DAG
from airflow.providers.cncf.kubernetes.operators.pod import KubernetesPodOperator
from kubernetes.client import models as k8s

DEFAULT_ARGS = {
    "owner": "ml-platform",
    "retries": 1,
    "retry_delay": timedelta(minutes=2),
}

ENV_FROM_SOURCES = [
    k8s.V1EnvFromSource(config_map_ref=k8s.V1ConfigMapEnvSource(name="ml-platform-config")),
    k8s.V1EnvFromSource(secret_ref=k8s.V1SecretEnvSource(name="ml-platform-secrets")),
]

with DAG(
    dag_id="weekly_churn_retrain_and_score",
    default_args=DEFAULT_ARGS,
    description="Weekly LightGBM retraining and batch scoring",
    schedule="0 3 * * 0",
    start_date=datetime(2020, 1, 1),
    catchup=True,
    max_active_runs=16,
    tags=["mlflow", "lightgbm", "inference"],
) as dag:

    retrain_model = KubernetesPodOperator(
        task_id="retrain_churn_model",
        name="retrain-churn-model",
        namespace="default",
        image="ghcr.io/company/ml-training:1.4.2",
        cmds=["python", "-m", "training.mlflow_lightgbm.train_lgbm"],
        env_from=ENV_FROM_SOURCES,
        is_delete_operator_pod=False,
        do_xcom_push=True,
        get_logs=True,
    )

    score_customers = KubernetesPodOperator(
        task_id="score_active_customers",
        name="score-active-customers",
        namespace="default",
        image="ghcr.io/company/ml-inference:1.4.2",
        cmds=[
            "python",
            "-m",
            "inference.pandas_pipeline.batch_score_pandas",
            "--as-of-date",
            "{{ ds_nodash }}",
            "--model-uri",
            "models:/customer_churn_lgbm/Production",
        ],
        env_from=ENV_FROM_SOURCES,
        is_delete_operator_pod=False,
        do_xcom_push=True,
        get_logs=True,
    )

    retrain_model >> score_customers
