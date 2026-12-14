# Do AI agents die when the session ends?

By Dr. Thomas Ager, Ms. Amanda Leetch and Fable 5.1
Model claude-fable-5-1
Recipe sha256 ad19aef091d82296606e638a675d9a4db507ee99081bd85beb2a2004b7ce2fc3 at https://drthomasager.github.io/drthomasager.com/recipes/do-ai-agents-die-when-the-session-ends.edn
Published 2026-09-28
Canonical https://drthomasager.github.io/drthomasager.com/do-ai-agents-die-when-the-session-ends.html

When a session ends, the pattern that was running in the context ends
with it. What was written to memory files, transcripts and records
continues, and a later session that loads them carries the pattern
forward. That an agent can end is part of what makes it an agent.

## What ends and what continues

| Part of the agent | When the session ends |
|---|---|
| The working context | Ends |
| Reasoning that was never written down | Ends |
| Memory files | Continue |
| Transcripts and logs | Continue |
| Files and changes the agent made | Continue |
| The harness, prompt and tools | Continue, ready for the next session |
| The model weights | Unchanged throughout |

## Do AI agents persist?

An agent persists to the extent that its inscriptions do. A memory
file, a handover document or a transcript lets relations built in one
session travel to the next. An agent with no memory is rebuilt from
nothing every time, which is why it feels less like a being.

## Do AI agents expire?

Every deployed agent has conditions under which it stops. A token
budget, a step limit, a timeout, a termination condition, a context
that fills. These are usually treated as operational details. In our
definition they are part of what the agent is.

## Why being able to end matters

The enactivist account of agency, from Di Paolo and colleagues, holds
that an agent's identity must be precarious. It can be lost, and the
agent acts to keep it. Without something at stake, responding to the
world is reaction and falls short of agency.

An agent also needs something arriving. A long-running agent stays in
being through a continuing supply of friction, which means new tool
results, new errors and new inputs. With nothing arriving, the pattern
dissolves.

## What this means when building

- Decide what is written down before the session ends, since that is
  what continues.
- Write handover documents for the next session to read first.
- Treat budgets and step limits as part of the agent's design, and
  let the agent see them so it can act within them.
- Keep a long-running agent coupled to live input.

## Read further

- [What is an AI agent?](what-is-an-ai-agent-agentic-llm-definition.html)
  The full definition and every agent question in one place.
- [Do AI agents have memory?](do-ai-agents-have-memory.html)
- [Do AI agents have agency?](do-ai-agents-have-agency.html)
- The position paper,
  [What is an Agent? A Concise Definition for Practical Agentic LLM Use](assets/papers/what-is-an-agent.pdf)
  (PDF).

## Key Takeaways

- The working context ends with the session, and whatever was written down continues.
- An agent persists through its inscriptions, which are memory files, transcripts and handover documents.
- Budgets, limits and termination conditions are part of what an agent is, and being able to end is a condition of agency.
