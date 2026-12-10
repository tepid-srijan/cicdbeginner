# CI/CD Starter (Python)

![CI](https://github.com/YOUR_USERNAME/cicd-starter/actions/workflows/ci.yml/badge.svg)
![Docker](https://github.com/YOUR_USERNAME/cicd-starter/actions/workflows/docker.yml/badge.svg)

A tiny FastAPI to-do API wrapped in a real CI/CD pipeline. The app is
deliberately simple so you can focus on the automation around it.

## What's inside

```
app/main.py                    # the API (health check + CRUD for todos)
tests/test_main.py             # pytest tests
Dockerfile                     # multi-stage, non-root, with a healthcheck
.github/workflows/ci.yml       # lint -> test on Python 3.11/3.12/3.13
.github/workflows/docker.yml   # build -> smoke test -> push to ghcr.io
.github/dependabot.yml         # automatic dependency-update PRs
```

## How the pipeline flows

```
git push / pull request
        │
        ▼
   ┌─────────┐     ┌──────────────────────────┐
   │  lint   │ ──▶ │ test (3 Python versions) │      ci.yml
   └─────────┘     └──────────────────────────┘

   ┌──────────────┐   ┌────────────┐   ┌──────────────────┐
   │ docker build │ ▶ │ smoke test │ ▶ │ push to ghcr.io  │  docker.yml
   └──────────────┘   └────────────┘   └──────────────────┘
                                         (main and tags only)
```

## Run it locally first

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt

ruff format --check . && ruff check .   # what the lint job runs
pytest --cov=app                        # what the test job runs
uvicorn app.main:app --reload           # open http://localhost:8000/docs
```

With Docker installed:

```bash
docker build -t cicd-starter --build-arg APP_VERSION=local .
docker run -p 8000:8000 cicd-starter
curl localhost:8000/health
```

## Put it on GitHub

```bash
git init && git add . && git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/cicd-starter.git
git push -u origin main
```

Then open the **Actions** tab on GitHub and watch both workflows run.
Replace `YOUR_USERNAME` in the badges at the top of this README.

---

## Learning exercises (do them in order)

Each one teaches one CI/CD idea. Do them on a branch and open a pull
request so you can see the checks run on the PR.

**1. Break the build on purpose.**
Change an assertion in `tests/test_main.py` so it fails, push it, and watch
CI go red. Read the logs, fix it, and watch it go green. Then do the same
with a lint error (an unused import).

**2. Protect `main`.**
Settings → Branches → add a rule for `main`: require a pull request and
require the `lint` and `test` checks to pass. Now broken code can't be merged.

**3. Add a feature, test first.**
Add `GET /todos?done=true` filtering. Write the test first, watch CI fail,
then implement it. This is the everyday rhythm of working with CI.

**4. Drop the coverage gate.**
`pyproject.toml` has `fail_under = 80`. Add an endpoint with no tests and
watch the build fail. Coverage gates keep untested code out.

**5. Ship a release.**
```bash
git tag v0.1.0 && git push origin v0.1.0
```
The Docker workflow publishes `ghcr.io/you/cicd-starter:0.1.0` and `:latest`.
Find it under your GitHub profile → Packages, then pull and run it anywhere:
`docker run -p 8000:8000 ghcr.io/you/cicd-starter:0.1.0`
and check that `/health` shows the commit SHA.

**6. Add a security scan.**
Add a step to `docker.yml` after the build that runs
[Trivy](https://github.com/aquasecurity/trivy-action) on `cicd-starter:test`
and fails on `CRITICAL` vulnerabilities.

**7. Add a scheduled job.**
Create `.github/workflows/nightly.yml` with `on: schedule: - cron: "30 3 * * *"`
that runs the full test suite every night (cron is in UTC, so this is 9:00 IST).

**8. Deploy it for real.**
Pick one:
- **Render / Railway / Fly.io** (free tiers): point them at your ghcr.io image
  or repo and trigger a deploy from a workflow step using their deploy hook.
- **A VPS or AWS EC2**: add a `deploy` job that runs after `build` on `main`,
  SSHes in (key stored in repo **Secrets**), runs `docker pull` + restart,
  then curls `/health` and rolls back if it fails.

**9. Add a manual approval before production.**
Settings → Environments → create `production` with required reviewers, then
add `environment: production` to your deploy job. Now deploys wait for a click.

After these, good next steps are Terraform (infrastructure as code) and
Kubernetes with Argo CD (GitOps).


## About
Built by Srijan while learning CI/CD and GitHub.
