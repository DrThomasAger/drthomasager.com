;; (: Tests of review_page.clj and of The New Body's look, run with bb review_page_test.clj from this folder (:
;;     Small made-up sites first, then the look's colours measured for contrast, then the page written from the
;;     real site.toml, the real Ghost texts and the real Blog Template stylesheets.
;; :) End tests of review_page.clj and of the look :) thank you
(require '[babashka.fs :as fs] '[clojure.string :as str] '[clojure.test :refer [deftest is testing run-tests]])

(def test-dir (fs/parent (fs/absolutize *file*)))
(load-file (str (fs/file test-dir "review_page.clj")))

(def toml
  (str "[site]\nname = \"Lotus Garden\"\n\n"
       "[roots]\n"
       "\"The Pond\" = [\"Lotus Care\"]\n"
       "\"The Sky\" = [\"Morning Light\"]   # the second group\n\n"
       "[categories.\"Lotus Care\"]\nslug = \"lotus-care\"\nblurb = \"Tending a lotus from seed to bloom.\"\n"
       "[categories.\"Lotus Care\".subs.\"Planting Seeds\"]\nchildren = []\nblurb = \"Twenty two seeds in warm water.\"   # a note after the words\n"
       "[categories.\"Lotus Care\".subs.\"First Leaves\"]\nchildren = []\nblurb = \"The first leaf says \\\"here\\\" at the surface.\"\n"
       "[categories.\"Morning Light\"]\nslug = \"morning-light\"\nblurb = \"What the garden looks like at sunrise.\"\n"
       "[categories.\"Morning Light\".subs.\"Sunrise\"]\nchildren = []\nblurb = \"Gold on the water.\"\n\n"
       "[home]\nhero_title = \"Lotus Garden\"\n"))

(def ghost-text-of-a-post
  (str "---\ntitle: Twenty Two Seeds\nslug: twenty-two-seeds\nexcerpt: How the seeds were planted.\n"
       "tags: Morning Light, Sunrise, The Sky, seeds\ndate: 2026-11-11\nstatus: draft\n---\n"
       "Eleven seeds rose.\n\n## The pond\n\nWarm water\nand morning light.\n"))

;; ---- small pure parts

(deftest html-marks-are-escaped
  (is (= "Joy &amp; Peace &lt;3 &quot;lotus&quot;" (esc "Joy & Peace <3 \"lotus\""))))

(deftest a-heading-becomes-an-id-of-small-letters-and-hyphens
  (is (= "the-spiritual-body" (id-of "The Spiritual Body")))
  (is (= "what-is-eds-a-gentle-introduction" (id-of "What Is EDS? A Gentle Introduction"))))

(deftest every-table-is-found-with-its-body
  (let [ts (tables toml)]
    (is (= 8 (count ts)))
    (is (= "site" (ffirst ts)))
    (is (str/includes? (second (nth ts 2)) "Tending a lotus"))))

(deftest a-table-with-square-brackets-in-a-value-is-read-whole
  (let [[[_ body]] (filter #(= "categories.\"Lotus Care\".subs.\"Planting Seeds\"" (first %)) (tables toml))]
    (is (str/includes? body "children = []"))
    (is (str/includes? body "Twenty two seeds"))))

(deftest a-blurb-is-read-with-a-note-after-it-and-with-quotes-inside-it
  (let [o (outline toml)
        subs (:subs (first (:categories (first o))))]
    (is (= "Twenty two seeds in warm water." (:blurb (first subs))))
    (is (= "The first leaf says \"here\" at the surface." (:blurb (second subs))))))

(deftest the-outline-keeps-the-order-written
  (let [o (outline toml)]
    (is (= ["The Pond" "The Sky"] (map :group o)))
    (is (= ["Lotus Care"] (map :name (:categories (first o)))))
    (is (= ["Planting Seeds" "First Leaves"] (map :name (:subs (first (:categories (first o)))))))
    (is (= "Gold on the water." (:blurb (first (:subs (first (:categories (second o))))))))))

(deftest a-site-toml-with-windows-line-ends-gives-the-same-outline
  (is (= (outline toml) (outline (str/replace toml "\n" "\r\n")))))

(deftest a-body-becomes-headings-and-paragraphs-with-one-drop-capital
  (is (= "<p class=\"drop\">Eleven seeds rose.</p>\n<h3>The pond</h3>\n<p>Warm water and morning light.</p>"
         (body-html "Eleven seeds rose.\n\n## The pond\n\nWarm water\nand morning light.\n"))))

(deftest a-name-asked-for-has-no-mark-and-a-composed-name-has-one
  (is (nil? (mark "EDS Insight")))
  (is (str/includes? (mark "Lotus Care") "Starting Place")))

(deftest each-group-is-drawn-with-its-own-wash
  (let [html (outline-html (outline toml))]
    (is (str/includes? html "<div class=\"callout key\"><h3>Lotus Care"))
    (is (str/includes? html "<div class=\"callout learn\"><h3>Morning Light"))
    (is (not (str/includes? html "class=\"label\"")))
    (is (str/includes? html "<h2 id=\"the-pond\">The Pond"))))

(deftest a-post-shows-its-title-first-and-its-category-and-subcategory-under-it
  (let [[m body] (front-and-body ghost-text-of-a-post)
        html (posts-html [{:m m :body body}])]
    (is (str/includes? html "<p class=\"kicker\">Morning Light › Sunrise</p>"))
    (is (str/includes? html "<h2 id=\"twenty-two-seeds\">Twenty Two Seeds <span class=\"mark draft\">Draft</span></h2>"))
    (is (< (str/index-of html "<h2 id=\"twenty-two-seeds\">") (str/index-of html "<p class=\"kicker\">") (str/index-of html "<p class=\"lede\">")))
    (is (= 4 (count (re-seq #"<span class=\"tag\">" html))))))

(deftest only-ghost-texts-are-read-as-posts
  (is (true? (post-text? ghost-text-of-a-post)))
  (is (false? (post-text? "# A note about the garden\n\nPetals open at sunrise.\n")))
  (is (false? (post-text? "---\ntitle: A Title With No Slug\n---\nWords.\n"))))

(deftest a-folder-gives-its-ghost-texts-in-the-order-of-their-categories
  (let [garden (fs/create-temp-dir {:prefix "lotus-ghost-"})]
    (spit (fs/file garden "b-sunrise.md") ghost-text-of-a-post :encoding "UTF-8")
    (spit (fs/file garden "a-seeds.md") (-> ghost-text-of-a-post (str/replace "Morning Light, Sunrise, The Sky" "Lotus Care, Planting Seeds, The Pond")
                                            (str/replace "twenty-two-seeds" "planting-day") (str/replace "\n" "\r\n")) :encoding "UTF-8")
    (spit (fs/file garden "README.md") "# A note\n\nThis folder has Ghost texts.\n" :encoding "UTF-8")
    (is (= ["planting-day" "twenty-two-seeds"] (map #(get-in % [:m "slug"]) (ghost-posts garden toml))))
    (fs/delete-tree garden)))

;; ---- the look, measured

(defn lin [c] (let [v (/ c 255.0)] (if (<= v 0.03928) (/ v 12.92) (Math/pow (/ (+ v 0.055) 1.055) 2.4))))
(defn luminance [hex]
  (let [[r g b] (map #(Integer/parseInt (apply str %) 16) (partition 2 (subs hex 1)))]
    (+ (* 0.2126 (lin r)) (* 0.7152 (lin g)) (* 0.0722 (lin b)))))
(defn contrast [a b] (let [[hi lo] (sort > [(luminance a) (luminance b)])] (/ (+ hi 0.05) (+ lo 0.05))))
(def look (into {} (for [[_ k v] (re-seq #"--([a-z0-9-]+):(#[0-9a-f]{6})" (slurp (str aesthetic-file) :encoding "UTF-8"))] [k v])))

(deftest contrast-is-measured-as-the-web-guidelines-measure-it
  (is (< 20.9 (contrast "#000000" "#ffffff") 21.1))
  (is (= 1.0 (contrast "#a3456a" "#a3456a"))))

(deftest the-look-gives-every-token-of-the-template-a-value
  (is (= #{"paper" "surface" "ink" "ink-2" "rule" "accent" "accent-soft"
           "hue-1" "hue-1-soft" "hue-2" "hue-2-soft" "hue-3" "hue-3-soft" "hue-4" "hue-4-soft"}
         (set (keys look)))))

(deftest every-tone-of-the-look-reads-on-the-paper
  (is (<= 7.0 (contrast (look "ink") (look "paper"))))
  (doseq [tone ["ink-2" "accent" "hue-1" "hue-2" "hue-3" "hue-4"]]
    (is (<= 4.5 (contrast (look tone) (look "paper"))) tone)))

(deftest every-tone-reads-on-its-own-wash-and-on-the-surface
  (doseq [hue ["hue-1" "hue-2" "hue-3" "hue-4"]]
    (is (<= 4.5 (contrast (look hue) (look (str hue "-soft")))) hue)
    (is (<= 4.5 (contrast (look "ink-2") (look (str hue "-soft")))) (str "ink-2 on " hue "-soft")))
  (is (<= 4.5 (contrast (look "ink-2") (look "surface"))))
  (is (<= 4.5 (contrast (look "paper") (look "accent"))) "the words on a button"))

(deftest the-look-is-written-for-the-body-class-of-the-theme-setting
  (let [css (slurp (str aesthetic-file) :encoding "UTF-8")]
    (is (str/includes? css "body.aesthetic-newbody{"))
    (is (str/includes? css "hr.ornament::before{content:\"❀\"}"))
    (is (not (str/includes? css "data-theme")))))

;; ---- the page

(deftest the-page-uses-the-template-and-the-look-and-is-day-only
  (let [html (page (outline toml) [] {:template ".kicker{color:var(--accent)}" :widgets ".tag-row{display:flex}" :aesthetic "body.aesthetic-newbody{--paper:#fdf9f7}"})]
    (is (str/includes? html "width=device-width"))
    (is (str/includes? html "<title>The New Body Review</title>"))
    (is (str/includes? html "<body class=\"aesthetic-newbody\">"))
    (is (< (str/index-of html ".kicker{") (str/index-of html ".tag-row{") (str/index-of html "body.aesthetic-newbody{") (str/index-of html ".mark{")))
    (testing "the title opens the page, then what the page is, then its summary, then who wrote and how many"
      (is (< (str/index-of html "<h1>The New Body</h1>") (str/index-of html "<p class=\"kicker\">Categories and first posts</p>")
             (str/index-of html "<p class=\"lede\">") (str/index-of html "<div class=\"byline\">"))))
    (testing "the last link breaks inside a narrow window"
      (is (str/includes? html ".kept a{overflow-wrap:anywhere}")))
    (is (not (str/includes? html "id=\"theme\"")))
    (is (not (str/includes? html "<script")))))

(deftest the-real-page-of-the-new-body
  (let [counts (write-page)
        html (slurp (fs/file test-dir page-name) :encoding "UTF-8")]
    (testing "two groups, five categories, twelve subcategories and three posts"
      (is (= {:groups 2 :categories 5 :subcategories 12 :posts 3} counts))
      (is (str/includes? html "<span>5 categories</span>"))
      (is (str/includes? html "<span>12 subcategories</span>"))
      (is (str/includes? html "<span>3 first posts</span>")))
    (testing "every name asked for is on the page with no mark"
      (is (every? #(str/includes? html (str "<h3>" % "</h3>")) ["EDS Insight" "Everything About MCAS" "The Spiritual Body and the Physical Body"])))
    (testing "sixteen composed names have the mark, two groups, two categories and twelve subcategories"
      (is (= 16 (count (re-seq #"Starting Place</span>" html)))))
    (testing "the physical body is drawn in rose and the spiritual body in sage"
      (is (= 3 (count (re-seq #"<div class=\"callout key\">" html))))
      (is (= 2 (count (re-seq #"<div class=\"callout learn\">" html)))))
    (testing "three drafts, in the order of their categories, each opening with a drop capital"
      (is (= 3 (count (re-seq #"class=\"mark draft\">Draft" html))))
      (is (= 3 (count (re-seq #"<p class=\"drop\">" html))))
      (is (= 3 (count (re-seq #"</h2>\n<p class=\"kicker\">" html))) "each post title is followed by its category and subcategory")
      (is (< (str/index-of html "<h2 id=\"what-is-eds\">") (str/index-of html "<h2 id=\"what-is-mcas\">") (str/index-of html "<h2 id=\"the-spiritual-body-and-the-physical-body\">"))))
    (testing "the contents link to every group and every post"
      (is (= 5 (count (re-seq #"<li><a href=\"#" html))))
      (is (every? #(str/includes? html (str "id=\"" % "\"")) ["the-physical-body" "the-spiritual-body" "what-is-eds" "what-is-mcas" "the-spiritual-body-and-the-physical-body"])))
    (testing "the page carries the real template, the widgets and the look"
      (is (str/includes? html "The base template for every blog."))
      (is (str/includes? html ".tag-row .tag{"))
      (is (str/includes? html "body.aesthetic-newbody{")))
    (testing "no join line of the older site reaches the page"
      (is (not (str/includes? html "[[join"))))))

(let [{:keys [fail error test pass]} (run-tests)]
  (println "Tests" test "checks passed" pass "failed" fail "errors" error)
  (System/exit (if (zero? (+ fail error)) 0 1)))
