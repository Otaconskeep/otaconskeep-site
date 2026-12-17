# Reading: Ansible Fundamentals for Homelabs

**Module:** Compose Operations & IaC
**Activity type:** Reading (Learn)
**Objective:** Explain the roles of an Ansible inventory, play, task, module, variable, notification, and handler.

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

## Required reading

- Ansible documentation: Getting started with Ansible.
- Ansible documentation: How to build your inventory.
- Ansible documentation: Intro to playbooks.
- Ansible documentation: Validating tasks with check mode and diff mode.
- Ansible documentation: Handlers—running operations on change.
- Ansible documentation for ansible.builtin.copy, ansible.builtin.file, ansible.builtin.stat, ansible.builtin.slurp, and ansible.builtin.assert.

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
