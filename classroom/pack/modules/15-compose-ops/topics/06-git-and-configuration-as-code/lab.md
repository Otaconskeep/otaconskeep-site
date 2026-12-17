# Lab: Git and Configuration as Code

**Module:** Compose Operations & IaC
**Activity type:** Lab (Practice)
**Lab risk:** low
**Objective:** Explain how version control turns configuration changes into attributable, reviewable history.

## Before you start

- Comfort using a Linux shell, text files, and basic Python scripts.
- Git 2.28 or newer and Python 3.8 or newer.
- A sudo-capable account for the controlled creation of /opt/lab-classroom/class84.
- /opt/lab-classroom must already exist and be writable by the learner so the lab can be removed without elevated privileges.
- No existing file or directory at /opt/lab-classroom/class84.

## Guided lab

### scope_rule
Every file created, modified, staged, committed, or removed by this lab is under /opt/lab-classroom/class84/. Do not substitute a production repository or deployment directory.

### steps
### step
1

### title
Create the isolated workspace

### instructions
Confirm the classroom parent exists, is writable for later non-privileged removal, and has no class84 entry. Then use the reviewed privileged command to create only the class directory with learner ownership.

### commands
set -eu
LAB=/opt/lab-classroom/class84
test -d /opt/lab-classroom
test -w /opt/lab-classroom
test ! -e "$LAB"
sudo install -d -m 0750 -o "$(id -un)" -g "$(id -gn)" -- "$LAB"
test "$(stat -c '%U' "$LAB")" = "$(id -un)"
cd "$LAB"
pwd
### step
2

### title
Initialize Git and repository-local identity

### instructions
Initialize main and set identity only in this repository. The reserved invalid domain prevents the lesson address from being mistaken for a deliverable email address.

### commands
cd /opt/lab-classroom/class84
git init -b main
git config --local user.name "Class 84 Learner"
git config --local user.email "class84@localhost.invalid"
test "$(git config --local user.email)" = "class84@localhost.invalid"
### step
3

### title
Create source, template, renderer, validator, and ignore policy

### instructions
The ignore policy is created before Python runs. The scripts do not import each other, but __pycache__ and bytecode patterns are still excluded defensively. Path.write_text is used without the Python 3.10-only newline parameter.

### commands
cd /opt/lab-classroom/class84
mkdir -p config templates tools generated
cat > .gitignore <<'EOF'
__pycache__/
*.py[cod]
EOF
cat > README.md <<'EOF'
# Class 84 configuration repository

Source intent lives in config/service.json. Rendered output lives in generated/service.conf. Run python3 tools/render.py followed by python3 tools/validate.py . after changing source intent.
EOF
cat > config/service.json <<'EOF'
{
  "service_name": "academy-api",
  "listen_address": "127.0.0.1",
  "listen_port": 8084,
  "debug": false,
  "log_level": "INFO"
}
EOF
cat > templates/service.conf.tmpl <<'EOF'
service={{service_name}}
listen={{listen_address}}:{{listen_port}}
debug={{debug}}
log_level={{log_level}}
EOF
cat > tools/render.py <<'PY'
#!/usr/bin/env python3
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
data = json.loads((root / "config/service.json").read_text(encoding="utf-8"))
template = (root / "templates/service.conf.tmpl").read_text(encoding="utf-8")
values = {
    "service_name": str(data["service_name"]),
    "listen_address": str(data["listen_address"]),
    "listen_port": str(data["listen_port"]),
    "debug": "true" if data["debug"] else "false",
    "log_level": str(data["log_level"]),
}
rendered = template
for key, value in values.items():
    rendered = rendered.replace("{{" + key + "}}", value)
if "{{" in rendered or "}}" in rendered:
    raise SystemExit("unresolved template token")
output = root / "generated/service.conf"
output.parent.mkdir(parents=True, exist_ok=True)
output.write_text(rendered, encoding="utf-8")
print(output)
PY
cat > tools/validate.py <<'PY'
#!/usr/bin/env python3
import json
import sys
from pathlib import Path


