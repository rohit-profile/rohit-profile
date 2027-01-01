# Setup

## 1. Upload
Your profile repository is `rohit-profile/rohit-profile`. Your old README points to `assets/visual-01.svg`
while the files sit in `assets/visuals/`, so this package replaces both.

Git keeps hidden folders such as `.github` reliably, so use it rather than drag-and-drop:

```bash
git clone https://github.com/rohit-profile/rohit-profile.git
cd rohit-profile
git rm -r assets snake.yml UPLOAD-INSTRUCTIONS.txt
cp -R /path/to/rohit-profile-premium/. .
git add -A
git commit -m "Redesign profile"
git push
```

## 2. Turn on the automation
1. Repository **Settings > Actions > General > Workflow permissions**: choose **Read and write permissions**.
2. **Actions** tab: run **Update profile graphics**, then **Generate contribution snake** (Run workflow).
3. Both then run daily. Until the first run, the analytics cards say they are waiting for data.

Notes
- Live numbers come from GitHub's API and the Platane/snk action. Images are committed into your repo, so the README loads nothing from other hosts.
- Only public, non-fork repositories are counted. The streak covers the last 12 months.
- GitHub may pause scheduled workflows in a repository with no activity for 60 days.

## 3. Personalize
- **Contact links:** edit the Connect section of `README.md`.
- **Project links:** each card has a comment showing the line to add once a repository is public.
- **Project wording:** keep only work you have done; cards describe project scope, not results.
- **Skills and learning status:** check the "learning" labels and the status table.
- Edit `scripts/build_readme.py` to keep changes across rebuilds.

## Local commands
```bash
pip install -r requirements.txt
python scripts/generate_assets.py    # rebuild artwork (keeps real statistics)
python scripts/build_readme.py       # rebuild README.md
python scripts/optimize_images.py
python scripts/validate_assets.py
```

## What GitHub allows
README pages run no JavaScript or custom CSS. Motion comes from GIFs and animated SVG files.
The menu drawn inside the hero banner is artwork; the buttons under it are the real links.
