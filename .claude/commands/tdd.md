# TDD Command

Execute test-driven development workflow.

## Usage
```
/tdd [feature-name]
```

## Workflow

1. **Red Phase**: Write failing test
   - Create test file if not exists
   - Write test for expected behavior
   - Run test to confirm failure

2. **Green Phase**: Write minimal code
   - Implement just enough to pass
   - No premature optimization
   - Run test to confirm pass

3. **Refactor Phase**: Improve code
   - Clean up implementation
   - Extract helpers if needed
   - Run test to confirm still passing

## Example Session

```
/tdd calculateDiscount

→ Creating test: tests/calculateDiscount.test.ts
→ Running test... ❌ FAILED (expected)
→ Create implementation? [Y/n]
→ Creating: src/calculateDiscount.ts
→ Running test... ✅ PASSED
→ Refactor suggestions:
   - Extract tax calculation
   - Add input validation
```

## Agent Configuration

This command uses the TDD Guide agent with:
- Tools: Read, Write, Edit, Bash
- Coverage target: 80%
- Auto-generate edge case tests
