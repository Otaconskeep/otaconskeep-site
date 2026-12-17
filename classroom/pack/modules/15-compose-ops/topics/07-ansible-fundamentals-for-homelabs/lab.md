# Lab: Ansible Fundamentals for Homelabs

**Module:** Compose Operations & IaC
**Activity type:** Lab (Practice)
**Lab risk:** low
**Objective:** Explain the roles of an Ansible inventory, play, task, module, variable, notification, and handler.

## Before you start

- A Linux host with Ansible Core or the Ansible community package installed.
- Python 3 and PyYAML available to the account running Ansible.
- A POSIX-compatible shell such as Bash.
- Permission to create /opt/lab-classroom/class85/ under an already provisioned /opt/lab-classroom/ directory.
- Basic familiarity with YAML indentation and Linux file paths.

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

## Verification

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

## Security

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
