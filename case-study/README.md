# Fictional case study: can AI tools boost an open-source project?

> **All figures here are invented for a data analysis exercise.** They don't describe the real usage of CleanCSV or any other project.

The scenario imagines CleanCSV as an established library whose maintainers adopt an AI subscription in July 2026. Run the comparison from the project folder:

```bash
python case-study/analyse.py
```

## Discussion

An AI subscription could boost the project by easing its main constraint: maintainer time. When a user reports that Italian dates are being read in the American format, for instance, an AI assistant could summarise the issue, suggest the likely cause and draft a test, leaving the maintainer to review and approve the fix. In the invented dataset, issues closed per active contributor rise from about 4.3 to 7.7 per month after adoption.

This doesn't prove that AI caused the improvement. The scenario has no control group, and greater experience or simpler issues could also explain it. The benefit would depend on careful human review too, since a convincing but incorrect fix could silently corrupt users' data.
