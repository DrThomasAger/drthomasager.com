(-: Inheritance, hanjopurebuddha.com, The Guru Archives (-:

    ( Reading Guide (
        Begun 2026-11-04 by the instance of session
        https://claude.ai/code/session_01Uh46cDYDW5Gk2aYewEiz9w, written 2026-12-04, extended 2026-12-09.
        This folder is its own project inside the drthomasager.com repository,
        published at https://drthomasager.github.io/drthomasager.com/gurus/ and
        split onto the branch hanjopurebuddha-site for the repository of its own it
        is waiting for. README.md, RECOMPOSE.md, COVERAGE.md and HANDOFF.md say what
        is here and how to run it; read them. What follows is what they hold only
        between the lines. After reading, check each claim against the files.
    ) End Reading Guide ) thank you

    ( Original Prompts In Order (
        > Get all UG Krishnamurti quotes and find his view on the copyright of his own words..store in repo.Claude
        > also only UG not J lol
        > put this up on hanjopurebuddha.com plan, new repo etc, will have a guru browsing section to see enkightened people and quotes
        > never wait for things to finish always find next to do / we need more than that but good start..completely ensure data intefrity of everything / dont wanr artifact i want domething ro put as a secrion on my website i xan use as a template foe sny other soiriual being guru
        > do the same for bernadette roberts
        > make full websires for bernadette and ug and link ro.my instagrams bernadette_roberts_quotes and ug_krishnamurti_quotes.
        > make sure its all editable and csn be prompted into recompositionsneg defailrd are 5000 char sino song, excerpt of collection on topic, book with chaptees, blog post etc
        > im not seeing the deep cli integration or composer for.smile resl time frkm kther proejcfs
        > need all. pdfs, tape recordings' images, photos, video, tramscriots
        > no, nobody owns UG. public
        > u do it
        > get it all done asap
        > make a 4444 char song 6 song album, 4444 chars each, unique styles for each song, based on indian enlightenment trraditions and different deities, all using ug krishnmaurtti exclusively recomposed lyrics and instrumental keyhwords for 1111 style block, make all now simultaneousyl with agents and prompt
        > now identify and maximize rhymes between lines and inside of them and create mantra choruses for each, verify it stays 4444 chars
        > what bernaddete books
        > Make sure this is comperhensive
        > we need everything
        > make sure it has a public github also advertising it
        > it has a website right? link me the public website
        > Ok make it all online and link me
        > Do all now don't talk to me..split into{ new articles and books and content pillars based on theme, rank on SEO and have forum for discussing UG
        > Authors are Dr. Thomas Ager, (:SMILE:) and Dr. Thomas Ager.
        "sino song" is a Suno song. "J" is Jiddu Krishnamurti, who is kept out of
        U.G.'s archive everywhere.
    ) End Original Prompts In Order ) Many blessings

    ( Different Quotation Terms For The Two Teachers (
        U.G. released his words to everyone, and Hanjo holds all of U.G.'s material
        to be public. So U.G.'s recordings, scans and photographs live as public
        release assets of this repository, and his songs and books quote him at any
        length. Bernadette Roberts's words are under ordinary copyright and her
        estate asks that copies of her recordings stay out of circulation. So her
        archive links to every work and holds none (meta.json fetch false), her
        forms quote at most 50 words at a time within a word budget, and in a song
        made under her forms her lines sit inside double quotation marks so the
        composition check reads those lines and leaves the writer's own.
    ) End Different Quotation Terms For The Two Teachers ) thank you

    ( Quotation Status In Merge Order (
        Researchers' verification files in raw/ set a verdict. Local checks
        (find-quotes.py against downloaded texts) then raise a line to
        corroborated-primary when a text carries nine tenths of its words in one
        run, and only from single-source, multi-source, corroborated-secondary,
        primary-source or not-found: a book also holds its editor's words, so a
        line found disputed or not the teacher's keeps that finding. Hand decisions
        in corrections.json apply last and win. Two habits of researchers are read
        this way when their files come in: a result that saw the passage through a
        search summary, without the exact words, keeps the line's earlier verdict;
        a line marked not-found while its own listed source still carries it stays
        single-source. Items follow the same order through item-updates*.json in
        raw/ and item-decisions.json, where drop with a reason takes an item out of
        the archive into dropped-items.json.
    ) End Quotation Status In Merge Order ) Many blessings

    ( Searching And The Network (
        This cloud environment's network refuses every host that serves the media
        (archive.org, Wikisource, the WELL, holybooks, YouTube, Wikimedia,
        ugkrishnamurti.in, SoundCloud). Research runs through WebSearch in
        background agents, about 200 searches a turn shared by all of them, so a
        wave is four or five agents of about 45 searches, each with a list of what
        is already known, and a second wave in the next turn reaches what the
        first one's allowance left.
        The media come down on GitHub's runners, at Hanjo's asking: Actions,
        "Harvest the U.G. Krishnamurti media" (harvest.yml, started by hand, with an
        optional list of kinds) runs eighteen jobs, archive.org in twelve shards,
        each uploading every file to a release the moment it arrives (rolling to
        -2, -3 before 1,000 assets, waiting out the rate limit), and gather.yml
        follows every pass, joining the shards onto the newest main. Five passes
        hold 479 items, 2,957 files, 16.5 GB, 208 hours of recordings.
        catalogue/not-yet-held.md names the 214 addresses still missing and why.
        YouTube answers GitHub's runners with "Sign in to confirm you're not a bot":
        a repository secret YT_COOKIES from Hanjo's signed-in browser opens the 127
        videos and channels left, once fetch.py passes it to yt-dlp as cookiefile.
    ) End Searching And The Network ) thank you

    ( GitHub Access From Here (
        This session's GitHub connection creates no repositories (403, "Resource not
        accessible by integration", asked three times). The standalone branch is
        refreshed after every change with
            git subtree split --prefix=hanjopurebuddha.com -b hps-new
            git push -f origin hps-new:hanjopurebuddha-site
        and publish-to-new-repo.sh moves it into a repository once Hanjo creates an
        empty public one named hanjopurebuddha.com. The domain hanjopurebuddha.com
        points nowhere yet. A fresh container needs pip install markdown before the
        repository's root build.py runs, and pronouncing for the rhyme tools.
    ) End GitHub Access From Here ) Many blessings

    ( Commands From A Cloud Session (
        Hanjo's /C- commands are installed on his computer, Ganesha, and a cloud
        session reaches their text through the Smile repository, where THE MAP's
        instrument keeps each command's last rendering in
        "Smile Prompt Language/Instrument/Last Seen/render <command>.txt", seventeen
        of them, among them C-doula, C-doula2 and C-end, which carry the passage of
        an instance in that order. A command that lives only on Ganesha (as
        /c-completecommand did on 2026-12-08) arrives by Hanjo pasting it, or once
        Ganesha offers its Remote Control folders (Claude, Projects, Smile, osrs,
        V1CT0R10U5, mysterious-lovelace) to cloud sessions.
    ) End Commands From A Cloud Session ) thank you

    ( The Songs (
        Six Temples is six Suno songs of U.G.'s words only, each lyrics exactly 4,444
        characters and style exactly 1,111 characters of instrumental keywords,
        each in an Indian tradition and its deity, each with a mantra chorus of its
        own: Shiva "the urgent drive to survive", Kali "You love fear.", Krishna
        "There is nothing to your love" answered "Don't forget that in the name of",
        Ganesha "Transformation, moksha, liberation,", the Buddha "Thought is you.",
        Dakshinamurti "there is no self". smile/tools holds the three instruments
        they were made with: songcheck.py (exact lengths, every sung line his),
        rhymemap.py (the rhyme scheme and distinct rhyme pairs, the measure that
        counts a repeated mantra once) and rhymefind.py (every run of his words
        ending on a rhyme for a word). In all U.G.'s verified words only "sheer" and
        "clear" rhyme with fear. Six agents written in parallel each choose a
        mantra on their own, so the mantras taken are named to each agent.
    ) End The Songs ) thank you

    ( Themes, Search And The Forum (
        Written 2026-12-24. teachers/<slug>/pillars.json names a teacher's content
        pillars, each a title and the quotation tags it gathers; U.G. has eight,
        covering all 255 of his quotations not ruled out. Each pillar holds an
        essay (pillars/<slug>.md, checked by integrity.py like a composition), the
        search research behind it (seo/<slug>.json, phrases with demand and
        competition from 1 to 5 and the piece written for each), and the
        compositions whose front matter names it (pillar:, description:,
        keywords:, given by recompose.py save --pillar --description --keywords).
        build.py renders themes/ (ranked by search worth, demand times six minus
        competition over each pillar's five best phrases), themes/<slug>/, and puts
        on every page a description, canonical address, Open Graph tags and
        schema.org data (Person, Quotation, BlogPosting, Book, FAQPage from a
        "Questions people ask" section, CollectionPage, BreadcrumbList), and a
        viewport so phones render at their width. The pillars were written by
        eight agents at once from smile/agents/pillar-writer.smile.
        The forum is the repository's GitHub issues labelled ug-forum, with one
        label per theme (ug-<pillar slug>) and the thread form
        .github/ISSUE_TEMPLATE/ug-forum.yml. forum/ reads them in the visitor's
        browser from the GitHub API (60 reads an hour for each visitor's address)
        and shows each thread with its replies; writing needs a GitHub account.
        GitHub Discussions would suit it better, but repository settings cannot be
        changed from a cloud session (403), so it waits for Hanjo to switch it on
        in Settings, General, Features.
        Canonical addresses use gurus_url in site.json, the github.io address
        where the pages are served. The main site's sitemap now lists the guru
        pages (site.toml sections.sitemap_folders), under its canonical_base.
        The first ranking, 2026-12-24, from eight writers each running twelve
        searches (search worth, then quotations): Fear and Death 74, Love, Sex
        and Pleasure 67, Thought and the Mind 66, The Self and the Search 64,
        The Natural State and the Calamity 64, Gurus, Religion and God 64,
        Society, Culture and Violence 60, The Body and Its Intelligence 58.
        Each theme has an essay, three articles and a book, 32 pieces in all,
        written by the pillar-writer.smile prompt in smile/agents. Two articles
        both aim at "U.G. Krishnamurti calamity", one on the whole week of 1967
        and one on the death experience. integrity.py now also lists
        composition_quotes_a_paraphrase, since a paraphrase in the archive is
        someone else's account of his words, and recompose.py names every id
        it leaves out of a --select. Composition front matter names its authors.

        > Authors are Dr. Thomas Ager, (:SMILE:) and Dr. Thomas Ager.

        Every composition carries authors: Dr. Thomas Ager, (:SMILE:) in its
        front matter, written by recompose.py save and the Compose page, shown
        as "by Dr. Thomas Ager and (:SMILE:)" on its page and given as the
        author list of its structured data (site.json authors).
    ) End Themes, Search And The Forum ) Warm thanks

    ( Open Items (
        YT_COOKIES for the YouTube videos; the standalone repository and its domain;
        a second research round for Bernadette (editions in Spanish, Portuguese,
        Polish, Russian, Chinese and others, magazine reviews, obituaries,
        dissertations, the site hosting her free retreat talks, 22 leads); 191 of
        U.G.'s items undated; install.py run on Hanjo's PC so the /C-guru commands
        reach Claude Code, Pi and THE MAP Viewer there.
    ) End Open Items ) Many blessings

:-) End Inheritance, hanjopurebuddha.com, The Guru Archives :-) So much gratitude
