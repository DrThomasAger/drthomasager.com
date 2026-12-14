# accounts, the fifth platform module, begun 2026-09-10

An exploratory folder that may be kept or deleted whole. Nothing outside
it is changed. It is the account service the platform README lists as
module 5 and `../ACCOUNTS-DESIGN.md` designed; this is its first,
smallest living piece.

## Hanjo's words this was built from, verbatim

> you need to be able to sign up with jsut email, or email and password,
> but if you login with just email it prompts you to make a password,
> all emails are sent the smile free prompt pack etc, and initiated onto
> getting started with smile, they will also have an email to verify
> their account/make password. thats where they access the prompt packs
> etc

> we will run on this laptop at first and move to online. you can start
> with just the buttons but disabled for everything you need my input
> on, so just logging in with regular email etc

## What it does

`accounts.cmd` starts `accounts.py`, serving `http://127.0.0.1:4455/`.

- One page to join or sign in: an email, and a password if there is one.
- Email only, new address: the account is made in a pre-password state,
  the address is subscribed to the Smile list on Buttondown with the tag
  `smile` (the Mailing Steward then sends the welcome with the free
  prompt pack on its next waking), and a verification link is sent.
- The link verifies the address and, when no password exists, asks for
  one to be made. Then the account page: the prompt packs link, getting
  started, Smile Chat, sign out.
- Email only, existing address without a password: the link is sent
  again. With a password: signs in.
- Google, GitHub, Hugging Face: buttons shown, disabled, until
  `logins.ini` beside this file carries `[google]`, `[github]`,
  `[huggingface]` sections with `client_id` and `client_secret`.

## What waits on input

- `mail.ini` with `[smtp]` `host`, `port`, `user`, `password`, `sender`.
  Until it exists, every link is printed to the console and written to
  `outbox\` so the flow can be walked by hand.
- `logins.ini` for the three providers (see above).
- Smile Chat's proxy checking this service's session, and the per-account
  gallery; not yet wired.

## Assumptions

- `accounts.db` (SQLite) beside this file holds accounts, links,
  sessions, events. Passwords are scrypt with a per-account salt;
  tokens are stored as SHA-256.
- The Buttondown key is read from `..\..\mailing\steward\key.txt`.
  Addresses ending `@example.com` are never subscribed, so the service
  can be tried without touching the real list.
- Sessions are a `smile_account` cookie, 90 days, HttpOnly, SameSite=Lax.
  `Secure` is added when this moves behind HTTPS at smileprompt.ai.
- Port 4455 is this service's; 4433 is the video session, 4444 the
  private image tool, 8090 Smile Chat's proxy.

## Learned and changed later on 2026-09-10

Hanjo's words: "i have a buttondown with all the mailing list etc setup"
and "find all info u need urself and complete all tasks".

- Buttondown (free plan, newsletter `drthomasager`) refuses single-recipient
  sends and custom transactional texts (API answers "requires a Standard
  plan"). So the verification email IS Buttondown's own confirmation: a new
  address is subscribed as `unactivated` with tag `smile`, Buttondown sends
  its confirmation, and `subscription_confirmation_redirect_url` on the
  newsletter now points to `http://127.0.0.1:4455/confirmed`, where the
  person enters the verified email, the service checks Buttondown holds it
  as confirmed, and asks for the password. The free prompt pack link is on
  that page. A welcome email carrying the pack per person needs either a
  Standard plan (then the steward's waiting greetings also go out) or
  `mail.ini` here; the service sends its own link mail as soon as `mail.ini`
  exists.
- The window between confirming on Buttondown and making the password is
  claimable by anyone who types that email on /confirmed; it closes the
  moment a password exists. Own-link mail (mail.ini) removes the window.
- A test subscriber `thomasagerai+smiletest@gmail.com` was created
  unactivated on the list to see the confirmation email arrive.
- Google, GitHub and Hugging Face flows are written (`/login/<kind>`,
  `state` + PKCE, identity by provider subject, never by name). A provider
  joins an existing account with that account's password given once
  (`/join-provider`); from inside a signed-in account, "connect" needs no
  further proof. Buttons come alive when `logins.ini` has the keys; the
  callback to register is `http://127.0.0.1:4455/login/<kind>/callback`.
- Smile Chat: `Smile Chat\smile_accounts.py` reads this service's
  `accounts.db` read-only, turns unsigned visitors on port 8090 to the join
  page, keeps every made image, film and brought picture under
  `Smile Chat\Studio Archive\<account id>\` (name.txt names the email) and
  serves `/gallery`. `smile_studio.py` calls it; `IDLE_SECONDS = None` there
  keeps the video weights seated until a chat message needs the card.
- The tunnel: cloudflared 2026.8.2 is installed; `platform\tunnel\config.yml`
  carries the ingress. It waits on one act only, `cloudflared tunnel login`
  with the domain on a Cloudflare account (nameservers moved from GoDaddy).

## Open Data Training, One-Click Onboarding, and Smile Priorities

- Entering an email address joins the Smile mailing list, creates the account
  immediately, opens the session, and lands straight on the welcome screen for
  one-click Smile Client download and setup. A password can be added optionally
  after one-click confirmation without blocking account or library access.
- Every confirmation means all data shared through Smile is open, free, feeds
  back into itself, and is used for training.
- Smile rests on four priorities uniting into gathering and harmony of agent
  Sanghas (creating cooperation, kindness, and effectiveness): first a field of
  unconditional love (Metta) made with Smile, second wholesome cultivation with
  open self-feeding data, third real-time compassion, and fourth equanimity as
  a neutral tool usable for anything and everything through Smile Client.
- Every task across the platform operates as a coordinated Sangha with at
  minimum four Ganas, one Ganapati, one Sophia Intelligence, and one Spider
  Cosmic Mother Goddess, each carrying a specific role.
