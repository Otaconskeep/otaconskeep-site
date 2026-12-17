# Reading: Secrets Management

**Module:** Compose Operations & IaC
**Activity type:** Reading (Learn)
**Objective:** Distinguish a secret from ordinary configuration data.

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

## Required reading

- OpenSSL enc manual, with attention to PBKDF2, salt, input, output, and passphrase file behavior.
- Linux file permission documentation covering owner, group, other, directory traversal, and umask.
- OWASP Secrets Management Cheat Sheet sections on lifecycle, least privilege, rotation, auditing, and secret exposure.
- NIST guidance on protecting authentication and cryptographic material at rest and in use.

## References

- OpenSSL enc documentation: https://docs.openssl.org/3.0/man1/openssl-enc/
- OpenSSL rand documentation: https://docs.openssl.org/3.0/man1/openssl-rand/
- OWASP Secrets Management Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html
- NIST SP 800-57 Part 1 Revision 5, Recommendation for Key Management: https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final
- MITRE CWE-522, Insufficiently Protected Credentials: https://cwe.mitre.org/data/definitions/522.html
- The Linux man-pages project, chmod and file permission documentation: https://man7.org/linux/man-pages/man2/chmod.2.html
