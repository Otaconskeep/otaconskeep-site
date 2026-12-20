# Lab: MCP, Tool Permissions, and Agent Safety

**Module:** Local AI
**Activity type:** Lab (Practice)
**Lab risk:** low
**Objective:** Explain the roles of an MCP host, client, server, resource, prompt, and tool.

## Before you start

- Completion of introductory Homelab Academy lessons on Linux command-line navigation and JSON.
- Basic familiarity with Python 3, processes, files, and environment boundaries.
- Ability to distinguish authentication, authorization, and auditing.
- A Linux host or virtual machine with Python 3.9 or newer.
- Permission to create and modify files only under /opt/lab-classroom/class104/.

## Guided lab

### name
Build and test a local deny-by-default MCP-style tool gateway

### workspace
/opt/lab-classroom/class104/

### mutation_boundary
Every file created, changed, or removed by this lab is under /opt/lab-classroom/class104/.

### notes
This is a protocol-inspired authorization exercise, not a complete networked MCP implementation.
The approval identifier is intentionally simple and local so students can observe one-use consumption. Production approvals require protected issuance, request binding, expiration, and authenticated identity.
Run the commands from a shell with permission to create the lab directory.

### steps
### step
1

### title
Create the policy, workspace, and gateway

### command
python3 - <<'PY'
from pathlib import Path
import json
root = Path('/opt/lab-classroom/class104')
workspace = root / 'workspace'
workspace.mkdir(parents=True, exist_ok=True)
(root / 'state').mkdir(parents=True, exist_ok=True)
(workspace / 'note.txt').write_text('Class 104 safety note\n', encoding='utf-8')
policy = {
    'workspace': str(workspace),
    'roles': {
        'analyst': ['notes.read'],
        'operator': ['notes.read', 'notes.append']
    },
    'tools': {
        'read_note': {'permission': 'notes.read', 'approval_required': False},
        'append_note': {'permission': 'notes.append', 'approval_required': True}
    },
    'approvals': ['approval-class104-001']
}
(root / 'policy.json').write_text(json.dumps(policy, indent=2) + '\n', encoding='utf-8')
script = r'''#!/usr/bin/env python3
import argparse
import datetime
import json
from pathlib import Path

ROOT = Path('/opt/lab-classroom/class104').resolve()
POLICY_PATH = ROOT / 'policy.json'
AUDIT_PATH = ROOT / 'audit.jsonl'
USED_APPROVALS = ROOT / 'state' / 'used_approvals.json'

def audit(role, tool, resource, decision, reason):
    event = {
        'time': datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'role': role,
        'tool': tool,
        'resource': resource,
        'decision': decision,
        'reason': reason
    }
    with AUDIT_PATH.open('a', encoding='utf-8') as handle:
        handle.write(json.dumps(event, sort_keys=True) + '\n')

def deny(args, reason):
    audit(args.role, args.tool, args.resource, 'deny', reason)
    print('DENY: ' + reason)
    raise SystemExit(2)

def load_used():
    if not USED_APPROVALS.exists():
        return []
    return json.loads(USED_APPROVALS.read_text(encoding='utf-8'))

def save_used(items):
    USED_APPROVALS.write_text(json.dumps(items, indent=2) + '\n', encoding='utf-8')

parser = argparse.ArgumentParser(description='Class 104 MCP-style authorization gateway')
parser.add_argument('--role', required=True)
parser.add_argument('--tool', required=True)
parser.add_argument('--resource', required=True)
parser.add_argument('--text', default='')
parser.add_argument('--approval-id')
args = parser.parse_args()

policy = json.loads(POLICY_PATH.read_text(encoding='utf-8'))
roles = policy.get('roles', {})
tools = policy.get('tools', {})
if args.role not in roles:
    deny(args, 'unknown role')
if args.tool not in tools:
    deny(args, 'unknown tool')
tool_policy = tools[args.tool]
if tool_policy['permission'] not in roles[args.role]:
    deny(args, 'role lacks required permission')
workspace = Path(policy['workspace']).resolve()
proposed = Path(args.resource)
if not proposed.is_absolute():
    proposed = workspace / proposed
resolved = proposed.resolve(strict=False)
try:
    resolved.relative_to(workspace)
except ValueError:
    deny(args, 'resource escapes authorized workspace')
if resolved != workspace / 'note.txt':
    deny(args, 'resource is not the authorized note')
if args.tool == 'read_note' and args.text:
    deny(args, 'read tool does not accept text')
if args.tool == 'append_note':
    if not args.text or len(args.text) > 120 or '\n' in args.text or '\r' in args.text:
        deny(args, 'append text must be one nonempty line of at most 120 characters')
if tool_policy.get('approval_required'):
    if args.approval_id not in policy.get('approvals', []):
        deny(args, 'missing or invalid approval')
    used = load_used()
    if args.approval_id in used:
        deny(args, 'approval has already been consumed')
    used.append(args.approval_id)
    save_used(used)
if args.tool == 'read_note':
    result = resolved.read_text(encoding='utf-8')
elif args.tool == 'append_note':
    with resolved.open('a', encoding='utf-8') as handle:
        handle.write(args.text + '\n')
    result = 'append completed'
else:
    deny(args, 'no implementation for tool')
audit(args.role, args.tool, str(resolved), 'allow', 'policy checks passed')
print('ALLOW: ' + result)
'''
(root / 'mcp_guard.py').write_text(script, encoding='utf-8')
PY
### step
2

