(ns reader.words
  "What a word is, once, for the build on the JVM and the reader in the
  page. reader.build walks a jsoup document with it to time the speech,
  and reader (in Scittle) walks the live page with it to light the words,
  so word n of the speech is word n of the page by construction. The
  check in reader.check proves it on every article.

  Nothing here touches jsoup or the DOM. Each side passes an adapter of
  three functions, how to tell a node's kind, its tag, and its children."
  (:require [clojure.string :as str]))

;; Elements whose text is never read, and never counted.
(def skip-tags #{"aside" "pre" "script" "style" "form" "button" "svg"})

;; The elements a word belongs to for speaking and for measuring dwell.
(def block-tags ["h1" "h2" "h3" "h4" "p" "li" "td" "th" "blockquote" "figcaption" "dt" "dd"])
(def block-tag? (set block-tags))
(def block-selector (str/join "," block-tags))

;; The regions of a page that are read, marked in the HTML by the build.
(def region-selector "[data-read]")

;; White space is exactly these six characters on both sides. Java's \S
;; and JavaScript's \s disagree about others (the no-break space among
;; them), so neither is used.
(def ^:private spaces " \\t\\n\\x0B\\f\\r")

(def space-re (re-pattern (str "[" spaces "]+")))
(def word-re  (re-pattern (str "[^" spaces "]+")))
(def part-re  (re-pattern (str "[" spaces "]+|[^" spaces "]+")))

(defn split
  "The words of one text node, in order."
  [s]
  (vec (re-seq word-re (str s))))

(defn parts
  "The text of one text node as alternating runs of space and word, every
  character kept, for wrapping words in place."
  [s]
  (vec (re-seq part-re (str s))))

(defn space? [s] (boolean (re-matches space-re s)))

(defn walk
  "Calls (on-text node) for every text node under each root, in document
  order, never descending into a skipped element. `adapter` is
  {:kind (fn [node] -> :text, :element or :other)
   :tag (fn [element] -> lower-case tag name)
   :children (fn [node] -> a vector of child nodes, taken before any change)}"
  [{:keys [kind tag children]} roots on-text]
  (letfn [(go [n]
            (case (kind n)
              :text (on-text n)
              :element (when-not (skip-tags (tag n))
                         (doseq [c (children n)] (go c)))
              nil))]
    (doseq [r roots] (go r))))

;; ---------------------------------------------------------------- fixation units
;; A fluent eye skips most short function words, taking them in with the
;; word after (the review, 2026-10-02). So word by word lights units, not
;; single words. A word of three letters or fewer that does not end a
;; clause or sentence joins the word after it, within its own block, up to
;; three words to a unit.

(defn- letters [w] (count (re-seq #"[A-Za-z0-9\u00C0-\u024F]" w)))
(defn- ends-clause? [w] (boolean (re-find #"[.!?,;:)\]\"'\u2019\u201D]$" w)))

(defn units
  "Fixation units over a sequence of words, as [start end) index pairs.
  `texts` are the words, `blocks` the block each belongs to (any values,
  compared with =), so a unit never crosses from one block to the next."
  [texts blocks]
  (let [texts (vec texts) blocks (vec blocks) n (count texts)]
    (loop [i 0 out []]
      (if (>= i n)
        out
        (let [end (loop [j i]
                    (if (and (< (inc j) n)
                             (< (- j i) 2)
                             (<= (letters (texts j)) 3)
                             (not (ends-clause? (texts j)))
                             (= (blocks j) (blocks (inc j))))
                      (recur (inc j))
                      (inc j)))
              ;; three short words in a row end before the third, so it
              ;; can lead the next unit to its content word
              last-w (texts (dec end))
              end (if (and (= 3 (- end i)) (< end n)
                           (<= (letters last-w) 3) (not (ends-clause? last-w)))
                    (dec end) end)]
          (recur end (conj out [i end])))))))
