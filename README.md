# PR-Agent_Test — Data & ML Lakehouse Mock Repository

Static mock codebase for evaluating **PR-Agent** (powered by GitHub Actions + Google Gemini) across our company's Data & ML tech stack.

> **Note**: This repository contains static mock code for PR review & logic testing only. No live Kubernetes, MinIO, Trino, Feast, MLflow, Spark, or Airflow infrastructure is deployed.

## Tech Stack Covered

| Layer | Technology | Location |
| :--- | :--- | :--- |
| **Infrastructure** | Kubernetes (`K8s`) | `infra/k8s/` |
| **Lakehouse Storage** | `MinIO` + `Apache Iceberg` | `lakehouse/iceberg_minio/` |
| **Transformations & Query** | `dbt` + `Trino` | `dbt_features/` |
| **Feature Store** | `Feast` | `feature_store/feast/` |
| **Model Training & Registry** | `MLflow` + `LightGBM` | `training/mlflow_lightgbm/` |
| **Batch Inference** | `pandas` & `PySpark` | `inference/pandas_pipeline/`, `inference/pyspark_pipeline/` |
| **Orchestration** | `Apache Airflow` (`KubernetesPodOperator`) | `orchestration/airflow/dags/` |

## PR-Agent Setup

- Workflow: `.github/workflows/pr_agent.yml` (auto-runs `/describe` and `/review` on PR open/sync)
- Config: `.pr_agent.toml` (configured for `gemini/gemini-3.8-flash` with stack-specific review instructions)
- Step-by-step guides: `docs/`
