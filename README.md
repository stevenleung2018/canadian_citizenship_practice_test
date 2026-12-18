# canadian_citizenship_practice_test

## Canadian Citizenship Practice Test

## Disclaimer

This is an unofficial application and is not affiliated with or endorsed by the
Government of Canada. I am not responsible for any damages caused by using this
application.

This repository includes a Shiny for Python practice test in [`src/app.py`](src/app.py).

The app randomly selects 20 questions with a balanced 10-question split across the two
sections in `data/questions/questions.csv`. It shows one question at a time, calculates
the final score, and reviews each answer after submission.

The app is available on Posit Connect Cloud: [Canadian Citizenship Practice Test (Unofficial)](https://stevenleung-canadian-citizenship-practice-test-unofficial.share.connect.posit.cloud)

### Run locally

Please use Python 3.14. Do not use Python 3.15 because it is not supported by Posit Connect Cloud.
```bash
python -m pip install -r requirements.txt
shiny run --reload src/app.py
```

For deployment on Posit Connect Cloud, set the entry point to `src/app.py` and include
the repository's `requirements.txt`. The app resolves the question CSV relative to the
repository, so it is also available during deployment.