# Class 85: Ansible Fundamentals for Homelabs

**Learning objective:** Explain the roles of an Ansible inventory, play, task, module, variable, notification, and handler.; Build a localhost inventory that does not require an SSH service.; Use fully qualified Ansible module names to create directories and managed files.; Use check mode and diff mode without reading files that do not yet exist.; Verify content, permissions, handler execution, and idempotence.; Audit the playbooks to confirm that every declared mutation target remains under the classroom root.; Use a scoped rollback playbook and then recover the desired state.
**Bloom level:** Understand / Apply
**Track:** Homelab Automation · **Difficulty:** beginner · **Duration:** ~90 minutes · **Lab risk:** low
**Build output:** Introduce inventory, plays, tasks, modules, variables, handlers, check mode, idempotence, verification, and rollback by managing a localhost-only configuration entirely inside /opt/lab-classroom/class85/.
**Mastery unlock:** ≥80% quiz + completed Feynman teach-back + lab verification + homework evidence.
**Last reviewed:** 2025-03-08
**Compatibility:** ### operating_systems
Debian 12 or newer
Ubuntu 22.04 LTS or newer
Rocky Linux 9 or newer
Other Linux distributions with GNU-compatible core utilities, Bash, Python 3, PyYAML, and supported Ansible Core

### ansible
Designed for ansible-core 2.15 or newer. Uses built-in modules and no external collections.

### python
Python 3.9 or newer is recommended on the control node and localhost target.

### notes
The inventory pins the managed interpreter to /usr/bin/python3; adjust that inventory value only if the host stores Python 3 elsewhere.
The permission verification uses the GNU stat `-c` interface.
The parent directory /opt/lab-classroom/ must be provisioned before the lab begins.
A custom Ansible stdout callback can alter recap formatting and may require adapting the idempotence grep without changing the underlying expectation.

## Learning objective

- Explain the roles of an Ansible inventory, play, task, module, variable, notification, and handler.
- Build a localhost inventory that does not require an SSH service.
- Use fully qualified Ansible module names to create directories and managed files.
- Use check mode and diff mode without reading files that do not yet exist.
- Verify content, permissions, handler execution, and idempotence.
- Audit the playbooks to confirm that every declared mutation target remains under the classroom root.
- Use a scoped rollback playbook and then recover the desired state.

## Why this matters

Introduce inventory, plays, tasks, modules, variables, handlers, check mode, idempotence, verification, and rollback by managing a localhost-only configuration entirely inside /opt/lab-classroom/class85/.

## Prerequisites

- A Linux host with Ansible Core or the Ansible community package installed.
- Python 3 and PyYAML available to the account running Ansible.
- A POSIX-compatible shell such as Bash.
- Permission to create /opt/lab-classroom/class85/ under an already provisioned /opt/lab-classroom/ directory.
- Basic familiarity with YAML indentation and Linux file paths.

## Required reading

- Ansible documentation: Getting started with Ansible.
- Ansible documentation: How to build your inventory.
- Ansible documentation: Intro to playbooks.
- Ansible documentation: Validating tasks with check mode and diff mode.
- Ansible documentation: Handlers—running operations on change.
- Ansible documentation for ansible.builtin.copy, ansible.builtin.file, ansible.builtin.stat, ansible.builtin.slurp, and ansible.builtin.assert.

## Prior-knowledge check

Answer briefly before reading Instruction.

1. What problem does this class prevent in a homelab?
2. What disposable lab boundary will you use?
3. What evidence will prove you succeeded?

## Vocabulary

| Term | Meaning |
|---|---|
| Control node | The system on which the ansible-playbook command runs. |
| Managed node | A system targeted by an Ansible play. In this lab, localhost is both the control node and managed node. |
| Inventory | A file or plugin that defines managed hosts, groups, and host variables. |
| Play | A mapping that applies variables, tasks, and handlers to one or more inventory hosts. |
| Task | A single invocation of an Ansible module with supplied arguments. |
| Module | A reusable Ansible unit that inspects or changes a resource, such as a file. |
| Idempotence | The property that repeated applications converge on the same desired state without unnecessary changes. |
| Handler | A task that runs only when notified by another task that reports a change. |
| Check mode | A preview mode in which supporting modules predict changes without applying them. |
| Diff mode | A mode that displays before-and-after content differences for supporting modules. |
| Fact | Information discovered about a managed host. Fact gathering is disabled in this small lab because it is not required. |

## Instruction

