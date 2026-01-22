# Plan Command

Create detailed implementation plan for a feature.

## Usage
```
/plan [feature-description]
```

## What It Does

1. **Analyze Requirements**
   - Parse feature description
   - Identify acceptance criteria
   - Clarify ambiguities

2. **Research Codebase**
   - Find related files
   - Understand existing patterns
   - Identify dependencies

3. **Generate Plan**
   - Architecture decisions
   - Task breakdown
   - Risk assessment
   - Timeline estimate

## Output

Creates `PLAN.md` with:
- Overview and goals
- Architecture diagram (ASCII)
- Phased task list
- Risks and mitigations
- Acceptance criteria

## Example

```
/plan Add OAuth2 login with Google and GitHub

→ Analyzing requirements...
→ Searching codebase for auth patterns...
→ Found: src/auth/local-strategy.ts
→ Generating implementation plan...

Created: ./PLAN-oauth2-login.md
- 3 phases
- 12 tasks
- Est. 2-3 days
```

## Agent Configuration

Uses Planner agent with:
- Tools: Read, Glob, Grep
- Model: sonnet (faster planning)
- Output: Markdown plan document
