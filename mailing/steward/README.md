# The Mailing Steward (begun 2026-08-30)

## What this folder is

The caretaker of the drthomasager.com mailing list on Buttondown's
free plan. Windows Task Scheduler wakes `steward.py` every hour
(task name "DrThomasAger Mailing Steward"). Each waking it:

1. **Greets new subscribers**, the main welcome to everyone, the
   Smile welcome additionally to anyone whose tags include `smile`.
2. **Sends the seven-day invitations**, to Smile for those who
   joined without it, to the wider list for those who joined
   Smile-only, once each subscriber's seventh day arrives.
3. **Emails new posts**, reads the site's live `atom.xml`; any
   entry not yet in its memory is sent as a broadcast, filtered by
   the entry's category tags so subscribers receive only their
   chosen projects.

## Assumptions and thoughts that went into this

- Buttondown Standard was declined; the timing brain lives here
  instead. Its one dependence: sendings go out when this machine is
  on. Hanjo chose this knowingly ("okay i will do free").
- Per-subscriber sending uses a temporary solo tag: tag the one
  subscriber, broadcast to that tag, untag. Buttondown's free API
  has no direct single-recipient send.
- Email texts are the approved files in `../` (welcome-drthomasager,
  welcome-smile, invite-to-smile, invite-to-drthomasager); this
  script carries their bodies verbatim. Edit there and here together.
- `state.json` is the memory (greeted ids, invited ids, sent post
  urls). First run seeds every post already in the feed as sent, so
  the back catalogue never mass-mails.
- `key.txt` holds the API key; both files are gitignored.
- The site's own feed is the only source of post-truth; the steward
  never reads `posts/` directly.

## Hand tools

- `python steward.py`, one waking, logged to `steward.log`.
- `python steward.py --status`, show memory and subscriber counts,
  send nothing.