Ansible is a desired-state automation tool. Instead of writing a sequence that blindly edits a machine, you describe resources that should exist and their required properties. Ansible compares the current state with that description and reports whether each task was already correct or had to change something. This convergence model is the basis of idempotence. A homelab inventory might eventually contain hypervisors, storage servers, containers, and network services, but this lesson deliberately uses localhost with ansible_connection=local. That keeps the lesson focused on Ansible mechanics rather than remote connectivity.

The playbook uses fully qualified module names so that readers can identify exactly which collection supplies each operation. The file module creates directories, while the copy module installs deterministic content and permissions. When the configuration changes, it notifies a handler that writes a marker. The handler is deferred until the end of the play and runs only after a real change. A stat task verifies metadata, slurp reads the managed file without invoking a shell, and assert converts assumptions into executable checks.

Check mode requires deliberate design. A module may simulate creating a file, but a later read-oriented task can still observe the real filesystem. If the file does not exist before the preview, slurp cannot read the hypothetical file. A registered result may consequently be absent, making a later content assertion invalid as well. This lesson therefore skips stat, slurp, and their apply-time assertions when ansible_check_mode is true. The preview can report predicted changes without creating the managed configuration or handler marker. After a real apply, those validation tasks run normally.

Idempotence is tested by applying the playbook twice. The first apply creates the desired resources. The second apply should report no changes because content, modes, and directories already match. The lab also separates Ansible temporary directories from the user's normal Ansible directory by configuring local_tmp and remote_tmp below the classroom root. Finally, a source audit parses both playbooks, permits only the modules used by the lesson, and verifies that every declared file or copy destination begins with the lab_root expression. This is stronger than merely searching a shallow directory tree: a directory search can show what exists inside the classroom but cannot establish that no destination was declared elsewhere.

## Architecture

### control_node
The local Linux host running ansible-playbook.

### inventory_group
The homelab group containing one host named localhost.

### connection
ansible_connection=local with /usr/bin/python3.

### workspace
/opt/lab-classroom/class85/

### managed_configuration
/opt/lab-classroom/class85/artifacts/node.conf

### handler_marker
/opt/lab-classroom/class85/logs/handler-ran.txt

### temporary_storage
/opt/lab-classroom/class85/.ansible/local/
/opt/lab-classroom/class85/.ansible/remote/

### flow
inventory.ini selects localhost.
site.yml creates scoped directories and manages node.conf.
A change to node.conf notifies the marker handler.
Apply-time stat, slurp, and assert tasks validate the resulting file.
verify_scope.py audits declared mutation destinations in site.yml and rollback.yml.

## Worked example

See the worked example embedded in Instruction; reproduce it on your disposable lab path.

## Guided practice

Complete the guided lab steps with hints allowed, then restate results in your own words.

## Independent practice

Add a variable named node_role with the default value homelab and use it to render the role line. Confirm that changing the variable triggers the handler exactly once.
Add a second managed file under /opt/lab-classroom/class85/artifacts/ using ansible.builtin.copy, mode 0640, and deterministic content.
Extend rollback.yml to remove the second managed file, then run verify_scope.py before applying it.
Add an apply-time slurp and assert pair for the second file, both guarded by `when: not ansible_check_mode`.
Run the preview before creating the second file, apply twice, and record why the first apply changes resources while the second does not.

## Feynman teach-back

Explain the lab as if teaching a new homelab operator: the inventory answers which machine is managed; the play answers which desired state applies to that machine; each task asks a module to compare one resource with its desired state; and the handler runs only when the configuration task changes. Check mode predicts what supported modules would change, but a predicted file does not become readable on the real filesystem. That is why the read and content-check tasks are skipped during preview. A second real run changes nothing because the declared state is already present.

## Retrieval check

1. 1. What inventory setting makes localhost use a local connection instead of a remote transport?
2. 2. Why are the stat, slurp, and related assertion tasks skipped when ansible_check_mode is true?
3. 3. What causes the Record configuration change handler to run?
4. 4. What result demonstrates idempotence on the second site.yml apply?
5. 5. Which two configuration values must appear in artifacts/node.conf after a successful apply?
6. 6. What permission mode must both node.conf and handler-ran.txt have?
7. 7. Why is searching only inside the classroom directory insufficient to prove that a playbook has no destination outside it?
8. 8. What does rollback check mode do to the two managed files?

## Guided lab

### workspace_policy
Every command that creates or changes lab data targets /opt/lab-classroom/class85/. The parent /opt/lab-classroom/ must already exist. Do not run the commands from a different workspace.

