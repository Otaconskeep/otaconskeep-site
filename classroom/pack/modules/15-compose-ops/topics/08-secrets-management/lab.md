# Lab: Secrets Management

**Module:** Compose Operations & IaC
**Activity type:** Lab (Practice)
**Lab risk:** medium
**Objective:** Distinguish a secret from ordinary configuration data.

## Before you start

- Comfort using a Linux shell and environment variables.
- Basic understanding of users, groups, file ownership, and Unix permission modes.
- OpenSSL 1.1.1 or newer installed on the lab host.
- GNU coreutils or compatible implementations of install, stat, find, awk, and sha256-related OpenSSL operations.
- Administrative permission to create and assign ownership beneath /opt/lab-classroom/class86/.

## Guided lab

### scope_rule
Run the commands exactly as written from a Bash-compatible shell. The commands create or modify data only beneath /opt/lab-classroom/class86/.

### steps
### step
1

### title
Create the controlled workspace

### commands
BASE=/opt/lab-classroom/class86
sudo install -d -m 0750 "$BASE"
sudo chown "$(id -u):$(id -g)" "$BASE"
umask 077
install -d -m 0700 "$BASE/active" "$BASE/active/control" "$BASE/active/keyring" "$BASE/active/store" "$BASE/active/run" "$BASE/active/audit"

### explanation
The base directory is created administratively, ownership is assigned to the current lab account, and all working directories deny group and other access. The restrictive umask protects files created later even before explicit permission checks occur.
### step
2

### title
Generate lab material without embedding it in the lesson

### commands
openssl rand -base64 48 > "$BASE/active/keyring/wrapping-material"
openssl rand -base64 36 > "$BASE/active/run/plaintext"
chmod 0600 "$BASE/active/keyring/wrapping-material" "$BASE/active/run/plaintext"
openssl dgst -sha256 "$BASE/active/run/plaintext" | awk '{print $2}' > "$BASE/active/control/expected.sha256"
chmod 0600 "$BASE/active/control/expected.sha256"

### explanation
Both sensitive inputs are generated at runtime and written directly into protected files. The checksum supports later integrity verification but is not a replacement for access control or encryption.
### step
3

### title
Encrypt the generated plaintext

### commands
openssl enc -aes-256-cbc -pbkdf2 -iter 200000 -salt -in "$BASE/active/run/plaintext" -out "$BASE/active/store/protected.bin" -pass file:"$BASE/active/keyring/wrapping-material"
chmod 0600 "$BASE/active/store/protected.bin"
test -s "$BASE/active/store/protected.bin"

### explanation
The encryption operation uses PBKDF2, an explicit iteration count, and a random salt. The nonempty-file test must succeed before the plaintext file is removed.
### step
4

### title
Record safe audit metadata

### commands
printf 'event: encrypted\ntime_utc: %s\nartifact: protected.bin\nplaintext_logged: no\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" > "$BASE/active/audit/encryption-event.txt"
chmod 0600 "$BASE/active/audit/encryption-event.txt"

### explanation
The event record states what happened and when, but it does not contain the generated value or the wrapping material.
### step
5

### title
Inspect the deletion target and remove the initial plaintext copy

### commands
find "$BASE/active/run" -maxdepth 1 -type f -name 'plaintext' -print
find "$BASE/active/run" -maxdepth 1 -type f -name 'plaintext' -delete
test ! -e "$BASE/active/run/plaintext"

### explanation
The first command must print exactly one path beneath the authorized runtime directory. The second command deletes only a regular file with the exact expected name, and the final test confirms its absence.
### step
6

### title
Verify decryption without creating or printing plaintext

### commands
expected="$(cat "$BASE/active/control/expected.sha256")"
actual="$(openssl enc -d -aes-256-cbc -pbkdf2 -iter 200000 -in "$BASE/active/store/protected.bin" -pass file:"$BASE/active/keyring/wrapping-material" | openssl dgst -sha256 | awk '{print $2}')"
test "$actual" = "$expected"
printf 'integrity verification passed\n'

### explanation
Decrypted bytes flow directly into the digest operation. The shell stores only digest strings, not the protected plaintext. A successful comparison confirms that decryption recovered the original byte stream.
### step
7

### title
Verify permissions and inventory

### commands
stat -c '%a %U:%G %n' "$BASE/active" "$BASE/active/keyring" "$BASE/active/keyring/wrapping-material" "$BASE/active/store/protected.bin" "$BASE/active/control/expected.sha256" "$BASE/active/audit/encryption-event.txt"
find "$BASE/active/run" -maxdepth 1 -type f -print
find "$BASE/active" -xdev -type f -perm /077 -print

### explanation
The active and keyring directories should report mode 700, protected files should report mode 600, the runtime inventory should be empty, and the final permission search should print nothing.

## Expected results

- The directory /opt/lab-classroom/class86/active/ exists and is owned by the account running the lab.
- The active workspace and its sensitive subdirectories use owner-only access.
- The generated wrapping material, checksum, ciphertext, and audit event use mode 600.
- The ciphertext file exists and is nonempty.
- The initial plaintext file no longer exists after the controlled deletion step.
- Streamed decryption produces a digest equal to the digest recorded before encryption.
- The audit event identifies the operation and time without containing the generated plaintext or wrapping material.
- The search for files accessible by group or other users prints no paths.

