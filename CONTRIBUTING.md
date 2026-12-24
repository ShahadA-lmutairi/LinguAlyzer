# Contributing to LinguAlyzer

Thank you for your interest in LinguAlyzer — Arabic localization quality
analysis with multilingual NLP. Contributions that improve check accuracy,
Arabic language coverage, file-format support, or documentation are welcome.

## Getting started

```bash
git clone https://github.com/ShahadA-lmutairi/LinguAlyzer.git
cd LinguAlyzer
python -m venv .venv && source .venv/bin/activate
pip install -r LinguAlyzer_Final_Polished/requirements.txt
streamlit run LinguAlyzer_Final_Polished/app.py
```

## Running tests and lint

The rule-based checks in `LinguAlyzer_Final_Polished/checks.py` use only the
standard library, so their tests run without downloading the embedding model:

```bash
pip install pytest ruff
pytest -v tests
ruff check .
```

Please make sure both pass before opening a pull request.

## Guidelines

- Keep `checks.py` standard-library only so it stays fast to test.
- Add or update tests in `tests/` for any change to checks, scoring, or the
  XLIFF parser. Include Arabic examples where relevant, including
  Arabic-Indic numerals (٠١٢٣٤٥٦٧٨٩) when numbers are involved.
- Do not change scoring weights or thresholds without explaining the reason
  and the expected effect in the pull request.
- For naturalness dataset contributions, follow
  [`naturalness/GUIDELINES.md`](naturalness/GUIDELINES.md).
- Keep pull requests focused: one change per PR, with a clear description of
  what changed and why.

## Reporting issues

Use the issue templates for bug reports and feature requests. For bugs,
include the source/target pair (or a minimal file) that triggers the problem,
what you expected, and what LinguAlyzer reported instead.
