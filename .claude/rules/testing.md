# Testing Rules

## Coverage Requirements

| Type | Minimum | Target |
|------|---------|--------|
| Overall | 80% | 90% |
| Critical paths | 95% | 100% |
| New code | 80% | 85% |

## Test-Driven Development (TDD)

1. **Write test first** (RED)
2. **Write minimal code** (GREEN)
3. **Refactor** (IMPROVE)
4. **Repeat**

## Test Naming Convention

```typescript
describe('[Unit/Feature]', () => {
  describe('[Method/Scenario]', () => {
    it('should [expected behavior] when [condition]', () => {
      // ...
    });
  });
});
```

## What to Test

### ✅ DO Test
- Business logic
- Edge cases
- Error handling
- User flows (E2E)
- API contracts

### ❌ DON'T Test
- Third-party libraries
- Framework internals
- Simple getters/setters
- Constants

## Mocking Guidelines

```typescript
// Mock external dependencies
jest.mock('./external-service');

// Use dependency injection for testability
class UserService {
  constructor(private readonly db: Database) {}
}

// Test with mock
const mockDb = { query: jest.fn() };
const service = new UserService(mockDb);
```

## Running Tests

```bash
# All tests
npm test

# With coverage
npm test -- --coverage

# Watch mode
npm test -- --watch

# Single file
npm test -- path/to/file.test.ts
```
