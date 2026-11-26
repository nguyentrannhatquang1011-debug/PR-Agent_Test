# Step 4: 16-PR Test Suite — Step-by-Step Guide

This guide walks you through pushing **16 Pull Requests** (1 Happy Case + 1 Error Case for each of the 8 tech stack layers) from your local machine to your private GitHub repository `PR-Agent_Test` to test `PR-Agent` (`/describe` + `/review` powered by `gemini/gemini-3.8-flash`).

> [!IMPORTANT]
> **Gemini Free Tier Pacing Tip**: Open **one PR at a time** and wait **30–60 seconds** after PR-Agent finishes commenting before opening the next PR. This prevents hitting Google AI Studio Free Tier Requests-Per-Minute (RPM) rate limits.

---

## 4.1 The Standard 6-Step Loop for Every PR

Repeat this exact Git workflow for each PR (`PR #1` through `PR #16`). Every PR branches cleanly from `main` so each test is isolated:

```powershell
# 1. Always start from a clean, up-to-date main branch
git checkout main
git pull origin main

# 2. Create and switch to the PR branch (replace <branch-name> from the table below)
git checkout -b <branch-name>

# 3. Make the code change for this PR (edit/create the target file)
#    Tip: Ask your AI assistant "Generate PR #1" (or any PR #) to write the exact file changes for you!

# 4. Stage and commit your change
git add .
git commit -m "<commit-message>"

# 5. Push the branch to GitHub
git push -u origin <branch-name>
```

### 6. Open the Pull Request on GitHub & Watch PR-Agent
1. Open `https://github.com/nguyentrannhatquang1011-debug/PR-Agent_Test`.
2. GitHub will show a yellow banner: **`<branch-name> had recent pushes`** → click **Compare & pull request**.
3. Keep base branch as **`main`**, give it the PR title, and click **Create pull request**.
4. Wait ~20–45 seconds:
   - Go to the **Actions** tab (or stay on the PR page) and watch **Run PR-Agent** execute.
   - Return to the **Conversation** tab of your PR to inspect PR-Agent's auto-generated **`/describe`** summary and **`/review`** findings.
5. **Cleanup**: Do **not** merge Error-Case PRs into `main` (close them without merging after reviewing). You may merge Happy-Case PRs or close them to keep `main` clean—either way, run `git checkout main` before starting the next PR!

---

## 4.2 Complete 16-PR Test Matrix

### 1. Kubernetes (`K8s`)
| PR # | Case | Branch Name | Target File(s) | What It Tests / Expected PR-Agent Catch |
| :---: | :---: | :--- | :--- | :--- |
| **PR #1** | **Happy** | `feat/k8s-training-cronjob` | `infra/k8s/training-cronjob.yaml` | Clean K8s `CronJob` for LightGBM training: non-root `securityContext`, pinned image tag, CPU/mem `requests` & `limits`, `readOnlyRootFilesystem: true`, `secretRef`. **Expected**: Clean `/describe` & high score with zero false-positive security errors. |
| **PR #2** | **Error** | `test/k8s-manifest-bugs` | `infra/k8s/insecure-inference-deploy.yaml` | **Planted bugs**: `runAsUser: 0`, `privileged: true`, mutable `:latest` image tag, missing `resources` (`requests`/`limits`), missing `livenessProbe`/`readinessProbe`, overly permissive RBAC `ClusterRole` (`verbs: ["*"]`, `resources: ["*"]`). |

---

### 2. MinIO + Apache Iceberg
| PR # | Case | Branch Name | Target File(s) | What It Tests / Expected PR-Agent Catch |
| :---: | :---: | :--- | :--- | :--- |
| **PR #3** | **Happy** | `feat/iceberg-predictions-table` | `lakehouse/iceberg_minio/create_tables.sql`, `lakehouse/iceberg_minio/maintenance.sql` | Clean partitioned Iceberg predictions DDL (`days(inference_ts)`) on MinIO + `optimize` compaction & `expire_snapshots` maintenance. **Expected**: Clean summary & no false alarms. |
| **PR #4** | **Error** | `test/iceberg-minio-bugs` | `lakehouse/iceberg_minio/bad_lakehouse_ops.py`, `lakehouse/iceberg_minio/bad_table.sql` | **Planted bugs**: Missing `path.style.access = true` for MinIO, hardcoded MinIO secret key in Python, small-file explosion (row-by-row inserts in a loop), unbounded `DELETE` without partition filter, and partitioning Iceberg on high-cardinality `transaction_id`. |

---

### 3. dbt + Trino
| PR # | Case | Branch Name | Target File(s) | What It Tests / Expected PR-Agent Catch |
| :---: | :---: | :--- | :--- | :--- |
| **PR #5** | **Happy** | `feat/dbt-trino-avg-spend` | `dbt_features/models/marts/customer_features.sql`, `dbt_features/models/marts/schema.yml` | Adds `avg_30d_spend` safely (`COALESCE(..., 0.0)`, `NULLIF(COUNT(*), 0)`), preserves `{% if is_incremental() %}` filter, and adds `not_null` test in `schema.yml`. **Expected**: Clean review. |
| **PR #6** | **Error** | `test/dbt-trino-sql-bugs` | `dbt_features/models/marts/bad_customer_features.sql`, `dbt_features/trino_query_helper.py` | **Planted bugs**: `SELECT *` in incremental dbt model missing `is_incremental()` guard (full Iceberg scan), accidental many-to-many fan-out join, `VARCHAR` compared to `TIMESTAMP` in Trino, hardcoded table path instead of `{{ ref() }}`, missing `schema.yml` tests, and SQL injection via f-string in Trino Python helper. |

