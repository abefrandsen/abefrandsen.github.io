# GitHub Pages Resume (`<username>.github.io`)

Single source of truth in `resume.md`. Every push to `main` automatically builds and publishes:

- `/` — Clean web resume
- `/resume.pdf` — Single-column, selectable-text PDF (ATS & LLM friendly)
- `/resume.md` — Raw agent-readable Markdown
- `/llms.txt` — Discovery index for AI agents

## Setup Steps

1. **Edit `resume.md`** with your real details (keep personal phone/address out of the public version).
2. **Create a public repo on GitHub** named `<your-github-username>.github.io`.
3. **Push this folder to that repo:**
   ```bash
   git init
   git branch -M main
   git add .
   git commit -m "Initial resume site"
   git remote add origin https://github.com/<your-github-username>/<your-github-username>.github.io.git
   git push -u origin main
   ```
4. **Enable GitHub Pages:**
   - Go to **Settings → Pages** in your repo.
   - Under **Build and deployment → Source**, select **GitHub Actions**.
   - Ensure **Enforce HTTPS** is checked.
5. Wait ~30 seconds for the Actions workflow to finish, then visit `https://<your-github-username>.github.io`.

## Local Preview

```bash
python3 build.py
python3 -m http.server -d dist 8000
```
Then open `http://localhost:8000` (you can also press `Ctrl/Cmd+P` → **Save as PDF** to preview the PDF layout locally).
