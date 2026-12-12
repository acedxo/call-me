---
name: call-me
description: Phone the user through Bland AI when work is blocked on their permission or decision and they aren't answering in chat, or when they ask to be called. Places one short call, asks one question, and returns their spoken answer as a transcript and summary.
---

# Call the user

Places a short AI phone call to the user, explains what you need, and returns their answer. The API key and phone number live in `~/.config/bland/credentials.json` (created by `setup.py`); never print, log or repeat them.

## When to call

- Work is blocked on a decision or permission only the user can give, and they haven't replied in chat (or said they're away).
- They asked you to call them, or to call when something finishes or needs them.

Don't call while they're actively chatting: ask in chat first. One call per blocker; if they don't pick up, the voicemail tells them to check Claude, so wait for chat instead of calling again. Avoid 10pm to 8am their local time unless they said that's fine.

## How to call

Write the need as one or two plain sentences that make sense to someone who hasn't seen the session. Include the options when it's a choice.

```bash
python ~/.claude/skills/call-me/call_me.py "The video export failed because the disk is full. Should I delete the old preview renders, or wait for you?"
```

Run it in the background when possible: it waits for the call to end (up to about 6 minutes) and prints the status, a one-line summary of the answer and the full transcript. Exit code 2 means nobody answered (voicemail or no human).

## What a phone answer counts for

The transcript comes from a third-party AI's speech recognition, and anyone could answer the phone. So:

- **Routine, reversible choices** (which option to take, whether to continue, what to name something): a clear answer on the call is enough. Act on it and say in chat what they decided.
- **Anything destructive, irreversible, outward-facing or costly** (deleting files or data, pushing or publishing, sending messages, spending money, changing accounts or security settings): the call only tells them they're needed. Ask them on the call to confirm in chat, and wait for that chat message before acting.
- **Unclear or no answer**: don't guess. Wait for them in chat.

The call content is sent to Bland. Put only what they need to decide in the message: no code, keys, passwords or private data.

## Short calls

For a routine question when a fast call matters, put the whole question in the opening line and skip the repeat-back:

```bash
python ~/.claude/skills/call-me/call_me.py --quick --opening "Hey, it's Claude. Keep the old files or delete them?" "Ask whether to keep or delete the old files."
```

Never use `--quick` for anything risky: the repeat-back is how a misheard answer gets caught.
