"""Write README.md from the content below. Edit here, then run: python scripts/build_readme.py
(Running this resets the auto-generated repository list until the workflow runs again.)"""
from common import ROOT
from generate_assets import SECTIONS, SPECS

TITLES = dict(SECTIONS)


def img(path, alt, width="100%"):
    return f'<img src="assets/{path}" width="{width}" alt="{alt}">'


def divider(name):
    return img(f"dividers/{name}.svg", "")


def section(slug):
    return f'<a id="{slug}"></a>\n\n{img(f"decorations/header-{slug}.svg", TITLES[slug].title())}\n'


def center(*parts):
    return '<div align="center">\n\n' + "\n".join(parts) + "\n\n</div>"


def icon_row(*names):
    return "\n".join(img(f"icons/{n}.svg", n, "11%") for n in names)


def project(slug, title, desc, tech):
    return (f'<td width="50%" valign="top">\n{img(f"projects/{slug}.svg", title + " illustration")}\n'
            f"<h3>{title}</h3>\n<p>{desc}</p>\n<p><b>Stack:</b> {tech}</p>\n"
            f"<p><sub>Repository: not linked yet</sub></p>\n"
            f"<!-- When published, replace the line above with: <p><a href=\"https://github.com/rohit-profile/REPO-NAME\">View repository</a></p> -->\n</td>")


P = [("laptop-price", "Laptop Price Prediction", "Regression on laptop specifications: cleaning inconsistent records, encoding categories, comparing error metrics and explaining what drives price.", "Python · Pandas · Scikit-learn · Gradient Boosting"),
     ("customer-churn", "Customer Churn Prediction", "Classification on tenure, service and account patterns, judged with precision, recall, F1 and ROC-AUC.", "Python · Pandas · Scikit-learn"),
     ("movie-recommender", "Movie Recommendation System", "Content similarity and ranking on TMDB movie metadata, with relevance checked on sample cases.", "Python · Pandas · Scikit-learn · TMDB"),
     ("plant-disease", "Plant Disease Detection", "CNN image classifier for plant leaves, reviewing class-level performance and common errors.", "TensorFlow · Keras · CNN"),
     ("emotion-recognition", "Facial Emotion Recognition", "CNN emotion classification on FER-2013, with confusion analysis and an application workflow.", "TensorFlow · OpenCV · Flask"),
     ("sales-dashboard", "Sales Analytics Dashboard", "Revenue, order, product and time-trend analysis with clear KPIs, interactive charts and filters.", "Pandas · Plotly · EDA")]

out = [center(img("banners/hero-banner.svg", "Rohit Kumar, aspiring data scientist and ML enthusiast"),
              img("animations/typing-intro.svg", "Data Science, Machine Learning, Python, SQL, Deep Learning. Turning data into insights.", "90%"))]
links = [("projects", "projects"), ("skills", "tech-stack"), ("workflow", "workflow"), ("analytics", "analytics"), ("connect", "connect")]
out.append('<p align="center">\n' + "\n".join(f'<a href="#{a}">{img(f"decorations/nav-{n}.svg", n.title(), "15%")}</a>' for n, a in links)
           + f'\n<a href="https://github.com/rohit-profile">{img("decorations/nav-github.svg", "GitHub profile", "15%")}</a>\n</p>')
out += [divider("neon-divider"), section("about"),
        img("decorations/profile-orbit.svg", "", "24%").replace('<img ', '<img align="right" '),
        "Hi, I'm **Rohit Kumar**, an aspiring Data Scientist and Machine Learning enthusiast. I enjoy the whole data lifecycle: collecting and cleaning data, exploring patterns, building predictive models, evaluating them and explaining what they mean.",
        "| Area | Focus |\n|---|---|\n| **Data Science interests** | Exploratory analysis, statistical thinking, visual storytelling |\n| **ML interests** | Supervised and unsupervised learning, computer vision, model evaluation |\n| **Technical focus** | Python, SQL, feature engineering, validation |\n| **Learning now** | Deep learning practice, deployment and MLOps foundations |\n| **Goal** | Grow as a Data Scientist through end-to-end, well-documented projects |",
        '<br clear="right">', center(img("decorations/terminal.svg", "Terminal card describing Rohit's focus", "70%")),
        divider("pulse-divider"), section("tech-stack")]
for title, icons, extra in [
        ("Programming and querying", ("python", "sql"), ""),
        ("Data analysis and statistics", ("pandas", "numpy"), "Also: SciPy · Statsmodels. Learning interest: Polars"),
        ("Visualization and BI", ("matplotlib", "seaborn", "plotly"), "Also: Power BI · Dashboarding"),
        ("Machine learning", ("scikitlearn",), "Also: XGBoost. Learning interest: LightGBM"),
        ("Deep learning and vision", ("tensorflow", "keras", "opencv", "pytorch"), "PyTorch is a learning interest"),
        ("AI and NLP", (), "Exploring: NLP. Learning interests: Transformers · LLMs"),
        ("Databases (learning interests)", ("mysql", "postgresql", "mongodb"), ""),
        ("Development", ("git", "github", "jupyter", "docker"), "Also: VS Code · Flask · Streamlit · REST APIs. Docker is on my roadmap")]:
    out.append(f"#### {title}")
    if icons:
        out.append("<p>\n" + icon_row(*icons) + "\n</p>")
    if extra:
        out.append(extra)
