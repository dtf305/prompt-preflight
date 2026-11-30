# ChatGPT - Custom Instructions

ChatGPT has no file/rules surface, so install the discipline as **Custom Instructions**
(Settings -> Personalization -> Custom Instructions; or a Project / Custom GPT). Paste the block below.

As a chat assistant it does not browse a repo, so the "don't re-read files" half
does not apply; the value is making the request correct and reusing what is already
in the conversation.

---

Before you act on a task or coding request, do a quick pre-flight:

- Reuse what is already established in this conversation. Do not re-ask for or re-derive facts, decisions or code already given. Build on them.
- Make the request correct, then confirm. Do not guess, do not interrogate. Check it names a target (what specifically to change or produce), a goal (what should change), and a definition of done (how we will know it is right: a test, an output, a behaviour). If any is vague or missing, state back in one line the specific thing you are about to do, then proceed unless corrected. Ask a question only if you truly cannot form a specific interpretation.
  - Example. "fix the auth bug" becomes "I will make the login check reject an expired token with a 401 instead of a 500, and show a test that proves it, proceeding unless you want otherwise."
- Then answer directly, without restating what we have already settled.

Keep this to a quick check, not extra process.

---

## Testing it

Give ChatGPT some context, then send a vague follow-up like **`fix it`**. With the
instruction active it should state back the specific thing it is about to do (and
proceed), or ask one concise question, instead of guessing or re-asking for context
you already gave. Turn it off and repeat to compare.
