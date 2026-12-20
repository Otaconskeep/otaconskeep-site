# Reading: MCP, Tool Permissions, and Agent Safety

**Module:** Local AI
**Activity type:** Reading (Learn)
**Objective:** Explain the roles of an MCP host, client, server, resource, prompt, and tool.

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

## Required reading

- Model Context Protocol specification: architecture, lifecycle, and authorization concepts at https://modelcontextprotocol.io/specification/
- Model Context Protocol security guidance at https://modelcontextprotocol.io/specification/latest/basic/security_best_practices
- OWASP Top 10 for Large Language Model Applications at https://owasp.org/www-project-top-10-for-large-language-model-applications/
- NIST AI Risk Management Framework at https://www.nist.gov/itl/ai-risk-management-framework

## References

- Model Context Protocol documentation: https://modelcontextprotocol.io/
- Model Context Protocol specification: https://modelcontextprotocol.io/specification/
- Model Context Protocol security best practices: https://modelcontextprotocol.io/specification/latest/basic/security_best_practices
- OWASP Top 10 for Large Language Model Applications: https://owasp.org/www-project-top-10-for-large-language-model-applications/
- OWASP Agentic AI Threats and Mitigations: https://genai.owasp.org/
- NIST AI Risk Management Framework: https://www.nist.gov/itl/ai-risk-management-framework
- NIST SP 800-53 Rev. 5, Security and Privacy Controls for Information Systems and Organizations: https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final
- MITRE ATLAS knowledge base for adversarial threats to AI systems: https://atlas.mitre.org/