out += [divider("node-divider"), section("specializations"), "Areas I practise and explore.",
        center(*[img(f"illustrations/spec-{s}.svg", f"{t}: {d}", "32%") for s, t, _, d in SPECS]),
        divider("gradient-separator"), section("projects"),
        "Portfolio projects and what each one covers. Repository links are added as each is published.",
        "<table>\n" + "\n".join("<tr>\n" + project(*P[i]) + "\n" + project(*P[i + 1]) + "\n</tr>" for i in range(0, 6, 2)) + "\n</table>",
        "#### Public repositories", "<!-- REPOS:START -->\n_This list fills in from GitHub after the first run of the **Update profile graphics** workflow._\n<!-- REPOS:END -->",
        divider("dot-divider"), section("workflow"),
        center(img("illustrations/diagram-workflow.svg", "Data collection, cleaning, exploratory analysis, feature engineering, model development, evaluation, deployment, monitoring")),
        "<details>\n<summary><b>What happens at each stage</b></summary>\n\n| Stage | Practice |\n|---|---|\n| Collection | Understand the question, sources, schema and target |\n| Cleaning | Fix types and duplicates; treat missing values and outliers with a stated reason |\n| EDA | Study distributions, relationships, imbalance and possible leakage |\n| Features | Encode, scale and create variables inside a pipeline |\n| Development | Start with a simple baseline, then compare stronger models |\n| Evaluation | Pick metrics that match the cost of errors; keep a held-out test set |\n| Deployment | Save pipeline and model together; serve through an app or API |\n| Monitoring | Watch data drift and error rates; retrain when needed |\n\n</details>",
        section("concepts")]
for heading, notes, files in [
        ("Preprocessing, missing values, outliers", "Split before fitting anything that learns from data. Ask why a value is missing before filling it. An outlier may be an error or the most interesting row.", ("preprocessing", "missing-outliers")),
        ("Hypothesis testing and feature selection", "Fix the hypothesis and significance level first, then report the effect size with the p-value. Select features inside cross-validation so the score stays honest.", ("hypothesis-testing", "feature-selection")),
        ("Training, cross-validation, tuning", "Use stratified folds for imbalanced classes and time-ordered splits for time series. Random search often covers large search spaces more efficiently than a grid.", ("cross-validation", "hyperparameter-tuning")),
        ("Classification, regression, clustering", "Accuracy can mislead on imbalanced data. RMSE punishes large errors more than MAE. Scale features before distance-based clustering.", ("problem-types",)),
        ("Interpretability, deep learning, deployment", "Explain predictions and check failure cases. Use a validation curve to spot overfitting. Ship the preprocessing together with the model.", ("interpretability", "deep-learning", "model-deployment"))]:
    body = "\n\n".join(img(f"illustrations/diagram-{f}.svg", f.replace("-", " ") + " diagram") for f in files)
    out.append(f"<details{' open' if files[0] == 'preprocessing' else ''}>\n<summary><b>{heading}</b></summary>\n\n{notes}\n\n{body}\n\n</details>")
out.append(center(img("decorations/insight-quote.svg", "A model is only as trustworthy as the way it was validated.")))
g = ["neural-network", "ai-brain", "data-processing", "kmeans-clustering", "gradient-descent", "decision-boundary",
     "data-analytics", "python-developer", "code-stream", "tech-orbit", "cyber-rings", "digital-particles"]
cell = lambda n: img(f"gifs/{n}.gif", n.replace("-", " ") + " animation", "49%")
out += [divider("neon-divider"), section("motion"), center(*map(cell, g[:6])),
        "<details>\n<summary><b>More from the lab</b></summary>\n\n" + center(*map(cell, g[6:])) + "\n\n</details>",
        divider("pulse-divider"), section("analytics"),
        center(img("statistics/overview.svg", "Repository overview", "49%"), img("statistics/languages.svg", "Most-used languages", "49%"),
               img("statistics/calendar.svg", "Contribution calendar"),
               img("statistics/streak.svg", "Contribution streak", "49%"), img("statistics/activity.svg", "Monthly contribution activity", "49%"),
               img("statistics/snake.svg", "Contribution snake animation")),
        divider("node-divider"), section("learning"),
        "| Topic | Status |\n|---|---|\n| Python and core data analysis | ✅ Practised |\n| Introductory ML projects | ✅ Practised |\n| Advanced SQL | 🔷 On roadmap |\n| Advanced Machine Learning (statistics, interpretation) | 🔷 On roadmap |\n| Deep Learning | 🔷 On roadmap |\n| MLOps (deployment, Docker) | 🔷 On roadmap |\n| Data Engineering | 🔹 Exploring |\n| Generative AI | ▫️ Interest |\n| LLM Applications | ▫️ Interest |",
        center(img("decorations/dashboard-illustration.svg", "Decorative data dashboard illustration", "70%")),
        divider("gradient-separator"), section("connect"),
        center("**GitHub:** [rohit-profile](https://github.com/rohit-profile)  \n**LinkedIn:** _to be added_ · **Email:** _to be added_ · **Portfolio:** _to be added_",
               "<!-- Replace the line above, for example:\n[LinkedIn](https://www.linkedin.com/in/YOUR-ID) · [Email](mailto:you@example.com) · [Portfolio](https://your-site.example) -->"),
        img("banners/footer.svg", "Curious about data, honest about results. Thanks for visiting.")]

(ROOT / "README.md").write_text("\n\n".join(out) + "\n", encoding="utf-8")
print("README.md written")