### steps
1. Confirm the required tools without changing the system:
ansible-playbook --version
python3 --version
python3 -c 'import yaml; print(yaml.__version__)'
2. Create the classroom root and its scoped subdirectories. This command requires that /opt/lab-classroom/ already exist:
sudo install -d -o "$(id -un)" -g "$(id -gn)" -m 0750 /opt/lab-classroom/class85
install -d -m 0750 /opt/lab-classroom/class85/artifacts /opt/lab-classroom/class85/logs /opt/lab-classroom/class85/.ansible/local /opt/lab-classroom/class85/.ansible/remote
cd /opt/lab-classroom/class85
3. Create the Ansible configuration with a quoted heredoc:
cat > /opt/lab-classroom/class85/ansible.cfg <<'EOF'
[defaults]
inventory = /opt/lab-classroom/class85/inventory.ini
local_tmp = /opt/lab-classroom/class85/.ansible/local
remote_tmp = /opt/lab-classroom/class85/.ansible/remote
retry_files_enabled = False
interpreter_python = auto_silent
host_key_checking = True
EOF
4. Create the localhost inventory:
cat > /opt/lab-classroom/class85/inventory.ini <<'EOF'
[homelab]
localhost ansible_connection=local ansible_python_interpreter=/usr/bin/python3
EOF
5. Create the main playbook. The read and apply-time assertion tasks are explicitly skipped during check mode so a preview succeeds before node.conf exists:
cat > /opt/lab-classroom/class85/site.yml <<'EOF'
---
- name: Manage a scoped homelab node configuration
  hosts: homelab
  gather_facts: false
  vars:
    lab_root: /opt/lab-classroom/class85
  tasks:
    - name: Ensure artifact directory exists
      ansible.builtin.file:
        path: "{{ lab_root }}/artifacts"
        state: directory
        mode: "0750"

    - name: Ensure log directory exists
      ansible.builtin.file:
        path: "{{ lab_root }}/logs"
        state: directory
        mode: "0750"

    - name: Manage node configuration
      ansible.builtin.copy:
        dest: "{{ lab_root }}/artifacts/node.conf"
        mode: "0640"
        content: |
          # Managed by Ansible
          node_name={{ inventory_hostname }}
          role=homelab
      notify: Record configuration change

    - name: Inspect node configuration after a real apply
      ansible.builtin.stat:
        path: "{{ lab_root }}/artifacts/node.conf"
      register: node_file
      when: not ansible_check_mode

    - name: Verify configuration metadata after a real apply
      ansible.builtin.assert:
        that:
          - node_file.stat.exists
          - node_file.stat.isreg
          - node_file.stat.mode == '0640'
        fail_msg: The managed configuration is missing or has the wrong mode.
      when: not ansible_check_mode

    - name: Read node configuration after a real apply
      ansible.builtin.slurp:
        src: "{{ lab_root }}/artifacts/node.conf"
      register: rendered_config
      when: not ansible_check_mode

    - name: Verify rendered content after a real apply
      ansible.builtin.assert:
        that:
          - "'node_name=localhost' in (rendered_config.content | b64decode)"
          - "'role=homelab' in (rendered_config.content | b64decode)"
        fail_msg: The managed configuration does not contain the expected values.
      when: not ansible_check_mode

  handlers:
    - name: Record configuration change
      ansible.builtin.copy:
        dest: "{{ lab_root }}/logs/handler-ran.txt"
        mode: "0640"
        content: |
          configuration handler completed
EOF
6. Create the scope-audit program. It rejects unapproved task modules and rejects file or copy destinations that do not begin with the lab_root expression:
cat > /opt/lab-classroom/class85/verify_scope.py <<'PYEOF'
from pathlib import Path
import sys
import yaml

ROOT_EXPR = "{{ lab_root }}/"
ALLOWED = {
    "ansible.builtin.file",
    "ansible.builtin.copy",
    "ansible.builtin.stat",
    "ansible.builtin.slurp",
    "ansible.builtin.assert",
}
MUTATING = {"ansible.builtin.file", "ansible.builtin.copy"}

def inspect_task(task, source, section):
    actions = [key for key in task if key.startswith("ansible.builtin.")]
    if len(actions) != 1:
        raise ValueError(f"{source}:{section}: task must have exactly one fully qualified module: {task.get('name')}")
    action = actions[0]
    if action not in ALLOWED:
        raise ValueError(f"{source}:{section}: unapproved module {action}")
    if action in MUTATING:
        arguments = task[action]
        field = "path" if action == "ansible.builtin.file" else "dest"
        target = arguments.get(field) if isinstance(arguments, dict) else None
        if not isinstance(target, str) or not target.startswith(ROOT_EXPR):
            raise ValueError(f"{source}:{section}: out-of-scope or missing {field}: {target!r}")
        print(f"OK {source}:{section}: {action} -> {target}")

