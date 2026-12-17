# Class 86: Secrets Management

**Learning objective:** Distinguish a secret from ordinary configuration data.; Explain the lifecycle stages of generation, storage, distribution, use, rotation, revocation, and retirement.; Apply least-privilege file and directory permissions to locally stored sensitive material.; Encrypt generated material at rest with a randomly generated wrapping value.; Consume encrypted material through a pipeline without writing a second plaintext copy.; Verify integrity without printing the protected value.; Identify the limitations of storing ciphertext and its decryption material under the same operating-system identity.; Describe how production secret managers improve identity, policy, auditing, leasing, and rotation.
**Bloom level:** Understand / Apply
**Track:** Homelab Security and Operations · **Difficulty:** intermediate · **Duration:** ~75 minutes · **Lab risk:** medium
**Build output:** Teach a practical secrets lifecycle for a homelab: generate sensitive material without embedding it in lesson content, restrict access, encrypt it at rest, consume it without exposing plaintext in terminal output, verify integrity, record safe audit metadata, and retire the lab without moving sensitive files outside the authorized classroom directory.
**Mastery unlock:** ≥80% quiz + completed Feynman teach-back + lab verification + homework evidence.
**Last reviewed:** 2025-03-08
**Compatibility:** ### operating_systems
Debian 12
Ubuntu Server 22.04 LTS or newer
Rocky Linux 9
AlmaLinux 9

### shell
Bash-compatible shell

### openssl
OpenSSL 1.1.1 or newer with enc, rand, dgst, PBKDF2, and AES-256-CBC support

### utilities
GNU coreutils or compatible install, stat, chmod, chown, find, awk, date, test, mv, and printf implementations

### notes
Permission output and find predicate behavior are written for common GNU/Linux systems. Run the lab on a Linux filesystem that supports Unix ownership and permission modes.

## Learning objective

- Distinguish a secret from ordinary configuration data.
- Explain the lifecycle stages of generation, storage, distribution, use, rotation, revocation, and retirement.
- Apply least-privilege file and directory permissions to locally stored sensitive material.
- Encrypt generated material at rest with a randomly generated wrapping value.
- Consume encrypted material through a pipeline without writing a second plaintext copy.
- Verify integrity without printing the protected value.
- Identify the limitations of storing ciphertext and its decryption material under the same operating-system identity.
- Describe how production secret managers improve identity, policy, auditing, leasing, and rotation.

## Why this matters

Teach a practical secrets lifecycle for a homelab: generate sensitive material without embedding it in lesson content, restrict access, encrypt it at rest, consume it without exposing plaintext in terminal output, verify integrity, record safe audit metadata, and retire the lab without moving sensitive files outside the authorized classroom directory.

## Prerequisites

- Comfort using a Linux shell and environment variables.
- Basic understanding of users, groups, file ownership, and Unix permission modes.
- OpenSSL 1.1.1 or newer installed on the lab host.
- GNU coreutils or compatible implementations of install, stat, find, awk, and sha256-related OpenSSL operations.
- Administrative permission to create and assign ownership beneath /opt/lab-classroom/class86/.

## Required reading

- OpenSSL enc manual, with attention to PBKDF2, salt, input, output, and passphrase file behavior.
- Linux file permission documentation covering owner, group, other, directory traversal, and umask.
- OWASP Secrets Management Cheat Sheet sections on lifecycle, least privilege, rotation, auditing, and secret exposure.
- NIST guidance on protecting authentication and cryptographic material at rest and in use.

## Prior-knowledge check

Answer briefly before reading Instruction.

1. What problem does this class prevent in a homelab?
2. What disposable lab boundary will you use?
3. What evidence will prove you succeeded?

## Vocabulary

