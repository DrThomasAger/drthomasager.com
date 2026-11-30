# Asset manifest — the placeholder zones awaiting your generated images

Every zone is a PNG in `assets/img/`. Replace the file with your real
image **using the same filename and size**, run `python build.py`, and
it is carried through every page. Transparent background wherever the
size row says so. Regenerate placeholders any time with
`python gen_placeholders.py` (it will overwrite — copy your real
assets somewhere safe first).

| File | Size | Transparent | Where it lives |
|---|---|---|---|
| logo-mark.png | 128×128 | yes | top-left of the floating nav bar, beside "Dr Thomas Ager / THE PROMPT DOCTOR" |
| free-prompts-book.png | 700×700 | yes | hero object on home + freebie bands + popup left pane + free landers |
| book-plinth.png | 900×440 | yes | the thing the book stands on, beneath it in the hero |
| award-phd.png | 620×330 | yes | Ph.D in Artificial Intelligence award |
| award-winning-prompts.png | 620×330 | yes | Award Winning Prompts award |
| award-monk.png | 620×330 | yes | Former Theravada Buddhist Monk award (Thai institutional style) |
| plate-bg-gold.png | 620×330 | yes | spare gold plate background for icons/credentials |
| product-professional-pack.png | 640×640 | yes | The Professional Tier Prompt Pack (also the sale section's large image) |
| product-professional-handbook.png | 640×640 | yes | How To Use It — The Professional Handbook |
| product-smile-pack.png | 640×640 | yes | The Smile Prompt Pack |
| product-smile-handbook.png | 640×640 | yes | The Smile Tutorial |
| shape-crystal-1.png | 440×440 | yes | hero right, drifting |
| shape-crystal-2.png | 360×360 | yes | freebie bands, drifting |
| shape-digital-1.png | 440×440 | yes | (reserve — place anywhere) |
| shape-digital-2.png | 360×360 | yes | hero lower middle, drifting |
| shape-spiritual-1.png | 420×420 | yes | sale section left, drifting |
| shape-fusion-1.png | 460×460 | yes | sale section right, drifting |
| shape-artistic-1.png | 500×500 | yes | hero left, drifting |
| shape-artistic-2.png | 380×380 | yes | (reserve) |
| texture-grain.png | 400×400 | no (tileable) | grain overlay on every band and the page ground |
| icon-prompt-engineering.png | 48×48 | yes | nav |
| icon-buddhism.png | 48×48 | yes | nav |
| icon-shop.png | 48×48 | yes | nav |
| icon-smile.png | 48×48 | yes | nav |
| icon-about.png | 48×48 | yes | nav |
| icon-login.png | 48×48 | yes | nav right |
| icon-join.png | 48×48 | yes | Join Now button |
| icon-free-prompts.png | 48×48 | yes | Send Me The Free Prompts buttons |
| icon-show-everything.png | 48×48 | yes | Show Me Everything button |

Shapes drift on three animation timings (13s / 17s / 22s) and are
free-floating with drop shadows — never inside a scene. Awards render
at ~20rem wide; products at ~13rem in cards and ~16rem on landers.
