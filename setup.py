"""One-time setup: saves your Bland AI key, phone number and name on this computer only."""

import getpass
import json
import os
from pathlib import Path

CREDENTIALS = Path.home() / ".config" / "bland" / "credentials.json"


def main():
    print("call-me setup. Nothing here leaves your computer.\n")
    print("1) Get a Bland AI key: sign up at https://app.bland.ai and copy your API key.")
    api_key = getpass.getpass("   Paste the key (hidden as you type): ").strip()
    print("2) Your phone number with country code, like +14155550123.")
    phone = input("   Phone number: ").strip().replace(" ", "")
    name = input("3) Your first name (what the caller says): ").strip() or "there"

    if not api_key or not phone.startswith("+"):
        raise SystemExit("Need a key and a phone number starting with + . Nothing was saved.")

    CREDENTIALS.parent.mkdir(parents=True, exist_ok=True)
    CREDENTIALS.write_text(
        json.dumps({"api_key": api_key, "phone_number": phone, "name": name}, indent=2),
        encoding="utf-8",
    )
    try:
        os.chmod(CREDENTIALS, 0o600)
    except OSError:
        pass
    print(f"\nSaved to {CREDENTIALS}")
    print('Test it:  python call_me.py "This is a test call. Say hello to confirm it works."')


if __name__ == "__main__":
    main()
