# Security Rules

## CRITICAL: Never commit secrets

Before ANY git operation, verify:
- [ ] No API keys in code
- [ ] No passwords hardcoded
- [ ] No tokens in config files
- [ ] .env files are gitignored

## Patterns to block

```bash
# These patterns should NEVER appear in committed code:
password=
api_key=
secret=
token=
AWS_SECRET
PRIVATE_KEY
-----BEGIN RSA PRIVATE KEY-----
```

## Safe secret handling

1. Use environment variables
2. Use secret managers (AWS Secrets Manager, Azure Key Vault)
3. Use .env files (gitignored)
4. Never log sensitive data

## Required checks before push

```bash
# Scan for secrets
git diff --staged | grep -E "(password|secret|api_key|token)" && echo "BLOCKED: Possible secret detected!"

# Use git-secrets if available
git secrets --scan
```