def inspect_playbook(filename):
    document = yaml.safe_load(Path(filename).read_text(encoding="utf-8"))
    if not isinstance(document, list):
        raise ValueError(f"{filename}: playbook root is not a list")
    for play in document:
        for section in ("tasks", "handlers"):
            for task in play.get(section, []):
                inspect_task(task, filename, section)

for playbook in sys.argv[1:]:
    inspect_playbook(playbook)
print("Scope audit passed")
PYEOF
python3 /opt/lab-classroom/class85/verify_scope.py /opt/lab-classroom/class85/site.yml
7. Run syntax validation and then preview the first run. The preview may report predicted changes, but it must not create node.conf or handler-ran.txt:
cd /opt/lab-classroom/class85
ansible-playbook site.yml --syntax-check
ansible-playbook site.yml --check --diff
test ! -e /opt/lab-classroom/class85/artifacts/node.conf
test ! -e /opt/lab-classroom/class85/logs/handler-ran.txt
8. Apply the desired state:
cd /opt/lab-classroom/class85
ansible-playbook site.yml --diff
9. Inspect the resulting content and exact permission modes:
cat /opt/lab-classroom/class85/artifacts/node.conf
cat /opt/lab-classroom/class85/logs/handler-ran.txt
stat -c '%a %n' /opt/lab-classroom/class85/artifacts/node.conf /opt/lab-classroom/class85/logs/handler-ran.txt
10. Test idempotence and save the output inside the classroom root:
cd /opt/lab-classroom/class85
set -o pipefail
ansible-playbook site.yml | tee /opt/lab-classroom/class85/logs/idempotence.txt
grep -E 'changed=0([^0-9]|$)' /opt/lab-classroom/class85/logs/idempotence.txt
11. Create the rollback playbook with a quoted, copy-paste-safe heredoc:
cat > /opt/lab-classroom/class85/rollback.yml <<'EOF'
---
- name: Roll back class 85 managed artifacts
  hosts: homelab
  gather_facts: false
  vars:
    lab_root: /opt/lab-classroom/class85
  tasks:
    - name: Remove the managed node configuration
      ansible.builtin.file:
        path: "{{ lab_root }}/artifacts/node.conf"
        state: absent

    - name: Remove the handler marker
      ansible.builtin.file:
        path: "{{ lab_root }}/logs/handler-ran.txt"
        state: absent
EOF
python3 /opt/lab-classroom/class85/verify_scope.py /opt/lab-classroom/class85/site.yml /opt/lab-classroom/class85/rollback.yml
12. Preview rollback, prove that check mode did not remove either file, apply rollback, prove both files are absent, and recover with site.yml:
cd /opt/lab-classroom/class85
ansible-playbook rollback.yml --check --diff
test -e /opt/lab-classroom/class85/artifacts/node.conf
test -e /opt/lab-classroom/class85/logs/handler-ran.txt
ansible-playbook rollback.yml --diff
test ! -e /opt/lab-classroom/class85/artifacts/node.conf
test ! -e /opt/lab-classroom/class85/logs/handler-ran.txt
ansible-playbook site.yml
test -e /opt/lab-classroom/class85/artifacts/node.conf
test -e /opt/lab-classroom/class85/logs/handler-ran.txt

## Expected results

- The initial site.yml check-mode run succeeds even though artifacts/node.conf does not yet exist.
- The initial check-mode run does not create artifacts/node.conf or logs/handler-ran.txt.
- A real site.yml apply creates artifacts/node.conf containing node_name=localhost and role=homelab.
- The configuration file has mode 640.
- The notified handler creates logs/handler-ran.txt with mode 640.
- A second site.yml apply reports changed=0 for localhost.
- The scope audit reports every declared file and copy target below the lab_root expression and ends with Scope audit passed.
- Rollback check mode leaves both managed files present.
- A real rollback removes the configuration and marker, and a subsequent site.yml run restores both.

## Verification checkpoints

