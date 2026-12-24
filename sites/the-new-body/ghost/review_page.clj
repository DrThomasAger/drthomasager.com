;; (: Writes one page for reading The New Body's categories and first posts on a phone (:
;;     bb review_page.clj from this folder writes "categories and first posts for review.html" here.
;;     It reads ..\site.toml for the groups, categories, subcategories and their blurbs, and the
;;     Ghost texts beside it that to_ghost_text.clj wrote. The page is for reading only. A name that
;;     was composed in the session, where the three category names asked for are EDS Insight,
;;     Everything About MCAS and The Spiritual Body and the Physical Body, has the mark Starting Place.
;;     A post body is drawn from its headings and paragraphs, which is all these first posts use.
;; :) End writes one page for reading the categories and first posts :) thank you
(require '[babashka.fs :as fs] '[clojure.string :as str])

(def page-dir (fs/parent (fs/absolutize *file*)))
(load-file (str (fs/file page-dir "to_ghost_text.clj")))

(def names-asked-for #{"EDS Insight" "Everything About MCAS" "The Spiritual Body and the Physical Body"})
(def page-name "categories and first posts for review.html")

(defn esc [s]
  (-> (str s) (str/replace "&" "&amp;") (str/replace "<" "&lt;") (str/replace ">" "&gt;") (str/replace "\"" "&quot;")))

(defn tables
  "site.toml text -> [[header body] ...], one for each [table]."
  [toml]
  (for [[_ header body] (re-seq #"(?m)^\[([^\]\n]+)\]\n((?:(?!\[).*\n?)*)" toml)]
    [header body]))

(defn blurb-of [body] (second (re-find #"(?m)^blurb\s*=\s*\"(.*)\"\s*$" body)))

(defn outline
  "site.toml text -> [{:group :categories [{:name :blurb :subs [{:name :blurb}]}]}], in the order written."
  [toml]
  (let [ts (tables toml)
        roots (some (fn [[h b]] (when (= h "roots") b)) ts)
        cat-blurb (into {} (for [[h b] ts :let [[_ c] (re-matches #"categories\.\"([^\"]+)\"" h)] :when c] [c (blurb-of b)]))
        subs (for [[h b] ts :let [[_ c s] (re-matches #"categories\.\"([^\"]+)\"\.subs\.\"([^\"]+)\"" h)] :when c]
               {:category c :name s :blurb (blurb-of b)})]
    (vec (for [l (str/split-lines (or roots ""))
               :let [[_ group cats] (re-matches #"\"([^\"]+)\"\s*=\s*\[(.*)\]\s*" l)]
               :when group]
           {:group group
            :categories (vec (for [[_ c] (re-seq #"\"([^\"]+)\"" cats)]
                               {:name c :blurb (cat-blurb c)
                                :subs (vec (for [s subs :when (= c (:category s))] (dissoc s :category)))}))}))))

(defn body-html
  "A post body of ## headings and paragraphs -> HTML."
  [body]
  (str/join "\n"
            (for [block (str/split (str/trim body) #"\n\s*\n")
                  :let [b (str/trim block)]
                  :when (seq b)]
              (if-let [[_ h] (re-matches #"##\s+(.*)" b)]
                (str "<h4>" (esc h) "</h4>")
                (str "<p>" (esc (str/replace b #"\s*\n\s*" " ")) "</p>")))))

(defn mark [name] (when-not (names-asked-for name) " <span class=\"mark\">Starting Place</span>"))

(defn outline-html [groups]
  (str/join "\n"
            (for [{:keys [group categories]} groups]
              (str "<section class=\"group\"><h2>" (esc group) (mark group) "</h2>\n"
                   (str/join "\n"
                             (for [{:keys [name blurb subs]} categories]
                               (str "<div class=\"card\"><h3>" (esc name) (mark name) "</h3>\n<p class=\"blurb\">" (esc blurb) "</p>\n<ul>\n"
                                    (str/join "\n" (for [s subs]
                                                     (str "<li><b>" (esc (:name s)) "</b>" (mark (:name s)) "<span class=\"blurb\">" (esc (:blurb s)) "</span></li>")))
                                    "\n</ul></div>")))
                   "\n</section>"))))

(defn posts-html [posts]
  (str/join "\n"
            (for [{:keys [m body]} posts]
              (str "<article class=\"card\"><h3>" (esc (m "title")) " <span class=\"mark draft\">Draft</span></h3>\n"
                   "<p class=\"blurb\">" (esc (m "excerpt")) "</p>\n"
                   "<p class=\"tags\">" (str/join " " (for [t (str/split (m "tags") #",\s*")] (str "<span>" (esc t) "</span>"))) "</p>\n"
                   (body-html body) "\n</article>"))))

(def css
  (str "body{margin:0;background:#fffdf9;color:#2b2326;font:17px/1.6 system-ui,-apple-system,'Segoe UI',sans-serif}"
       "main{box-sizing:border-box;max-width:640px;margin:0 auto;padding:22px 16px 44px;overflow-wrap:anywhere}"
       "h1,h2,h3,h4{font-family:Georgia,'Times New Roman',serif;line-height:1.2;margin:0}"
       "h1{font-size:34px}h2{font-size:24px;margin:33px 0 11px;color:#3f7a63}h3{font-size:20px}h4{font-size:17px;margin:17px 0 4px}"
       ".by{margin:4px 0 0;color:#a8496a;font-weight:600}.lead{margin:11px 0 0}"
       ".rule{height:4px;margin:22px 0 0;border-radius:4px;background:linear-gradient(90deg,#e8a0b4,#8fc1a9)}"
       ".card{border:1px solid #e9d9de;border-radius:14px;background:#fff;padding:16px;margin:11px 0}"
       ".blurb{color:#5d4f54;margin:4px 0 0}li .blurb{display:block}"
       "ul{list-style:none;margin:11px 0 0;padding:0}li{padding:8px 0;border-top:1px solid #f1e6e9}"
       ".mark{display:inline-block;padding:1px 8px;border-radius:999px;background:#eef6f2;color:#3f7a63;"
       "font:600 11px/1.7 system-ui,sans-serif;letter-spacing:.04em;text-transform:uppercase;vertical-align:middle;white-space:nowrap}"
       ".mark.draft{background:#fbeef2;color:#a8496a}"
       ".tags{margin:8px 0 4px}.tags span{display:inline-block;margin:0 6px 6px 0;padding:1px 9px;border:1px solid #e9d9de;border-radius:999px;font-size:13px;color:#5d4f54}"
       "article p{margin:8px 0 0}footer{margin-top:33px;color:#5d4f54;font-size:14px}footer a{color:#a8496a}"))

(defn page [groups posts]
  (str "<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
       "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
       "<title>The New Body Review</title>\n<style>" css "</style></head>\n<body><main>\n"
       "<h1>The New Body</h1>\n<p class=\"by\">with Ananda Purebuddha</p>\n"
       "<p class=\"lead\">The categories of the blog and its three first posts, gathered on one page for reading."
       " A name with the mark Starting Place was composed for this review, and every other name is one that was asked for.</p>\n"
       "<div class=\"rule\"></div>\n"
       (outline-html groups) "\n"
       "<section class=\"group\"><h2>First Posts</h2>\n" (posts-html posts) "\n</section>\n"
       "<footer>These words are kept at <a href=\"https://github.com/DrThomasAger/drthomasager.com/tree/claude/drthomasager-blog-structure-07uvlr/sites/the-new-body\">"
       "https://github.com/DrThomasAger/drthomasager.com/tree/claude/drthomasager-blog-structure-07uvlr/sites/the-new-body</a>,"
       " ready for The New Body's Ghost site.</footer>\n"
       "</main></body></html>\n"))

(defn ghost-posts
  "The Ghost texts beside this script, in the order of the categories they belong to."
  []
  (let [toml (slurp (fs/file site "site.toml") :encoding "UTF-8")
        order (vec (for [{:keys [categories]} (outline toml) c categories] (:name c)))]
    (->> (fs/glob page-dir "*.md")
         (map (fn [p] (let [[m body] (front-and-body (slurp (fs/file p) :encoding "UTF-8"))] {:m m :body body})))
         (sort-by (fn [{:keys [m]}] (.indexOf order (first (str/split (m "tags") #",\s*")))))
         vec)))

(defn write-page []
  (let [toml (slurp (fs/file site "site.toml") :encoding "UTF-8")
        groups (outline toml)
        posts (ghost-posts)]
    (spit (fs/file page-dir page-name) (page groups posts) :encoding "UTF-8")
    {:groups (count groups)
     :categories (count (mapcat :categories groups))
     :subcategories (count (mapcat :subs (mapcat :categories groups)))
     :posts (count posts)}))

(when (= *file* (System/getProperty "babashka.file"))
  (let [{:keys [groups categories subcategories posts]} (write-page)]
    (println "Wrote" (str "\"" page-name "\"") "with" groups "groups," categories "categories," subcategories "subcategories and" posts "posts.")))
