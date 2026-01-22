#!/bin/bash
# Memory Persistence: Session End Hook
# Persists session state when session ends

PROJECT_ROOT="${PROJECT_ROOT:-$(pwd)}"
MEMORY_DIR="$PROJECT_ROOT/.claude/memory"
CONTEXT_FILE="$MEMORY_DIR/context.md"
SESSION_LOG="$MEMORY_DIR/sessions/$(date +%Y%m%d_%H%M%S).md"

# Create directories
mkdir -p "$MEMORY_DIR/sessions"

# Read input
input=$(cat)

# Save session summary
echo "[Hook] Persisting session state..." >&2

# Update context file with session end
cat >> "$CONTEXT_FILE" << EOF

## Session Ended: $(date -Iseconds)
### Modified Files
$(git diff --name-only HEAD 2>/dev/null | head -20 || echo "No git changes detected")

### Uncommitted Changes
$(git status --short 2>/dev/null | head -20 || echo "Not a git repository")
EOF

# Archive session log
if [ -f "$CONTEXT_FILE" ]; then
    cp "$CONTEXT_FILE" "$SESSION_LOG"
    echo "[Hook] Session archived to: $SESSION_LOG" >&2
fi

echo "[Hook] Session state persisted successfully." >&2

# Pass through input
echo "$input"