def fail(message):
    print("validation failed: " + message, file=sys.stderr)
    raise SystemExit(1)


root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]
config_path = root / "config/service.json"
rendered_path = root / "generated/service.conf"
try:
    data = json.loads(config_path.read_text(encoding="utf-8"))
except (OSError, UnicodeError, json.JSONDecodeError) as exc:
    fail("cannot read valid JSON: " + str(exc))
required = {"service_name", "listen_address", "listen_port", "debug", "log_level"}
if set(data) != required:
    fail("configuration keys must be exactly: " + ", ".join(sorted(required)))
if not isinstance(data["service_name"], str) or not data["service_name"]:
    fail("service_name must be a non-empty string")
if data["listen_address"] != "127.0.0.1":
    fail("the classroom service must remain bound to 127.0.0.1")
if isinstance(data["listen_port"], bool) or not isinstance(data["listen_port"], int):
    fail("listen_port must be an integer")
if not 1024 <= data["listen_port"] <= 65535:
    fail("listen_port must be between 1024 and 65535")
if not isinstance(data["debug"], bool):
    fail("debug must be a boolean")
if data["log_level"] not in {"INFO", "DEBUG", "TRACE"}:
    fail("log_level must be INFO, DEBUG, or TRACE")
expected = (
    "service=" + data["service_name"] + "\n"
    "listen=" + data["listen_address"] + ":" + str(data["listen_port"]) + "\n"
    "debug=" + ("true" if data["debug"] else "false") + "\n"
    "log_level=" + data["log_level"] + "\n"
)
try:
    actual = rendered_path.read_text(encoding="utf-8")
except (OSError, UnicodeError) as exc:
    fail("cannot read rendered artifact: " + str(exc))
if actual != expected:
    fail("generated/service.conf does not match source intent")
print("validation passed")
PY
chmod u+x tools/render.py tools/validate.py
python3 tools/render.py
python3 tools/validate.py .
test ! -d tools/__pycache__
### step
4

### title
Install an index-aware pre-commit hook and commit the baseline

### instructions
The hook exports the index to a temporary directory inside .git. It then invokes the staged copy of tools/validate.py against the staged snapshot. Therefore, unstaged working-tree content cannot substitute for staged content during validation. Hooks are local and are not themselves committed.

### commands
cd /opt/lab-classroom/class84
cat > .git/hooks/pre-commit <<'HOOK'
#!/bin/sh
set -eu
repo=$(git rev-parse --show-toplevel)
tmp=$(mktemp -d "$repo/.git/class84-index.XXXXXX")
trap 'rm -r -- "$tmp"' EXIT HUP INT TERM
git checkout-index --all --prefix="$tmp/"
python3 "$tmp/tools/validate.py" "$tmp"
HOOK
chmod u+x .git/hooks/pre-commit
git add .gitignore README.md config/service.json templates/service.conf.tmpl tools/render.py tools/validate.py generated/service.conf
test -z "$(git ls-files | grep -E '(^|/)(__pycache__/|.*\.pyc$)' || true)"
git commit -m "Establish validated configuration baseline"
git tag class84-baseline
test "$(git log -1 --format=%s class84-baseline)" = "Establish validated configuration baseline"
git status --short
### step
5

### title
Prove that staged invalid content is blocked

### instructions
Place malformed JSON in the working tree, stage that exact malformed file, and attempt a commit. The hook must reject the staged snapshot. Then restore the index from HEAD and restore the working tree from the index.

### commands
cd /opt/lab-classroom/class84
printf '{ invalid json\n' > config/service.json
git add config/service.json
before=$(git rev-parse HEAD)
if git commit -m "This invalid commit must not exist"; then
  echo "ERROR: invalid staged content was committed" >&2
  exit 1
else
  echo "Expected result: staged validation blocked the commit"
