(ns reader.check
  "Proves that the page lights the same words the speech was timed for.

  For every article, the words reader.build counts (through reader.words)
  are compared with the words the page itself wrapped, read from headless
  Edge's dump of the page after the reader has run, and with the count,
  first and last word stored beside the article's speech. Edge reads the
  files straight from Reader\\out, so no server needs to be running.

  From a REPL
    (require '[reader.check :as c] :reload)
    (c/check-all)            ; one line per article, returns the failures
  From a shell
    clojure -J-Xmx512m -M -m reader.check"
  (:require [clojure.java.io :as io]
            [clojure.string :as str]
            [jsonista.core :as j]
            [reader.build :as b])
  (:import (org.jsoup Jsoup)))

(def edge "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe")

(defn page-words
  "The words the reader wrapped in a built page, in order, as Edge shows
  the page after its scripts have run (Scittle starts within four seconds
  of quiet, and Edge's virtual time runs those seconds at once)."
  [slug]
  (let [f (io/file b/out-dir (str slug ".html"))
        profile (io/file (System/getProperty "java.io.tmpdir") "reader-check-edge")
        p (-> (ProcessBuilder.
               [edge "--headless=new" "--disable-gpu" "--no-first-run"
                (str "--user-data-dir=" profile)
                "--allow-file-access-from-files"
                "--virtual-time-budget=20000"
                "--dump-dom"
                (str (.toURI f))])
              (.redirectErrorStream false)
              (.start))
        dom (slurp (.getInputStream p) :encoding "UTF-8")]
    (.waitFor p)
    (mapv #(.text %) (.select (Jsoup/parse dom) "[data-read] span.w"))))

(defn check-one [post]
  (let [slug (:slug post)
        built (mapv :text (b/tokens (b/article-doc post)))
        shown (page-words slug)
        jf (io/file b/out-dir "audio" (str slug ".json"))
        sp (when (.exists jf) (j/read-value jf j/keyword-keys-object-mapper))
        first-diff (first (keep-indexed (fn [i [a c]] (when (not= a c) [i a c]))
                                        (map vector built shown)))
        ok-page (= built shown)
        ok-speech (or (nil? sp) (and (= (:count sp) (count built))
                                     (= (:first sp) (first built))
                                     (= (:last sp) (last built))))]
    {:slug slug :built (count built) :shown (count shown) :speech (:count sp)
     :ok (and ok-page ok-speech) :first-difference first-diff}))

(defn check-all []
  (let [rs (doall (for [p (map b/read-post (b/md-files b/posts-dir))]
                    (let [r (check-one p)]
                      (println (if (:ok r) "agree " "DIFFER") (:slug r)
                               "build" (:built r) "page" (:shown r) "speech" (:speech r)
                               (if-let [d (:first-difference r)] (str "first difference " d) ""))
                      r)))]
    (println (count (filter :ok rs)) "of" (count rs) "articles agree")
    (remove :ok rs)))

(defn -main [& _]
  (b/build!)
  (let [bad (check-all)]
    (shutdown-agents)
    (System/exit (if (seq bad) 1 0))))
