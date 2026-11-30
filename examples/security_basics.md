# Security Basics (Sample Document)

This short file is included so the retrieval service can be tried without hunting for a document to upload. The statements are simplified examples for software testing, not a complete security standard.

## Principle of least privilege

The principle of least privilege means a person, service, or process should receive only the permissions needed to perform its assigned work. Access should be reviewed periodically and removed when it is no longer required. Limiting permissions reduces the impact of an accidental change or compromised account.

## Multi-factor authentication

Multi-factor authentication (MFA) asks a user to prove identity with more than one factor, such as something they know and something they possess. MFA can reduce the risk created by a stolen password. It does not eliminate phishing or account takeover risk, so recovery flows and phishing-resistant methods still matter.

## Network segmentation

Network segmentation separates systems into network zones and controls traffic between them. A compromised workstation should not automatically have unrestricted access to databases or management systems. Segmentation rules should be documented and tested so they support the actual application flows.

## Audit logging

Audit logs record security-relevant events such as authentication attempts, permission changes, and administrative actions. Logs are more useful when timestamps are consistent, identities are recorded clearly, and retention is defined. Access to logs should be restricted to reduce tampering and exposure of sensitive information.