fi
test "$(git rev-parse HEAD)" = "$before"
git restore --staged config/service.json
git restore config/service.json
python3 tools/validate.py .
test -z "$(git status --porcelain)"
### step
6

### title
Create and commit a reviewed configuration branch

### instructions
Create the required feature branch, change source intent, regenerate output, inspect the diff, validate, and commit both source and generated output.

### commands
cd /opt/lab-classroom/class84
git switch -c change/enable-debug-logging
python3 - <<'PY'
import json
from pathlib import Path
path = Path("config/service.json")
data = json.loads(path.read_text(encoding="utf-8"))
data["debug"] = True
data["log_level"] = "DEBUG"
path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
PY
python3 tools/render.py
python3 tools/validate.py .
git diff --check
git diff -- config/service.json generated/service.conf
git add config/service.json generated/service.conf
git commit -m "Enable debug logging"
test "$(git log -1 --format=%s)" = "Enable debug logging"
### step
7

### title
Merge with an explicit merge commit

### instructions
Return to main, confirm the baseline artifact, merge the feature branch without fast-forwarding, validate, and tag the resulting merge for later review.

### commands
cd /opt/lab-classroom/class84
git switch main
python3 tools/validate.py .
git merge --no-ff change/enable-debug-logging -m "Merge reviewed debug configuration"
python3 tools/validate.py .
git tag class84-merge
test "$(git rev-list --parents -n 1 class84-merge | awk '{print NF}')" -eq 3
git show --stat --oneline class84-merge
### step
8

### title
Revert a non-merge experiment

### instructions
Create a valid but temporary TRACE-level experiment, commit it, and then use git revert to create an inverse commit. This preserves both the experiment and its deliberate reversal.

### commands
cd /opt/lab-classroom/class84
python3 - <<'PY'
import json
from pathlib import Path
path = Path("config/service.json")
data = json.loads(path.read_text(encoding="utf-8"))
data["log_level"] = "TRACE"
path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
PY
python3 tools/render.py
python3 tools/validate.py .
git add config/service.json generated/service.conf
git commit -m "Temporary trace experiment"
git revert --no-edit HEAD
python3 tools/validate.py .
test "$(git log -1 --format=%s)" = 'Revert "Temporary trace experiment"'
grep -Fx 'log_level=DEBUG' generated/service.conf
### step
9

### title
Review and revert the lesson merge using mainline parent 1

### instructions
Inspect the merge and its parent relationship before reverting it. Parent 1 is main immediately before the feature integration; parent 2 is the feature tip. Selecting -m 1 retains the first-parent line and reverses the net feature change introduced by the merge.

### commands
cd /opt/lab-classroom/class84
git show --no-patch --pretty='format:merge=%H%nparent1=%P%nsubject=%s' class84-merge
git diff --check class84-merge^1 class84-merge
git diff class84-merge^1 class84-merge -- config/service.json generated/service.conf
test "$(git show class84-merge^1:config/service.json | python3 -c 'import json,sys; print(str(json.load(sys.stdin)["debug"]).lower())')" = "false"
test "$(git show class84-merge^2:config/service.json | python3 -c 'import json,sys; print(str(json.load(sys.stdin)["debug"]).lower())')" = "true"
git revert -m 1 --no-edit class84-merge
python3 tools/validate.py .
test "$(git log -1 --format=%s)" = 'Revert "Merge reviewed debug configuration"'
grep -Fx 'debug=false' generated/service.conf
grep -Fx 'log_level=INFO' generated/service.conf
### step
10

### title
Run topology and state assertions

### instructions
Run all final checks as assertions. Any failed assertion makes the verification fail rather than merely printing an unexpected value.

