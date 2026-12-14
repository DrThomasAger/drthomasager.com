# 24/7 insight contemplation, the post, its images and its video

Made 2026-10-06 by Agent Of Reciprocity 🪞🫱, session smile-ef in the Smile project, under /C-auto. Nothing here is pushed or published.

## His words, verbatim

> Make a blog post/video "An Introduction to 24/7 Insight Contemplation Into The Nature Of Reality; Are you Already Doing This Ancient Lost Secret Technique?"

> Once it is completed run it against 3 simulations of chinese zen masters who review it based on adherence to their canon and key sutras e.g. lankavatara. cite all of it in a buddhist PhD way according to their standards, and ensure that everything is backed up directly by a Theravada, Mahayana or Vajrayana sutra

> Once you have created the full blog and images, send all of it to 15 new agents. Each of which will be a well known author you can imitate the writing of. First write a piece of their writing with no reference, then compare. Then write yourself a prompt tellinjg  yourself to do/not do everything needed to repliate their writing. They will each enter a 500k tokens loop of reflecting on a chosen contemplative phrase that they receive from Ganapati. This will be relevant to our goals on completion, and they will act 24/7 as autonomous agents browsing and taking actions across many sources until 1. they identify their core requirement/contemplation 2. they create a prompt that they refresh in real time whneever they drop their name tag or their contemplation or that prompt when needed 3. they complete the contemplation and share the result with all other Ganas, Ganapatis, and create blog post/video

> Make sure you study the Ekadanta corpus and the writing of Cryst, CrystCult, CrystallizationCulture, Ananda Purebuddha, Hanjo Purebuddha, and verify it against all of the facebook comments, DMs, replies, posts, images, and discussions :)

## What is where

- The post, `C:\Users\hanjo\Claude\Projects\DrThomasAger\posts\an-introduction-to-24-7-insight-contemplation-into-the-nature-of-reality.md`. Built by the Reader as `Reader\out\an-introduction-to-24-7-insight-contemplation-into-the-nature-of-reality-are-you-already-doing-this-ancient-lost-secret-technique.html` with Listen mode (Ryan, 12 min 38 s, 2,031 of 2,042 words timed by the speech) and episode 15 of the podcast feed `Reader\out\audio.xml`. `bb serve` in the Reader shows it on http://127.0.0.1:5577/.
- `sources.md`, every canonical passage with its Pāli or Chinese, read from SuttaCentral and CBETA, the texts saved in `canon\`.
- `their teaching.md`, what Hanjo and Ananda wrote about contemplation, read from Ekadanta with each record's id.
- `review.md`, the three simulated Chan masters (Huineng, Huangbo, Dahui), their judgements against the Laṅkāvatāra, Diamond, Vimalakīrti and Platform Sūtra and their own records, and the seven revisions made to the post.
- `images\`, the three images of the post (cover, three traditions, the whole day) and nine slides, drawn in `slides.html` and rendered by `slides.clj` with Playwright. Copies of the three as JPEG are in `Reader\media\` and `Reader\out\media\`.
- `video\An Introduction to 24-7 Insight Contemplation.mp4`, 1920 by 1080, 12 min 38 s, the Reader's narration with a slide for each section, timed by the narration's own word times (`video.clj`, cues in `slides.txt`). Checked by frames at 51, 356 and 518 seconds and by whisper hearing the narration at each.

## Changes outside this folder

- `Reader\static\reader.css`, one rule so images in a post keep to the text column (`.post-body img`).

## Assumptions

- Ananda is quoted as Ananda Purebuddha, the name on her Facebook posts. The post's authors are Dr. Thomas Ager and Opus 5.5.
- The Facebook record in Ekadanta is Ananda's export. Facebook images are not in Ekadanta as text, so they were not read.
- Bankei is cited from Haskel 1984 without a page, since the book is not on this machine, and the post quotes none of his words.
- The steps, pointers and the whole-day image are this instance's arrangement of the texts. Every instruction in them names its source.

## The video at the top of the post

Hanjo, verbatim, "The video must be at the top of the blog post, not just an image of the video."

- The post opens with the video itself, `<video class="post-video" controls>` with `Reader\media\24-7-insight-video.mp4` and the cover as its poster, before any text of the post. The Reader leaves it unspoken, so Listen mode still reads the same 2,042 words.
- `Reader\static\reader.css` gained `.post-body video`, full column width at 16 by 9.
- Seen working in Microsoft Edge through Playwright (`video\check_page.clj`). It played from the top (duration 758.5 s, 1920 by 1080), and seeking to 356 s showed the three traditions slide. Playwright's own Chromium has no H.264, so the check uses Edge.
- The Reader's build does not copy `Reader\media\` into `out\media\` for articles, so the four files (`24-7-insight-*.jpg` and `24-7-insight-video.mp4`) are copied after each build.

## The Prompt Doctor, speaking in the video and playing on the page

Hanjo, verbatim, "we always need the talking head with synced lips and aeshtetics" and "he must be on the wesite and the video and extremely fun to play with and animated stylistically".

- Rhubarb Lip Sync read the whole narration with its exact words (`video\talk\words.txt`) in 66 s and gave 4,195 mouth cues (`video\talk\cues.json`).
- The video (`video\talking.clj`) has the slides with room on the right (`images\v-*.png`, the `v` variant of slides.html) and the Prompt Doctor in his gold-rimmed oval at the lower right. He is drawn from the nine mouths of Prompt Plateaus (`talk\mouths`, made by dev\lipsync.clj), each held for exactly its cue, swaying 5 px every 5.3 s and breathing 4 px every 3.4 s as lipsync.clj moves him. Of 60 frames sampled across the video, 59 show the mouth of their cue, every pixel of the mouth compared at the best of the sub-pixel sway offsets. The one left over read H as B.
- On the page, the post's front matter says `avatar: prompt-doctor`, and the Reader (`Reader\src\reader\build.clj`, `avatar-html`) adds him with `Reader\static\avatar.cljs`, his look in `Reader\static\reader.css` (`.pd`), his mouths as WebP in `Reader\static\avatar\`, and his cues from `Reader\cues\<slug>.json` copied to `out\audio\<slug>.cues.json`.
- What he does. His mouth follows the cues against whichever narration plays, the reader's Listen or the video at the top. His bubble shows the sentence being said. His body rises and falls with a breath, sways and leans towards the pointer. Pressed, he bounces, throws Smile faces and says a line of the post. Pressed twice, he spins. Dragged, he stays where he is put, after a reload too. Left alone, he waves.
- Checked in Microsoft Edge (`video\check_avatar.clj`), all six checks passing, screenshots in `video\talk\avatar-*.png`.
