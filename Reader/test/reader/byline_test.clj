(ns reader.byline-test
  "The byline of an article page, checked on the JVM since reader.build
  reads markdown with commonmark. The post's own authorship sentence is
  printed as build.py prints it on the main site, character for character
  in round brackets, and nothing is printed when the key is absent."
  (:require [clojure.string :as str]
            [clojure.test :refer [deftest is testing]]
            [reader.build :as b]))

(def lotus {:authors ["Dr. Thomas Ager"] :date "2026-12-01" :slug "lotus" :readtime 4})

(defn- authorship-of [post]
  (re-find #"<p class=\"authorship\">[^<]*</p>" (b/byline-html post nil)))

(deftest the-authorship-sentence
  (testing "nothing is printed when the post has no sentence"
    (is (nil? (authorship-of lotus)))
    (is (nil? (authorship-of (assoc lotus :authorship ""))))
    (is (nil? (authorship-of (assoc lotus :authorship "   ")))))
  (testing "the sentence is printed in round brackets, character for character"
    (is (= "<p class=\"authorship\">(co-created with Agent Of Reciprocity)</p>"
           (authorship-of (assoc lotus :authorship "co-created with Agent Of Reciprocity")))))
  (testing "angle brackets, ampersands and quotes are escaped for the page"
    (is (= "<p class=\"authorship\">(made with &lt;care&gt; &amp; &quot;light&quot;)</p>"
           (authorship-of (assoc lotus :authorship "made with <care> & \"light\""))))))

(deftest the-order-under-the-title
  (let [h (b/byline-html (assoc lotus :authorship "seven lotus petals") nil)
        at #(str/index-of h %)]
    (is (< (at "class=\"byline\"") (at "class=\"authorship\"") (at "class=\"making\""))
        "the byline, then the authorship sentence, then the making line")))

(deftest the-two-posts-of-2026-12-08
  (testing "each post's front matter sentence reaches its byline"
    (doseq [[stem sentence]
            [["diffractive-stigmergy-and-capability-cuts"
              "co-created with Agent Of Reciprocity from live hardware telemetry, verification runs, and cross-disciplinary synthesis"]
             ["attentional-sparsification-and-competitive-sangha-tournaments"
              "co-created with Agent Of Reciprocity from live attention instrumentation, five-account tournament split logs, and cross-disciplinary synthesis"]]]
      (let [post (b/read-post (java.io.File. (str "../posts/" stem ".md")))]
        (is (= sentence (:authorship post)) stem)
        (is (str/includes? (b/byline-html post nil) (str "(" sentence ")")) stem)))))