## Verification

- [ ] Run: test -d /opt/lab-classroom/class86/active && printf 'workspace present\n'
- [ ] Run: test -s /opt/lab-classroom/class86/active/store/protected.bin && printf 'ciphertext present\n'
- [ ] Run: test ! -e /opt/lab-classroom/class86/active/run/plaintext && printf 'plaintext absent\n'
- [ ] Run: test "$(stat -c '%a' /opt/lab-classroom/class86/active/keyring)" = 700 && printf 'keyring mode correct\n'
- [ ] Run: test "$(stat -c '%a' /opt/lab-classroom/class86/active/keyring/wrapping-material)" = 600 && printf 'wrapping file mode correct\n'
- [ ] Run: test "$(stat -c '%a' /opt/lab-classroom/class86/active/store/protected.bin)" = 600 && printf 'ciphertext mode correct\n'
- [ ] Run the streamed checksum comparison from lab step 6 and confirm that it prints integrity verification passed.
- [ ] Run: find /opt/lab-classroom/class86/active -xdev -type f -perm /077 -print and confirm that it produces no output.
- [ ] Inspect /opt/lab-classroom/class86/active/audit/encryption-event.txt and confirm that it contains event metadata but no generated plaintext.

## Break/fix

| Symptom | Likely cause | Fix |
|---|---|---|
| Creating the base directory returns a permission-denied error. | The current account cannot create directories beneath /opt without administrative authorization. | Use the provided sudo install and sudo chown commands for the class86 base directory, then perform all remaining work as the assigned owner. |
| OpenSSL reports that the input file cannot be opened. | The BASE variable was not set in the current shell, or the generation step did not complete. | Set BASE=/opt/lab-classroom/class86, verify that $BASE/active/run/plaintext exists, and rerun only the incomplete generation commands. |
| OpenSSL reports a bad decrypt error. | The wrapping material, iteration count, algorithm, or ciphertext differs from the values used during encryption. | Use the same wrapping-material file, AES-256-CBC algorithm, PBKDF2 option, and iteration count shown in the encryption step. If a lab file was replaced, recreate the active workspace rather than guessing. |
| The checksum comparison exits unsuccessfully. | The ciphertext, checksum, or wrapping material was changed, truncated, or paired with a file from another run. | Check file sizes and modification times beneath the active directory. Restore a consistent archived set or repeat the generation and encryption sequence within the class86 workspace. |
| The permission search prints one or more paths. | A file inherited an unsafe mode or was manually made readable or writable by group or other users. | Run chmod 0600 on each reported file beneath /opt/lab-classroom/class86/active/, rerun the search, and investigate why the restrictive umask was bypassed. |
| The runtime directory still contains the plaintext file. | The deletion command was skipped or the exact file name was changed. | First run the scoped find command with -print. Proceed with the matching scoped deletion command only when the printed path is exactly /opt/lab-classroom/class86/active/run/plaintext. |
| The audit file contains unintended command output. | A command redirected diagnostic or protected data into the audit file. | Replace the audit file using the exact printf command from the lab and keep decryption output connected only to the digest pipeline. |

## Security

### rules
Never display the generated plaintext or wrapping material in terminal output.
Do not copy lab material into source repositories, notes, tickets, chat systems, shell arguments, or directories outside /opt/lab-classroom/class86/.
Treat the wrapping-material file as sensitive even though it protects another generated value.
Keep owner-only permissions on the keyring and all files containing cryptographic or integrity material.
Do not interpret local encryption as protection against an administrator or a compromised owner account.
Rotate all affected access material after suspected disclosure; changing only file permissions does not invalidate a copied value.
Keep audit records focused on identity, action, target, outcome, and time rather than protected content.
Prefer workload identity and short-lived retrieval over long-lived static values in production.

### threat_model
The lab protects against casual browsing, accidental group access, and disclosure of ciphertext without its wrapping material. It does not protect against a privileged local administrator, malware running as the owner, memory inspection during use, or compromise of both the keyring and store.

### production_guidance
A production design should separate decryption authority from ciphertext storage, authenticate workloads, enforce policy centrally, encrypt transport, issue short-lived values where possible, maintain tamper-resistant audit logs, support revocation, and test automated rotation.

## Rollback

### goal
Retire the active exercise without moving files outside the authorized class86 directory or immediately destroying evidence needed for review.

### commands
BASE=/opt/lab-classroom/class86
test -d "$BASE/active"
test ! -e "$BASE/retired"
mv "$BASE/active" "$BASE/retired"
chmod -R go-rwx "$BASE/retired"
test ! -e "$BASE/active" && test -d "$BASE/retired" && printf 'lab retired\n'

### notes
The retired directory remains sensitive because it contains the wrapping material and ciphertext. Keep it owner-restricted until an approved retention decision is made. If active is absent or retired already exists, stop and inspect the directory rather than overwriting either location.
