# Step 2: Install & Configure PR-Agent (GitHub Actions + Google Gemini)

This guide explains the two files we created to wire **PR-Agent** into your private `PR-Agent_Test` repository using **GitHub Actions** and your **Google AI Studio Free Tier** key.

---

## 2.1 Files Created

1. **[`.github/workflows/pr_agent.yml`](../.github/workflows/pr_agent.yml)** — Runs PR-Agent automatically inside GitHub Actions whenever a PR is opened, updated, or commented on.
2. **[`.pr_agent.toml`](../.pr_agent.toml)** — Repository-level configuration controlling PR-Agent's behavior, security checks, and tech-stack-specific review instructions.

> [!IMPORTANT]
> Both files **must be pushed and present on your `main` branch** before you open Pull Requests. GitHub Actions only triggers workflows that exist on the target/default branch.

---

## 2.2 How the Workflow Works (`.github/workflows/pr_agent.yml`)

| Setting | Purpose |
| :--- | :--- |
| `on.pull_request` (`opened`, `reopened`, `ready_for_review`, `synchronize`) | Triggers PR-Agent automatically when you open a PR or push new commits to an open PR. |
| `on.issue_comment` (`created`, `edited`) | Lets you trigger manual commands by commenting `/review`, `/describe`, `/improve`, or `/ask ...` on any PR. |
| `if: github.event.sender.type != 'Bot'` | Prevents infinite loops where PR-Agent triggers itself by posting a comment. |
| `permissions` (`contents: read`, `issues: write`, `pull-requests: write`) | Least-privilege permissions so PR-Agent can read diffs and post comments/labels without write access to your code. |
| `GOOGLE_AI_STUDIO.GEMINI_API_KEY: ${{ secrets.GEMINI_API_KEY }}` | Securely injects your Google AI Studio key from GitHub Actions Secrets (configured in Step 1.4). |
| `config.model: "gemini/gemini-3.8-flash"` | Tells PR-Agent's LiteLLM router to call Google AI Studio's Gemini 3.8 Flash model (the `gemini/` prefix is required). |
| `auto_describe: "true"`, `auto_review: "true"`, `auto_improve: "false"` | Automatically runs **`/describe` and `/review` only**, conserving your Gemini Free Tier rate limits. You can still comment `/improve` manually on any PR whenever you want code suggestions! |

---

## 2.3 How `.pr_agent.toml` Enhances Tech-Stack Understanding

In `.pr_agent.toml`, we enabled:
- **`require_security_review = true`** — Forces PR-Agent to explicitly report security vulnerabilities (hardcoded MinIO/MLflow keys, SQL injection, privileged K8s pods).
- **`require_score_review = true`** & **`require_tests_review = true`** — Gives each PR a review score and checks whether dbt/Python tests were included.
- **`extra_instructions`** — Gives PR-Agent domain context about your company's exact stack (`K8s`, `MinIO` + `Iceberg`, `dbt` + `Trino`, `Feast`, `MLflow` + `LightGBM`, `pandas`, `PySpark`, `Airflow`) so it knows *what* to look for.

> [!TIP]
> **Experiment Idea for Step 5**: After running a few PRs *with* `extra_instructions`, you can also test removing `extra_instructions` on a PR to see how well PR-Agent understands your stack "out of the box" vs. with custom company guidelines!

---

## 2.4 Google Gemini Free Tier Tips & Troubleshooting

1. **Wait ~15–30 seconds between opening PRs**: Google AI Studio Free Tier has Requests-Per-Minute (RPM) limits. Running auto `/describe` + `/review` makes ~2–3 LLM calls per PR, so opening 1 PR at a time avoids `429 Resource Exhausted` errors.
2. **If a GitHub Action run fails**, check **Actions tab → Run PR-Agent → PR-Agent Action Step** logs:
   - `API_KEY_INVALID` / `AuthenticationError` → Double-check that your secret in **Settings → Secrets and variables → Actions** is named **exact match**: `GEMINI_API_KEY`.
   - `403 Resource not accessible by integration` → Check **Step 1.5** (Actions permissions) and verify `permissions:` in `pr_agent.yml`.
   - `429 Too Many Requests` → Wait 60 seconds and click **Re-run failed jobs** in the Actions tab, or comment `/review` on the PR.
3. **Want to test a stronger Gemini model?** You can change `gemini/gemini-3.8-flash` to `gemini/gemini-2.5-pro` in both `.pr_agent.toml` and `.github/workflows/pr_agent.yml` (note that Pro has lower Free Tier RPM/RPD limits than Flash).

---

## Next Step

Once you've reviewed these files, we are ready for **Step 3: Scaffold the Clean Baseline Mock Codebase (`main` Branch)** and make our initial push to GitHub `PR-Agent_Test`!
