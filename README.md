# Canadian Citizenship Practice Test (Unofficial)

[![CI](https://github.com/stevenleung2018/canadian_citizenship_practice_test/actions/workflows/ci.yml/badge.svg)](https://github.com/stevenleung2018/canadian_citizenship_practice_test/actions/workflows/ci.yml)
[![CD](https://github.com/stevenleung2018/canadian_citizenship_practice_test/actions/workflows/deploy-posit-connect-cloud.yml/badge.svg)](https://github.com/stevenleung2018/canadian_citizenship_practice_test/actions/workflows/deploy-posit-connect-cloud.yml)
[![codecov](https://codecov.io/gh/stevenleung2018/canadian_citizenship_practice_test/branch/main/graph/badge.svg)](https://codecov.io/gh/stevenleung2018/canadian_citizenship_practice_test)

## Disclaimer

This is an unofficial application and is not affiliated with or endorsed by the
Government of Canada. I am not responsible for any damages caused by using this
application.

This repository includes a Shiny for Python practice test in [`src/app.py`](src/app.py).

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

Install the development dependencies and run pytest with coverage reporting:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest
```

The run produces a terminal summary and `coverage.xml`, which the CI workflow uploads
to Codecov.

For deployment on Posit Connect Cloud, set the entry point to `src/app.py` and include
the repository's `requirements.txt`. The app resolves the question CSV relative to the
repository, so it is also available during deployment.

### Continuous integration and deployment

The CI workflow in `.github/workflows/ci.yml` runs the pytest suite and validates the
question data for pushes and pull requests.

The CD workflow in `.github/workflows/deploy-posit-connect-cloud.yml` validates and
deploys updates to the existing Posit Connect Cloud content whenever `main` is updated.
It can also be started manually from the Actions tab.

Before the first automated deployment:

1. Create a Connect Cloud client credential at
   <https://login.posit.cloud/identity/credentials>.
2. In the GitHub repository settings, add the client ID as the
   `CONNECT_CLOUD_CLIENT_ID` Actions secret and the client secret as the
   `CONNECT_CLOUD_CLIENT_SECRET` Actions secret. If the repository uses a `production`
   environment, add the secrets to that environment instead.
3. Keep the Connect Cloud account and content ID in the workflow aligned with the
   intended destination. The client credential does not grant access to other
   accounts or content.

The client secret is only shown when the credential is created. Store it in GitHub
Actions secrets, never in the repository or workflow file.
