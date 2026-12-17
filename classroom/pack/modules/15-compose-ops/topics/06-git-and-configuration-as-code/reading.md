# Reading: Git and Configuration as Code

**Module:** Compose Operations & IaC
**Activity type:** Reading (Learn)
**Objective:** Explain how version control turns configuration changes into attributable, reviewable history.

## Vocabulary

| Term | Meaning |
|---|---|
| Configuration as Code | The practice of storing intended system or application settings in version-controlled, reviewable files and applying them through repeatable processes. |
| Working tree | The checked-out files that a learner can currently inspect and edit. |
| Index | Git's staged snapshot: the exact file content proposed for the next commit. |
| Commit | An immutable Git object recording a project snapshot, metadata, and one or more parent relationships. |
| Branch | A movable name pointing to a commit and normally advancing as new commits are created. |
| Merge commit | A commit with multiple parents that records the integration of histories. |
| Renderer | A program that converts source data and a template into a generated configuration artifact. |
| Validation | Automated checks that reject malformed, unsafe, inconsistent, or incomplete configuration. |
| Hook | A local executable invoked by Git at a defined lifecycle event, such as immediately before a commit is created. |
| Revert | A new commit that applies the inverse of an earlier commit while preserving the original history. |
| Mainline parent | For a merge revert, the parent selected as the history that should be retained. The argument to git revert -m is a parent number, not a commit identifier. |

## Instruction

Configuration as Code treats configuration as an engineered product rather than an undocumented state assembled directly on a server. Source files describe intent, templates define output structure, a renderer produces the consumable artifact, and validation checks whether the result obeys policy. Git then records who proposed each change, what changed, and how histories were integrated. A commit is not merely a save button: it is a snapshot linked to parent commits. A branch is a movable reference to one of those snapshots, while a merge commit records two lines of development coming together.

Git distinguishes three important views of a file. HEAD identifies content from the current commit, the index contains the proposed next snapshot, and the working tree contains current editable files. This distinction matters for enforcement. A hook that validates only the working tree can approve the wrong content: an invalid version may be staged while a valid unstaged version is visible on disk. This lesson's hook exports the index to a temporary directory beneath .git and runs the staged validator against that staged snapshot. The temporary export is removed after the check. Hooks remain local and should be reinforced by equivalent validation in shared automation; they are useful guardrails, not a complete trust boundary.

Generated files create an explicit reproducibility question. This lab tracks the rendered file so reviewers can inspect both the source change and its consequence. The validator independently reconstructs the expected output and compares it byte-for-byte with the tracked generated artifact. If source and output disagree, the commit is blocked. Other projects may generate artifacts only during deployment, but that policy must be deliberate and consistently enforced.

Recovery depends on whether a change has entered history. git restore can replace uncommitted working-tree or staged content and is appropriate for disposable local drift. git revert does not erase an existing commit; it creates a new commit containing the inverse change, making it suitable for shared history. Reverting a normal commit is usually direct. Reverting a merge requires choosing a mainline parent with -m because Git must know which side represents the history to preserve. In this lab, the first parent of the merge is main before integration, so git revert -m 1 reverses the feature introduced by the merge while preserving an auditable record that the merge happened and was later backed out.

Configuration repositories must not become secret stores. Commit references to externally managed credentials, not credential values. Historical objects may retain deleted data, so removing a secret in a later commit is not sufficient containment. Keep repository permissions narrow, validate inputs, review generated changes, sign or otherwise authenticate important changes where appropriate, and run deployment processes with the least privilege necessary.

## Architecture

### scope
/opt/lab-classroom/class84/

### components
config/service.json stores the intended service values.
templates/service.conf.tmpl defines the rendered text structure.
tools/render.py deterministically creates generated/service.conf using Python 3.8-compatible APIs.
tools/validate.py validates the source values and independently compares the generated artifact with expected output.
.git/hooks/pre-commit exports the index and validates staged content rather than the live working tree.
The main branch records baseline, merge, experiment, and revert history.
The retained change/enable-debug-logging branch identifies the reviewed feature commit.

### data_flow
config/service.json plus templates/service.conf.tmpl -> tools/render.py -> generated/service.conf -> tools/validate.py -> staged validation hook -> Git commit

### trust_boundaries
The repository contains non-secret configuration intent. Credential material must remain in an external secret-management system. A local hook improves operator feedback but shared automation must repeat validation before deployment.

## Required reading

- Pro Git, Chapter 2: Git Basics — https://git-scm.com/book/en/v2/Git-Basics-Getting-a-Git-Repository
- Pro Git, Chapter 3: Git Branching — https://git-scm.com/book/en/v2/Git-Branching-Branches-in-a-Nutshell
- Git documentation for git restore — https://git-scm.com/docs/git-restore
- Git documentation for git revert — https://git-scm.com/docs/git-revert
- Git documentation for githooks — https://git-scm.com/docs/githooks

## References

- Git Reference Manual — https://git-scm.com/docs
- git-commit documentation — https://git-scm.com/docs/git-commit
- git-checkout-index documentation — https://git-scm.com/docs/git-checkout-index
- git-merge documentation — https://git-scm.com/docs/git-merge
- git-restore documentation — https://git-scm.com/docs/git-restore
- git-revert documentation — https://git-scm.com/docs/git-revert
- githooks documentation — https://git-scm.com/docs/githooks
- Python 3 pathlib documentation — https://docs.python.org/3/library/pathlib.html
- Python 3 json documentation — https://docs.python.org/3/library/json.html
- Pro Git — https://git-scm.com/book/en/v2