---

### 4. Feast Feature Store
| PR # | Case | Branch Name | Target File(s) | What It Tests / Expected PR-Agent Catch |
| :---: | :---: | :--- | :--- | :--- |
| **PR #7** | **Happy** | `feat/feast-spend-feature-view` | `feature_store/feast/feature_views.py` | Registers `avg_30d_spend` with `Float32` dtype, explicit `ttl=timedelta(days=30)`, and matching `customer` entity. **Expected**: Clean review. |
| **PR #8** | **Error** | `test/feast-feature-store-bugs` | `feature_store/feast/bad_feature_views.py`, `feature_store/feast/bad_retrieval.py` | **Planted bugs**: Point-in-time **data leakage** (future timestamps / missing proper `event_timestamp` alignment), mismatched entity join key (`user_id` vs `customer_id`), dtype mismatch (`Int64` vs `Float32` in dbt mart), and missing/unbounded `ttl`. |

---

### 5. MLflow + LightGBM
| PR # | Case | Branch Name | Target File(s) | What It Tests / Expected PR-Agent Catch |
| :---: | :---: | :--- | :--- | :--- |
| **PR #9** | **Happy** | `feat/mlflow-lgbm-early-stopping` | `training/mlflow_lightgbm/train_lgbm.py` | Adds `avg_30d_spend` to `FEATURE_COLS`, logs feature importance artifact cleanly inside `with mlflow.start_run()`, and preserves chronological split. **Expected**: Clean review. |
| **PR #10** | **Error** | `test/mlflow-lgbm-training-bugs` | `training/mlflow_lightgbm/bad_train_lgbm.py` | **Planted bugs**: **Target/data leakage** (fitting `StandardScaler` on full dataset before split + leaving target column in `X_train` + random `train_test_split` on time-series data), hardcoded MLflow/MinIO credentials, unclosed `mlflow.start_run()`, and LightGBM `objective="binary"` paired with incompatible `metric="rmse"`. |

---

### 6. pandas Batch Inference
| PR # | Case | Branch Name | Target File(s) | What It Tests / Expected PR-Agent Catch |
| :---: | :---: | :--- | :--- | :--- |
| **PR #11** | **Happy** | `feat/pandas-vectorized-scoring` | `inference/pandas_pipeline/batch_score_pandas.py` | Adds vectorized spend-ratio calculation (`np.where` / `clip`) and clean Parquet write to MinIO. **Expected**: Clean review. |
| **PR #12** | **Error** | `test/pandas-inference-bugs` | `inference/pandas_pipeline/bad_batch_score_pandas.py` | **Planted bugs**: Row-by-row `.iterrows()` mutation, chained indexing (`SettingWithCopyWarning`), division-by-zero / `NaN` propagation, loading entire unfiltered Iceberg table into RAM, mutable default argument (`def fn(cols=[])`), and bare `except: pass`. |

---

### 7. PySpark Batch Inference
| PR # | Case | Branch Name | Target File(s) | What It Tests / Expected PR-Agent Catch |
| :---: | :---: | :--- | :--- | :--- |
| **PR #13** | **Happy** | `feat/pyspark-broadcast-iceberg` | `inference/pyspark_pipeline/batch_score_spark.py` | Adds native Spark SQL `F.when()` transform and `F.broadcast()` lookup join before writing to Iceberg. **Expected**: Clean review. |
| **PR #14** | **Error** | `test/pyspark-inference-bugs` | `inference/pyspark_pipeline/bad_batch_score_spark.py` | **Planted bugs**: `.collect()` on full inference DataFrame (driver OOM), `.repartition(1)` bottleneck, slow Python `@udf` instead of native Spark SQL, missing `fs.s3a.path.style.access` for MinIO, and hardcoded S3A access/secret keys. |

---

### 8. Airflow (`KubernetesPodOperator`) & Cross-Stack
| PR # | Case | Branch Name | Target File(s) | What It Tests / Expected PR-Agent Catch |
| :---: | :---: | :--- | :--- | :--- |
| **PR #15** | **Happy** | `feat/airflow-training-kpo-task` | `orchestration/airflow/dags/batch_inference_dag.py` | Adds clean `KubernetesPodOperator` task for LightGBM training with `retries`, `execution_timeout`, K8s `Secret` envFrom, and valid order (`dbt >> feast >> train >> infer`). **Expected**: Clean review. |
| **PR #16** | **Error** | `test/airflow-cross-stack-bugs` | `orchestration/airflow/dags/bad_batch_inference_dag.py`, `dbt_features/models/marts/customer_features.sql` | **Planted bugs**: Heavy Trino DB query at top-level DAG parse time (stalls Airflow scheduler), dynamic `datetime.now()` `start_date`, missing `retries`/`execution_timeout`, plain-text MinIO secret in `env_vars`, inverted task order (`infer` before `feast_materialize`), plus cross-stack column rename in `dbt` breaking `Feast` & `pandas`. |

---

## 4.3 Optional Interactive Commands to Try on Any PR

Once PR-Agent finishes its automatic `/describe` and `/review` comments, you can test interactive commands by posting a PR comment:
- **`/improve`** — Generates committable inline code fixes.
- **`/ask Does this PR introduce any data leakage, driver OOM, or MinIO connectivity bugs?`** — Tests deep stack reasoning.
- **`/add_docs`** — Generates docstrings for new Python functions.

---

## 4.4 How to Proceed Right Now

Tell me which PR(s) you want to start with—for example:
- **"Create PR #1 and PR #2"** (I will switch to the branch, create the files, commit, and give you the exact `git push` command!)
- Or **"Start with PR #1"** if you want to test one PR at a time.