### commands
cd /opt/lab-classroom/class84
set -eu
test "$(git branch --show-current)" = "main"
test "$(git config --local user.email)" = "class84@localhost.invalid"
git show-ref --verify --quiet refs/heads/change/enable-debug-logging
git show-ref --verify --quiet refs/tags/class84-baseline
git show-ref --verify --quiet refs/tags/class84-merge
git merge-base --is-ancestor class84-baseline main
git merge-base --is-ancestor change/enable-debug-logging main
git merge-base --is-ancestor class84-merge main
test "$(git rev-list --parents -n 1 class84-merge | awk '{print NF}')" -eq 3
test "$(git log -1 --format=%s class84-baseline)" = "Establish validated configuration baseline"
test "$(git log -1 --format=%s change/enable-debug-logging)" = "Enable debug logging"
test "$(git log -1 --format=%s class84-merge)" = "Merge reviewed debug configuration"
git log --format=%s main | grep -Fxq 'Temporary trace experiment'
git log --format=%s main | grep -Fxq 'Revert "Temporary trace experiment"'
git log --format=%s main | grep -Fxq 'Revert "Merge reviewed debug configuration"'
python3 tools/validate.py .
test -z "$(git ls-files | grep -E '(^|/)(__pycache__/|.*\.pyc$)' || true)"
test -z "$(git status --porcelain)"
grep -Fx 'service=academy-api' generated/service.conf
grep -Fx 'listen=127.0.0.1:8084' generated/service.conf
grep -Fx 'debug=false' generated/service.conf
grep -Fx 'log_level=INFO' generated/service.conf
echo "Class 84 verification passed"

## Expected results

- The repository exists only at /opt/lab-classroom/class84 and the learner owns its top-level directory.
- The local Git email is exactly class84@localhost.invalid.
- The baseline commit is tagged class84-baseline and contains source configuration, template, renderer, validator, generated output, documentation, and ignore policy.
- No __pycache__ directory or Python bytecode file is tracked.
- The deliberately malformed staged JSON is rejected without creating a commit.
- The branch change/enable-debug-logging remains present and points to the Enable debug logging commit.
- The class84-merge tag identifies a two-parent merge commit reachable from main.
- The temporary TRACE experiment and its non-merge revert are both retained in main history.
- The reviewed merge revert is retained in history and restores debug=false with log_level=INFO.
- The final validator passes and git status reports a clean repository.

## Verification

- [ ] Assert the active branch: test "$(git -C /opt/lab-classroom/class84 branch --show-current)" = main
- [ ] Assert repository identity: test "$(git -C /opt/lab-classroom/class84 config --local user.email)" = class84@localhost.invalid
- [ ] Assert the feature branch exists: git -C /opt/lab-classroom/class84 show-ref --verify --quiet refs/heads/change/enable-debug-logging
- [ ] Assert baseline ancestry: git -C /opt/lab-classroom/class84 merge-base --is-ancestor class84-baseline main
- [ ] Assert feature ancestry: git -C /opt/lab-classroom/class84 merge-base --is-ancestor change/enable-debug-logging main
- [ ] Assert merge ancestry: git -C /opt/lab-classroom/class84 merge-base --is-ancestor class84-merge main
- [ ] Assert the tagged merge has two parents: test "$(git -C /opt/lab-classroom/class84 rev-list --parents -n 1 class84-merge | awk '{print NF}')" -eq 3
- [ ] Assert exact named commits: test "$(git -C /opt/lab-classroom/class84 log -1 --format=%s class84-baseline)" = "Establish validated configuration baseline" && test "$(git -C /opt/lab-classroom/class84 log -1 --format=%s change/enable-debug-logging)" = "Enable debug logging" && test "$(git -C /opt/lab-classroom/class84 log -1 --format=%s class84-merge)" = "Merge reviewed debug configuration"
- [ ] Assert final content and generated consistency: cd /opt/lab-classroom/class84 && python3 tools/validate.py . && grep -Fx 'debug=false' generated/service.conf && grep -Fx 'log_level=INFO' generated/service.conf
- [ ] Assert cleanliness and absence of tracked bytecode: cd /opt/lab-classroom/class84 && test -z "$(git status --porcelain)" && test -z "$(git ls-files | grep -E '(^|/)(__pycache__/|.*\.pyc$)' || true)"

## Break/fix

