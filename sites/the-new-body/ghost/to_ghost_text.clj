;; (: Turns each post of The New Body into the text Ghost Trial\publish.clj reads (:
;;     bb to_ghost_text.clj from this folder writes one <slug>.md here for every post in ..\posts.
;;     The front matter has title, slug, excerpt, tags, date, written and status draft, one key and
;;     value a line, the same keys as Cybernetic Buddhism for AI Ethics\ghost\to_ghost_text.clj writes.
;;     The first tag is the category from ..\site.toml, then the subcategory, then the group the
;;     category belongs to, then the post's own tags. The slug is the post's file name.
;;     A [[join: ...]] line belongs to the older build.py site and is left out, since the Ghost theme
;;     has its own Subscribe. The posts in ..\posts are only read.
;; :) End turns each post into the text publish.clj reads :) thank you
(require '[babashka.fs :as fs] '[clojure.string :as str])

(def here (fs/parent (fs/absolutize *file*)))
(def site (fs/parent here))

(defn unix-text
  "A text with Windows line ends made Unix line ends and a byte order mark at its start left out."
  [s]
  (-> (str s) (str/replace #"^\uFEFF" "") (str/replace "\r\n" "\n")))

(defn text-of
  "A file read as UTF-8, as unix-text gives it."
  [f]
  (unix-text (slurp (fs/file f) :encoding "UTF-8")))

(defn groups-of
  "site.toml text -> {category group}, read from the [roots] table, wherever in the file that table is."
  [toml]
  (let [roots (second (re-find #"(?s)\n\[roots\]\n(.*?)(?:\n\[|\z)" (str "\n" (unix-text toml))))]
    (into {} (for [l (str/split-lines (or roots ""))
                   :let [[_ group cats] (re-matches #"\"([^\"]+)\"\s*=\s*\[(.*)\]\s*" l)]
                   :when group
                   [_ cat] (re-seq #"\"([^\"]+)\"" cats)]
               [cat group]))))

(defn categories-of
  "site.toml text -> {subcategory category}, read from the [categories.\"A\".subs.\"B\"] headers."
  [toml]
  (into {} (for [[_ cat sub] (re-seq #"(?m)^\[categories\.\"([^\"]+)\"\.subs\.\"([^\"]+)\"\]" (unix-text toml))]
             [sub cat])))

(defn front-and-body
  "post text -> [front matter as a map of strings, body]. A text with no front matter gives an empty map and
  the whole text as its body."
  [s]
  (let [s (unix-text s)
        [_ fm body] (re-matches #"(?s)---\n(.*?)\n---\n?(.*)" s)]
    (if fm
      [(into {} (for [l (str/split-lines fm)
                      :let [[_ k v] (re-matches #"(\w+):\s*(.*)" l)]
                      :when k]
                  [k (str/trim v)]))
       body]
      [{} s])))

(defn tags-for
  "Category, subcategory, group, then the post's own tags, each once, whatever its letter case."
  [m category-of group-of]
  (let [sub (m "subcategory")
        cat (category-of sub)
        own (map str/trim (str/split (or (m "tags") "") #","))]
    (->> (concat [cat sub (group-of cat)] own)
         (remove str/blank?)
         (reduce (fn [seen t] (if (some #(= (str/lower-case %) (str/lower-case t)) seen) seen (conj seen t))) []))))

(defn ghost-body
  "The post's body with every [[join: ...]] line left out, ending in one newline."
  [body]
  (str (->> (str/split-lines body)
            (remove #(re-matches #"\s*\[\[join:.*\]\]\s*" %))
            (str/join "\n")
            str/trimr)
       "\n"))

(defn ghost-text
  "One post as the text publish.clj reads."
  [slug m body category-of group-of]
  (str "---\n"
       "title: " (m "title") "\n"
       "slug: " slug "\n"
       "excerpt: " (m "description") "\n"
       "tags: " (str/join ", " (tags-for m category-of group-of)) "\n"
       "date: " (m "date") "\n"
       (when (m "written") (str "written: " (m "written") "\n"))
       "status: draft\n"
       "---\n"
       (ghost-body body)))

(defn convert-all
  "Writes <slug>.md into the out folder for every post of the site folder that has a title, and returns one map
  for each post, with :left-out true for a post with no title in its front matter. With nothing given, the site
  is the folder above this script and the out folder is this script's own."
  ([] (convert-all site here))
  ([site-dir out-dir]
   (let [toml (text-of (fs/file site-dir "site.toml"))
         category-of (categories-of toml)
         group-of (groups-of toml)]
     (vec (for [p (sort (fs/glob (fs/path site-dir "posts") "*.md"))
                :let [slug (str/replace (str (fs/file-name p)) #"\.md$" "")
                      [m body] (front-and-body (text-of p))]]
            (if (str/blank? (m "title"))
              {:slug slug :left-out true}
              (do (spit (fs/file out-dir (str slug ".md")) (ghost-text slug m body category-of group-of) :encoding "UTF-8")
                  {:slug slug :tags (tags-for m category-of group-of)})))))))

(when (= *file* (System/getProperty "babashka.file"))
  (doseq [{:keys [slug tags left-out]} (convert-all)]
    (if left-out
      (println "Left out" (str slug ".md") "which has no title in its front matter.")
      (println "Wrote" (str slug ".md") "with tags" (str/join ", " tags)))))
