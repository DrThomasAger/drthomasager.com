# The New Body: EDS Insight with Ananda Purebuddha

> **The approved template is the Dr Thomas Ager Ghost theme.** Hanjo's
> approved blog template is the blog-template theme of the Dr Thomas Ager
> Ghost site, `D:\Claude\Projects\Ghost Trial\site\content\themes\blog-template`,
> served on http://localhost:2368 and made to be repurposed for other
> projects. `D:\Claude\Projects\Ghost Sites` holds the other blogs on that
> theme, V1CT0RY, Hanjo Purebuddha and Smile, and a folder for The New Body.
> The `build.py` engine, GitHub Pages and the steps below are the older
> site, kept as they are. A new blog, a new article, or Ananda's The New
> Body with The Ultimate Supplement Stack starts from the Ghost theme.
> INHERITANCE.md, entry "2026-12-24, The Approved Template Is Ghost", has
> the detail.

## From your words to the blog

**Watch** [the walk of the categories and first posts](../../docs/release-review/the-new-body-review-walk.mp4), 43 seconds with a caption for each part.

Everything of The New Body is in this folder. The posts are in `posts`. The
folder `ghost` has each post as the text the Ghost site reads, the blog's own
look, and one page that shows it all.

### See what is here

Double-click `ghost\categories and first posts for review.html`. It opens in
your web browser and shows the two groups, the five categories, the twelve
subcategories and the first posts, in The New Body's own look. A name with
the mark Starting Place was composed for you to keep or change.

<img src="../../docs/release-review/new-body-1-the-categories.jpg" alt="The categories of The New Body at phone width" width="300"> <img src="../../docs/release-review/new-body-2-the-first-posts.jpg" alt="A first post of The New Body at phone width" width="300">

### Write a post

1. Open the folder `posts`.
2. Copy `what-is-eds.md` and give the copy a name of small letters and
   hyphens, such as `pots-and-standing-up.md`. The name becomes the
   post's address.
3. Open the copy in Notepad. The lines between the two `---` lines say what
   the post is.
   - `title` is the title a reader sees.
   - `description` is one or two sentences under the title.
   - `subcategory` is one of the twelve subcategories, written exactly as
     the review page shows it.
   - `tags` are a few words about the post, with commas between them.
   - `written` says who wrote the words. Take this line out when the words
     are your own.
4. Write the post under the second `---` line. A line that begins with `## `
   is a heading.
5. Save.

### Make the Ghost drafts

1. Double-click `ghost\Write the Ghost texts.bat`. It runs
   `to_ghost_text.clj` and `review_page.clj`, which write the Ghost text of
   every post and the review page again, and it opens the review page with
   the new post on it.
2. With The New Body's Ghost site running on the PC, each Ghost text goes in
   as a draft through `D:\Claude\Projects\Ghost Trial\publish.clj`. Claude
   on the PC sends them when asked.
3. Read the draft in Ghost and publish it when it says what you mean.

### Add a category or a subcategory

Open `site.toml` in Notepad. A subcategory is three lines, as each of the
twelve there shows. Add yours under its category, save, and double-click
`ghost\Write the Ghost texts.bat` again. A post with that subcategory then
has it as a tag, and the review page shows it.

### Ask the Weaver and the Feather

In Smile Client, press **Companions**, then **The New Body**. The 🧵 Weaver
Of The New Body answers any question about the blog, and the 🪶 Feather Of
The New Body changes a post or a category when you ask, one **Apply** press
for each change. **Watch**
[their walk](https://github.com/DrThomasAger/smile-client/blob/claude/drthomasager-blog-structure-07uvlr/docs/companions/the-new-body-companions.mp4),
34 seconds.

### The look

`ghost\the-new-body-aesthetic.css` is The New Body's look for the Ghost
theme, blossom white paper, plum ink, rose and sage, with a flower between
sections. On the PC it goes into the theme's stylesheet of looks,
`D:\Claude\Projects\Ghost Trial\site\content\themes\blog-template\assets\css\aesthetics.css`,
and the theme setting aesthetic takes the value `newbody`.

![A first post of The New Body on a wide screen](../../docs/release-review/new-body-3-a-first-post-on-a-wide-screen.jpg)

### Checks

In the folder `ghost`, `bb to_ghost_text_test.clj`, `bb review_page_test.clj`
and `bb tutorial_steps_test.clj` follow every step written here in a copy of
the blog and read what was written.

## The older site

> **Make your own, with no code.** A new article full of widgets, a
> one-page mailing list signup, a blog with a mailing list, or a blog
> with sign in: each is a button in the **Actions** tab, a double-click
> file on the PC, or a sentence to Claude. **[HOW-TO.md](HOW-TO.md)**
> shows every step, with pictures.

Made from the DrThomasAger template. `site.toml` is the whole site:
its name, address, categories, colours, mailing list, shop, freebie and
words. Posts are markdown in `posts/`.

- Build: press the site's publish button by committing any change, or
  double-click `Build a Site.bat` on the PC.
- The built site is `site/`. Open `site/index.html` to see it.
- Mailing list: `mailing/README.md`.
- The freebie, The Ultimate Supplement Stack: `freebie/the-ultimate-supplement-stack.md`.
