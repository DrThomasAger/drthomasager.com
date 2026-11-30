;; (: Turns the post written for build.py into the Pandoc text Ghost Trial\publish.clj reads (:
;;     bb to_ghost_text.clj from this folder. Each <sup><aside ...>[n]</aside></sup> becomes [^n],
;;     the numbered list under "## Notes" becomes [^n]: definitions, and the front matter gives
;;     title, slug, excerpt, tags and status draft. The post in posts\ is only read.
;; :) End turns the post into the text publish.clj reads :) thank you
(require '[babashka.fs :as fs] '[clojure.string :as str])

(def src "C:/Users/hanjo/Claude/Projects/DrThomasAger/posts/cybernetic-buddhism-for-ai-ethics.md")
(def out "cybernetic-buddhism-for-ai-ethics.md")

(let [s (slurp (fs/file src))
      [_ fm body] (re-matches #"(?s)---\n(.*?)\n---\n(.*)" s)
      m (into {} (for [l (str/split-lines fm) :let [[_ k v] (re-matches #"(\w+):\s*(.*)" l)] :when k] [k v]))
      [text notes] (str/split body #"\n## Notes\n" 2)
      text (-> text
               (str/replace #"<sup><aside[^>]*>\[(\d+)\]</aside></sup>" "[^$1]")
               ;; Each figure goes to Ghost as one HTML card, so its SVG is kept whole.
               (str/replace #"(?s)<figure.*?</figure>"
                            #(str "<!--kg-card-begin: html-->\n" (str/replace % #"\n\s*\n" "\n") "\n<!--kg-card-end: html-->"))
               (str/replace #"(?m)^</?aside>\s*$" ""))
      notes (str/replace notes #"(?m)^</?aside>\s*$" "")
      defs (for [l (str/split-lines notes) :let [[_ n t] (re-matches #"(\d+)\.\s+(.*)" l)] :when n]
             (str "[^" n "]: " t))
      head (str "---\n"
                "title: " (m "title") "\n"
                "slug: cybernetic-buddhism-for-ai-ethics\n"
                ;; publish.clj reads one key: value a line, so values go in bare.
                "excerpt: " (m "description") "\n"
                "tags: " (m "tags") "\n"
                "date: " (m "date") "\n"
                "written: co\n"
                "status: draft\n"
                "---\n")]
  (spit out (str head text "\n" (str/join "\n\n" defs) "\n"))
  (println "refs" (count (re-seq #"\[\^\d+\](?!:)" text)) "notes" (count defs)))
