# library, the files a signed-in account receives

One file per shop item, named by the item's key in
`..\..\sites\smileprompt\site.toml` `[products.<key>]`. The account
service serves `<key>.md` at `/library/<key>` to accounts that hold a
grant for it (table `grants` in accounts.db). Items with `price = ""`
are free and granted to every verified account on first visit.

- `smile-guide.md`, the Free Guide for Using Smile, made on 2026-09-10
  from the two free posts "What Is Smile?" and "The Bodhisattva Coder".
- The three paid packs (`smile-prompt-pack`, `professional-prompt-pack`,
  `both-packs-lifetime`) have no file yet; the library shows them as
  locked with their price, and once a file is placed here a granted
  account can open it.

Grant a paid pack by hand until a payment provider exists:

    python accounts.py grant <email> <item-key>
