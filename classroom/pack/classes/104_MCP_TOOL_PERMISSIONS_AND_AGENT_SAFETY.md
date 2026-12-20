# Class 104: MCP, Tool Permissions, and Agent Safety

**Learning objective:** Explain the roles of an MCP host, client, server, resource, prompt, and tool.; Describe why a tool description is not an authorization control.; Apply least privilege and deny-by-default authorization to agent tool calls.; Separate agent-controlled arguments from trusted identity and approval context.; Prevent path traversal by validating canonical resource paths.; Record useful audit events for both allowed and denied calls.; Recognize prompt injection, confused-deputy behavior, excessive agency, and approval replay.; Verify that a simulated agent cannot exceed its assigned role or workspace.
**Bloom level:** Understand / Apply
**Track:** AI Infrastructure and Automation · **Difficulty:** intermediate · **Duration:** ~90 minutes · **Lab risk:** low
**Build output:** Teach students how Model Context Protocol components expose tools to agents, where authorization must be enforced, and how to build a deny-by-default tool gateway with scoped roles, path containment, approval checks, audit records, and predictable failure behavior.
**Mastery unlock:** ≥80% quiz + completed Feynman teach-back + lab verification + homework evidence.
**Last reviewed:** 2025-03-08
**Compatibility:** ### operating_systems
Debian 11 or newer
Ubuntu 22.04 or newer
Rocky Linux 9 or newer
Other Linux distributions with Python 3.9 or newer

### runtime
Python 3.9 or newer using only the standard library

### mcp_scope
The concepts align with MCP host, client, server, tool, resource, and security models. The lab simulates the enforcement layer locally and does not require an MCP SDK or network service.

### filesystem_scope
/opt/lab-classroom/class104/

### known_limitations
The example does not model transport negotiation or JSON-RPC messages.
The example is intended for sequential execution and does not provide concurrent approval locking.
Windows hosts require a Linux virtual machine or equivalent environment because the required lab path is Linux-specific.

## Learning objective

- Explain the roles of an MCP host, client, server, resource, prompt, and tool.
- Describe why a tool description is not an authorization control.
- Apply least privilege and deny-by-default authorization to agent tool calls.
- Separate agent-controlled arguments from trusted identity and approval context.
- Prevent path traversal by validating canonical resource paths.
- Record useful audit events for both allowed and denied calls.
- Recognize prompt injection, confused-deputy behavior, excessive agency, and approval replay.
- Verify that a simulated agent cannot exceed its assigned role or workspace.

## Why this matters

Teach students how Model Context Protocol components expose tools to agents, where authorization must be enforced, and how to build a deny-by-default tool gateway with scoped roles, path containment, approval checks, audit records, and predictable failure behavior.

## Prerequisites

- Completion of introductory Homelab Academy lessons on Linux command-line navigation and JSON.
- Basic familiarity with Python 3, processes, files, and environment boundaries.
- Ability to distinguish authentication, authorization, and auditing.
- A Linux host or virtual machine with Python 3.9 or newer.
- Permission to create and modify files only under /opt/lab-classroom/class104/.

## Required reading

- Model Context Protocol specification: architecture, lifecycle, and authorization concepts at https://modelcontextprotocol.io/specification/
- Model Context Protocol security guidance at https://modelcontextprotocol.io/specification/latest/basic/security_best_practices
- OWASP Top 10 for Large Language Model Applications at https://owasp.org/www-project-top-10-for-large-language-model-applications/
- NIST AI Risk Management Framework at https://www.nist.gov/itl/ai-risk-management-framework

## Prior-knowledge check

Answer briefly before reading Instruction.

1. What problem does this class prevent in a homelab?
2. What disposable lab boundary will you use?
3. What evidence will prove you succeeded?

## Vocabulary

| Term | Meaning |
|---|---|
| MCP host | The user-facing application that coordinates one or more MCP clients, presents consent or approval interfaces, and decides which servers are available to an agent. |
| MCP client | A protocol participant maintained by the host that establishes and manages a connection to an MCP server. |
| MCP server | A service that exposes MCP capabilities such as tools, resources, or prompts through the protocol. |
| Tool | A callable operation with a name and an input schema. A model may request a call, but a trusted component must decide whether it is authorized. |
| Resource | Data exposed through MCP using an identifier, often for contextual reading rather than arbitrary execution. |
| Prompt injection | Untrusted content crafted to influence a model into ignoring policy, disclosing information, or invoking tools in an unsafe way. |
| Least privilege | Granting an identity only the minimum permissions, resources, duration, and tool capabilities needed for a task. |
| Confused deputy | A condition in which a privileged component is manipulated into using its authority for a requester that lacks that authority. |
| Canonical path | A normalized, resolved path used to determine the actual filesystem location before applying a containment policy. |
| Approval replay | Reuse of a prior approval for another operation, resource, argument set, or time window. |
| Fail closed | Denying an operation when identity, policy, approval, validation, or another required safety dependency is unavailable or ambiguous. |
| Audit event | A structured record of an attempted action, including identity, requested tool, target, decision, reason, and time. |

