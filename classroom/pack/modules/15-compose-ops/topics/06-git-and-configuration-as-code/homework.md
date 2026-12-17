# Homework: Git and Configuration as Code

**Module:** Compose Operations & IaC
**Activity type:** Homework / independent application
**Objective:** Explain how version control turns configuration changes into attributable, reviewable history.

## Requirements

Within /opt/lab-classroom/class84, add a validated request_timeout_seconds integer with a safe range of 1 through 300. Update the source, template, renderer, validator, generated output, and README on a new branch.
Demonstrate that staging source without the corresponding generated output is rejected by the index-aware hook, then restore the failed attempt cleanly.
Write a short file named REVIEW-NOTES.txt explaining why a local hook is helpful but insufficient for a shared repository, and describe where the same validator should run in automation.
Create a valid non-merge timeout experiment, revert it, and show both commits in git log without rewriting history.
Do not add actual credentials. If documenting a credential dependency, use an invented external reference name and explain where a real secret manager would resolve it.

## Submit / record

- [ ] Evidence artifacts (secrets redacted)
- [ ] Spiral connections written
- [ ] Ready for topic quiz
