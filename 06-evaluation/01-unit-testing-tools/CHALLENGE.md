# Challenge 5.4: Unit-Test Your Own Existing Agent Tools

> Saved for later — complete after finishing the core modules!

## Why This Matters

Writing tests for new tools is easy; retrofitting tests onto *existing* agent code exposes hidden globals, missing input checks, and weak docstrings.

## Your Mission

1. Pick **2 existing tools** from Levels 1–4 (for example, `01-fundamentals/02-react-loop-from-scratch/main.py` or `04-production-and-control/01-human-in-the-loop/main.py`).
2. Write at least **6 new deterministic `pytest` tests** in `06-evaluation/01-unit-testing-tools/test_legacy_tools.py` covering:
   - Schema & docstring contract check for each legacy tool.
   - Happy path + at least 2 weird/invalid LLM inputs per tool.
3. Fix any silent failures or missing input validation you discover in the legacy tools!
