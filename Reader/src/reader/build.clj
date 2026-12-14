(ns reader.build
  "Builds the DrThomasAger.com reading pages, in Clojure.

  Articles are read from the live site's posts folder (read only) and
  photo posts from Reader\\photos. Everything is written into Reader\\out,
  which is a complete small site that can be served and looked at.

  From a REPL started in the Reader folder (clojure -M:repl-any)
    (require '[reader.build :as b] :reload)
    (b/build!)                                   ; every page, audio as cached
    (b/build! {:speak #{\"do-ai-agents-have-memory\"}}) ; render that audio too
    (b/article \"do-ai-agents-have-memory\")      ; one post as data
  From a shell
    clojure -M -m reader.build do-ai-agents-have-memory"
  (:require [clojure.string :as str]
            [clojure.java.io :as io]
            [clojure.edn :as edn]
            [clojure.pprint]
            [jsonista.core :as j]
            [reader.speech :as speech]
            [reader.words :as words])
  (:import (org.commonmark.parser Parser)
           (org.commonmark.renderer.html HtmlRenderer)
           (org.commonmark.ext.gfm.tables TablesExtension)
           (org.jsoup Jsoup)
           (org.jsoup.nodes Element TextNode Node)
           (java.security MessageDigest)
           (java.awt RenderingHints)
           (java.awt.image BufferedImage)
           (javax.imageio ImageIO IIOImage ImageWriteParam)
           (java.time LocalDate)
           (java.time.format DateTimeFormatter)
           (java.util Locale)))

;; ---------------------------------------------------------------- places

(def reader-dir (io/file "C:/Users/hanjo/Claude/Projects/DrThomasAger/Reader"))
(def posts-dir  (io/file reader-dir ".." "posts"))
(def photos-dir (io/file reader-dir "photos"))
(def out-dir    (io/file reader-dir "out"))

;; The address every canonical link points at. When drthomasager.com is
;; connected this one value changes, as SITE_URL does in build.py.
(def site-url "https://drthomasager.github.io/drthomasager.com/")
(def site-name "Dr Thomas Ager")
(def prefs-url "http://127.0.0.1:4466/reader/prefs") ; reader.prefs, the account's reader settings
(def mailing-endpoint "https://buttondown.com/api/emails/embed-subscribe/drthomasager")

;; ---------------------------------------------------------------- helpers

(defn sha256 [^bytes b]
  (let [d (.digest (MessageDigest/getInstance "SHA-256") b)]
    (apply str (map #(format "%02x" (bit-and % 0xff)) d))))

(defn esc [s]
  (-> (str s) (str/replace "&" "&amp;") (str/replace "<" "&lt;")
      (str/replace ">" "&gt;") (str/replace "\"" "&quot;")))

(defn long-date [d]
  (.format (LocalDate/parse d) (DateTimeFormatter/ofPattern "d MMMM yyyy" Locale/UK)))

(defn slugify [s]
  (-> (str/lower-case s) (str/replace #"[^a-z0-9]+" "-") (str/replace #"^-|-$" "")))

(defn- split-list [s]
  (vec (remove str/blank? (map str/trim (str/split (or s "") #",")))))

(defn read-post
  "A markdown file with front matter, as a map. Front matter is read the
  same way build.py reads it, one `key: value` per line."
  [^java.io.File f]
  (let [raw (str/replace (slurp f :encoding "UTF-8") "\r\n" "\n")
        [_ head body] (re-matches #"(?s)^---\n(.*?)\n---\n(.*)$" raw)
        meta (into {} (for [[_ k v] (re-seq #"(?m)^(\w+):\s*(.+)$" head)]
                        [(keyword k) (str/trim v)]))
        stem (str/replace (.getName f) #"\.md$" "")]
    (assoc meta
           :stem stem
           :slug (or (:slug meta) (slugify (:title meta)))
           :kind (or (:kind meta) "article")
           :authors (split-list (or (:authors meta) site-name))
           :tags (split-list (:tags meta))
           :md body)))

(defn recipe
  "The recipe of a post, its bytes, its SHA-256 and its data, or nil."
  [slug]
  (let [f (io/file reader-dir "recipes" (str slug ".edn"))]
    (when (.exists f)
      (let [b (java.nio.file.Files/readAllBytes (.toPath f))]
        {:bytes b :sha256 (sha256 b) :data (edn/read-string (String. b "UTF-8"))}))))

;; ---------------------------------------------------------------- recipes

(defn- file-sha256 [f]
  (sha256 (java.nio.file.Files/readAllBytes (.toPath (io/file f)))))

(defn- git-commit-of [rel]
  (let [p (.exec (Runtime/getRuntime)
                 (into-array String ["git" "log" "--format=%H" "-1" "--" rel])
                 nil (io/file reader-dir ".."))]
    (str/trim (slurp (.getInputStream p)))))

(defn write-recipe!
  "Writes Reader/recipes/<slug>.edn for a post, computing every hash and
  the commit from the files themselves. `chat` is the full location of
  the conversation the post was made in, which is hashed and never
  published.
    (write-recipe! {:file \"what-is-agentiality.md\"
                    :people [{:name \"Dr. Thomas Ager\" :role \"first author\"}]
                    :models [{:name \"Fable 5.1\" :id \"claude-fable-5-1\" :maker \"Anthropic\"
                              :through \"Claude Code\" :session \"...\" :role \"...\"}]
                    :chat \"C:/Users/hanjo/.claude/projects/.../<session>.jsonl\"
                    :based-on {...}})"
  [{:keys [file people models chat based-on]}]
  (let [post (read-post (io/file posts-dir file))
        rel (str "posts/" file)
        data (cond-> {:post (:slug post)
                      :published (:date post)
                      :people people
                      :models models}
               based-on (assoc :based-on based-on)
               chat (assoc :inputs [{:what "the conversation in which the post was composed"
                                     :sha256 (file-sha256 chat)
                                     :bytes (.length (io/file chat))}])
               true (assoc :output {:file rel
                                    :commit (git-commit-of rel)
                                    :sha256 (file-sha256 (io/file posts-dir file))}))
        f (io/file reader-dir "recipes" (str (:slug post) ".edn"))]
    (spit f (str ";; The making of \"" (:title post) "\", recorded so it can be made
"
                 ";; again exactly. The page shows the SHA-256 of this file's bytes.
"
                 (with-out-str (clojure.pprint/pprint data)))
          :encoding "UTF-8")
    (str f)))

;; ---------------------------------------------------------------- markdown

(def ^:private exts [(TablesExtension/create)])
(def ^:private md-parser (-> (Parser/builder) (.extensions exts) (.build)))
(def ^:private md-renderer (-> (HtmlRenderer/builder) (.extensions exts) (.build)))

(defn md->html [md]
  (.render md-renderer (.parse md-parser md)))

(defn- join-form [id tag heading button]
  (str "<aside class=\"post-join\"><h2>" (esc heading) "</h2>"
       "<form class=\"signup\" id=\"" id "\" method=\"post\" action=\"" mailing-endpoint "\">"
       "<input type=\"hidden\" name=\"tag\" value=\"" (esc tag) "\">"
       "<input type=\"text\" name=\"metadata-name\" placeholder=\"Name\" aria-label=\"Name\" autocomplete=\"name\">"
       "<input type=\"email\" name=\"email\" placeholder=\"Email\" aria-label=\"Email\" autocomplete=\"email\" required>"
       "<button type=\"submit\" class=\"btn\">" (esc button) "</button>"
       "<p class=\"reassure\">We'll never share your info with anyone.</p></form></aside>"))

(def ^:private shop-block
  (str "<aside class=\"post-shop\"><h2>The prompt packs</h2>"
       "<p>The prompts these agents are built with are gathered in the shop.</p>"
       "<a class=\"btn\" href=\"" site-url "shop.html\">Visit the Shop</a></aside>"))

(defn shortcodes
  "[[join: tag | heading | button]] and [[shop]], as build.py has them."
  [html stem]
  (let [n (atom 0)]
    (-> html
        (str/replace #"<p>\[\[join:(.*?)\]\]</p>"
                     (fn [[_ inner]]
                       (let [[tag heading button] (map str/trim (str/split inner #"\|"))]
                         (join-form (str "join-" stem "-" (swap! n inc)) tag heading button))))
        (str/replace "<p>[[shop]]</p>" shop-block))))

(defn md-twin-body
  "The post's markdown for agents, with the site's shortcodes taken out."
  [md]
  (-> md
      (str/replace #"(?m)^\[\[join:.*\]\]\s*$" "")
      (str/replace #"(?m)^\[\[shop\]\]\s*$" "")
      (str/replace #"\n{3,}" "\n\n")
      str/trim))

;; ---------------------------------------------------------------- words
;; The browser reader counts words in exactly this way, in
;; reader.cljs (tokens). Both walk the [data-read] regions in document
;; order, skip the same elements, and split each text node on white
;; space, so word n here is word n there.

;; The rule lives in reader.words (words.cljc), shared with the page.

(def ^:private jsoup-adapter
  {:kind (fn [n] (cond (instance? TextNode n) :text (instance? Element n) :element :else :other))
   :tag (fn [^Element e] (.tagName e))
   :children (fn [^Node n] (vec (.childNodes n)))})

(defn- block-of [^Node n]
  (loop [^Node p (.parent n)]
    (cond (nil? p) nil
          (and (instance? Element p) (words/block-tag? (.tagName ^Element p))) p
          :else (recur (.parent p)))))

(defn tokens
  "Every word of the readable regions of a jsoup document, in order, as
  {:text w :block <Element>}, counted by reader.words exactly as the page
  counts them."
  [doc]
  (let [acc (volatile! [])]
    (words/walk jsoup-adapter (.select doc words/region-selector)
                (fn [^TextNode n]
                  (let [b (block-of n)]
                    (doseq [w (words/split (.getWholeText n))]
                      (vswap! acc conj {:text w :block b})))))
    @acc))

(defn- norm [s] (str/replace (str/lower-case (str s)) #"[^\p{L}\p{N}]" ""))

(defn align
  "Gives each page word of one piece the time of the spoken word(s) that
  say it. A page word such as long-tail can be said as several spoken
  words, so spoken words are taken while they together still begin the
  page word."
  [page-words spoken]
  (loop [[w & ws] page-words, sp spoken, out []]
    (if (nil? w)
      out
      (let [target (norm w)]
        (if (str/blank? target)
          (recur ws sp (conj out nil))
          (let [;; look a few spoken words ahead for where this word begins
                k (first (filter #(let [s (norm (:text (nth sp % nil)))]
                                    (and (seq s) (str/starts-with? target s)))
                                 (range (min 6 (count sp)))))]
            (if (nil? k)
              (recur ws sp (conj out nil))
              (let [sp (drop k sp)
                    [taken rest-sp]
                    (loop [taken [(first sp)], more (rest sp), so-far (norm (:text (first sp)))]
                      (let [nx (first more) nn (norm (:text nx))]
                        (if (and nx (seq nn) (< (count so-far) (count target))
                                 (str/starts-with? target (str so-far nn)))
                          (recur (conj taken nx) (rest more) (str so-far nn))
                          [taken more])))]
                (recur ws rest-sp
                       (conj out [(:start (first taken)) (:end (last taken))]))))))))))

(defn fill-gaps
  "A word the speech gave no time to (a symbol, a number said
  differently) takes the end of the word before it."
  [times]
  (loop [[t & ts :as all] (seq times), prev 0.0, out []]
    (if (empty? all)
      out
      (let [t' (or t [prev prev])]
        (recur ts (second t') (conj out t'))))))

(defn- round3 [x] (/ (Math/round (* 1000.0 (double x))) 1000.0))

(defn render-audio!
  "Speaks the readable words of a built page and writes
  out/audio/<slug>.mp3 and out/audio/<slug>.json. The json has one
  [start end] per page word. Skips the speaking when the words have not
  changed since the last time."
  [slug doc]
  (let [toks   (tokens doc)
        pieces (partition-by #(System/identityHashCode (:block %)) toks)
        texts  (mapv #(str/join " " (map :text %)) pieces)
        key    (sha256 (.getBytes (str speech/speaker "\n" (str/join "\n" texts)) "UTF-8"))
        jf     (io/file out-dir "audio" (str slug ".json"))
        old    (when (.exists jf) (j/read-value jf j/keyword-keys-object-mapper))]
    (if (= key (:key old))
      (println "audio unchanged" slug)
      (let [_ (println "speaking" slug (count texts) "pieces," (count toks) "words")
            {:keys [audio pieces] :as r} (speech/speak-paragraphs texts)
            aligned (vec (mapcat (fn [piece spoken] (align (map :text piece) spoken))
                                 (map vec (partition-by #(System/identityHashCode (:block %)) toks))
                                 pieces))
            matched (count (filter some? aligned))
            times (fill-gaps aligned)]
        (io/make-parents jf)
        (io/copy ^bytes audio (io/file out-dir "audio" (str slug ".mp3")))
        (j/write-value jf {:key key :speaker speech/speaker
                           :count (count toks) :matched matched
                           :duration (round3 (or (second (last times)) 0))
                           :first (:text (first toks)) :last (:text (last toks))
                           :times (mapv (fn [[a b]] [(round3 a) (round3 b)]) times)})
        (println "spoke" slug "-" matched "of" (count toks) "words timed by the speech itself")))))

;; ---------------------------------------------------------------- images

(defn resize-jpeg!
  "Writes a copy of an image at most `w` pixels wide as a JPEG. Returns
  [width height] of the written image."
  [^java.io.File src ^java.io.File dst w]
  (let [img (ImageIO/read src)
        sw (.getWidth img) sh (.getHeight img)
        tw (min w sw) th (Math/round (* sh (/ (double tw) sw)))
        out (BufferedImage. tw th BufferedImage/TYPE_INT_RGB)
        g (.createGraphics out)]
    (.setRenderingHint g RenderingHints/KEY_INTERPOLATION RenderingHints/VALUE_INTERPOLATION_BICUBIC)
    (.setRenderingHint g RenderingHints/KEY_RENDERING RenderingHints/VALUE_RENDER_QUALITY)
    (.drawImage g img 0 0 tw th nil)
    (.dispose g)
    (io/make-parents dst)
    (let [writer (.next (ImageIO/getImageWritersByFormatName "jpeg"))
          param (doto (.getDefaultWriteParam writer)
                  (.setCompressionMode ImageWriteParam/MODE_EXPLICIT)
                  (.setCompressionQuality (float 0.78))
                  (.setProgressiveMode ImageWriteParam/MODE_DEFAULT))]
      (with-open [ios (ImageIO/createImageOutputStream dst)]
        (.setOutput writer ios)
        (.write writer nil (IIOImage. out nil nil) param)
        (.dispose writer)))
    [tw th]))

;; ---------------------------------------------------------------- authorship

(defn credits
  "Each author of a post as {:name :model? :id}, people and models both,
  read from the front matter's authors and the recipe's models."
  [post rec]
  (let [known (edn/read-string (slurp (io/file reader-dir "models.edn") :encoding "UTF-8"))
        models (merge (into {} (map (fn [[n m]] [n (assoc m :name n)])) known)
                      (into {} (map (juxt :name identity)) (get-in rec [:data :models])))]
    (vec (for [a (:authors post)]
           (if-let [m (models a)]
             {:name a :model true :id (:id m) :maker (:maker m)}
             {:name a :model false})))))

(defn- and-list [xs]
  (case (count xs)
    0 "" 1 (first xs) 2 (str (first xs) " and " (second xs))
    (str (str/join ", " (butlast xs)) " and " (last xs))))

;; ---------------------------------------------------------------- people
;; Each person who writes here has a page of their own, so an engine can
;; tell this Thomas Ager from every other one. Only what the project
;; already says about each person is stated.

(def persons
  {"Dr. Thomas Ager"
   {:slug "thomas-ager"
    :about (str "Dr Thomas Ager holds a Ph.D in Artificial Intelligence and writes on "
                "AI agents, prompt engineering and spirituality. His current research is "
                "the Smile Prompt Language. He is first author of the paper What is an "
                "Agent? A Concise Definition for Practical Agentic LLM Use.")
    :same-as ["https://github.com/DrThomasAger"]
    :knows ["Artificial intelligence" "AI agents" "Prompt engineering" "Smile Prompt Language" "Buddhism"]}
   "Ms. Amanda Leetch"
   {:slug "amanda-leetch"
    :about (str "Ms. Amanda Leetch is second author of the paper What is an Agent? A "
                "Concise Definition for Practical Agentic LLM Use, and of the posts on this "
                "site that come from it.")
    :same-as []
    :knows ["AI agents"]}})

(defn person-url [n] (when-let [p (persons n)] (str site-url (:slug p) ".html")))

(defn- person [n]
  (cond-> {"@type" "Person" "name" n}
    (persons n) (assoc "@id" (str (person-url n) "#person") "url" (person-url n))))

;; The sentence an article defines its subject in, found in its own text,
;; marked up as a DefinedTerm so the definition is quoted with its source.
(def defines {"what-is-agentiality" "agentiality"
              "what-is-an-ai-agent-agentic-llm-definition" "AI agent"})

(defn definition-of [post term]
  (let [text (str/replace (:md post) #"\s+" " ")
        re (re-pattern (str "(?i)(?:^|[.!?] )((?:an? )?" (java.util.regex.Pattern/quote term) " is [^.!?]+[.!?])"))]
    (second (re-find re text))))

(defn byline-html [post rec]
  (let [cs (credits post rec)
        people (filter (complement :model) cs)
        models (filter :model cs)]
    (str "<p class=\"byline\">By "
         (and-list (map #(if (persons (:name %))
                                (str "<a class=\"author\" rel=\"author\" href=\"" (:slug (persons (:name %))) ".html\">" (esc (:name %)) "</a>")
                                (str "<span class=\"author\">" (esc (:name %)) "</span>"))
                             people))
         (when (seq models)
           (str ", with "
                (and-list (map #(str "<span class=\"author model\">" (esc (:name %)) "</span>") models))))
         "</p>"
         ;; the post's own authorship sentence, character for character in
         ;; round brackets as build.py prints it, and nothing when absent
         (when-not (str/blank? (:authorship post))
           (str "<p class=\"authorship\">(" (esc (:authorship post)) ")</p>"))
         "<p class=\"making\">"
         (str/join
          " · "
          (remove nil?
                  [(when (seq models)
                     (str "Model " (str/join ", " (map #(str "<code>" (esc (:id %)) "</code>") models))))
                   (when rec
                     (str "Recipe <a href=\"recipes/" (:slug post) ".edn\" title=\"SHA-256 of the recipe file\">"
                          "<code>sha256 " (subs (:sha256 rec) 0 12) "</code></a>"))
                   (str "<time datetime=\"" (:date post) "\">" (long-date (:date post)) "</time>")
                   (when (:readtime post) (str (:readtime post) " min read"))]))
         "</p>")))

;; ---------------------------------------------------------------- structured data


(defn article-ld [post rec words audio]
  (let [url (str site-url (:slug post) ".html")
        cs (credits post rec)]
    {"@context" "https://schema.org"
     "@graph"
     [(cond->
       {"@type" "BlogPosting"
        "@id" (str url "#article")
        "headline" (:title post)
        "description" (:description post)
        "datePublished" (:date post)
        "dateModified" (or (:updated post) (:date post))
        "author" (mapv (comp person :name) (remove :model cs))
        "publisher" {"@type" "Person" "name" site-name "url" site-url}
        "mainEntityOfPage" url "url" url
        "inLanguage" "en-GB"
        "articleSection" (:subcategory post)
        "keywords" (str/join ", " (:tags post))
        "wordCount" words
        "isAccessibleForFree" true
        "speakable" {"@type" "SpeakableSpecification"
                     "cssSelector" [".post-title" ".lede"]}}
        (seq (filter :model cs))
        (assoc "contributor"
               (mapv (fn [m] {"@type" "SoftwareApplication"
                              "name" (:name m) "identifier" (:id m)
                              "applicationCategory" "Large language model"
                              "creator" {"@type" "Organization" "name" (:maker m)}})
                     (filter :model cs)))
        rec
        (assoc "isBasedOn" {"@type" "CreativeWork"
                            "name" (str "Recipe of " (:title post))
                            "url" (str site-url "recipes/" (:slug post) ".edn")
                            "identifier" {"@type" "PropertyValue" "propertyID" "sha256"
                                          "value" (:sha256 rec)}})
        audio
        (assoc "audio" {"@type" "AudioObject"
                        "contentUrl" (str site-url "audio/" (:slug post) ".mp3")
                        "encodingFormat" "audio/mpeg"
                        "duration" (format "PT%dS" (long (Math/ceil (:duration audio))))}))
      {"@type" "BreadcrumbList"
       "itemListElement" [{"@type" "ListItem" "position" 1 "name" site-name "item" site-url}
                          {"@type" "ListItem" "position" 2 "name" (:subcategory post)
                           "item" (str site-url (slugify (:subcategory post)) ".html")}
                          {"@type" "ListItem" "position" 3 "name" (:title post) "item" url}]}]}))

(defn photo-ld [post url img-url [w h]]
  {"@context" "https://schema.org"
   "@type" "SocialMediaPosting"
   "@id" (str url "#post")
   "headline" (:title post)
   "articleBody" (str/trim (:md post))
   "datePublished" (:date post)
   "author" (mapv person (:authors post))
   "url" url
   "image" {"@type" "ImageObject" "contentUrl" img-url "width" w "height" h
            "caption" (str/trim (:md post)) "description" (:alt post)}})

;; ---------------------------------------------------------------- page

(defn- css [] (str/replace (slurp (io/file reader-dir "static" "reader.css") :encoding "UTF-8")
                           "url(fonts/" "url(assets/fonts/"))

(defn page
  [{:keys [title description path og-type ld body image md-twin]}]
  (let [url (str site-url path)]
    (str "<!doctype html>\n<html lang=\"en-GB\">\n<head>\n"
         "<meta charset=\"utf-8\">\n"
         "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
         "<title>" (esc title) "</title>\n"
         "<meta name=\"description\" content=\"" (esc description) "\">\n"
         "<link rel=\"canonical\" href=\"" url "\">\n"
         (when md-twin (str "<link rel=\"alternate\" type=\"text/markdown\" href=\"" md-twin "\" title=\"This page as markdown\">\n"))
         "<link rel=\"alternate\" type=\"application/atom+xml\" href=\"" site-url "feed.xml\" title=\"" site-name "\">\n"
         "<meta name=\"robots\" content=\"index, follow, max-snippet:-1, max-image-preview:large\">\n"
         "<meta property=\"og:type\" content=\"" og-type "\">\n"
         "<meta property=\"og:title\" content=\"" (esc title) "\">\n"
         "<meta property=\"og:description\" content=\"" (esc description) "\">\n"
         "<meta property=\"og:url\" content=\"" url "\">\n"
         "<meta property=\"og:site_name\" content=\"" site-name "\">\n"
         (when image (str "<meta property=\"og:image\" content=\"" image "\">\n"))
         "<meta name=\"twitter:card\" content=\"" (if image "summary_large_image" "summary") "\">\n"
         "<meta name=\"color-scheme\" content=\"light dark\">\n"
         "<link rel=\"preload\" href=\"assets/fonts/literata-latin-opsz-normal.woff2\" as=\"font\" type=\"font/woff2\" crossorigin>\n"
         "<style>\n" (css) "</style>\n"
         (when ld (str "<script type=\"application/ld+json\">" (j/write-value-as-string ld) "</script>\n"))
         "</head>\n<body>\n"
         "<header class=\"top\"><a href=\"index.html\">" site-name "</a>"
         "<a href=\"" site-url "\">The site</a></header>\n"
         body
         "\n<footer><p>Written by " site-name ". Every page has its markdown beside it for agents, "
         "and <a href=\"llms.txt\">llms.txt</a> lists them all.</p></footer>\n"
         "
<!-- Guru Rinpoche's blessing. The eyes of the Buddha rest at the bottom right, small, as they rest in the settings of Smile Chat and Smile Lens and in the footer of every DrThomasAger page, looking toward https://github.com/DrThomasAger. -->
<a class='buddha-eyes' href='https://github.com/DrThomasAger' aria-label='DrThomasAger on GitHub' title='github.com/DrThomasAger' style='position:fixed;right:11px;bottom:11px;z-index:2147483646;opacity:.55;transition:opacity .3s;line-height:0' onmouseover='this.style.opacity=1' onmouseout='this.style.opacity=.55'><img src='data:image/webp;base64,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' width='256' height='256' loading='lazy' decoding='async' alt='Buddha eyes' style='width:3.3rem;height:auto;display:block'></a>
</body>\n</html>\n")))

(defn- reader-scripts
  "Scittle is about a megabyte, so it is fetched when the person first
  scrolls, touches, moves or presses a key, or after four quiet seconds,
  and the article text never waits for it."
  []
  (str "<script>window.READER_REPL_PORT=1340;window.READER_PREFS='" prefs-url "';(function(){var go=false;"
       "function load(){if(go)return;go=true;var s=document.createElement('script');"
       "s.src='assets/js/scittle.js';s.onload=function(){scittle.core.eval_script_tags()};"
       "document.body.appendChild(s)}"
       "['scroll','pointerdown','keydown','touchstart','mousemove'].forEach(function(e){"
       "addEventListener(e,load,{once:true,passive:true})});setTimeout(load,4000)})();</script>"
       "<script type=\"application/x-scittle\" src=\"assets/words.cljc\"></script>"
       "<script type=\"application/x-scittle\" src=\"assets/pace.cljc\"></script>"
       "<script type=\"application/x-scittle\" src=\"assets/timing.cljc\"></script>"
       "<script type=\"application/x-scittle\" src=\"assets/reader.cljs\"></script>"))

(defn- reader-bar
  "The reader's bar, after Mahodara's player. A round play button, word
  by word, and one cog whose drawer holds the pace and the reading profile. Every
  control says in plain words what it does. The note under the bar keeps
  its height from the first paint, so the page never moves."
  []
  (let [play (str "<svg class=\"i-play\" viewBox=\"0 0 24 24\" aria-hidden=\"true\"><path d=\"M9 7l9 5-9 5z\" fill=\"currentColor\"/></svg>"
                  "<svg class=\"i-pause\" viewBox=\"0 0 24 24\" aria-hidden=\"true\"><path d=\"M8.5 7v10M15.5 7v10\" stroke=\"currentColor\" stroke-width=\"2.4\" stroke-linecap=\"round\"/></svg>")
        cog (str "<svg viewBox=\"0 0 24 24\" width=\"18\" height=\"18\" aria-hidden=\"true\"><path d=\"M21.32 10.75L21.32 13.25L19.04 13.52L18.05 15.91L19.47 17.70L17.70 19.47L15.91 18.05L13.52 19.04L13.25 21.32L10.75 21.32L10.48 19.04L8.09 18.05L6.30 19.47L4.53 17.70L5.95 15.91L4.96 13.52L2.68 13.25L2.68 10.75L4.96 10.48L5.95 8.09L4.53 6.30L6.30 4.53L8.09 5.95L10.48 4.96L10.75 2.68L13.25 2.68L13.52 4.96L15.91 5.95L17.70 4.53L19.47 6.30L18.05 8.09L19.04 10.48Z\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.6\" stroke-linejoin=\"round\"/><circle cx=\"12\" cy=\"12\" r=\"3.1\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.6\"/></svg>")]
    (str "<div class=\"reader\" id=\"reader\" role=\"region\" aria-label=\"Reader\">"
         "<div class=\"reader-in\" hidden>"
         "<div class=\"bar-row\">"
         "<button type=\"button\" class=\"pp\" data-act=\"listen\" aria-pressed=\"false\" aria-label=\"Listen\" "
         "title=\"listen - the article read aloud, each word lit as it is said\">"
         "<span class=\"ring\">" play "</span><span class=\"pp-word\">Listen</span></button>"
         "<button type=\"button\" class=\"wb\" data-act=\"words\" aria-pressed=\"false\" "
         "title=\"word by word - the words lit a few at a time, as the eye takes them, at your pace, with no sound\">"
         "<span class=\"long\">Word by word</span><span class=\"short\" aria-hidden=\"true\">Words</span></button>"
         "<button type=\"button\" class=\"wb\" data-act=\"guide\" aria-pressed=\"false\" "
         "title=\"guide - a band moves under the line at your pace, and the whole line stays in view\">Guide</button>"
         "<button type=\"button\" class=\"cog\" data-act=\"drawer\" aria-expanded=\"false\" aria-controls=\"reader-drawer\" "
         "aria-label=\"How it reads\" title=\"how it reads - the pace, the reading profile\">" cog "</button>"
         "</div>"
         "<div class=\"reader-drawer\" id=\"reader-drawer\" hidden>"
         "<label class=\"pace-label\" for=\"pace\">pace (<output id=\"pace-out\" for=\"pace\">238</output> words a minute<span id=\"pace-rate\"></span>)</label>"
         "<input type=\"range\" id=\"pace\" min=\"100\" max=\"600\" step=\"1\" value=\"238\" "
         "title=\"drag to any pace - this article keeps it, and similar articles begin from it\">"
         "<div class=\"choices\" id=\"pace-choices\" role=\"group\" aria-label=\"Paces from your natural pace\"></div>"
         "<span class=\"profile-label\" id=\"profiles-label\">reading</span>"
         "<div class=\"profiles\" id=\"profiles\" role=\"group\" aria-labelledby=\"profiles-label\">"
         "<button type=\"button\" data-profile=\"standard\" aria-pressed=\"true\" title=\"standard - the page as set for most readers\">Standard</button>"
         "<button type=\"button\" data-profile=\"spacious\" aria-pressed=\"false\" title=\"spacious - more room between lines, letters and words\">Spacious</button>"
         "<button type=\"button\" data-profile=\"dyslexia\" aria-pressed=\"false\" title=\"dyslexia - wide word spacing, a shorter line, no split words\">Dyslexia</button>"
         "<button type=\"button\" data-profile=\"low-vision\" aria-pressed=\"false\" title=\"low vision - larger text and a shorter line\">Low vision</button>"
         "</div>"
         "</div>"
         "</div>"
         "<p class=\"pace-note\" id=\"pace-note\" aria-live=\"polite\">Average reading pace. Read as you normally do and the reader learns yours.</p>"
         "</div>")))

;; ---------------------------------------------------------------- articles

(defn article
  "One article as data, with its rendered html."
  [slug]
  (let [f (first (filter #(= slug (:slug (read-post %)))
                         (.listFiles posts-dir (reify java.io.FilenameFilter
                                                 (accept [_ _ n] (str/ends-with? n ".md"))))))]
    (when f (read-post f))))

;; ---------------------------------------------------------------- difficulty
;; How hard an article is to read, from what the eye has to do. Mean word
;; length, mean sentence length and the share of words of seven letters or
;; more, each divided by its median over the site's articles and weighted
;; 0.4, 0.4 and 0.2, so the median article is about 1.0. Effort is that
;; raised to 0.8, the amount reading pace changes with it (reader.pace).

(defn article-doc
  "An article's readable HTML as a jsoup document, the same document the
  page is made from."
  [post]
  (let [html (-> (md->html (:md post)) (shortcodes (:stem post)))
        doc (Jsoup/parseBodyFragment
             (str "<h1 class=\"post-title\" data-read>" (esc (:title post)) "</h1>"
                  "<div class=\"post-body\" data-read>" html "</div>"))]
    (when-let [p (first (.select doc ".post-body > p"))] (.addClass p "lede"))
    (doseq [t (.select doc ".post-body table")] (.wrap t "<div class=\"table-wrap\"></div>"))
    doc))

(defn- features [doc]
  (let [ws (keep #(let [l (str/replace (:text %) #"[^\p{L}\p{N}]" "")] (when (seq l) [l (:text %)]))
                 (tokens doc))
        n (max 1 (count ws))
        sentences (max 1 (count (filter #(re-find #"[.!?][\"')\]]*$" (second %)) ws)))]
    {:word-length (/ (reduce + (map (comp count first) ws)) (double n))
     :sentence-length (/ n (double sentences))
     :long-share (/ (count (filter #(>= (count (first %)) 7) ws)) (double n))}))

(defn- median* [xs] (let [v (vec (sort xs)) n (count v)]
                      (if (odd? n) (v (quot n 2)) (/ (+ (v (dec (quot n 2))) (v (quot n 2))) 2.0))))

(defn difficulties
  "{slug {:difficulty d :effort e}} for every article given."
  [posts]
  (let [fs (into {} (map (fn [p] [(:slug p) (features (article-doc p))])) posts)
        m (fn [k] (median* (map k (vals fs))))
        mw (m :word-length) ms (m :sentence-length) ml (m :long-share)]
    (into {} (for [[slug f] fs
                   :let [d (+ (* 0.4 (/ (:word-length f) mw))
                              (* 0.4 (/ (:sentence-length f) ms))
                              (* 0.2 (/ (:long-share f) ml)))
                         r3 #(/ (Math/round (* 1000.0 %)) 1000.0)]]
               [slug {:difficulty (r3 d) :effort (r3 (Math/pow d 0.8))}]))))

(declare avatar-html)

(defn build-article!
  [post {:keys [speak difficulty]}]
  (let [slug (:slug post)
        rec  (recipe slug)
        doc  (article-doc post)
        _    (when (contains? speak slug) (render-audio! slug doc))
        jf   (io/file out-dir "audio" (str slug ".json"))
        audio (when (.exists jf) (j/read-value jf j/keyword-keys-object-mapper))
        n    (count (tokens doc))
        meta (merge {:slug slug :sub (:subcategory post) :tags (:tags post) :words n
                     :audio (when audio (str "audio/" slug))}
                    (get difficulty slug {:difficulty 1.0 :effort 1.0}))
        title-html (.outerHtml (first (.select doc "h1")))
        body-html (.outerHtml (first (.select doc ".post-body")))
        body (str "<main><article>\n" title-html "\n"
                  (byline-html post rec) "\n"
                  (reader-bar) "\n"
                  body-html
                  "\n</article></main>\n"
                  "<script type=\"application/json\" id=\"reader-meta\">" (j/write-value-as-string meta) "</script>"
                  (reader-scripts)
                  (when (= "prompt-doctor" (:avatar post)) (avatar-html slug)))]
    (spit (io/file out-dir (str slug ".html"))
          (page {:title (str (:title post) " | " site-name)
                 :description (:description post)
                 :path (str slug ".html") :og-type "article"
                 :md-twin (str slug ".md")
                 :ld (let [ld (article-ld post rec n audio)
                           term (defines slug)
                           sentence (when term (definition-of post term))]
                       (if sentence
                         (update ld "@graph" conj
                                 {"@type" "DefinedTerm"
                                  "@id" (str site-url slug ".html#term")
                                  "name" term
                                  "description" sentence
                                  "url" (str site-url slug ".html")
                                  "inDefinedTermSet"
                                  {"@type" "DefinedTermSet"
                                   "name" (or (get-in rec [:data :based-on :title]) site-name)}})
                         ld))
                 :body body})
          :encoding "UTF-8")
    (spit (io/file out-dir (str slug ".md"))
          (str "# " (:title post) "\n\n"
               "By " (and-list (map :name (credits post rec))) "\n"
               (let [ms (filter :model (credits post rec))]
                 (when (seq ms) (str "Model " (str/join ", " (map :id ms)) "\n")))
               (when rec (str "Recipe sha256 " (:sha256 rec) " at " site-url "recipes/" slug ".edn\n"))
               "Published " (:date post) "\n"
               "Canonical " site-url slug ".html\n\n"
               (md-twin-body (:md post)) "\n")
          :encoding "UTF-8")
    (when rec
      (io/make-parents (io/file out-dir "recipes" "x"))
      (io/copy ^bytes (:bytes rec) (io/file out-dir "recipes" (str slug ".edn"))))
    (assoc post :words n :audio? (boolean audio))))

;; ---------------------------------------------------------------- photos

(defn build-photo! [post]
  (let [slug (:slug post)
        src (io/file reader-dir "media" (:image post))
        base (str/replace (:image post) #"\.\w+$" "")
        dst-name (str base "-1200.jpg")
        size (resize-jpeg! src (io/file out-dir "media" dst-name) 1200)
        _ (resize-jpeg! src (io/file out-dir "media" (str base "-480.jpg")) 480)
        _ (resize-jpeg! src (io/file out-dir "media" (str base "-800.jpg")) 800)
        url (str site-url slug ".html")
        img-url (str site-url "media/" dst-name)
        caption (str/trim (:md post))
        body (str "<main><article>"
                  "<h1 class=\"post-title\">" (esc (:title post)) "</h1>"
                  (byline-html (assoc post :readtime nil) nil)
                  "<figure class=\"photo\">"
                  "<img src=\"media/" dst-name "\" srcset=\"media/" base "-480.jpg 480w, media/" base "-800.jpg 800w, media/" dst-name " 1200w\" sizes=\"(max-width: 40rem) 100vw, 40rem\" width=\"" (first size) "\" height=\"" (second size) "\" "
                  "alt=\"" (esc (:alt post)) "\" fetchpriority=\"high\">"
                  (when-not (str/blank? caption) (str "<figcaption>" (esc caption) "</figcaption>"))
                  "</figure></article></main>")]
    (spit (io/file out-dir (str slug ".html"))
          (page {:title (str (:title post) " | " site-name)
                 :description (if (str/blank? caption) (:alt post) caption)
                 :path (str slug ".html") :og-type "article" :image img-url
                 :md-twin (str slug ".md")
                 :ld (photo-ld post url img-url size)
                 :body body})
          :encoding "UTF-8")
    (spit (io/file out-dir (str slug ".md"))
          (str "# " (:title post) "\n\nBy " (and-list (:authors post)) "\nPublished " (:date post)
               "\nCanonical " url "\n\n![" (:alt post) "](media/" dst-name ")\n\n" caption "\n")
          :encoding "UTF-8")
    (assoc post :thumb (str "media/" base "-480.jpg"))))

;; ---------------------------------------------------------------- index and llms.txt

(defn build-index! [items]
  (let [cards (for [p items]
                (str "<a class=\"card\" href=\"" (:slug p) ".html\">"
                     (when (:thumb p) (str "<img src=\"" (:thumb p) "\" alt=\"" (esc (:alt p)) "\" loading=\"lazy\" width=\"480\" height=\"480\">"))
                     "<span>" (esc (:title p)) "<small>" (if (= "photo" (:kind p)) "Photo" (:subcategory p))
                     " · " (:date p) "</small></span></a>"))]
    (spit (io/file out-dir "index.html")
          (page {:title (str site-name " | Reader preview")
                 :description "Articles and photos by Dr Thomas Ager, with a reader that listens or lights each word at your own pace."
                 :path "index.html" :og-type "website"
                 :body (str "<main><div class=\"feed\"><h1>" site-name "</h1><div class=\"feed-grid\">"
                            (apply str cards) "</div></div></main>")})
          :encoding "UTF-8")))

(defn build-llms! [items]
  (spit (io/file out-dir "llms.txt")
        (str "# " site-name "\n\n"
             "> Writing by Dr Thomas Ager (Ph.D in Artificial Intelligence) on AI agents, "
             "prompt engineering with the Smile Prompt Language, and Buddhism. Each page has "
             "a markdown copy at the same address ending in .md, and each article names its "
             "human authors, the exact model that co-created it, and the SHA-256 of the recipe "
             "that made it.\n\n"
             "## Articles\n\n"
             (apply str (for [p items :when (= "article" (:kind p))]
                          (str "- [" (:title p) "](" site-url (:slug p) ".md): " (:description p) "\n")))
             "\n## Photos\n\n"
             (apply str (for [p items :when (= "photo" (:kind p))]
                          (str "- [" (:title p) "](" site-url (:slug p) ".md): " (:alt p) "\n"))))
        :encoding "UTF-8"))

(defn- copy-static! []
  (doseq [[from to] [["static/fonts/literata-latin-opsz-normal.woff2" "assets/fonts/literata-latin-opsz-normal.woff2"]
                     ["static/fonts/literata-latin-opsz-italic.woff2" "assets/fonts/literata-latin-opsz-italic.woff2"]
                     ["static/js/scittle.js" "assets/js/scittle.js"]
                     ["static/js/scittle.nrepl.js" "assets/js/scittle.nrepl.js"]
                     ["static/favicon.svg" "assets/favicon.svg"]
                     ["src/reader/words.cljc" "assets/words.cljc"]
                     ["src/reader/pace.cljc" "assets/pace.cljc"]
                     ["src/reader/timing.cljc" "assets/timing.cljc"]
                     ["src/reader/reader.cljs" "assets/reader.cljs"]
                     ["static/avatar.cljs" "assets/avatar.cljs"]]]
    (let [dst (io/file out-dir to)]
      (io/make-parents dst)
      (io/copy (io/file reader-dir from) dst)))
  ;; the Prompt Doctor's nine mouths (avatar.cljs)
  (doseq [f (.listFiles (io/file reader-dir "static" "avatar"))]
    (let [dst (io/file out-dir "assets" "avatar" (.getName f))]
      (io/make-parents dst)
      (io/copy f dst))))

(def avatar-shapes ["A" "B" "C" "D" "E" "F" "G" "H" "X"])

(defn- avatar-html
  "The Prompt Doctor, for a post whose front matter says avatar: prompt-doctor.
  avatar.cljs brings him to life. His mouth cues for the post's narration
  are copied from cues\\<slug>.json to audio\\<slug>.cues.json."
  [slug]
  (let [src (io/file reader-dir "cues" (str slug ".json"))]
    (when (.exists src)
      (io/make-parents (io/file out-dir "audio" "x"))
      (io/copy src (io/file out-dir "audio" (str slug ".cues.json")))))
  (str "<div id=\"pd\" class=\"pd\" tabindex=\"0\" role=\"button\" aria-label=\"The Prompt Doctor. Press him to hear a line of the post, press twice to spin him, drag him anywhere.\">"
       "<div class=\"pd-bubble\"></div>"
       "<div class=\"pd-sway\"><div class=\"pd-breathe\"><div class=\"pd-tilt\"><div class=\"pd-fig\"><div class=\"pd-ring\"></div>"
       (apply str (for [s avatar-shapes]
                    (str "<img class=\"pd-m" (when (= s "X") " on") "\" data-shape=\"" s "\" src=\"assets/avatar/mouth-" s ".webp\" alt=\"\" draggable=\"false\""
                         (when-not (= s "X") " loading=\"lazy\"") ">")))
       "</div></div></div></div><div class=\"pd-fx\"></div></div>"
       "<script type=\"application/x-scittle\" src=\"assets/avatar.cljs\"></script>"))

(defn write-favicon-ico!
  "favicon.ico for browsers that ask the site root for it, drawn as the
  site's favicon.svg draws it, a gold (-: on a dark rounded square. The
  icon file holds one 64 pixel PNG."
  []
  (let [img (BufferedImage. 64 64 BufferedImage/TYPE_INT_ARGB)
        g (.createGraphics img)]
    (.setRenderingHint g RenderingHints/KEY_ANTIALIASING RenderingHints/VALUE_ANTIALIAS_ON)
    (.setRenderingHint g RenderingHints/KEY_TEXT_ANTIALIASING RenderingHints/VALUE_TEXT_ANTIALIAS_ON)
    (.setColor g (java.awt.Color. 0x0b 0x0b 0x0b))
    (.fillRoundRect g 0 0 64 64 24 24)
    (.setColor g (java.awt.Color. 0xf5 0xc5 0x42))
    (.setFont g (java.awt.Font. "Segoe UI" java.awt.Font/BOLD 30))
    (let [fm (.getFontMetrics g) t "(-:"]
      (.drawString g t (int (- 32 (/ (.stringWidth fm t) 2))) (int 43)))
    (.dispose g)
    (let [png (java.io.ByteArrayOutputStream.)
          _ (ImageIO/write img "png" png)
          pb (.toByteArray png)
          bb (doto (java.nio.ByteBuffer/allocate (+ 22 (alength pb)))
               (.order java.nio.ByteOrder/LITTLE_ENDIAN)
               (.putShort (short 0)) (.putShort (short 1)) (.putShort (short 1))
               (.put (byte 64)) (.put (byte 64)) (.put (byte 0)) (.put (byte 0))
               (.putShort (short 1)) (.putShort (short 32))
               (.putInt (alength pb)) (.putInt 22)
               (.put pb))]
      (io/copy (.array bb) (io/file out-dir "favicon.ico")))))

;; ---------------------------------------------------------------- answer first
;; Answer engines quote the opening of a section. A section whose first
;; sentence leans on the one before (a pronoun or a joining word) or runs
;; past 40 words is hard to quote on its own. This lists them and changes
;; nothing.

(def leaning #{"it" "its" "this" "that" "these" "those" "they" "their" "he" "she"
               "there" "here" "but" "and" "so" "also" "however" "yet" "then" "which" "such"})

(defn lint
  "[{:slug :section :first :why}] for the sections of a post that do not
  open with a sentence that answers on its own."
  [post]
  (for [[_ heading body] (re-seq #"(?m)^##\s+(.+)\n+([\s\S]*?)(?=^##\s|\z)" (:md post))
        :let [para (first (remove #(re-find #"^\s*([-*|>]|\d+\.|\[\[)" %)
                                  (str/split (str/trim body) #"\n\s*\n")))
              text (when para (str/replace para #"\s+" " "))
              sentence (when text (or (re-find #"^[^.!?]+[.!?]" text) text))
              first-word (when sentence (str/lower-case (str/replace (first (str/split sentence #"\s+")) #"[^\p{L}]" "")))
              n (when sentence (count (str/split sentence #"\s+")))
              why (cond (nil? sentence) nil
                        (leaning first-word) (str "opens with \"" first-word "\"")
                        (> n 40) (str n " words"))]
        :when why]
    {:slug (:slug post) :section (str/trim heading) :first sentence :why why}))

(defn write-lint! [posts]
  (let [rows (mapcat lint posts)]
    (spit (io/file out-dir "lint.txt")
          (str "Sections whose first sentence does not answer on its own, "
               (count rows) " of them. Nothing was changed.\n\n"
               (apply str (for [r rows]
                            (str (:slug r) "\n  ## " (:section r) "\n  " (:why r) "\n  " (:first r) "\n\n"))))
          :encoding "UTF-8")
    (println "answer-first check," (count rows) "sections listed in out/lint.txt")))

;; ---------------------------------------------------------------- podcast cover
(defn write-podcast-cover!
  "The 1400 px square cover podcast apps ask for, from media/hanjo.jpg,
  with the feed's title at the foot on a soft dark fade."
  []
  (let [src (ImageIO/read (io/file reader-dir "media" "hanjo.jpg"))
        side (min (.getWidth src) (.getHeight src))
        x0 (quot (- (.getWidth src) side) 2)
        n 1400
        out (BufferedImage. n n BufferedImage/TYPE_INT_RGB)
        g (.createGraphics out)]
    (.setRenderingHint g RenderingHints/KEY_INTERPOLATION RenderingHints/VALUE_INTERPOLATION_BICUBIC)
    (.setRenderingHint g RenderingHints/KEY_ANTIALIASING RenderingHints/VALUE_ANTIALIAS_ON)
    (.setRenderingHint g RenderingHints/KEY_TEXT_ANTIALIASING RenderingHints/VALUE_TEXT_ANTIALIAS_LCD_HRGB)
    (.drawImage g src 0 0 n n x0 0 (+ x0 side) side nil)
    (.setPaint g (java.awt.GradientPaint. (float 0) (float 860) (java.awt.Color. 20 18 16 0)
                                          (float 0) (float 1400) (java.awt.Color. 20 18 16 225)))
    (.fillRect g 0 860 n 540)
    (.setColor g (java.awt.Color. 251 248 241))
    (.setFont g (java.awt.Font. "Georgia" java.awt.Font/BOLD 112))
    (.drawString g "Dr Thomas Ager" (int 90) (int 1210))
    (.setFont g (java.awt.Font. "Georgia" java.awt.Font/ITALIC 76))
    (.drawString g "read aloud" (int 94) (int 1310))
    (.dispose g)
    (let [writer (.next (ImageIO/getImageWritersByFormatName "jpeg"))
          param (doto (.getDefaultWriteParam writer)
                  (.setCompressionMode ImageWriteParam/MODE_EXPLICIT)
                  (.setCompressionQuality (float 0.86)))
          dst (io/file out-dir "media" "podcast-cover.jpg")]
      (io/make-parents dst)
      (with-open [ios (ImageIO/createImageOutputStream dst)]
        (.setOutput writer ios)
        (.write writer nil (IIOImage. out nil nil) param)
        (.dispose writer)))))

;; ---------------------------------------------------------------- the podcast feed
;; Every article with speech as an episode, so the readings reach podcast
;; apps and the indexes built from them. Each episode links its article
;; and gives its markdown copy as the transcript.

(defn- rfc822 [d]
  (.format (.atStartOfDay (LocalDate/parse d) java.time.ZoneOffset/UTC)
           java.time.format.DateTimeFormatter/RFC_1123_DATE_TIME))

(defn write-podcast! [arts]
  (let [eps (for [p arts
                  :let [jf (io/file out-dir "audio" (str (:slug p) ".json"))
                        mp3 (io/file out-dir "audio" (str (:slug p) ".mp3"))]
                  :when (and (.exists jf) (.exists mp3))
                  :let [sp (j/read-value jf j/keyword-keys-object-mapper)]]
              (str "<item><title>" (esc (:title p)) "</title>"
                   "<link>" site-url (:slug p) ".html</link>"
                   "<guid isPermaLink=\"false\">" site-url "audio/" (:slug p) ".mp3</guid>"
                   "<pubDate>" (rfc822 (:date p)) "</pubDate>"
                   "<description>" (esc (:description p)) "</description>"
                   "<enclosure url=\"" site-url "audio/" (:slug p) ".mp3\" length=\"" (.length mp3) "\" type=\"audio/mpeg\"/>"
                   "<itunes:duration>" (long (Math/ceil (:duration sp))) "</itunes:duration>"
                   "<itunes:author>" (esc (str/join ", " (remove #(contains? (set (keys (edn/read-string (slurp (io/file reader-dir "models.edn"))))) %) (:authors p)))) "</itunes:author>"
                   "<podcast:transcript url=\"" site-url (:slug p) ".md\" type=\"text/markdown\"/>"
                   "</item>"))]
    (spit (io/file out-dir "audio.xml")
          (str "<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n"
               "<rss version=\"2.0\" xmlns:itunes=\"http://www.itunes.com/dtds/podcast-1.0.dtd\" "
               "xmlns:podcast=\"https://podcastindex.org/namespace/1.0\" xmlns:atom=\"http://www.w3.org/2005/Atom\">"
               "<channel><title>Dr Thomas Ager, read aloud</title>"
               "<link>" site-url "</link>"
               "<atom:link href=\"" site-url "audio.xml\" rel=\"self\" type=\"application/rss+xml\"/>"
               "<language>en-gb</language>"
               "<description>The articles of Dr Thomas Ager on AI agents, prompt engineering and Buddhism, read aloud.</description>"
               "<itunes:author>Dr Thomas Ager</itunes:author>"
               "<itunes:image href=\"" site-url "media/podcast-cover.jpg\"/>"
               "<image><url>" site-url "media/podcast-cover.jpg</url><title>Dr Thomas Ager, read aloud</title><link>" site-url "</link></image>"
               "<itunes:category text=\"Technology\"/>"
               "<itunes:explicit>false</itunes:explicit>"
               (apply str eps)
               "</channel></rss>\n")
          :encoding "UTF-8")
    (println "podcast feed," (count eps) "episodes in out/audio.xml")))

;; ---------------------------------------------------------------- people pages

(defn build-people! [items]
  (doseq [[n {:keys [slug about same-as knows]}] persons]
    (let [url (str site-url slug ".html")
          theirs (filter #(some #{n} (:authors %)) items)
          body (str "<main><article><h1 class=\"post-title\">" (esc n) "</h1>"
                    "<div class=\"post-body\"><p class=\"lede\">" (esc about) "</p>"
                    (when (seq theirs)
                      (str "<h2>Writing</h2><ul>"
                           (apply str (for [p theirs]
                                        (str "<li><a href=\"" (:slug p) ".html\">" (esc (:title p)) "</a></li>")))
                           "</ul>"))
                    (when (seq same-as)
                      (str "<h2>Elsewhere</h2><ul>"
                           (apply str (for [u same-as] (str "<li><a href=\"" u "\" rel=\"me\">" (esc u) "</a></li>")))
                           "</ul>"))
                    "</div></article></main>")]
      (spit (io/file out-dir (str slug ".html"))
            (page {:title (str n " | " site-name) :description about
                   :path (str slug ".html") :og-type "profile"
                   :ld {"@context" "https://schema.org"
                        "@type" "ProfilePage"
                        "url" url
                        "mainEntity" (cond-> {"@type" "Person" "@id" (str url "#person")
                                              "name" n "url" url "description" about
                                              "knowsAbout" knows}
                                       (seq same-as) (assoc "sameAs" same-as))}
                   :body body})
            :encoding "UTF-8"))))

(defn md-files [dir]
  (sort (filter #(str/ends-with? (.getName ^java.io.File %) ".md") (.listFiles (io/file dir)))))

(defn build!
  ([] (build! {}))
  ([{:keys [speak only] :or {speak #{}}}]
   (.mkdirs out-dir)
   (copy-static!)
   (write-favicon-ico!)
   (let [posts (cond->> (map read-post (md-files posts-dir))
                 only (filter #(contains? only (:slug %))))
         diff (difficulties (map read-post (md-files posts-dir)))
         arts (doall (for [p posts] (build-article! p {:speak speak :difficulty diff})))
         photos (doall (for [f (md-files photos-dir)] (build-photo! (read-post f))))
         items (sort-by :date #(compare %2 %1) (concat arts photos))]
     (build-index! items)
     (build-people! items)
     (write-lint! posts)
     (write-podcast-cover!)
     (write-podcast! arts)
     (build-llms! items)
     (println "built" (count arts) "articles and" (count photos) "photos into" (str out-dir))
     items)))

(defn -main [& slugs]
  (build! {:speak (set slugs)})
  (shutdown-agents))