| Term | Meaning |
|---|---|
| Secret | Sensitive data whose disclosure could grant access, enable impersonation, weaken encryption, or expose protected information. |
| Secret zero | The initial trusted credential or identity used to obtain other secrets; protecting it is a foundational bootstrap problem. |
| Least privilege | Granting only the minimum access required to a specific identity for a specific task and duration. |
| Encryption at rest | Cryptographic protection applied while data is stored so that the stored ciphertext is not directly usable as plaintext. |
| Wrapping material | Sensitive cryptographic input used by this lab to derive an encryption key for protecting another generated value. |
| Rotation | Replacing sensitive material and updating consumers so that old material can be retired. |
| Revocation | Actively making previously issued access or sensitive material unusable before its normal expiration. |
| Dynamic secret | Short-lived access material issued on demand, commonly scoped to an identity, operation, and expiration time. |
| Audit metadata | A record of security-relevant events that excludes the protected value itself. |
| Exposure window | The period during which disclosed or misused sensitive material can provide unauthorized access. |

## Instruction

Secrets management is a lifecycle discipline rather than a special directory containing sensitive files. A complete design considers how a secret is generated, which identity may retrieve it, how it reaches a consumer, where it exists during use, when it rotates, how access is revoked, what metadata is audited, and how every remaining copy is retired. Ordinary configuration can usually be committed, logged, copied, and inspected. A secret must instead be excluded from source control, command output, screenshots, diagnostic bundles, process arguments, and broadly readable files. Encryption at rest is useful, but it does not solve authorization by itself. If one compromised identity can read both ciphertext and the material needed to decrypt it, the encryption mainly protects backups, accidental browsing, or partial data loss rather than a fully compromised account. Production systems therefore combine authenticated workload identity, policy evaluation, protected transport, centralized audit records, narrowly scoped access, and automated rotation. This lab deliberately uses local files so each lifecycle step remains visible. It creates all state beneath one authorized directory, generates values at runtime, applies restrictive permissions, encrypts plaintext before removing the initial copy, and validates decryption through a checksum pipeline that does not print the protected value. The checksum proves that the recovered byte stream matches the original, but it is not authorization and must not be confused with encryption. The exercise also demonstrates the secret-zero problem: the wrapping material must itself be protected. A stronger homelab design can place that bootstrap capability in a hardware-backed keystore, a dedicated secret service, or a workload identity system. Good operational behavior is equally important. Do not place protected values directly in shell commands, environment files, chat messages, tickets, or container image layers. Prefer short-lived retrieval by the consuming process, minimize copies, constrain permissions, keep audit data free of sensitive content, rotate after suspected disclosure, and test revocation before an emergency.

## Architecture

### scope
Every file or directory created, modified, renamed, or deleted by the lab is beneath /opt/lab-classroom/class86/.

### components
The active/keyring directory contains runtime-generated wrapping material and is accessible only to the lab owner.
The active/store directory contains salted ciphertext and no intended plaintext copy.
The active/run directory temporarily holds the generated plaintext during encryption and is empty after controlled deletion.
The active/control directory contains a checksum used to verify the recovered byte stream without displaying it.
The active/audit directory contains event metadata and intentionally excludes protected values.
OpenSSL performs PBKDF2-based AES-256-CBC encryption and streamed decryption.
Unix ownership, umask, and permission modes provide the local authorization boundary.

### data_flow
OpenSSL generates random wrapping material directly into the protected keyring.
OpenSSL generates random lab plaintext directly into the protected runtime directory.
A SHA-256 digest is recorded in the control directory.
OpenSSL encrypts the plaintext into the store directory using PBKDF2 and a random salt.
The initial plaintext file is removed after the ciphertext and checksum exist.
Verification decrypts ciphertext to a pipeline, computes a digest, and compares it with the recorded digest without displaying plaintext.

### trust_boundary
The operating-system account owning the active directory is trusted for this exercise. Local administrators and any process executing as that account remain capable of accessing the lab material.

### known_limitation
Ciphertext and wrapping material reside on the same host under the same owner. This demonstrates mechanics and permissions, not the isolation offered by a dedicated secret manager or hardware-backed key service.

