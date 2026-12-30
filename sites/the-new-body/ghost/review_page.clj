;; (: Writes One Page For Reading The Categories And First Posts (:
;;     bb review_page.clj from this folder writes "categories and first posts for review.html" here.
;;     The page is styled by the approved Blog Template, assets\blog\blog.css and widgets.css of this repository, with
;;     The New Body's own look from the-new-body-aesthetic.css beside this script. All three are written into the
;;     page, so the one file shows the same on a phone, on GitHub and on the PC.
;;     Each title comes first, the page's and each post's, with what it belongs to under it, then its summary,
;;     then who wrote it, and the smallest text, where the words are kept, is at the end of the page.
;;     It reads ..\site.toml for the groups, categories, subcategories and their blurbs, and the Ghost texts beside
;;     it that to_ghost_text.clj wrote. The page is for reading only. A name that was composed in the session, where
;;     the three category names asked for are EDS Insight, Everything About MCAS and The Spiritual Body and the
;;     Physical Body, has the mark Starting Place. A post body is drawn from its headings and paragraphs, which is
;;     all these first posts use.
;; :) End Writes One Page For Reading The Categories And First Posts :) thank you
(require '[babashka.fs :as fs] '[clojure.string :as str])

(def page-dir (fs/parent (fs/absolutize *file*)))
(load-file (str (fs/file page-dir "to_ghost_text.clj")))

