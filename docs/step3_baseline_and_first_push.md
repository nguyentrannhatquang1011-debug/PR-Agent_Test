# Step 3: Push Baseline Mock Codebase & Protect `main`

Your local repository in `c:\Users\nguye\Coding_Project\PR-Agent_Test` now contains the clean baseline mock codebase covering all 8 layers of your tech stack, plus `.github/workflows/pr_agent.yml` and `.pr_agent.toml`.

---

## 3.1 Initialize Git, Commit, and Push `main`

Run these commands in **PowerShell** inside `c:\Users\nguye\Coding_Project\PR-Agent_Test`:

```powershell
# 1. Initialize Git with 'main' as default branch
git init -b main

# 2. Check status (verify .env or secrets are NOT listed)
git status

# 3. Stage and commit the clean baseline + PR-Agent config
git add .
git commit -m "chore: scaffold baseline lakehouse mock repo and PR-Agent config"

# 4. Connect to your private GitHub repo (choose ONE based on Step 1.3):
# Option A (SSH - recommended):
git remote add origin git@github.com:<YOUR_GITHUB_USERNAME>/PR-Agent_Test.git

# Option B (HTTPS with Fine-Grained PAT):
# git remote add origin https://github.com/<YOUR_GITHUB_USERNAME>/PR-Agent_Test.git

# 5. Push baseline to GitHub
git push -u origin main
```

---

## 3.2 Enable Branch Protection on `main` (Now That `main` Exists!)

Now that `main` is pushed to GitHub, lock it down so every future change goes through a Pull Request and triggers **PR-Agent**:

1. Open **`PR-Agent_Test`** on GitHub → **Settings** → **Rules** → **Rulesets**.
2. Click **New ruleset** → **New branch ruleset**.
3. Configure:
   - **Ruleset Name**: `protect-main`
   - **Enforcement status**: `Active`
   - **Target branches**: Click **Add target** → **Include default branch**
   - **Branch rules** (check these):
     - **Restrict deletions** ✅
     - **Block force pushes** ✅
     - **Require a pull request before merging** ✅ *(Set **Required approvals** to `0` so you can still merge solo after PR-Agent reviews)*
4. Click **Create**.

---

## Next Step

Once your baseline `main` branch is pushed and protected, reply **"Step 4"** and we will start running the **16-PR Test Suite** (1 Happy Case + 1 Error Case per tech stack)!
