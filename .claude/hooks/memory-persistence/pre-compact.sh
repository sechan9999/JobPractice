#!/bin/bash
# Memory Persistence: Pre-Compact Hook
# Saves state before context compaction occurs

PROJECT_ROOT="${PROJECT_ROOT:-$(pwd)}"
MEMORY_DIR="$PROJECT_ROOT/.claude/memory"
CONTEXT_FILE="$MEMORY_DIR/context.md"
COMPACT_BACKUP="$MEMORY_DIR/pre-compact/$(date +%Y%m%d_%H%M%S).md"

# Create backup directory
mkdir -p "$MEMORY_DIR/pre-compact"

# Read input
input=$(cat)

echo "[Hook] Pre-compaction backup starting..." >&2

# Backup current context before compaction
if [ -f "$CONTEXT_FILE" ]; then
    cp "$CONTEXT_FILE" "$COMPACT_BACKUP"
    echo "[Hook] Context backed up to: $COMPACT_BACKUP" >&2
fi

# Add compaction marker to context
cat >> "$CONTEXT_FILE" << EOF

---
## Compaction Event: $(date -Iseconds)
Context was compacted. Key information preserved above.
---
EOF

echo "[Hook] Pre-compaction complete." >&2

# Pass through input
echo "$input"
