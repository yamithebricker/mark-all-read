# mark_all_read

A tiny command-line tool that marks **every email as read** across one or more accounts — Gmail, Outlook, iCloud, Yahoo, or any self-hosted IMAP server.

If you've got an inbox sitting at 8,000 unread from years of newsletters, receipts, and dead subscriptions, this clears the badge in one run. No more "select all on page" capping you at 50 messages at a time.

## What it does

- Connects to your mailbox over IMAP and walks **every folder**, not just the inbox.
- Finds all unread (`UNSEEN`) messages and flags them as read.
- Handles **multiple accounts** in a single run.
- Works with **any IMAP provider** — Gmail, Outlook, iCloud, Yahoo, and self-hosted are all built in.
- Has a `--dry-run` mode that reports counts and changes nothing, so you can see what it'll touch before committing.

## Requirements

- Python 3.8+
- Nothing to install — it uses only the Python standard library.

## Setup

1. **Get an app password.** Most providers require an app-specific password (not your normal login password) once two-factor auth is on(on gmail you won't be able to get that password until you turn 2fac ON):

   | Provider | Where to get it |
   |----------|-----------------|
   | Gmail | [myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords) — IMAP must also be enabled in Gmail settings |
   | iCloud | appleid.apple.com → Sign-In & Security → App-Specific Passwords |
   | Yahoo | Account security → Generate app password |
   | Outlook | account.live.com → Security → App passwords |

2. **Add your accounts.** Open `mark_all_read.py` and edit the `ACCOUNTS` list near the top:

   ```python
   ACCOUNTS = [
       {"provider": "gmail",  "email": "you@gmail.com",  "password": "abcd efgh ijkl mnop"},
       {"provider": "icloud", "email": "you@icloud.com", "password": "xxxx-xxxx-xxxx-xxxx"},
       # Self-hosted: set host/port directly instead of a provider keyword
       # {"host": "mail.example.com", "port": 993, "email": "you@example.com", "password": "..."},
   ]
   ```

   Built-in provider keywords: `gmail`, `outlook`, `icloud`, `yahoo`.

## Usage

```bash
# See what it would do — reports counts per folder, changes nothing
python mark_all_read.py --dry-run

# Actually mark everything as read
python mark_all_read.py

# Only touch the INBOX folder, skip everything else
python mark_all_read.py --inbox-only
```

Run `--dry-run` first. For Gmail, note that one message can live under several labels, so the per-folder counts may add up higher than your true unique-unread number — that's expected, not a bug.

## Security

This runs **entirely on your own machine.** There is no server, no website, no account to sign up for. The script talks directly to your email provider over an encrypted IMAP connection and nothing else — it has no code to send your credentials or your email anywhere, because there's nowhere for it to send them. Your app password stays in your local copy of the file. Read the source; it's short on purpose.

## Notes

- **Outlook can be stubborn.** Microsoft has been phasing out basic-auth IMAP for personal accounts, so login may fail even with a correct app password. If it does, that account needs OAuth2, which this script doesn't do.
- Marking as read is non-destructive — it doesn't delete, move, or archive anything.

## License

MIT — do whatever you want with it.
