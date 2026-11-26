# Step 1: Secure GitHub Private Repo Setup (`PR-Agent_Test`)

This guide walks through setting up a private GitHub repository (`PR-Agent_Test`) following essential industry-standard security practices before configuring `PR-Agent`.

---

## 1.1 Verify Two-Factor Authentication (2FA)

1. Go to **GitHub → Settings** (your profile icon, top-right) → **Password and authentication**.
2. Confirm **Two-factor authentication** is enabled (Authenticator app or Passkey).

---

## 1.2 Create the Private Repository `PR-Agent_Test`

1. Click the **`+`** icon (top-right) → **New repository**.
2. Fill in:
   - **Repository name**: `PR-Agent_Test`
   - **Visibility**: Select **Private**
   - **Initialize this repository**: Leave **Add a README**, **Add `.gitignore`**, and **Choose a license** all **unchecked / None** (we will generate clean, tailored files locally in Steps 2–3 and push them without merge conflicts).
3. Click **Create repository**.

---

## 1.3 Set Up Secure Local Authentication (Choose Option A or B)

Industry practice avoids passwords and classic full-account tokens. Pick one of the two methods below:

### Option A: SSH Key (Ed25519) — *Recommended*

Run these commands in **PowerShell**:

```powershell
# 1. Generate a modern Ed25519 SSH key (press Enter to accept default path; optional passphrase)
ssh-keygen -t ed25519 -C "nguyen.trannhatquang1011@gmail.com"

# 2. Copy your PUBLIC key to clipboard (never share the private key without .pub)
Get-Content "$HOME\.ssh\id_ed25519.pub" | Set-Clipboard
```

Then on GitHub:
1. Go to **GitHub → Settings (profile) → SSH and GPG keys → New SSH key**.
2. Title it (e.g., `Windows-Dev-Laptop`), paste the copied public key, and click **Add SSH key**.
3. Test the connection in PowerShell:
   ```powershell
   ssh -T git@github.com
   ```
   *(Type `yes` if prompted about authenticity. You should see `Hi <username>! You've successfully authenticated...`)*

### Option B: Fine-Grained Personal Access Token (HTTPS)

If you prefer HTTPS over SSH:
1. Go to **GitHub → Settings (profile) → Developer settings → Personal access tokens → Fine-grained tokens → Generate new token**.
2. Set:
   - **Token name**: `pr-agent-test-local`
   - **Expiration**: 30 or 90 days (avoid "No expiration")
   - **Repository access**: **Only select repositories** → select **`PR-Agent_Test`**
   - **Repository permissions**:
     - **Contents**: `Read and write`
     - **Workflows**: `Read and write` *(required to push `.github/workflows/pr_agent.yml`)*
     - **Pull requests**: `Read and write`
3. Generate and save the token securely (Windows Git Credential Manager will prompt for it on your first `git push`).

---

## 1.4 Store Your Google Gemini API Key in GitHub Actions Secrets

Never put API keys in code, committed `.env` files, or `.pr_agent.toml`.

1. Open your **`PR-Agent_Test`** repo on GitHub.
2. Go to **Settings** (repo tab) → **Secrets and variables** → **Actions**.
3. Click **New repository secret**:
   - **Name**: `GEMINI_API_KEY`
   - **Secret**: Paste your Google AI Studio API key from `aistudio.google.com`.
4. Click **Add secret**.

---

## 1.5 Verify GitHub Actions Permissions (Least Privilege)

1. In **`PR-Agent_Test` → Settings → Actions → General**.
2. Scroll to **Workflow permissions**:
   - Select **Read repository contents and packages permissions** (least-privilege default — our workflow YAML will explicitly request only `issues: write` and `pull-requests: write`).
3. Click **Save**.

---

## 1.6 Plan for Branch Protection on `main` (Timing Tip)

> [!TIP]
> **Wait until right after our first push to `main` in Step 3** before turning on "Require a pull request before merging"—otherwise GitHub will block your very first `git push -u origin main`.

Once our baseline code is on `main`, enable a **Repository Ruleset** on `main` (**Settings → Rules → Rulesets → New branch ruleset**):
- **Ruleset Name**: `protect-main`
- **Enforcement status**: `Active`
- **Target branches**: Include default branch (`main`)
- **Branch rules**:
  - **Restrict deletions** ✅
  - **Block force pushes** ✅
  - **Require a pull request before merging** ✅ *(Set Required approvals to `0` since you are testing solo, so you can merge PRs after PR-Agent reviews them.)*
