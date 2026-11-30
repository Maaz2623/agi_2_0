# Version control

## Repository

- Canonical remote: `https://github.com/Maaz2623/agi_2_0.git`
- Primary branch: `main`
- Keep experiment code, configurations, manifests, and documentation in Git.
- Keep raw/processed datasets, credentials, virtual environments, caches, and generated `runs/` artifacts out of Git. Store data externally and track its source, license, and content fingerprint in manifests.

## Working changes

- Keep `main` in a runnable state.
- Use a short branch for a focused change, named `work/<short-topic>`.
- Commit related code, tests, experiment records, and documentation together.
- Use a concise imperative commit subject, for example `Add CPU resource sampling`.
- Before committing runtime changes, run `python -m pytest -q`; this includes the integration and scale checks. Record any intentionally unrun check and why.
- For each experiment, commit its plan before execution when practical, then commit its actual result record and index/document updates after execution. Never amend expected results after observing held-out test outcomes.

## Revisions and artifacts

Runs record the current Git commit and working-tree state when available. For exploratory runs with uncommitted changes, the runner records a SHA-256 source-tree snapshot; such results should be rerun from a committed revision before they support a milestone claim. Keep large run artifacts local or in an explicitly managed artifact store, and link the location from the experiment record.
