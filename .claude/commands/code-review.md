# Code Review Command

Perform comprehensive code review.

## Usage
```
/code-review [file-or-directory]
/code-review --staged  # Review staged changes
/code-review --pr      # Review current PR
```

## Review Checklist

### 🔴 Critical (Blockers)
- [ ] Security vulnerabilities
- [ ] Data exposure risks  
- [ ] Breaking changes without migration

### 🟡 Important
- [ ] Error handling
- [ ] Test coverage
- [ ] Performance concerns
- [ ] API contracts

### 🟢 Suggestions
- [ ] Code style
- [ ] Naming clarity
- [ ] Documentation
- [ ] DRY improvements

## Output Format

```markdown
## Code Review: [Target]

### Summary
[Overall: ✅/⚠️/❌]

### Critical Issues
...

### Suggestions
...

### Good Practices
...
```

## Example

```
/code-review src/api/users.ts

→ Scanning for security issues...
→ Checking error handling...
→ Analyzing complexity...

Review complete:
- 0 Critical
- 2 Suggestions  
- 3 Good practices

✅ Approved with minor suggestions
```

## Agent Configuration

Uses Code Reviewer agent with:
- Tools: Read, Grep, Glob, Bash
- Model: opus (thorough review)
- Security-first approach
