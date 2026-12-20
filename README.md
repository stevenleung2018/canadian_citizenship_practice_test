# Canadian Citizenship Practice Test (Unofficial)

[![CI](https://github.com/stevenleung2018/canadian_citizenship_practice_test/actions/workflows/ci.yml/badge.svg)](https://github.com/stevenleung2018/canadian_citizenship_practice_test/actions/workflows/ci.yml)
[![CD](https://github.com/stevenleung2018/canadian_citizenship_practice_test/actions/workflows/deploy-posit-connect-cloud.yml/badge.svg)](https://github.com/stevenleung2018/canadian_citizenship_practice_test/actions/workflows/deploy-posit-connect-cloud.yml)

## Disclaimer

This is an unofficial application and is not affiliated with or endorsed by the
Government of Canada. I am not responsible for any damages caused by using this
application.

This repository includes a Shiny for Python practice test in [`src/app.py`](src/app.py).
The application version is stored in [`version.txt`](version.txt) and displayed with
the current question-pool verification counts.

The app randomly selects 20 questions while ensuring that every study guide section is
represented. It shows one question at a time, calculates the final score, and reviews
each answer after submission.

The app is available on Posit Connect Cloud: [Canadian Citizenship Practice Test (Unofficial)](https://stevenleung-canadian-citizenship-practice-test-unofficial.share.connect.posit.cloud)

### Run locally

Please use Python 3.14. Do not use Python 3.15 because it is not supported by Posit Connect Cloud.
```bash
python -m pip install -r requirements.txt
shiny run --reload src/app.py
```

### Run tests

Install the development dependencies and run pytest:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest
```

For deployment on Posit Connect Cloud, deploy the repository root with the
`src.app` entry point and the repository's `requirements.txt`. This includes the
root-level `data/questions/questions.csv` used by the application.

### Continuous integration and deployment

The CI workflow in `.github/workflows/ci.yml` runs the pytest suite and validates the
question data for pushes and pull requests.

The CD workflow in `.github/workflows/deploy-posit-connect-cloud.yml` validates and
deploys updates to the existing Posit Connect Cloud content whenever `main` is updated.
It can also be started manually from the Actions tab.

