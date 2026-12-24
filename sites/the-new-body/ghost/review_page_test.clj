;; (: Tests of review_page.clj, run with bb review_page_test.clj from this folder (:
;;     Small made-up sites first, then the page written from the real site.toml and Ghost texts.
;; :) End tests of review_page.clj :) thank you
(require '[babashka.fs :as fs] '[clojure.string :as str] '[clojure.test :refer [deftest is testing run-tests]])

(def test-dir (fs/parent (fs/absolutize *file*)))
(load-file (str (fs/file test-dir "review_page.clj")))

(def toml
  (str "[site]\nname = \"Lotus Garden\"\n\n"
       "[roots]\n"
       "\"The Pond\" = [\"Lotus Care\"]\n"
       "\"The Sky\" = [\"Morning Light\"]\n\n"
       "[categories.\"Lotus Care\"]\nslug = \"lotus-care\"\nblurb = \"Tending a lotus from seed to bloom.\"\n"
       "[categories.\"Lotus Care\".subs.\"Planting Seeds\"]\nchildren = []\nblurb = \"Twenty two seeds in warm water.\"\n"
       "[categories.\"Lotus Care\".subs.\"First Leaves\"]\nchildren = []\nblurb = \"The first leaf reaches the surface.\"\n"
       "[categories.\"Morning Light\"]\nslug = \"morning-light\"\nblurb = \"What the garden looks like at sunrise.\"\n"
       "[categories.\"Morning Light\".subs.\"Sunrise\"]\nchildren = []\nblurb = \"Gold on the water.\"\n\n"
       "[home]\nhero_title = \"Lotus Garden\"\n"))

(deftest html-marks-are-escaped
  (is (= "Joy &amp; Peace &lt;3 &quot;lotus&quot;" (esc "Joy & Peace <3 \"lotus\""))))

(deftest every-table-is-found-with-its-body
  (let [ts (tables toml)]
    (is (= 8 (count ts)))
    (is (= "site" (ffirst ts)))
    (is (str/includes? (second (nth ts 2)) "Tending a lotus"))))

(deftest a-table-with-square-brackets-in-a-value-stays-whole
  (let [[[_ body]] (filter #(= "categories.\"Lotus Care\".subs.\"Planting Seeds\"" (first %)) (tables toml))]
    (is (str/includes? body "children = []"))
    (is (str/includes? body "Twenty two seeds"))))

(deftest the-outline-keeps-the-order-written
  (let [o (outline toml)]
    (is (= ["The Pond" "The Sky"] (map :group o)))
    (is (= ["Lotus Care"] (map :name (:categories (first o)))))
    (is (= ["Planting Seeds" "First Leaves"] (map :name (:subs (first (:categories (first o)))))))
    (is (= "Gold on the water." (:blurb (first (:subs (first (:categories (second o))))))))))

(deftest a-body-becomes-headings-and-paragraphs
  (is (= "<p>Eleven seeds rose.</p>\n<h4>The pond</h4>\n<p>Warm water and morning light.</p>"
         (body-html "Eleven seeds rose.\n\n## The pond\n\nWarm water\nand morning light.\n"))))

(deftest a-name-asked-for-has-no-mark-and-a-composed-name-has-one
  (is (nil? (mark "EDS Insight")))
  (is (str/includes? (mark "Lotus Care") "Starting Place")))

(deftest the-page-is-day-only-and-fits-a-phone
  (let [html (page (outline toml) [])]
    (is (str/includes? html "width=device-width"))
    (is (not (str/includes? html "prefers-color-scheme")))
    (is (str/includes? html "<title>The New Body Review</title>"))))

(deftest the-real-page-of-the-new-body
  (let [counts (write-page)
        html (slurp (fs/file test-dir page-name) :encoding "UTF-8")]
    (testing "two groups, five categories, twelve subcategories and three posts"
      (is (= {:groups 2 :categories 5 :subcategories 12 :posts 3} counts)))
    (testing "every name asked for is on the page"
      (is (every? #(str/includes? html (str "<h3>" % "</h3>")) ["EDS Insight" "Everything About MCAS"]))
      (is (str/includes? html "<h3>The Spiritual Body and the Physical Body</h3>")))
    (testing "sixteen composed names have the mark, two groups, two categories and twelve subcategories"
      (is (= 16 (count (re-seq #"Starting Place</span>" html)))))
    (testing "three drafts, in the order of their categories"
      (is (= 3 (count (re-seq #"class=\"mark draft\">Draft" html))))
      (is (< (str/index-of html "What Is EDS?") (str/index-of html "What Is MCAS?") (str/index-of html "<article class=\"card\"><h3>The Spiritual Body"))))
    (testing "no join line of the older site reaches the page"
      (is (not (str/includes? html "[[join"))))))

(let [{:keys [fail error test pass]} (run-tests)]
  (println "Tests" test "checks passed" pass "failed" fail "errors" error)
  (System/exit (if (zero? (+ fail error)) 0 1)))
