#!/usr/bin/env python3
"""
mark_all_read.py — mark every email as read across multiple accounts via IMAP.

Works with any IMAP provider (Gmail, Outlook/Microsoft, iCloud, Yahoo,
self-hosted, etc.). It walks every selectable folder in each account,
finds UNSEEN messages, and flags them \\Seen.

Setup:
  1. pip install nothing — uses only the Python standard library.
  2. Most providers require an APP PASSWORD (not your normal password) when
     2-factor auth is on:
       - Gmail:   myaccount.google.com/apppasswords  (IMAP must be enabled in settings)
       - iCloud:  appleid.apple.com -> Sign-In & Security -> App-Specific Passwords
       - Yahoo:   account security -> Generate app password
       - Outlook/Microsoft personal: account.live.com -> Security -> App passwords
         (NOTE: Microsoft is killing basic-auth IMAP for many accounts. If login
          fails, that account needs OAuth2, which this script does not do.)
  3. Fill in ACCOUNTS below.
  4. Run with --dry-run first to see counts, then for real.

Usage:
  python mark_all_read.py --dry-run     # report only, change nothing
  python mark_all_read.py               # actually mark as read
  python mark_all_read.py --inbox-only  # only the INBOX folder per account
"""

import argparse
import imaplib
import sys

# IMAP host presets so you only type a keyword, not the server name.
PRESETS = {
    "gmail":   ("imap.gmail.com", 993),
    "outlook": ("outlook.office365.com", 993),
    "icloud":  ("imap.mail.me.com", 993),
    "yahoo":   ("imap.mail.yahoo.com", 993),
}

# ---------------------------------------------------------------------------
# EDIT THIS. One dict per account.
#   provider: a key from PRESETS, OR set "host"/"port" directly for self-hosted.
#   email / password: your address and an APP PASSWORD.
# ---------------------------------------------------------------------------
ACCOUNTS = [
    {"provider": "gmail",   "email": "you@gmail.com",        "password": "abcd efgh ijkl mnop"},
    {"provider": "icloud",  "email": "you@icloud.com",       "password": "xxxx-xxxx-xxxx-xxxx"},
    # Self-hosted example:
    # {"host": "mail.example.com", "port": 993, "email": "you@example.com", "password": "..."},
]


def connect(acct):
    if "host" in acct:
        host, port = acct["host"], acct.get("port", 993)
    else:
        host, port = PRESETS[acct["provider"]]
    conn = imaplib.IMAP4_SSL(host, port)
    conn.login(acct["email"], acct["password"])
    return conn


def list_folders(conn, inbox_only):
    if inbox_only:
        return ["INBOX"]
    typ, data = conn.list()
    if typ != "OK":
        return ["INBOX"]
    folders = []
    for raw in data:
        if raw is None:
            continue
        line = raw.decode(errors="replace")
        # Skip non-selectable containers (e.g. Gmail's "[Gmail]" parent).
        if "\\Noselect" in line:
            continue
        # Folder name is the last quoted segment, or the trailing token.
        if '"' in line:
            name = line.split('"')[-2]
        else:
            name = line.split()[-1]
        folders.append(name)
    return folders or ["INBOX"]


def mark_folder(conn, folder, dry_run):
    # Quote folder names that contain spaces/brackets (e.g. "[Gmail]/All Mail").
    typ, _ = conn.select(f'"{folder}"', readonly=dry_run)
    if typ != "OK":
        return 0
    typ, data = conn.search(None, "UNSEEN")
    if typ != "OK" or not data or not data[0]:
        return 0
    ids = data[0].split()
    if ids and not dry_run:
        # Batch in chunks to keep the command string sane on huge mailboxes.
        for i in range(0, len(ids), 500):
            chunk = b",".join(ids[i:i + 500])
            conn.store(chunk, "+FLAGS", "\\Seen")
    return len(ids)


def run(acct, inbox_only, dry_run):
    label = acct["email"]
    try:
        conn = connect(acct)
    except Exception as e:
        print(f"  [FAIL] {label}: login error — {e}")
        return
    total = 0
    try:
        for folder in list_folders(conn, inbox_only):
            try:
                n = mark_folder(conn, folder, dry_run)
                if n:
                    print(f"    {folder}: {n} unread")
                total += n
            except Exception as e:
                print(f"    {folder}: skipped ({e})")
    finally:
        try:
            conn.logout()
        except Exception:
            pass
    verb = "would mark" if dry_run else "marked"
    print(f"  [OK]   {label}: {verb} {total} as read")


def main():
    ap = argparse.ArgumentParser(description="Mark all emails as read via IMAP.")
    ap.add_argument("--dry-run", action="store_true", help="report counts, change nothing")
    ap.add_argument("--inbox-only", action="store_true", help="only the INBOX folder")
    args = ap.parse_args()

    if not ACCOUNTS or ACCOUNTS[0]["email"].startswith("you@"):
        print("Edit the ACCOUNTS list at the top of this file first.")
        sys.exit(1)

    mode = "DRY RUN" if args.dry_run else "LIVE"
    print(f"=== mark_all_read ({mode}) ===")
    for acct in ACCOUNTS:
        print(f"\n{acct['email']}:")
        run(acct, args.inbox_only, args.dry_run)
    print("\nDone.")


if __name__ == "__main__":
    main()
