# Coding Style Rules

## File Organization

- **Max file length**: 300 lines (split if larger)
- **Max function length**: 50 lines
- **Imports**: Grouped by external → internal → relative

## Immutability Preference

```typescript
// ❌ Avoid mutations
let array = [1, 2, 3];
array.push(4);

// ✅ Prefer immutable operations
const array = [1, 2, 3];
const newArray = [...array, 4];
```

## Naming Conventions

| Type | Convention | Example |
|------|------------|---------|
| Variables | camelCase | `userName` |
| Functions | camelCase | `getUserById` |
| Classes | PascalCase | `UserService` |
| Constants | UPPER_SNAKE | `MAX_RETRIES` |
| Files | kebab-case | `user-service.ts` |

## Comments

- Explain **why**, not **what**
- Use JSDoc for public APIs
- Remove commented-out code
- TODO format: `// TODO(username): Description`

## Error Handling

```typescript
// ✅ Always handle errors explicitly
try {
  await riskyOperation();
} catch (error) {
  logger.error('Operation failed', { error, context });
  throw new ApplicationError('User-friendly message', error);
}
```