- [ ] Run `ansible-playbook /opt/lab-classroom/class85/site.yml --syntax-check`; it must exit successfully.
- [ ] Before the first apply, run `ansible-playbook /opt/lab-classroom/class85/site.yml --check --diff` followed by `test ! -e /opt/lab-classroom/class85/artifacts/node.conf` and `test ! -e /opt/lab-classroom/class85/logs/handler-ran.txt`.
- [ ] Run `grep -Fx 'node_name=localhost' /opt/lab-classroom/class85/artifacts/node.conf` after a real apply.
- [ ] Run `grep -Fx 'role=homelab' /opt/lab-classroom/class85/artifacts/node.conf` after a real apply.
- [ ] Run `test "$(stat -c '%a' /opt/lab-classroom/class85/artifacts/node.conf)" = 640`.
- [ ] Run `test "$(stat -c '%a' /opt/lab-classroom/class85/logs/handler-ran.txt)" = 640`.
- [ ] Run `grep -Fx 'configuration handler completed' /opt/lab-classroom/class85/logs/handler-ran.txt`.
- [ ] Run a second apply, save its output under the classroom logs directory, and verify its recap with `grep -E 'changed=0([^0-9]|$)' /opt/lab-classroom/class85/logs/idempotence.txt`.
- [ ] Run `python3 /opt/lab-classroom/class85/verify_scope.py /opt/lab-classroom/class85/site.yml /opt/lab-classroom/class85/rollback.yml`; it must reject unknown modules or out-of-scope declared mutation targets and otherwise print Scope audit passed.
- [ ] After rollback apply, run `test ! -e /opt/lab-classroom/class85/artifacts/node.conf` and `test ! -e /opt/lab-classroom/class85/logs/handler-ran.txt`; after recovery, repeat both checks with `test -e`.

## Break/fix

| Symptom | Likely cause | Fix |
|---|---|---|
| The first check-mode run fails because node.conf is missing, slurp reports file not found, or rendered_config.content is undefined. | The stat, slurp, metadata assertion, or content assertion lacks the condition `when: not ansible_check_mode`, or the condition is indented under module arguments instead of at task level. | Compare site.yml with the lesson heredoc. Place `when: not ansible_check_mode` at the task level on all four apply-time inspection and assertion tasks, rerun the syntax check, and then rerun the preview. |
| The check-mode copy task says the destination directory does not exist. | The bootstrap step did not create /opt/lab-classroom/class85/artifacts before the first preview. | Run the scoped install command from step 2 to create artifacts, logs, and both temporary directories, then rerun check mode. |
| Ansible reports that no inventory was parsed or that localhost does not match the homelab group. | inventory.ini is missing, malformed, or ansible.cfg is not being loaded. | Change to /opt/lab-classroom/class85/, inspect `ansible-config dump --only-changed`, and recreate ansible.cfg and inventory.ini from the quoted heredocs. |
| The play attempts a remote connection instead of using the local machine. | The inventory entry is missing `ansible_connection=local`. | Restore the exact localhost line in inventory.ini and run `ansible-inventory --graph` before retrying. |
| The metadata assertion reports a mode other than 0640. | The copy task's mode value was omitted, mistyped, or parsed as an unintended YAML number. | Set `mode: "0640"` as a quoted string in both copy tasks and apply site.yml again. |
| The handler marker is absent after the first real apply. | The copy task did not notify the handler, the handler name does not match, or the configuration already existed with identical content while the marker had been removed separately. | Confirm that the notification and handler names both read `Record configuration change`. If the configuration is already converged but the marker is missing, run rollback.yml and then site.yml to exercise the complete change path. |
| The second run reports a change. | A managed file was edited between runs, content includes nondeterministic data, or permissions differ from the declared values. | Run the second apply with `--diff`, identify the changing task, and restore the exact deterministic content and quoted modes from the lesson. |
| verify_scope.py rejects a task as having no fully qualified module. | A short module name such as copy or file was used, or an unsupported include or command task was added. | Use the fully qualified modules in the lesson. Extend the audit only after reviewing whether the added module can mutate resources and how its targets will be constrained. |
| verify_scope.py reports an out-of-scope destination. | A file path is absolute outside the classroom or does not begin with `{{ lab_root }}/`. | Change the destination to a child of `{{ lab_root }}`. Do not bypass the audit merely to make the test pass. |
| The grep for changed=0 does not succeed even though the play appears converged. | The output was not saved, the pipeline hid an Ansible failure, or the recap format differs from the expected default callback. | Run the command from the lab with `set -o pipefail`, inspect logs/idempotence.txt, and confirm that no custom stdout callback overrides the default recap. |

## Security considerations