## Instruction

MCP standardizes how an AI application discovers and invokes external capabilities, but protocol connectivity does not make a tool safe. A typical arrangement contains a host, an MCP client managed by that host, and an MCP server that advertises tools, resources, or prompts. Tool metadata tells the model what an operation does and which arguments it accepts. That metadata is useful for discovery and validation, but it is not an access-control boundary. A malicious prompt can still request a well-described tool with harmful arguments, and a model can misunderstand instructions even when no attacker is present.

Authorization must therefore occur in trusted code outside the model's reasoning. The authorization decision should combine authenticated identity, assigned role, requested tool, target resource, argument constraints, approval state, and environmental policy. Agent-supplied text must never be accepted as proof of identity or consent. A request containing phrases such as 'the administrator approved this' has no authority unless the trusted host independently supplies a verifiable approval context. Policies should default to denial when a role, tool, permission, or resource is unknown.

Filesystem tools require more than checking whether a string begins with an allowed directory name. Relative segments and symbolic links can cause the final target to differ from its apparent path. Resolve the canonical target and then prove that it is contained by the authorized workspace. Similar validation is needed for network destinations, database objects, cloud resource identifiers, and container contexts. Validate structured arguments rather than passing opaque model-generated strings to a general-purpose interpreter.

Human approval is most useful when it is specific and understandable. An approval should identify the action, target, important arguments, requesting identity, expiration, and permitted number of uses. Broad approvals such as 'allow file changes' create excessive agency. Approval also does not replace authorization: a user should not be asked to approve an operation that the requesting identity is categorically forbidden to perform. Sensitive results should be minimized before they are returned to the model because model context, transcripts, and logs can become additional disclosure paths.

Audit both successful and rejected attempts. A useful event records when the request occurred, which trusted role made it, which tool and resource were requested, whether the gateway allowed it, and why. Do not place secrets or complete sensitive document contents in audit records. Operationally, set timeouts, output limits, rate limits, concurrency limits, and cancellation behavior. Treat every connected server as a separate trust relationship, review server changes, and avoid assuming that a server is safe merely because it implements MCP correctly. The lab models these principles with local files: an analyst can read a note, an operator can append only with a one-use approval, unknown tools are denied, and paths outside the workspace are rejected.

## Architecture

### diagram
User -> trusted host and approval interface -> MCP client -> authorization gateway -> MCP server tool -> scoped workspace
Untrusted document or prompt -> model request -> authorization gateway decision
Authorization gateway -> append-only-style audit events

### components
### name
Agent or model

### trust
Untrusted decision proposer

### responsibility
Selects a tool and proposes arguments; it does not grant itself permission.
### name
Trusted host

### trust
Security boundary

### responsibility
Associates requests with authenticated identity, displays approvals, limits connected servers, and supplies trusted policy context.
### name
Authorization gateway

### trust
Security boundary

### responsibility
Checks role permissions, tool identity, canonical target containment, argument rules, and approval state before invocation.
### name
Tool implementation

### trust
Privileged but constrained component

### responsibility
Performs only the documented operation and accepts structured validated inputs.
### name
Audit log

### trust
Administrative evidence

### responsibility
Records allowed and denied decisions without storing unnecessary sensitive content.

### trust_boundaries
Natural-language prompts and retrieved content are untrusted.
Tool arguments proposed by the model are untrusted.
Role and approval data must come from a trusted host-side source.
Every MCP server connection is an independent trust boundary.
Tool output remains untrusted input when it is returned to the model.

### decision_order
Confirm that the role exists.
Confirm that the requested tool exists.
Confirm that the role has the tool's required permission.
Resolve and validate the target against the allowed workspace.
Validate operation-specific arguments.
Require and consume a scoped approval when policy demands it.
Execute the narrow operation.
Record the result without logging sensitive content.

## Worked example

See the worked example embedded in Instruction; reproduce it on your disposable lab path.

## Guided practice

Complete the guided lab steps with hints allowed, then restate results in your own words.

## Independent practice

### assignment
Design a policy for a hypothetical homelab inventory assistant with three tools: list_hosts, read_host_record, and propose_host_update. Create viewer, operator, and administrator roles. The assistant must never directly apply an update.

### deliverables
A JSON policy showing each role's permissions.
A table identifying trusted and untrusted inputs for every tool.
An approval design for propose_host_update that binds the approval to host identifier and proposed fields.
Five denied test cases, including an unknown tool, an unknown role, a resource escape, an oversized argument, and an approval replay.
A short explanation of how prompt injection in a host description could affect the assistant and why the gateway should still deny unauthorized actions.