## Worked example

See the worked example embedded in Instruction; reproduce it on your disposable lab path.

## Guided practice

Complete the guided lab steps with hints allowed, then restate results in your own words.

## Independent practice

Draw a lifecycle diagram for one real homelab integration, including generation, authorized consumers, retrieval, use, rotation, revocation, audit, backup treatment, and retirement.
List every place that the integration could accidentally expose sensitive material, including source control, process arguments, environment inspection, container layers, logs, monitoring labels, backups, and support bundles.
Design a rotation procedure that allows an old and new value to overlap briefly, validates the new value, updates all consumers, and then revokes the old value.
Compare the local-file lab with a dedicated secret manager across authentication, policy granularity, audit quality, availability, disaster recovery, and secret-zero handling.
Propose a workload identity method for one service in your homelab and explain how it reduces reliance on long-lived static credentials.

## Feynman teach-back

Explain the lab to a new homelab operator without using jargon: a protected value is created inside a private room, a locked version is placed in storage, the original loose copy is removed, and an authorized process can temporarily unlock a byte stream to prove it is correct without showing it. Then explain the weakness: the key to the lock is still in another private drawer controlled by the same account. File permissions and encryption reduce accidental exposure, but a thief controlling that account can open both drawers. A dedicated secret manager improves the design by checking workload identity, enforcing policy, recording access, issuing shorter-lived values, and supporting rapid revocation and rotation.

## Retrieval check

1. Why is placing ciphertext and its decryption material under the same operating-system identity weaker than using a separate secret service?
2. What does a restrictive umask accomplish during secret creation?
3. Why does this lab decrypt into a checksum pipeline instead of a normal output file?
4. What security property does the checksum comparison verify, and what important property does it not provide?
5. Why must audit records exclude protected values even when the audit directory has restrictive permissions?
6. What should happen after a protected value is suspected of being disclosed?
7. How do short-lived dynamic secrets reduce risk compared with long-lived static secrets?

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

## Verification checkpoints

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

## Security considerations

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

## Video narration notes

Welcome to Class 86, Secrets Management. In this lesson, we treat secrets management as a complete lifecycle rather than a place to store sensitive files. We begin by creating a tightly scoped workspace under the class86 laboratory directory. A restrictive umask and owner-only directory modes establish the first access boundary. Next, OpenSSL generates both the lab plaintext and its wrapping material at runtime, so no usable sensitive value is embedded in the curriculum. We record a digest for later integrity checking, encrypt the plaintext with AES-256-CBC using PBKDF2 and a random salt, and confirm that the ciphertext exists before removing the initial plaintext file. Notice that the audit event records the operation, time, and artifact name but not the protected value. During verification, decrypted bytes flow directly into a digest operation. No second plaintext file is created, and the terminal never displays the protected content. A matching digest confirms that decryption recovered the original byte stream. It does not prove that the user was authorized, and it does not replace encryption. Finally, we inspect permissions and discuss the central limitation of the design: the same account can read both the ciphertext and its wrapping material. This local exercise is valuable for understanding mechanics, but a production secret manager adds workload identity, centralized policy, protected transport, stronger auditing, leasing, rotation, revocation, and potentially hardware-backed protection. The operational takeaway is simple: minimize copies, limit access, avoid logs and command arguments, rotate after suspected disclosure, and design retirement before an emergency occurs.

## References

- OpenSSL enc documentation: https://docs.openssl.org/3.0/man1/openssl-enc/
- OpenSSL rand documentation: https://docs.openssl.org/3.0/man1/openssl-rand/
- OWASP Secrets Management Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html
- NIST SP 800-57 Part 1 Revision 5, Recommendation for Key Management: https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final
- MITRE CWE-522, Insufficiently Protected Credentials: https://cwe.mitre.org/data/definitions/522.html
- The Linux man-pages project, chmod and file permission documentation: https://man7.org/linux/man-pages/man2/chmod.2.html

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
