# Homework: Ansible Fundamentals for Homelabs

**Module:** Compose Operations & IaC
**Activity type:** Homework / independent application
**Objective:** Explain the roles of an Ansible inventory, play, task, module, variable, notification, and handler.

## Requirements

Add a variable named node_role with the default value homelab and use it to render the role line. Confirm that changing the variable triggers the handler exactly once.
Add a second managed file under /opt/lab-classroom/class85/artifacts/ using ansible.builtin.copy, mode 0640, and deterministic content.
Extend rollback.yml to remove the second managed file, then run verify_scope.py before applying it.
Add an apply-time slurp and assert pair for the second file, both guarded by `when: not ansible_check_mode`.
Run the preview before creating the second file, apply twice, and record why the first apply changes resources while the second does not.

## Submit / record

- [ ] Evidence artifacts (secrets redacted)
- [ ] Spiral connections written
- [ ] Ready for topic quiz
