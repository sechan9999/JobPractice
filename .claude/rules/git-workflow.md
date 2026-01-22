# Git Workflow Rules

## Commit Message Format

```
<type>(<scope>): <subject>

[optional body]

[optional footer]
```

### Types
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation
- `style`: Formatting (no code change)
- `refactor`: Code restructure (no behavior change)
- `test`: Adding tests
- `chore`: Build, dependencies, tooling

### Examples
```
feat(auth): add OAuth2 login support

fix(api): handle null response from external service

docs(readme): update installation instructions
```

## Branch Naming

```
<type>/<ticket>-<short-description>

Examples:
- feat/PROJ-123-user-authentication
- fix/PROJ-456-null-pointer
- chore/PROJ-789-update-deps
```

## Pull Request Process

1. **Before PR**:
   - Run all tests
   - Check linting
   - Remove console.logs
   - Update documentation

2. **PR Title**: Same as commit message format

3. **PR Description**:
   - What changed
   - Why it changed
   - How to test
   - Screenshots (for UI changes)

## Pre-push Checklist

- [ ] Tests pass locally
- [ ] No console.log statements
- [ ] No hardcoded secrets
- [ ] Branch is up-to-date with main
- [ ] PR description is complete
