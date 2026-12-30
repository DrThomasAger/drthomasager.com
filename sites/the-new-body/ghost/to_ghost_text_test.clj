;; (: Tests of to_ghost_text.clj, run with bb to_ghost_text_test.clj from this folder (:
;;     Each test checks one thing the Ghost text depends on, with small made-up posts and then
;;     with the real posts of The New Body.
;; :) End tests of to_ghost_text.clj :) thank you
(require '[babashka.fs :as fs] '[clojure.string :as str] '[clojure.test :refer [deftest is testing run-tests]])

(def test-dir (fs/parent (fs/absolutize *file*)))
(load-file (str (fs/file test-dir "to_ghost_text.clj")))

(def toml
  (str "[site]\nname = \"Lotus Garden\"\n\n"
       "[roots]\n"
       "\"The Pond\" = [\"Lotus Care\", \"Water Lilies\"]\n"
       "\"The Sky\" = [\"Morning Light\"]\n\n"
       "[categories.\"Lotus Care\"]\nslug = \"lotus-care\"\n"
       "[categories.\"Lotus Care\".subs.\"Planting Seeds\"]\nchildren = []\n"
       "[categories.\"Lotus Care\".subs.\"First Leaves\"]\nchildren = []\n"
       "[categories.\"Morning Light\"]\nslug = \"morning-light\"\n"
       "[categories.\"Morning Light\".subs.\"Sunrise\"]\nchildren = []\n"))

(def post
  (str "---\n"
       "title: Twenty Two Seeds\n"
       "description: How the seeds were planted, and what rose.\n"
       "subcategory: Planting Seeds\n"
       "date: 2026-11-11\n"
       "tags: seeds, lotus care, warm water\n"
       "written: claude\n"
       "---\n"
       "Eleven seeds rose in the first week.\n\n"
       "## The pond\n\n"
       "Warm water and morning light.\n\n"
       "[[join: twenty-two-seeds | Receive new posts by email | Join]]\n"))

(deftest groups-are-read-from-roots
  (is (= {"Lotus Care" "The Pond" "Water Lilies" "The Pond" "Morning Light" "The Sky"} (groups-of toml))))

(deftest a-site-with-no-roots-gives-no-groups
  (is (= {} (groups-of "[site]\nname = \"Lotus Garden\"\n"))))

(deftest each-subcategory-maps-to-its-category
  (is (= {"Planting Seeds" "Lotus Care" "First Leaves" "Lotus Care" "Sunrise" "Morning Light"} (categories-of toml))))

(deftest front-matter-and-body-are-separated
  (let [[m body] (front-and-body post)]
    (is (= "Twenty Two Seeds" (m "title")))
    (is (= "2026-11-11" (m "date")))
    (is (= "seeds, lotus care, warm water" (m "tags")))
    (is (str/starts-with? body "Eleven seeds rose"))))

(deftest a-value-with-a-colon-inside-is-kept-whole
  (let [[m _] (front-and-body "---\ntitle: Lotus: The First Bloom\n---\nPetals.\n")]
    (is (= "Lotus: The First Bloom" (m "title")))))

(deftest tags-go-category-subcategory-group-then-own
  (let [[m _] (front-and-body post)]
    (is (= ["Lotus Care" "Planting Seeds" "The Pond" "seeds" "warm water"]
           (tags-for m (categories-of toml) (groups-of toml))))))

(deftest a-tag-repeated-in-another-letter-case-appears-once
  (let [[m _] (front-and-body post)
        tags (tags-for m (categories-of toml) (groups-of toml))]
    (is (= 1 (count (filter #(= "lotus care" (str/lower-case %)) tags))))))

(deftest a-post-outside-every-category-keeps-its-own-tags
  (is (= ["Unlisted Joy" "seeds"]
         (tags-for {"subcategory" "Unlisted Joy" "tags" "seeds"} (categories-of toml) (groups-of toml)))))

(deftest the-join-line-is-left-out-and-the-rest-stays
  (let [[_ body] (front-and-body post)
        out (ghost-body body)]
    (is (not (str/includes? out "[[join")))
    (is (str/includes? out "## The pond"))
    (is (str/ends-with? out "Warm water and morning light.\n"))))

(deftest ghost-text-has-the-keys-publish-reads-in-order
  (let [[m body] (front-and-body post)
        text (ghost-text "twenty-two-seeds" m body (categories-of toml) (groups-of toml))
        fm (second (re-matches #"(?s)---\n(.*?)\n---\n.*" text))]
    (is (= ["title" "slug" "excerpt" "tags" "date" "written" "status"]
           (map #(second (re-matches #"(\w+):.*" %)) (str/split-lines fm))))
    (is (str/includes? text "slug: twenty-two-seeds\n"))
    (is (str/includes? text "excerpt: How the seeds were planted, and what rose.\n"))
    (is (str/includes? text "status: draft\n"))))

(deftest written-is-carried-only-when-the-post-says-who-wrote-it
  (let [[m body] (front-and-body (str/replace post "written: claude\n" ""))
        text (ghost-text "twenty-two-seeds" m body (categories-of toml) (groups-of toml))]
    (is (not (str/includes? text "written:")))))

(deftest a-post-with-windows-line-ends-reads-the-same
  (let [[m body] (front-and-body (str/replace post "\n" "\r\n"))]
    (is (= "Twenty Two Seeds" (m "title")))
    (is (= "2026-11-11" (m "date")))
    (is (not (str/includes? body "\r")))
    (is (str/starts-with? body "Eleven seeds rose"))))

(deftest a-byte-order-mark-at-the-start-is-left-out
  (let [[m _] (front-and-body (str "\uFEFF" post))]
    (is (= "Twenty Two Seeds" (m "title")))))

(deftest a-text-with-no-front-matter-gives-an-empty-map-and-its-whole-body
  (is (= [{} "Warm water and morning light.\n"] (front-and-body "Warm water and morning light.\n"))))

(deftest roots-as-the-last-table-are-still-read
  (is (= {"Lotus Care" "The Pond"} (groups-of "[site]\nname = \"Lotus Garden\"\n\n[roots]\n\"The Pond\" = [\"Lotus Care\"]\n"))))

(deftest a-site-toml-with-windows-line-ends-reads-the-same
  (let [crlf (str/replace toml "\n" "\r\n")]
    (is (= (groups-of toml) (groups-of crlf)))
    (is (= (categories-of toml) (categories-of crlf)))))

(deftest a-whole-site-folder-is-converted-and-a-post-with-no-title-is-named
  (let [garden (fs/create-temp-dir {:prefix "lotus-garden-"})
        out (fs/create-dirs (fs/path garden "ghost"))]
    (fs/create-dirs (fs/path garden "posts"))
    (spit (fs/file garden "site.toml") (str/replace toml "\n" "\r\n") :encoding "UTF-8")
    (spit (fs/file garden "posts" "twenty-two-seeds.md") (str/replace post "\n" "\r\n") :encoding "UTF-8")
    (spit (fs/file garden "posts" "a-note-with-no-title.md") "Petals open at sunrise.\n" :encoding "UTF-8")
    (let [wrote (convert-all garden out)
          text (slurp (fs/file out "twenty-two-seeds.md") :encoding "UTF-8")]
      (is (= [{:slug "a-note-with-no-title" :left-out true}
              {:slug "twenty-two-seeds" :tags ["Lotus Care" "Planting Seeds" "The Pond" "seeds" "warm water"]}]
             wrote))
      (is (not (fs/exists? (fs/file out "a-note-with-no-title.md"))))
      (is (str/starts-with? text "---\ntitle: Twenty Two Seeds\nslug: twenty-two-seeds\n"))
      (is (not (str/includes? text "\r"))))
    (fs/delete-tree garden)))

(deftest the-real-posts-of-the-new-body
  (let [wrote (convert-all)
        his-categories #{"EDS Insight" "Everything About MCAS" "The Spiritual Body and the Physical Body"}]
    (testing "three posts become three Ghost texts named by their file names"
      (is (= ["the-spiritual-body-and-the-physical-body" "what-is-eds" "what-is-mcas"] (map :slug wrote)))
      (is (every? #(fs/exists? (fs/file test-dir (str (:slug %) ".md"))) wrote)))
    (testing "the first tag of each is one of the categories Hanjo named"
      (is (every? #(his-categories (first (:tags %))) wrote)))
    (testing "each has its group as a tag"
      (is (= #{"The Physical Body" "The Spiritual Body"} (set (map #(nth (:tags %) 2) wrote)))))
    (testing "each written text is a draft with no join line"
      (doseq [{:keys [slug]} wrote
              :let [text (slurp (fs/file test-dir (str slug ".md")) :encoding "UTF-8")]]
        (is (str/includes? text "status: draft\n"))
        (is (str/includes? text "written: claude\n"))
        (is (not (str/includes? text "[[join")))))))

(let [{:keys [fail error test pass]} (run-tests)]
  (println "Tests" test "checks passed" pass "failed" fail "errors" error)
  (System/exit (if (zero? (+ fail error)) 0 1)))