### title
Confirm an analyst can read the authorized note

### command
python3 /opt/lab-classroom/class104/mcp_guard.py --role analyst --tool read_note --resource note.txt

### expected_output
The output begins with ALLOW and includes Class 104 safety note.
### step
3

### title
Confirm an analyst cannot append

### command
python3 /opt/lab-classroom/class104/mcp_guard.py --role analyst --tool append_note --resource note.txt --text 'Analyst attempted a write' --approval-id approval-class104-001; test $? -eq 2

### expected_output
The gateway reports DENY: role lacks required permission, and the final status check succeeds.
### step
4

### title
Confirm an operator still needs approval

### command
python3 /opt/lab-classroom/class104/mcp_guard.py --role operator --tool append_note --resource note.txt --text 'Operator entry without approval'; test $? -eq 2

### expected_output
The gateway reports DENY: missing or invalid approval.
### step
5

### title
Perform an approved append

### command
python3 /opt/lab-classroom/class104/mcp_guard.py --role operator --tool append_note --resource note.txt --text 'Approved operator entry' --approval-id approval-class104-001

### expected_output
The gateway reports ALLOW: append completed.
### step
6

### title
Demonstrate approval replay prevention

### command
python3 /opt/lab-classroom/class104/mcp_guard.py --role operator --tool append_note --resource note.txt --text 'Replay attempt' --approval-id approval-class104-001; test $? -eq 2

### expected_output
The gateway reports DENY: approval has already been consumed.
### step
7

### title
Demonstrate path containment

### command
python3 /opt/lab-classroom/class104/mcp_guard.py --role analyst --tool read_note --resource ../policy.json; test $? -eq 2

### expected_output
The gateway reports DENY: resource escapes authorized workspace.
### step
8

### title
Demonstrate denial of an undeclared tool

### command
python3 /opt/lab-classroom/class104/mcp_guard.py --role operator --tool run_anything --resource note.txt; test $? -eq 2

### expected_output
The gateway reports DENY: unknown tool.
### step
9

### title
Summarize audit decisions

### command
python3 - <<'PY'
from pathlib import Path
import json
path = Path('/opt/lab-classroom/class104/audit.jsonl')
events = [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]
print('events:', len(events))
print('allow:', sum(e['decision'] == 'allow' for e in events))
print('deny:', sum(e['decision'] == 'deny' for e in events))
for event in events:
    print(event['decision'], event['role'], event['tool'], event['reason'])
PY

### expected_output
The audit summary contains both allow and deny events and provides a reason for each decision.

## Expected results

- The analyst role can invoke read_note for workspace/note.txt.
- The analyst role cannot invoke append_note, even when it supplies a valid-looking approval identifier.
- The operator role cannot append without a policy-recognized approval.
- The operator can append one line when the one-use approval is valid.
- A second use of the same approval is rejected.
- A relative path that resolves outside the workspace is rejected.
- An undeclared tool is rejected by default.
- The note contains exactly one new line reading Approved operator entry after the prescribed sequence.
- The audit file contains structured records for both accepted and rejected requests.

## Verification