(def names-asked-for #{"EDS Insight" "Everything About MCAS" "The Spiritual Body and the Physical Body"})
(def page-name "categories and first posts for review.html")
(def aesthetic-file (fs/file page-dir "the-new-body-aesthetic.css"))
(def template-dir (fs/file site ".." ".." "assets" "blog"))
(def kept-at "https://github.com/DrThomasAger/drthomasager.com/tree/claude/drthomasager-blog-structure-07uvlr/sites/the-new-body")
;; The wash each group's categories are drawn with, in the order of the groups. Rose for the first and sage for the second.
(def washes ["key" "learn" "vision" "caveat"])
;; The fonts of the Blog Template, as build.py links them.
(def fonts
  (str "<link rel=\"preconnect\" href=\"https://fonts.googleapis.com\">"
       "<link rel=\"preconnect\" href=\"https://fonts.gstatic.com\" crossorigin>"
       "<link href=\"https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght,SOFT@0,9..144,300..700,0..100;1,9..144,300..700,0..100"
       "&family=Newsreader:ital,opsz,wght@0,6..72,300..600;1,6..72,300..600&family=Inter:wght@400;500;600;700&family=JetBrains+Mono&display=swap\" rel=\"stylesheet\">"))

(defn esc [s]
  (-> (str s) (str/replace "&" "&amp;") (str/replace "<" "&lt;") (str/replace ">" "&gt;") (str/replace "\"" "&quot;")))

(defn id-of
  "A heading's words as an id, small letters and digits joined by hyphens."
  [s]
  (-> (str/lower-case (str s)) (str/replace #"[^a-z0-9]+" "-") (str/replace #"^-|-$" "")))

(defn tables
  "site.toml text -> [[header body] ...], one for each [table]."
  [toml]
  (for [[_ header body] (re-seq #"(?m)^\[([^\]\n]+)\]\n((?:(?!\[).*\n?)*)" (unix-text toml))]
    [header body]))

(defn blurb-of
  "The blurb of a table's body, whatever follows its closing quote on the line."
  [body]
  (some-> (second (re-find #"(?m)^blurb\s*=\s*\"((?:[^\"\\]|\\.)*)\"" body))
          (str/replace #"\\(.)" "$1")))

(defn outline
  "site.toml text -> [{:group :categories [{:name :blurb :subs [{:name :blurb}]}]}], in the order written."
  [toml]
  (let [ts (tables toml)
        roots (some (fn [[h b]] (when (= h "roots") b)) ts)
        cat-blurb (into {} (for [[h b] ts :let [[_ c] (re-matches #"categories\.\"([^\"]+)\"" h)] :when c] [c (blurb-of b)]))
        subs (for [[h b] ts :let [[_ c s] (re-matches #"categories\.\"([^\"]+)\"\.subs\.\"([^\"]+)\"" h)] :when c]
               {:category c :name s :blurb (blurb-of b)})]
    (vec (for [l (str/split-lines (or roots ""))
               :let [[_ group cats] (re-matches #"\"([^\"]+)\"\s*=\s*\[(.*)\]\s*(?:#.*)?" l)]
               :when group]
           {:group group
            :categories (vec (for [[_ c] (re-seq #"\"([^\"]+)\"" cats)]
                               {:name c :blurb (cat-blurb c)
                                :subs (vec (for [s subs :when (= c (:category s))] (dissoc s :category)))}))}))))

(defn body-html
  "A post body of ## headings and paragraphs -> HTML, its first paragraph opening with the template's drop capital."
  [body]
  (let [blocks (for [block (str/split (str/trim (unix-text body)) #"\n\s*\n")
                     :let [b (str/trim block)]
                     :when (seq b)]
                 (if-let [[_ h] (re-matches #"##\s+(.*)" b)]
                   (str "<h3>" (esc h) "</h3>")
                   (str "<p>" (esc (str/replace b #"\s*\n\s*" " ")) "</p>")))]
    (str/replace-first (str/join "\n" blocks) "<p>" "<p class=\"drop\">")))

(defn mark [name] (when-not (names-asked-for name) " <span class=\"mark\">Starting Place</span>"))

(defn outline-html [groups]
  (str/join "\n"
            (map-indexed
             (fn [i {:keys [group categories]}]
               (str "<h2 id=\"" (id-of group) "\">" (esc group) (mark group) "</h2>\n"
                    (str/join "\n"
                              (for [{:keys [name blurb subs]} categories]
                                (str "<div class=\"callout " (nth washes (mod i (count washes))) "\">"
                                     "<h3>" (esc name) (mark name) "</h3>\n<p>" (esc blurb) "</p>\n<div class=\"terms\">\n"
                                     (str/join "\n" (for [s subs]
                                                      (str "<div class=\"term\">" (esc (:name s)) (mark (:name s)) "</div><div>" (esc (:blurb s)) "</div>")))
                                     "\n</div></div>")))))
             groups)))

(defn tags-of [m] (remove str/blank? (map str/trim (str/split (str (m "tags")) #","))))

(defn posts-html [posts]
  (str/join "\n<hr class=\"ornament\">\n"
            (for [{:keys [m body]} posts
                  :let [tags (tags-of m)]]
              (str "<section class=\"post\">"
                   "<h2 id=\"" (esc (m "slug")) "\">" (esc (m "title")) " <span class=\"mark draft\">Draft</span></h2>\n"
                   "<p class=\"kicker\">" (esc (str/join " › " (take 2 tags))) "</p>\n"
                   "<p class=\"lede\">" (esc (m "excerpt")) "</p>\n"
                   (body-html body) "\n"
                   "<p class=\"tag-row\">" (str/join "" (for [t tags] (str "<span class=\"tag\">" (esc t) "</span>"))) "</p>\n</section>"))))

;; What this page adds to the template, written with the template's own tokens.
(def page-css
  (str ".mark{display:inline-block;padding:4px 9px;border-radius:99px;background:var(--hue-4-soft);color:var(--hue-4);"
       "font:600 11px/1 var(--sans);letter-spacing:.08em;text-transform:uppercase;vertical-align:middle;white-space:nowrap}"
       ".callout .mark{background:var(--paper)}"
       ".mark.draft{background:var(--hue-1-soft);color:var(--hue-1)}"
       ".callout h3{margin-top:0}"
       ".callout .terms{margin-top:var(--sp2);padding-top:var(--sp2);border-top:1px solid color-mix(in srgb,var(--tone) 22%,transparent)}"
       ".callout .terms .term{white-space:normal}"
       ".post h2{margin:0 0 var(--sp1)}"
       ".kept{margin-top:var(--sp5);font:400 var(--s-1)/1.55 var(--sans);color:var(--ink-2)}"
       ".kept a{overflow-wrap:anywhere}"))

(defn toc-html [groups posts]
  (str "<nav class=\"toc\" aria-label=\"Contents\"><div class=\"label\">Contents</div><ol>"
       (str/join "" (concat (for [{:keys [group]} groups] (str "<li><a href=\"#" (id-of group) "\">" (esc group) "</a></li>"))
                            (for [{:keys [m]} posts] (str "<li><a href=\"#" (esc (m "slug")) "\">" (esc (m "title")) "</a></li>"))))
       "</ol></nav>"))

(defn page
  "The whole page, given the outline, the posts and the three stylesheets written into it."
  [groups posts {:keys [template widgets aesthetic]}]
  (let [categories (mapcat :categories groups)
        counts [(str (count categories) " categories") (str (count (mapcat :subs categories)) " subcategories") (str (count posts) " first posts")]]
    (str "<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
         "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
         "<title>The New Body Review</title>" fonts "\n"
         "<style>\n" template "\n" widgets "\n" aesthetic "\n" page-css "\n</style></head>\n"
         "<body class=\"aesthetic-newbody\"><div class=\"page\"><article>\n"
         "<header class=\"letterhead\"><h1>The New Body</h1>\n"
         "<p class=\"kicker\">Categories and first posts</p>\n"
         "<p class=\"lede\">With Ananda Purebuddha. The categories of the blog and its first posts, gathered on one page for reading.</p>\n"
         "<div class=\"byline\"><span class=\"who\">Ananda Purebuddha</span>"
         (str/join "" (for [c counts] (str "<span class=\"dot\"></span><span>" c "</span>")))
         "</div></header>\n"
         (toc-html groups posts) "\n"
         "<div class=\"article-body\">\n"
         "<p>A name with the mark Starting Place was composed for this review, and every other name is one that was asked for."
         " Each first post is a draft, for Ananda's own words to follow.</p>\n"
         (outline-html groups) "\n"
         "<hr class=\"ornament\">\n"
         (posts-html posts) "\n"
         "</div>\n"
         "<p class=\"kept\">These words are kept at <a href=\"" kept-at "\">" kept-at "</a>, ready for The New Body's Ghost site.</p>\n"
         "</article></div></body></html>\n")))

(defn post-text?
  "True for a text with front matter that names a title and a slug, as to_ghost_text.clj writes."
  [text]
  (let [[m _] (front-and-body text)]
    (not (or (str/blank? (m "title")) (str/blank? (m "slug"))))))

(defn ghost-posts
  "The Ghost texts in a folder, in the order of the categories they belong to. Other files there are left out."
  ([] (ghost-posts page-dir (text-of (fs/file site "site.toml"))))
  ([dir toml]
   (let [order (vec (for [{:keys [categories]} (outline toml) c categories] (:name c)))]
     (->> (sort (fs/glob dir "*.md"))
          (map text-of)
          (filter post-text?)
          (map (fn [text] (let [[m body] (front-and-body text)] {:m m :body body})))
          (sort-by (fn [{:keys [m]}] [(.indexOf order (first (tags-of m))) (m "slug")]))
          vec))))

(defn stylesheets []
  {:template (text-of (fs/file template-dir "blog.css"))
   :widgets (text-of (fs/file template-dir "widgets.css"))
   :aesthetic (text-of aesthetic-file)})

(defn write-page []
  (let [groups (outline (text-of (fs/file site "site.toml")))
        posts (ghost-posts)]
    (spit (fs/file page-dir page-name) (page groups posts (stylesheets)) :encoding "UTF-8")
    {:groups (count groups)
     :categories (count (mapcat :categories groups))
     :subcategories (count (mapcat :subs (mapcat :categories groups)))
     :posts (count posts)}))

(when (= *file* (System/getProperty "babashka.file"))
  (let [{:keys [groups categories subcategories posts]} (write-page)]
    (println "Wrote" (str "\"" page-name "\"") "with" groups "groups," categories "categories," subcategories "subcategories and" posts "posts.")))
