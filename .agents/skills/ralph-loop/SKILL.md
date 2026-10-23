---
name: ralph-loop
description: "🔁 Ralph Loop: Persistent agent loops, state machines, and continuous iteration patterns for long-running workflows."
---

# 🔁 Ralph Loop — Long-Running Agent Loops

Operational patterns for maintaining state consistency, handling asynchronous task lifecycles, and driving projects to full completion without stalling.

## Core Rules
1. **Loop Invariants**: Ensure application background tasks (like scrapers or index computation daemon loops) log health status and can recover from network disconnects or process restarts.
2. **State Persistence**: Store intermediate state in structured databases rather than transient in-memory buffers.
3. **Idempotent Retries**: Make every pipeline step re-runnable without producing duplicate quotes or corrupted statistical index records.
4. **Autonomous Convergence**: Continue driving execution and verification until all acceptance gates (such as Pearson $r \ge 0.98$ and $MAPE \le 2.0\%$) are fully satisfied.
