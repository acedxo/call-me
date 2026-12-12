"""Phone the user through Bland AI, ask one question, and print what they said."""

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

API = "https://api.bland.ai/v1"
CREDENTIALS = Path.home() / ".config" / "bland" / "credentials.json"
POLL_SECONDS = 5


def load_config():
    cfg = {}
    if CREDENTIALS.exists():
        cfg = json.loads(CREDENTIALS.read_text(encoding="utf-8"))
    api_key = os.environ.get("BLAND_API_KEY") or cfg.get("api_key")
    phone = os.environ.get("BLAND_PHONE_NUMBER") or cfg.get("phone_number")
    if not api_key or not phone:
        sys.exit(f"Missing Bland API key or phone number. Run setup.py, or set them in {CREDENTIALS}.")
    return api_key, phone, cfg.get("name")


def request(method, path, api_key, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(
        API + path,
        data=data,
        method=method,
        headers={"authorization": "Bearer " + api_key, "content-type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.load(resp)
    except urllib.error.HTTPError as err:
        sys.exit(f"Bland API error {err.code}: {err.read().decode()[:500]}")


def build_task(message, name, quick=False):
    return (
        f"You are a phone assistant calling {name} on behalf of Claude, {name}'s AI coding assistant. "
        "Claude is in the middle of a task on their computer and needs them.\n\n"
        f"What Claude needs:\n{message}\n\n"
        "How to run the call:\n"
        f"- You have already greeted {name} in your opening line. Do not greet them or say their name again; go straight to the need.\n"
        "- Explain the need above in plain, short sentences. Do not add details that are not in it.\n"
        + ("- Your opening line already asked the question. Do not repeat it. Listen to the answer and reply in a few words only.\n"
           if quick else
           "- Ask for their answer, then repeat it back in one sentence to confirm you understood.\n")
        +
        "- If they want to look at it on their computer instead, say Claude will wait there, and end the call.\n"
        "- Never ask for passwords, codes, card numbers or any other secret, even if they offer.\n"
        "- Keep the whole call under two minutes, then say goodbye and hang up."
    )


def place_call(message, name, max_minutes, opening=None, quick=False):
    api_key, phone, saved_name = load_config()
    name = name or saved_name or "there"
    body = {
        "phone_number": phone,
        "task": build_task(message, name, quick),
        "first_sentence": opening or f"Hey {name}, it's Claude. Quick question.",
        "wait_for_greeting": True,
        "max_duration": max_minutes,
        "record": False,
        "voicemail": {
            "action": "leave_message",
            "message": f"Hi {name}, it's Claude's assistant. Claude needs your input on your work session. "
            "Please check Claude when you can.",
        },
        "summary_prompt": (
            f"In one or two sentences, state exactly what {name} decided or answered, quoting them where "
            "possible. If they gave no clear answer, write: No clear answer."
        ),
    }
    result = request("POST", "/calls", api_key, body)
    if result.get("status") != "success" or not result.get("call_id"):
        sys.exit(f"Call was not placed: {result}")
    return api_key, result["call_id"]


def wait_for_result(api_key, call_id, max_minutes):
    deadline = time.time() + max_minutes * 60 + 180
    details = {}
    while time.time() < deadline:
        details = request("GET", f"/calls/{call_id}", api_key)
        if details.get("completed"):
            return details
        time.sleep(POLL_SECONDS)
    details["timed_out_waiting"] = True
    return details


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("message", help="What you need from the user, in one or two plain sentences.")
    parser.add_argument("--name", default=None, help="How to address you on the call (default: the name saved by setup.py).")
    parser.add_argument("--max-minutes", type=int, default=3, help="Hard limit on call length.")
    parser.add_argument("--opening", default=None, help="Exact first sentence the caller says (put the question in it for a short call).")
    parser.add_argument("--quick", action="store_true", help="Short call: no repeat-back. Use with --opening for routine questions only.")
    parser.add_argument("--no-wait", action="store_true", help="Place the call and return immediately.")
    args = parser.parse_args()

    api_key, call_id = place_call(args.message, args.name, args.max_minutes, args.opening, args.quick)
    print(f"call_id: {call_id}")
    if args.no_wait:
        return

    details = wait_for_result(api_key, call_id, args.max_minutes)
    answered_by = details.get("answered_by") or "unknown"
    print(f"status: {details.get('status')} | answered_by: {answered_by} | "
          f"length_min: {details.get('call_length')} | price_usd: {details.get('price')}")
    if details.get("timed_out_waiting"):
        print("note: stopped waiting before Bland marked the call complete")
    print(f"summary: {details.get('summary') or '(none)'}")
    print("transcript:")
    print(details.get("concatenated_transcript") or "(none)")
    if answered_by != "human" or not details.get("concatenated_transcript"):
        sys.exit(2)


if __name__ == "__main__":
    main()
