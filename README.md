# prepublish-check

Not a product gap. The demo shows a cheap automatic check across many sites, before an agent or a person spends time.

## Run
Python 3.10+, no packages.

```
python make_sample.py
python prepublish.py sample
python -m unittest
```

## Limits
Reads static HTML only. No browser, forms or sign-up journeys. Phrase list is short. Pairwise comparison would be too slow for thousands of pages.

Not affiliated with We The Flywheel.