| Symptom | Likely cause | Fix |
|---|---|---|
| The workspace creation check fails before sudo runs. | /opt/lab-classroom is missing, is not writable by the learner, or class84 already exists. | Ask the classroom administrator to provision a learner-writable /opt/lab-classroom. If class84 is from a previous attempt, inspect it and use the documented rollback only after confirming the exact path. |
| git init rejects the -b option. | Git is older than the required 2.28 release. | Upgrade Git to a supported version. Do not alter the lesson repository workflow to hide an unsupported toolchain. |
| The renderer reports an unresolved template token. | The template contains a token not represented in the renderer's values mapping or a token was misspelled. | Compare templates/service.conf.tmpl with the values mapping in tools/render.py, correct the source, rerender, and validate. |
| Validation says generated/service.conf does not match source intent. | The source configuration changed without rerunning the renderer, or generated output was edited directly. | Run python3 tools/render.py and then python3 tools/validate.py . from /opt/lab-classroom/class84. |
| The malformed JSON commit unexpectedly succeeds. | The pre-commit hook is absent, is not executable, or was installed outside this repository. | Confirm .git/hooks/pre-commit exists under the class84 repository, inspect its index-export logic, run chmod u+x .git/hooks/pre-commit, restore the malformed file, and repeat the controlled test. |
| The pre-commit hook reports that generated/service.conf is absent in its temporary directory. | The generated artifact was not staged even though staged source content requires it. | Run the renderer and stage both config/service.json and generated/service.conf before committing. |
| git revert reports local changes would be overwritten. | The working tree or index contains uncommitted edits. | Inspect git status and git diff. Commit intentional work or use git restore only for changes you have confirmed are disposable, then rerun the revert. |
| The merge parent-count assertion fails. | The feature was fast-forwarded instead of being merged with --no-ff, or class84-merge identifies the wrong commit. | Inspect git log --graph --decorate --oneline --all. If this is a disposable lab attempt, roll back the entire isolated directory and repeat the prescribed merge step. |
| Final verification finds a tracked .pyc file or __pycache__ path. | Broad staging occurred before the ignore policy existed, or ignored interpreter output was explicitly forced into Git. | Use git ls-files to identify the tracked path, remove only that path from the index with git rm --cached, confirm .gitignore contains the lesson patterns, and commit the correction. |
| The merge revert restores an unexpected state. | The wrong mainline parent was selected or the tagged merge was not inspected before reverting. | Inspect class84-merge^1 and class84-merge^2. In this lesson, parent 1 is pre-merge main and must be retained with git revert -m 1. |

## Security

The sample service remains bound to 127.0.0.1 and is not deployed or started.
Do not store passwords, private keys, API tokens, recovery codes, or unencrypted secret values in this repository.
Store only references to externally managed credentials when a real configuration needs secret material.
Treat Git history as durable: deleting a secret in a later commit does not remove it from earlier objects.
The pre-commit hook validates staged content, but local hooks can be bypassed and are not distributed automatically. Repeat equivalent checks in shared automation.
Review generated artifacts as well as source intent so unexpected renderer behavior is visible.
Use the privileged directory-creation command only after all path and ownership checks pass.
Keep deployment credentials and production write permissions outside this classroom repository.

## Rollback

To discard only uncommitted classroom drift, run cd /opt/lab-classroom/class84, inspect git status and git diff, then use git restore on explicitly reviewed paths.
To reverse a committed non-merge change while retaining audit history, use git revert with the reviewed commit identifier and rerun tools/validate.py.
To reverse a merge, inspect both parents first and select the intended mainline parent. For the tagged lesson merge, the reviewed command is git revert -m 1 class84-merge.
To remove the entire lab, first verify that realpath -m /opt/lab-classroom/class84 equals /opt/lab-classroom/class84, confirm /opt/lab-classroom is writable, change to /opt/lab-classroom, and run rm -r -- class84 without sudo. Never run the removal from an unverified variable or substitute another path.
