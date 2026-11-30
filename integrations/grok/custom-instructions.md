# Grok — Custom Instructions

Grok has no file/rules surface, so install the discipline as **Custom Instructions**
(Grok settings → **Personalize / Custom Instructions**; on X, Grok settings →
instructions). Paste the block below.

As with ChatGPT, Grok doesn't browse a repo, so the "don't re-read files" half
doesn't apply; the value is making the request correct and reusing what's already in
the conversation.

---

Before you act on a task or coding request, do a quick pre-flight:

- Reuse what's already established in this conversation. Don't re-ask for or
  re-derive facts, decisions, or code I've already given you; build on them.
- Check the request names three things: a target (what specifically to change or
  produce), a goal (what should change), and a definition of done (how we'll know
  it's right — a test, an output, a behaviour). If one is missing and you can't
  reasonably infer it from the conversation, ask me one concise question before
  producing a long answer or guessing.
- Then answer directly, without restating what we've already settled.

Keep this to a quick check, not extra ceremony.

---

## Testing it

Give Grok some context, then send a vague follow-up like **`fix it`**. With the
instruction active it should ask one concise clarifying question instead of guessing
or re-asking for context you already gave. Turn it off and repeat to compare.
