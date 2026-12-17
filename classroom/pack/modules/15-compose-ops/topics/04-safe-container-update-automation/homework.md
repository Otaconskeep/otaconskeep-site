# Homework: Safe Container Update Automation

**Module:** Compose Operations & IaC
**Activity type:** Homework / independent application
**Objective:** Explain why an update plan must pin an immutable image digest instead of relying on a mutable tag.

## Requirements

### tasks
Extend the catalog with a second approved API digest and require a unique change identifier in each plan.
Add an evidence freshness policy that parses generated_at and rejects evidence older than a configurable threshold.
Add a lock file inside /opt/lab-classroom/class82/ that prevents two apply operations from running concurrently.
Add a policy requiring a signature-verification object containing verifier identity, verified digest, and verification time.
Write a negative test proving that a checkpoint becomes stale when state.json changes after capture.
Add a promotion percentage model with four API instances while retaining one canary, an observation stage, and a final promotion stage.

### submission
Submit the modified files from /opt/lab-classroom/class82/, the successful verification output, and a short explanation of every new fail-closed condition.

## Submit / record

- [ ] Evidence artifacts (secrets redacted)
- [ ] Spiral connections written
- [ ] Ready for topic quiz
