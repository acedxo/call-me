# call-me: Claude Code phones you when it's stuck

Claude Code can work for hours on its own. But when it needs a decision from you, it just sits and waits. With this skill it **calls your phone**, asks its question out loud, hears your answer, and keeps working.

Made by [@acedxo](https://www.instagram.com/acedxo/).

## What you need

- **Claude Code** (the AI coding assistant from Anthropic)
- **Python 3.8 or newer** (nothing else to install)
- **A Bland AI account** at https://app.bland.ai. Bland is the service that places the phone call. Calls are billed by the minute, so check their current pricing and any free starting credit.

## Setup (about 3 minutes)

**1. Put this folder where Claude Code looks for skills.**

Mac / Linux:
```bash
mkdir -p ~/.claude/skills && cp -r call-me ~/.claude/skills/
```

Windows (PowerShell):
```powershell
New-Item -ItemType Directory -Force "$HOME\.claude\skills"; Copy-Item -Recurse call-me "$HOME\.claude\skills\"
```

**2. Run the setup.** It asks for your Bland key, your phone number and your first name, and saves them on your computer only.

```bash
python ~/.claude/skills/call-me/setup.py
```

**3. Test it.** Your phone should ring within a few seconds.

```bash
python ~/.claude/skills/call-me/call_me.py "This is a test call. Say hello to confirm it works."
```

## How to use it

Start Claude Code and just say it in plain words:

> "Work on this, and call me if you get stuck or need a decision."

or

> "Call me when the build is finished."

## Safety, built in

- Claude only acts on a phone answer for **small, undoable choices**. For anything risky (deleting, publishing, spending money) the call just tells you you're needed, and Claude waits for you to confirm in chat.
- One call per problem. No calls between 10pm and 8am unless you allow it.
- The caller never asks for passwords or codes.
- Your key and number stay in `~/.config/bland/credentials.json` on your machine. What Claude needs to ask you is sent to Bland to make the call, so the skill keeps code and secrets out of it.

## Problems?

- **"Missing Bland API key or phone number"**: run `setup.py` again.
- **Phone doesn't ring**: check the number starts with `+` and your country code, and that your Bland account has credit.
- **`python` not found**: try `python3` instead.

MIT license. Free to use and change.
