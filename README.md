# GitHub Pages Resume (`abefrandsen.github.io`)

Single source of truth in `resume.md`. Every push to `main` automatically builds and publishes:

- `/` — Clean web resume
- `/resume.pdf` — Single-column, selectable-text PDF (ATS & LLM friendly)
- `/resume.md` — Raw agent-readable Markdown
- `/llms.txt` — Discovery index for AI agents

## Local Preview

```bash
python3 build.py
python3 -m http.server -d dist 8000
```
Then open `http://localhost:8000` (you can also press `Ctrl/Cmd+P` → **Save as PDF** to preview the PDF layout locally).
