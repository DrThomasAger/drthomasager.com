;; (: Tests that the steps of the tutorial in ..\README.md do what it says (:
;;     bb tutorial_steps_test.clj from this folder. Each test makes a copy of the blog in a folder of its own, with
;;     the Blog Template beside it as in the repository, follows one step of the tutorial there with bb, and reads
;;     what was written. The blog itself is only read.
;; :) End tests of the tutorial's steps :) thank you
(require '[babashka.fs :as fs] '[babashka.process :as p] '[clojure.string :as str] '[clojure.test :refer [deftest is testing run-tests]])

(def test-dir (fs/parent (fs/absolutize *file*)))
(def blog-dir (fs/parent test-dir))
(def repo (fs/parent (fs/parent blog-dir)))

(defn copy-of-the-blog
  "A new folder with assets/blog and sites/the-new-body laid out as in the repository. Gives the copy's own folders."
  []
  (let [tmp (fs/create-temp-dir {:prefix "new-body-tutorial-"})
        blog (fs/path tmp "sites" "the-new-body")]
    (fs/create-dirs (fs/path tmp "assets"))
    (fs/copy-tree (fs/path repo "assets" "blog") (fs/path tmp "assets" "blog"))
    (fs/create-dirs blog)
    (doseq [d ["posts" "ghost"]] (fs/copy-tree (fs/path blog-dir d) (fs/path blog d)))
    (fs/copy (fs/path blog-dir "site.toml") (fs/path blog "site.toml"))
    {:tmp tmp :blog blog :posts (fs/path blog "posts") :ghost (fs/path blog "ghost")}))

(defn bb-in
  "bb run on a script inside a folder, as a double-click on the .bat runs it. Gives its exit and what it printed."
  [dir script]
  (select-keys (p/shell {:dir (str dir) :out :string :err :string :continue true} "bb" script) [:exit :out :err]))

(defn read-file [& parts] (slurp (str (apply fs/path parts)) :encoding "UTF-8"))

(def a-post-in-her-own-words
  (str "---\n"
       "title: POTS And Standing Up\n"
       "description: What the heart does when a body with POTS rises, and three kind ways to rise.\n"
       "subcategory: POTS and Dysautonomia\n"
       "date: 2026-12-24\n"
       "readtime: 4\n"
       "glyph: ❀\n"
       "project: The New Body\n"
       "tags: pots, standing\n"
       "---\n"
       "Rise slowly, with a breath between lying, sitting and standing.\n\n"
       "## Three kind ways to rise\n\n"
       "Water first. Feet moving before the body lifts. A hand on something steady.\n"))

(deftest a-new-post-becomes-a-ghost-text-with-its-category-first
  (let [{:keys [tmp posts ghost]} (copy-of-the-blog)]
    (spit (str (fs/path posts "pots-and-standing-up.md")) a-post-in-her-own-words :encoding "UTF-8")
    (let [{:keys [exit out]} (bb-in ghost "to_ghost_text.clj")
          text (read-file ghost "pots-and-standing-up.md")]
      (is (zero? exit))
      (is (str/includes? out "Wrote pots-and-standing-up.md with tags EDS Insight, POTS and Dysautonomia, The Physical Body, pots, standing"))
      (is (str/starts-with? text "---\ntitle: POTS And Standing Up\nslug: pots-and-standing-up\n"))
      (is (str/includes? text "tags: EDS Insight, POTS and Dysautonomia, The Physical Body, pots, standing\n"))
      (is (str/includes? text "status: draft\n"))
      (testing "a post in her own words has no line saying a model wrote it"
        (is (not (str/includes? text "written:")))))
    (fs/delete-tree tmp)))

(deftest the-review-page-then-shows-the-new-post
  (let [{:keys [tmp posts ghost]} (copy-of-the-blog)]
    (spit (str (fs/path posts "pots-and-standing-up.md")) a-post-in-her-own-words :encoding "UTF-8")
    (bb-in ghost "to_ghost_text.clj")
    (let [{:keys [exit out]} (bb-in ghost "review_page.clj")
          html (read-file ghost "categories and first posts for review.html")]
      (is (zero? exit))
      (is (str/includes? out "with 2 groups, 5 categories, 12 subcategories and 4 posts."))
      (is (str/includes? html "<span>4 first posts</span>"))
      (is (str/includes? html "<h2 id=\"pots-and-standing-up\">POTS And Standing Up"))
      (is (str/includes? html "<p class=\"kicker\">EDS Insight › POTS and Dysautonomia</p>"))
      (testing "it is placed with the other post of its category, before the posts of the next one"
        (is (< (str/index-of html "<h2 id=\"pots-and-standing-up\">") (str/index-of html "<h2 id=\"what-is-mcas\">")))))
    (fs/delete-tree tmp)))

(deftest a-new-subcategory-in-site-toml-becomes-a-tag-and-is-shown
  (let [{:keys [tmp blog posts ghost]} (copy-of-the-blog)
        toml (read-file blog "site.toml")
        after "[categories.\"EDS Insight\".subs.\"POTS and Dysautonomia\"]\nchildren = []\nblurb = \"The nervous system companions that often travel with EDS.\"\n"]
    (is (str/includes? toml after) "the subcategory the new one is written after is in site.toml as the tutorial shows it")
    (spit (str (fs/path blog "site.toml"))
          (str/replace toml after (str after "[categories.\"EDS Insight\".subs.\"Sleep and Rest\"]\nchildren = []\nblurb = \"Rest that restores a soft body.\"\n"))
          :encoding "UTF-8")
    (spit (str (fs/path posts "a-night-of-good-rest.md"))
          (-> a-post-in-her-own-words (str/replace "POTS And Standing Up" "A Night Of Good Rest") (str/replace "subcategory: POTS and Dysautonomia" "subcategory: Sleep and Rest"))
          :encoding "UTF-8")
    (let [made (bb-in ghost "to_ghost_text.clj")
          page (bb-in ghost "review_page.clj")
          html (read-file ghost "categories and first posts for review.html")]
      (is (str/includes? (:out made) "Wrote a-night-of-good-rest.md with tags EDS Insight, Sleep and Rest, The Physical Body, pots, standing"))
      (is (str/includes? (:out page) "13 subcategories and 4 posts."))
      (is (str/includes? html "<div class=\"term\">Sleep and Rest <span class=\"mark\">Starting Place</span></div><div>Rest that restores a soft body.</div>")))
    (fs/delete-tree tmp)))

(deftest taking-out-the-written-line-takes-it-out-of-the-ghost-text
  (let [{:keys [tmp posts ghost]} (copy-of-the-blog)
        post (read-file posts "what-is-eds.md")]
    (is (str/includes? post "written: claude\n"))
    (spit (str (fs/path posts "what-is-eds.md")) (str/replace post "written: claude\n" "") :encoding "UTF-8")
    (bb-in ghost "to_ghost_text.clj")
    (is (not (str/includes? (read-file ghost "what-is-eds.md") "written:")))
    (is (str/includes? (read-file ghost "what-is-mcas.md") "written: claude\n"))
    (fs/delete-tree tmp)))

(deftest a-post-saved-by-notepad-with-windows-line-ends-is-written-the-same
  (let [{:keys [tmp posts ghost]} (copy-of-the-blog)]
    (spit (str (fs/path posts "pots-and-standing-up.md")) (str "\uFEFF" (str/replace a-post-in-her-own-words "\n" "\r\n")) :encoding "UTF-8")
    (let [{:keys [exit]} (bb-in ghost "to_ghost_text.clj")
          text (read-file ghost "pots-and-standing-up.md")]
      (is (zero? exit))
      (is (str/starts-with? text "---\ntitle: POTS And Standing Up\n"))
      (is (not (str/includes? text "\r"))))
    (fs/delete-tree tmp)))

(deftest the-double-click-file-runs-both-scripts-and-opens-the-page
  (let [bat (read-file test-dir "Write the Ghost texts.bat")]
    (is (< (str/index-of bat "bb to_ghost_text.clj") (str/index-of bat "bb review_page.clj") (str/index-of bat "categories and first posts for review.html")))
    (is (str/includes? bat "cd /d \"%~dp0\""))
    (is (every? #(fs/exists? (fs/path test-dir %)) ["to_ghost_text.clj" "review_page.clj" "categories and first posts for review.html"]))))

(deftest every-file-the-tutorial-names-is-in-the-blog
  (let [readme (read-file blog-dir "README.md")
        tutorial (subs readme (str/index-of readme "## From your words to the blog") (str/index-of readme "## The older site"))
        named (->> (re-seq #"`([^`]+)`" tutorial) (map second) (map #(str/replace % #"^bb " "")) (filter #(re-find #"\.(md|html|bat|css|toml|clj)$" %)) (remove #(str/starts-with? % "D:")) distinct)]
    (is (<= 11 (count named)) (str "the tutorial names " (count named) " files"))
    (doseq [n named
            :let [here (apply fs/path blog-dir (str/split n #"[\\/]"))]]
      (is (or (fs/exists? here) (fs/exists? (fs/path test-dir n)) (= n "pots-and-standing-up.md")) n))))

(let [{:keys [fail error test pass]} (run-tests)]
  (println "Tests" test "checks passed" pass "failed" fail "errors" error)
  (System/exit (if (zero? (+ fail error)) 0 1)))