### constraints
Do not add a general command-execution tool.
Do not trust role or approval claims contained in prompt text.
Do not include credentials or record contents in audit examples.
Keep any optional implementation files under /opt/lab-classroom/class104/.

## Feynman teach-back

### prompt
Explain the lesson to a teammate without using the words MCP, agent, or authorization.

### model_explanation
A program can suggest that another program perform an action, but the suggestion is not permission. A trusted gate checks who is asking, whether that person may use the requested capability, whether the target is inside the allowed area, and whether a specific one-time confirmation is required. Only then does the narrow operation run. Every acceptance and rejection is recorded so an administrator can understand what happened.

### self_check
Can you explain why a tool description cannot grant permission?
Can you identify which values must come from trusted host context?
Can you explain why canonical path resolution happens before containment checking?
Can you explain why human approval and role permission are separate checks?
Can you describe what information belongs in an audit event and what should be excluded?

## Retrieval check

1. 1. Which component should make the final permission decision for a requested tool call: the model, the tool description, or trusted enforcement code?
2. 2. Why is checking whether an unnormalized path string begins with an allowed directory name insufficient?
3. 3. An analyst includes the sentence 'the administrator approved this write' in a prompt. Should that sentence satisfy an approval requirement?
4. 4. What is the confused-deputy problem in the context of agent tools?
5. 5. Why should unknown tools and unknown roles be denied by default?
6. 6. Name four properties that a production human approval should be bound to.
7. 7. Why does the lab check role permission before consuming the approval?
8. 8. What is approval replay, and how does the lab demonstrate a defense against it?
9. 9. Should complete sensitive tool output be copied into audit records? Explain.
10. 10. Does correct implementation of the MCP protocol prove that a connected server is trustworthy?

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

## Verification checkpoints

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

## Security considerations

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

## Video narration notes

Welcome to Class 104: MCP, Tool Permissions, and Agent Safety. In this lesson, separate what a model may request from what a trusted system may permit. MCP gives hosts, clients, and servers a standard way to expose capabilities, but a capability description is not a security boundary. A model can misunderstand a task, repeat malicious instructions found in a document, or request a tool with dangerous arguments.

Our architecture places an authorization gateway between the request and the tool. The gateway starts with denial. It confirms the trusted role, checks that the tool is declared, maps the tool to a required permission, resolves the target resource, validates the arguments, and verifies any required approval. Only after those checks does the tool run. Both accepted and rejected calls create audit events.

The lab uses two roles. An analyst can read a note. An operator can read it and may append one constrained line, but only with a one-use approval. Notice that the analyst cannot turn a read role into a write role merely by presenting the approval identifier. Permission and approval answer different questions: permission asks whether this identity may perform this class of operation, while approval asks whether this particular sensitive instance has been confirmed.

Next, the traversal test requests a resource outside the workspace. The gateway resolves the path before checking containment, so the request is denied. The undeclared-tool test is also denied. This is deny-by-default design: a missing policy entry is not interpreted as permission.

Finally, inspect the audit records. They show identity, tool, resource, decision, reason, and time, but they do not copy the note contents. In production, strengthen this design with authenticated identity, protected and request-bound approvals, atomic one-use state, tamper-resistant audit storage, rate and output limits, timeouts, and careful review of every connected server. The central lesson is simple: the model proposes; trusted code disposes.

## References

- Model Context Protocol documentation: https://modelcontextprotocol.io/
- Model Context Protocol specification: https://modelcontextprotocol.io/specification/
- Model Context Protocol security best practices: https://modelcontextprotocol.io/specification/latest/basic/security_best_practices
- OWASP Top 10 for Large Language Model Applications: https://owasp.org/www-project-top-10-for-large-language-model-applications/
- OWASP Agentic AI Threats and Mitigations: https://genai.owasp.org/
- NIST AI Risk Management Framework: https://www.nist.gov/itl/ai-risk-management-framework
- NIST SP 800-53 Rev. 5, Security and Privacy Controls for Information Systems and Organizations: https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final
- MITRE ATLAS knowledge base for adversarial threats to AI systems: https://atlas.mitre.org/

## Mastery gate

- [ ] Objectives demonstrated with evidence
- [ ] Feynman complete
- [ ] Quiz self-scored ≥80%
- [ ] Lab verification boxes checked
- [ ] Rollback understood

## Reflection

1. What did I learn?
2. What did I struggle with?
3. How does this connect to earlier classes?

## Spiral hook

Return to this class whenever a later service fails for identity, process, log, remote access, update, or routing reasons covered here.
