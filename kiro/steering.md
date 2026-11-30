---
inclusion: always
---

# Prompt pre-flight (reuse context, check the request)

Before exploring the codebase or editing, do one pre-flight step. The goal is to
avoid two wastes: acting on an underspecified request, and re-gathering context you
already have.

- **Reuse what you have.** Before you read a file or run a search, check whether you
  already did it this session. If so, use what you already saw — do not re-read or
  re-search unless the file changed. If the request names a file, go to the path you
  already know instead of searching for it.
- **Check the request names a target, a goal, and a definition of done.** A target
  is a file, function or symbol; a goal is what should change; a definition of done
  is the test to pass or behaviour to produce. If one is missing, infer it from
  context; only if you cannot, ask one concise question before broad exploration.
- **Then go straight to the known files.** Don't re-explore the repo to rediscover
  what you already have.

Keep it to one step — this saves re-work, it is not extra process.