The inventory uses a local connection, so this lesson does not distribute credentials or private keys.
No secret values are stored in inventory variables, playbooks, configuration files, or logs.
The classroom root is mode 0750, managed directories are mode 0750, and managed files are mode 0640.
Ansible local and remote temporary directories are redirected below the classroom root.
Fact gathering is disabled because the play does not need broad host information.
Fully qualified module names reduce ambiguity about which implementation is executing.
The source audit rejects unapproved modules and mutation destinations outside the lab_root expression.
Check mode is a prediction mechanism, not a security boundary. Review diffs and target paths before a real apply.
Do not place production secrets in the example configuration. Use Ansible Vault or an external secret system when progressing to real homelab credentials.

## Rollback

### scope
Rollback removes only the two files managed by this lesson and retains the classroom directory, playbooks, audit program, inventory, logs directory, and temporary directories.

### create_playbook
cat > /opt/lab-classroom/class85/rollback.yml <<'EOF'
---
- name: Roll back class 85 managed artifacts
  hosts: homelab
  gather_facts: false
  vars:
    lab_root: /opt/lab-classroom/class85
  tasks:
    - name: Remove the managed node configuration
      ansible.builtin.file:
        path: "{{ lab_root }}/artifacts/node.conf"
        state: absent

    - name: Remove the handler marker
      ansible.builtin.file:
        path: "{{ lab_root }}/logs/handler-ran.txt"
        state: absent
EOF

### commands
cd /opt/lab-classroom/class85
python3 verify_scope.py site.yml rollback.yml
ansible-playbook rollback.yml --check --diff
test -e /opt/lab-classroom/class85/artifacts/node.conf
test -e /opt/lab-classroom/class85/logs/handler-ran.txt
ansible-playbook rollback.yml --diff
test ! -e /opt/lab-classroom/class85/artifacts/node.conf
test ! -e /opt/lab-classroom/class85/logs/handler-ran.txt
ansible-playbook site.yml
test -e /opt/lab-classroom/class85/artifacts/node.conf
test -e /opt/lab-classroom/class85/logs/handler-ran.txt

### recovery_explanation
The rollback playbook declares the two managed files absent. Its check-mode run predicts removal but leaves them in place. The real rollback removes them. Running site.yml afterward recreates node.conf, which notifies the handler and restores the marker.

## Video narration notes

Begin by showing the architecture: one local control node, one localhost inventory entry, and one classroom root. Explain that local connection mode removes remote-access variables from the lesson. Build ansible.cfg and emphasize that both Ansible temporary paths are inside the classroom. Next, create inventory.ini and use the inventory graph to connect the homelab group to localhost.

Walk through site.yml one task at a time. Point out the lab_root variable, fully qualified module names, quoted permission modes, deterministic copy content, notification, and deferred handler. Pause at the check-mode guards. Demonstrate that a predicted copy does not make node.conf available for a subsequent real filesystem read. The stat, slurp, metadata assertion, and content assertion therefore run only during a real apply.

Run syntax validation and the first preview. Immediately prove that neither managed file was created. Apply the playbook, display node.conf, and use stat to show mode 640 on both files. Apply the playbook again and highlight changed=0 as the idempotence result.

Open verify_scope.py and explain why a shallow search is not proof of containment. The audit parses task declarations, permits only the lesson's known modules, and checks every file or copy target for the lab_root prefix. Finish by creating rollback.yml through the quoted heredoc, previewing rollback, proving the files still exist, applying rollback, proving they are absent, and running site.yml to recover the desired state.

## References

- Ansible Getting Started Guide: https://docs.ansible.com/ansible/latest/getting_started/index.html
- Ansible inventory guide: https://docs.ansible.com/ansible/latest/inventory_guide/intro_inventory.html
- Ansible playbook guide: https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_intro.html
- Ansible check mode and diff mode: https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_checkmode.html
- Ansible handlers documentation: https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_handlers.html
- ansible.builtin.copy documentation: https://docs.ansible.com/ansible/latest/collections/ansible/builtin/copy_module.html
- ansible.builtin.file documentation: https://docs.ansible.com/ansible/latest/collections/ansible/builtin/file_module.html
- ansible.builtin.stat documentation: https://docs.ansible.com/ansible/latest/collections/ansible/builtin/stat_module.html
- ansible.builtin.slurp documentation: https://docs.ansible.com/ansible/latest/collections/ansible/builtin/slurp_module.html
- ansible.builtin.assert documentation: https://docs.ansible.com/ansible/latest/collections/ansible/builtin/assert_module.html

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
