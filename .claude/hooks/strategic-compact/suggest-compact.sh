#!/bin/bash
# Strategic Compact: Suggest Compaction Hook
# Suggests manual compaction at logical intervals

PROJECT_ROOT="${PROJECT_ROOT:-$(pwd)}"
STATE_FILE="$PROJECT_ROOT/.claude/memory/.edit_count"

# Read input
input=$(cat)

# Initialize or read edit count
if [ -f "$STATE_FILE" ]; then
    count=$(cat "$STATE_FILE")
else
    mkdir -p "$(dirname "$STATE_FILE")"
    count=0
fi

# Increment edit count
count=$((count + 1))
echo "$count" > "$STATE_FILE"

# Suggest compaction every 50 edits
if [ $((count % 50)) -eq 0 ]; then
    echo "" >&2
    echo "╔══════════════════════════════════════════════════════════════╗" >&2
    echo "║  [Strategic Compact] $count edits since last compaction          ║" >&2
    echo "║                                                              ║" >&2
    echo "║  Consider running /compact to:                               ║" >&2
    echo "║  • Reduce context window usage                               ║" >&2
    echo "║  • Improve response quality                                  ║" >&2
    echo "║  • Save token costs                                          ║" >&2
    echo "║                                                              ║" >&2
    echo "║  Current state will be preserved automatically.              ║" >&2
    echo "╚══════════════════════════════════════════════════════════════╝" >&2
    echo "" >&2
fi

# Stronger suggestion every 100 edits
if [ $((count % 100)) -eq 0 ] && [ $count -ne 0 ]; then
    echo "" >&2
    echo "⚠️  [Strategic Compact] HIGH: $count edits accumulated!" >&2
    echo "⚠️  Context window may be saturated. Compaction recommended." >&2
    echo "" >&2
fi

# Pass through input
echo "$input"