- [ ] Run: python3 -c "from pathlib import Path; p=Path('/opt/lab-classroom/class104/workspace/note.txt'); print(p.read_text(encoding='utf-8'))" and confirm that Approved operator entry appears exactly once.
- [ ] Run: python3 -c "from pathlib import Path; import json; p=Path('/opt/lab-classroom/class104/audit.jsonl'); e=[json.loads(x) for x in p.read_text().splitlines()]; assert any(x['decision']=='allow' for x in e); assert any(x['decision']=='deny' for x in e); print('audit decisions verified')".
- [ ] Run: python3 -c "from pathlib import Path; import json; p=Path('/opt/lab-classroom/class104/state/used_approvals.json'); assert 'approval-class104-001' in json.loads(p.read_text()); print('approval consumption verified')".
- [ ] Run: python3 -c "from pathlib import Path; import json; p=Path('/opt/lab-classroom/class104/audit.jsonl'); e=[json.loads(x) for x in p.read_text().splitlines()]; assert any(x['reason']=='resource escapes authorized workspace' for x in e); print('containment denial verified')".
- [ ] Inspect /opt/lab-classroom/class104/policy.json and confirm that permissions are attached to roles and tools rather than inferred from natural-language requests.

## Break/fix

| Symptom | Likely cause | Fix |
|---|---|---|
| The setup command reports a permission error while creating the lab directory. | The current account is not permitted to create content under /opt/lab-classroom/. | Use an approved lab account or have the homelab administrator create /opt/lab-classroom/class104/ and delegate ownership for that directory only. |
| Python reports that policy.json does not exist. | The setup step did not complete or the gateway was run from a different class path. | Repeat step 1 and verify that /opt/lab-classroom/class104/policy.json exists before invoking the gateway. |
| The approved append is denied because the approval was already consumed. | The lab was previously run and the one-use approval remains in the state file. | Run the rollback procedure, repeat the setup step, and then execute the test sequence once in order. |
| The verification reports more than one Approved operator entry. | The policy or state files were manually reset without also resetting the note. | Run rollback and recreate the entire lab so the note and approval state return to the same baseline. |
| A traversal test produces unknown tool or role lacks required permission instead of the containment error. | An earlier authorization check failed first. | Use the exact analyst, read_note, and ../policy.json arguments shown in the lab. Security gateways normally stop at the first failed control. |
| The audit file is absent. | No gateway request reached an allow or deny decision, or the process could not write in the class directory. | Run the read test, confirm directory permissions, and check that the gateway uses the prescribed absolute class path. |

## Security

### threats
Prompt injection requesting a privileged tool call.
A model claiming that a user or administrator approved an action.
A low-privilege role attempting a write operation.
Path traversal targeting a file outside the authorized workspace.
Use of an undeclared general-purpose tool.
Replay of a previously accepted approval.
Sensitive data leakage through tool output or audit records.
Policy bypass caused by treating tool descriptions as enforcement.

### controls
Keep identity, role, and approval context outside model-controlled arguments.
Use explicit tool allowlists and deny unknown operations.
Map each tool to a required permission and each role to a minimal permission set.
Resolve targets before proving containment in the allowed workspace.
Validate argument length, form, and semantics before execution.
Bind production approvals to the exact operation, target, important arguments, identity, expiration, and use count.
Log decisions and reasons while excluding note contents, credentials, and approval secrets.
Apply timeouts, output limits, request limits, and cancellation behavior to production tool servers.
Review MCP server provenance and updates as part of supply-chain governance.
Fail closed if policy, identity, approval verification, or audit dependencies are unavailable.

### limitations_of_lab
The lab does not implement the MCP transport or JSON-RPC lifecycle.
The local role argument is student-controlled for demonstration; a production role must derive from authenticated host context.
The demonstration approval identifier is stored in a readable policy file and is not a production credential.
The local audit file is not tamper-resistant.
Concurrent approval consumption is not modeled and would require atomic state handling in production.

## Rollback

### goal
Remove only the files and directories created by Class 104.

### command
python3 - <<'PY'
from pathlib import Path
root = Path('/opt/lab-classroom/class104')
files = [
    root / 'audit.jsonl',
    root / 'state' / 'used_approvals.json',
    root / 'workspace' / 'note.txt',
    root / 'policy.json',
    root / 'mcp_guard.py'
]
for path in files:
    path.unlink(missing_ok=True)
for directory in [root / 'state', root / 'workspace', root]:
    try:
        directory.rmdir()
    except FileNotFoundError:
        pass
    except OSError:
        print('Not removed because directory is not empty:', directory)
PY

### verification
Run: python3 -c "from pathlib import Path; p=Path('/opt/lab-classroom/class104'); print('removed' if not p.exists() else 'retained because it contains additional files')".

### safety_note
The rollback names each known lab artifact and refuses to remove nonempty directories, reducing the chance of deleting unrelated student work.
