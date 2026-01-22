#!/bin/bash
# Memory Persistence: Session Start Hook
# Loads previous context when a new session begins

PROJECT_ROOT="${PROJECT_ROOT:-$(pwd)}"
MEMORY_DIR="$PROJECT_ROOT/.claude/memory"
CONTEXT_FILE="$MEMORY_DIR/context.md"

# Create memory directory if it doesn't exist
mkdir -p "$MEMORY_DIR"

# Check if previous context exists
if [ -f "$CONTEXT_FILE" ]; then
    echo "[Hook] Loading previous session context..." >&2
    echo "---" >&2
    echo "Previous Session Summary:" >&2
    head -50 "$CONTEXT_FILE" >&2
    echo "---" >&2
    echo "[Hook] Context loaded. Continue where you left off." >&2
else
    echo "[Hook] No previous context found. Starting fresh session." >&2
    
    # Create initial context file
    cat > "$CONTEXT_FILE" << EOF
# Session Context

## Current Project
- Path: $PROJECT_ROOT
- Started: $(date -Iseconds)

## Active Tasks
(None yet)

## Recent Decisions
(None yet)

## Key Files
(Will be populated automatically)
EOF
fi

# Pass through input
cat
