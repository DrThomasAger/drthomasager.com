(ns reader
  "The reader of DrThomasAger.com, ClojureScript run in the page by
  Scittle, so it needs no compile step and can be changed live.

  Live from an editor
    1. In the Reader folder run   bb live
    2. Open the page with ?repl at the end of its address
    3. Connect the editor's nREPL to port 1339 and evaluate in (ns reader)
       e.g. (set-pace! 300) or (start! :words) or @state

  What it does
    Listen        plays the article's rendered speech and lights each word
                  as it is said. Without rendered speech, the browser's
                  own speech is used instead.
    Word by word  lights one word after another with no sound, at the
                  reader's pace, longer on long words and at the ends of
                  sentences.
    Pace          begins from the pace measured while the person reads
                  normally. Set by hand on an article, it is kept for
                  that article, and articles that share its subcategory
                  or tags begin from it."
  (:require [clojure.string :as str]
            [reader.words :as wd]
            [reader.pace :as pace]
            [reader.timing :as timing]))

;; ---------------------------------------------------------------- settings

(def store-key "dta-reader-v2")
(def old-store-key "dta-reader-v1")
(def min-wpm pace/min-wpm)
(def max-wpm pace/max-wpm)
(def block-sel wd/block-selector)

(declare sync-buttons! finish! stop! browser-speak!)

(defonce state (atom {:mode nil :i -1 :timer nil :audio nil :times nil}))
(defonce words (atom []))

(def page-meta
  (some-> (js/document.getElementById "reader-meta") .-textContent js/JSON.parse
          (js->clj :keywordize-keys true)))

;; ---------------------------------------------------------------- storage
;; Kept in this browser. Every read and write is wrapped, so a private
;; window or blocked storage leaves the reader working at its defaults.

;; The store is {:facts [...] :places {slug word} :profile "dyslexia" :t ms}.
;; JSON gives :attr back as a string, so it is made a keyword again here.

(defn- read-json [s]
  (some-> s js/JSON.parse (js->clj :keywordize-keys true)))

(defn normalise [store]
  (update store :facts (fn [fs] (mapv #(update % :attr keyword) fs))))

(defn from-old
  "A store in the first form (dta-reader-v1) as a store of facts."
  [old]
  (cond-> {:facts (pace/from-v1 old) :t (:t old)}
    (:places old) (assoc :places (:places old))
    (:spacing old) (assoc :spacing (:spacing old))))

(defn load-store []
  (try (or (some-> (.getItem js/localStorage store-key) read-json normalise)
           (some-> (.getItem js/localStorage old-store-key) read-json from-old)
           {:facts []})
       (catch :default _ {:facts []})))

(defn save-store! [m]
  (try (.setItem js/localStorage store-key
                 (js/JSON.stringify (clj->js (update m :facts pace/compact))))
       (catch :default _ nil)))

;; ---------------------------------------------------------------- the account
;; When the person is signed in, reader.prefs keeps the same data with
;; their account. On arrival the account's copy and this browser's copy
;; are merged, each article's newest setting winning, and every change
;; afterwards is sent to the account a second after it is made.

(defonce signed-in? (atom false))
(defonce push-timer (atom nil))

(defn merge-stores
  "The facts of both, joined (reader.pace/join). The places and the
  spacing come from whichever copy changed last."
  [a b]
  (let [newer (if (> (or (:t b) 0) (or (:t a) 0)) b a)]
    (merge a b (select-keys newer [:places :spacing :profile :t])
           {:facts (pace/join (:facts a) (:facts b))})))

(defn- prefs-url [] (.-READER_PREFS js/window))

(defn push-to-account! []
  (when (and @signed-in? (prefs-url))
    (js/clearTimeout @push-timer)
    (reset! push-timer
            (js/setTimeout
             (fn [] (js/fetch (prefs-url)
                              (clj->js {:method "PUT" :credentials "include"
                                        :headers {"Content-Type" "application/json"}
                                        :body (js/JSON.stringify (clj->js (load-store)))})))
             1000))))

(defn update-store! [f & args]
  (let [m (assoc (apply f (load-store) args) :t (.now js/Date))]
    (save-store! m) (push-to-account!) m))

(defn pull-from-account!
  "Asks for the account's settings. Calls `then` with the merged store
  when the person is signed in."
  [then]
  (when (prefs-url)
    (-> (js/fetch (prefs-url) (clj->js {:credentials "include"}))
        (.then (fn [r] (when (.-ok r) (.json r))))
        (.then (fn [doc]
                 (when (and doc (not (false? (.-signed_in doc))))
                   (reset! signed-in? true)
                   (let [theirs (js->clj doc :keywordize-keys true)
                         theirs (if (:facts theirs) (normalise theirs) (from-old theirs))
                         merged (merge-stores (load-store) theirs)]
                     (save-store! merged)
                     (push-to-account!)
                     (then merged)))))
        (.catch (fn [_] nil)))))

;; ---------------------------------------------------------------- words
;; Counted exactly as reader.build/tokens counts them, so word n of the
;; page is word n of the rendered speech.

(def ^:private dom-adapter
  {:kind (fn [n] (case (.-nodeType n) 3 :text 1 :element :other))
   :tag (fn [e] (str/lower-case (.-tagName e)))
   :children (fn [n] (vec (js/Array.from (.-childNodes n))))})

(defn- wrap-text! [node]
  (let [text (.-nodeValue node)]
    (when (seq (wd/split text))
      (let [frag (js/document.createDocumentFragment)]
        (doseq [part (wd/parts text)]
          (if (wd/space? part)
            (.appendChild frag (js/document.createTextNode part))
            (let [s (js/document.createElement "span")]
              (set! (.-className s) "w")
              (set! (.-textContent s) part)
              (.setAttribute s "data-i" (count @words))
              (swap! words conj s)
              (.appendChild frag s))))
        (.replaceChild (.-parentNode node) frag node)))))

(defn wrap-words! []
  (reset! words [])
  (wd/walk dom-adapter
              (js/Array.from (js/document.querySelectorAll wd/region-selector))
              wrap-text!)
  (doseq [w @words]
    (when-let [b (.closest w block-sel)]
      (when-not (.hasAttribute b "data-w0") (.setAttribute b "data-w0" (.getAttribute w "data-i")))))
  (count @words))

;; ---------------------------------------------------------------- pace
;; Worked out by reader.pace (pace.cljc) from the record of facts, the same
;; code the build's JVM can load.

(defn clamp [x lo hi] (pace/clamp x lo hi))

(def article
  "This article as reader.pace sees it."
  {:slug (:slug page-meta) :sub (:sub page-meta) :tags (vec (:tags page-meta))
   :effort (or (:effort page-meta) 1)})

(defn pace-for
  "The pace this article begins at, and why, as [wpm reason]."
  [store]
  (pace/current (:facts store) article))

(defn- note! [s]
  (when-let [n (js/document.getElementById "pace-note")] (set! (.-textContent n) s)))

;; THE SLIDER AND THE FIVE CHOICES ARE ONE THING, as in Mahodara's pace
;; (Hanjo, 2026-08-10). Drag anywhere and that is the pace. Press a choice
;; and the slider goes there. A choice lights only when the pace is exactly
;; its own, and the label always says the number.

(defn show-pace!
  "Puts a pace on the slider, the number and the choices."
  [v]
  (set! (.-value (js/document.getElementById "pace")) v)
  (set! (.-textContent (js/document.getElementById "pace-out")) v)
  (doseq [b (js/Array.from (js/document.querySelectorAll "#pace-choices button"))]
    (.setAttribute b "aria-pressed" (str (= (str v) (.getAttribute b "data-wpm"))))))

(defn draw-choices! [store]
  (when-let [box (js/document.getElementById "pace-choices")]
    (set! (.-innerHTML box) "")
    (let [here (pace/natural-here (:facts store) article)]
      (doseq [v (pace/choices (:facts store) article)]
        (let [b (js/document.createElement "button")]
          (set! (.-type b) "button")
          (.setAttribute b "data-wpm" v)
          (.setAttribute b "aria-pressed" "false")
          (set! (.-title b) (if (= v here) "your natural pace on this article" (str v " words a minute")))
          (set! (.-textContent b) (str v))
          (when (= v here) (.add (.-classList b) "natural"))
          (.appendChild box b))))))

(defn- explain [[wpm why] store]
  (case why
    :own      "Your pace for this article."
    :similar  "Begun from your pace on articles of similar difficulty."
    :measured (str "Your natural reading pace, measured paragraph by paragraph, is "
                   (js/Math.round (pace/natural (:facts store))) " wpm on an average article.")
    :default  "Average reading pace. Read as you normally do and the reader learns yours."))

;; ---------------------------------------------------------------- lighting

(defn- light-set!
  "Lights exactly the words at these indices, the first of them being
  where reading is."
  [idxs]
  (doseq [k (:lit @state)] (some-> (get @words k) .-classList (.remove "lit")))
  (let [idxs (vec (filter #(< -1 % (count @words)) idxs))]
    (swap! state assoc :lit idxs :i (if (seq idxs) (first idxs) -1))
    (when-let [w (some->> (first idxs) (get @words))]
      (doseq [k idxs] (.add (.-classList (get @words k)) "lit"))
      (let [r (.getBoundingClientRect w)
            h (.-innerHeight js/window)]
        ;; THE WORD TRAVELS ONLY WHEN IT IS NOT ALREADY ON THE GLASS, as in
        ;; Mahodara, so a line being read is never pulled out from under the
        ;; eye. It comes back to the middle when it leaves the screen, above
        ;; the bar or below the foot.
        (when (or (< (.-top r) 90) (> (.-bottom r) (- h 100)))
          (.scrollBy js/window
                     (clj->js {:top (- (.-top r) (* 0.45 h))
                               :behavior (if (.-matches (js/matchMedia "(prefers-reduced-motion: reduce)"))
                                           "auto" "smooth")})))))))

(defn light! [i] (light-set! (if (neg? i) [] [i])))

(defn- breathe!
  "One soft blue breath on a word that was gone to, as Mahodara's cards
  rise once when they are found."
  [w]
  (.remove (.-classList w) "found")
  (.-offsetWidth w)
  (.add (.-classList w) "found")
  (js/setTimeout #(.remove (.-classList w) "found") 1200))

(defn- first-visible-word []
  (let [h (.-innerHeight js/window)]
    (or (first (keep-indexed (fn [i w] (when (> (.-top (.getBoundingClientRect w)) (* 0.18 h)) i)) @words))
        0)))

;; ---------------------------------------------------------------- word by word

(defn- weight [^string w]
  (+ 0.78 (* 0.045 (min 14 (count w)))
     (cond (re-find #"[.!?]['\")\]]*$" w) 0.95
           (re-find #"[,;:)]$" w) 0.4
           :else 0)))

(defonce mean-weight (atom 1))
(defonce units-of (atom []))   ; fixation units from reader.words/units

(defn current-wpm [] (js/parseInt (.-value (js/document.getElementById "pace")) 10))

(defn- ms-for
  "How long the words from a to b stay lit at the chosen pace. Longer
  words and the ends of clauses and sentences take longer, and over the
  article the mean is exactly the chosen words a minute."
  [a b]
  (* (/ 60000 (current-wpm))
     (/ (reduce + (map #(weight (.-textContent (get @words %))) (range a b))) @mean-weight)))

(defn- unit-at [i]
  (or (first (keep-indexed (fn [u [a b]] (when (and (<= a i) (< i b)) u)) @units-of)) 0))

(defn- step! []
  (let [u (inc (:u @state))]
    (if (>= u (count @units-of))
      (finish!)
      (let [[a b] (get @units-of u)]
        (swap! state assoc :u u)
        (light-set! (range a b))
        (swap! state assoc :timer (js/setTimeout step! (ms-for a b)))))))

;; ---------------------------------------------------------------- guide
;; GUIDE (the review, 2026-10-02). A soft band lies under the line being
;; read and moves on line by line at the chosen pace, the way a ruler is
;; held under a line of print. The whole line stays in view, so the eye can
;; still look ahead and back, which lighting single words takes away.

(defonce lines (atom []))

(defn- find-lines!
  "The lines of the article as they lie on the page now, from the words'
  own positions, each {:a first-word :b after-last :top :bottom}."
  []
  (let [y (.-scrollY js/window)]
    (reset! lines
            (reduce (fn [ls [i w]]
                      (let [r (.getBoundingClientRect w)
                            top (+ y (.-top r)) bottom (+ y (.-bottom r))
                            cur (peek ls)]
                        (if (and cur (< (js/Math.abs (- top (:top cur))) 4))
                          (conj (pop ls) (assoc cur :b (inc i) :bottom (max (:bottom cur) bottom)))
                          (conj ls {:a i :b (inc i) :top top :bottom bottom}))))
                    [] (map-indexed vector @words)))))

(defn- band []
  (or (js/document.getElementById "guide-band")
      (let [d (js/document.createElement "div")]
        (set! (.-id d) "guide-band")
        (.setAttribute d "aria-hidden" "true")
        (.appendChild js/document.body d)
        d)))

(defn- line-at [i]
  (or (first (keep-indexed (fn [k {:keys [a b]}] (when (and (<= a i) (< i b)) k)) @lines)) 0))

(defn- guide-step! []
  (let [k (inc (:line @state))]
    (if (>= k (count @lines))
      (do (set! (.. (band) -style -display) "none") (finish!))
      (let [{:keys [a b top bottom]} (get @lines k)
            col (.getBoundingClientRect (js/document.querySelector "article"))
            d (band)
            h (.-innerHeight js/window)
            pad 3]
        (swap! state assoc :line k :i a)
        (set! (.-cssText (.-style d))
              (str "display:block;top:" (- top pad) "px;height:" (+ (- bottom top) (* 2 pad))
                   "px;left:" (- (+ (.-scrollX js/window) (.-left col)) 10) "px;width:" (+ (.-width col) 20) "px"))
        (let [screen-top (- top (.-scrollY js/window))]
          (when (or (< screen-top 90) (> screen-top (- h 120)))
            (.scrollBy js/window (clj->js {:top (- screen-top (* 0.4 h))
                                           :behavior (if (.-matches (js/matchMedia "(prefers-reduced-motion: reduce)"))
                                                       "auto" "smooth")}))))
        (swap! state assoc :timer (js/setTimeout guide-step! (ms-for a b)))))))

;; ---------------------------------------------------------------- listen

(defn- audio-wpm [times]
  (let [d (- (second (last times)) (first (first times)))]
    (if (pos? d) (* 60 (/ (count times) d)) 150)))

(defn- show-rate!
  "While Listen plays, the label says the speech's own rate beside the
  words a minute (the review, 2026-10-02), so the reader sees what they
  set and what the ear is given."
  [r]
  (when-let [el (js/document.getElementById "pace-rate")]
    (set! (.-textContent el) (if r (str ", " (/ (js/Math.round (* r 10)) 10) "x") ""))))

(defn- apply-rate! []
  (when-let [a (:audio @state)]
    (let [r (clamp (/ (current-wpm) (audio-wpm (:times @state))) 0.5 3)]
      (set! (.-playbackRate a) r)
      (show-rate! (when (= :listen (:mode @state)) r)))))

;; THE WORD FOLLOWS THE SOUND BY ITS OWN CLOCK (2026-12-08). The lighting
;; first followed the audio once per painted frame. A page that paints no
;; frames, in a pane or tab out of view, or a window covered by another,
;; played the speech and lit nothing (measured in the built-in browser pane,
;; 0 frames in 1.5 seconds while timers ran 15 times). The lighting now
;; reads the audio's time, lights the word being said, and sets a timer for
;; the moment the next word begins at the present playback rate, so it runs
;; whether or not the page paints. Seeking, a change of rate, and the audio
;; starting or pausing set it again at once.

(defn- follow! []
  (when-let [t (:timer @state)] (js/clearTimeout t))
  (let [a (:audio @state)]
    (when (and a (= :listen (:mode @state)) (not (.-paused a)))
      (let [times (:times @state)
            t (.-currentTime a)
            i (timing/index-at times t)]
        (when (and (>= i 0) (not= i (:i @state))) (light! i))
        (swap! state assoc :timer
               (js/setTimeout follow! (timing/next-wait-ms times i t (.-playbackRate a))))))))

(defn- watch-audio!
  "Once per audio element, the events that move the sound's clock set the
  lighting again at once."
  [a]
  (when-not (.-readerWatched a)
    (set! (.-readerWatched a) true)
    (doseq [ev ["playing" "seeked" "ratechange"]]
      (.addEventListener a ev (fn [_] (follow!))))
    ;; if the speech stops with an error, the browser's own speech carries
    ;; on from the word that was lit
    (.addEventListener a "error"
                       (fn [_]
                         (when (= :listen (:mode @state))
                           (js/console.warn "reader: the speech stopped with error"
                                            (some-> (.-error a) .-code))
                           (browser-speak! (max 0 (:i @state))))))))

(defn- speech-ok? [data]
  (and data (= (.-count data) (count @words))
       (= (.-first data) (.-textContent (first @words)))
       (= (.-last data) (.-textContent (last @words)))))

(defn browser-speak! [from]
  ;; Speaks block by block with the browser's own speech, lighting words
  ;; from its boundary events. Used when no rendered speech exists.
  (let [ws @words
        blk (.closest (nth ws from) block-sel)
        upto (or (first (filter #(not= blk (.closest (nth ws %) block-sel)) (range from (count ws))))
                 (count ws))
        parts (map #(.-textContent (nth ws %)) (range from upto))
        starts (vec (reductions + 0 (map #(inc (count %)) parts)))
        u (js/SpeechSynthesisUtterance. (str/join " " parts))]
    (set! (.-lang u) "en-GB")
    (set! (.-rate u) (clamp (/ (current-wpm) 180) 0.5 2))
    (set! (.-onboundary u)
          (fn [e] (let [c (.-charIndex e)
                        k (dec (count (take-while #(<= % c) starts)))]
                    (light! (+ from (max 0 k))))))
    (set! (.-onend u)
          (fn [_] (when (= :listen (:mode @state))
                    (if (< upto (count ws)) (browser-speak! upto)
                        (finish!)))))
    (.speak js/speechSynthesis u)))

;; THE SPEECH IS FETCHED WHOLE, ONCE (2026-12-08). Played from its address,
;; the audio element asked the server for ranges as it went, and in the
;; built-in browser pane it made 64 range requests and stopped at 2.96
;; seconds with a network error (code 2) while the file was fully buffered
;; and the server answered every range correctly. The speech of one article
;; is about 1.4 MB, so it is fetched once as a whole file when Listen is
;; first pressed and played from memory, the same on every server.

(defonce speech-blob-url (atom nil))

(defn- speech-audio
  "A promise of [timing data, audio element] for this article's speech."
  [base]
  (if-let [a (:audio @state)]
    (-> (js/fetch (str base ".json")) (.then #(.json %)) (.then (fn [d] [d a])))
    (-> (js/Promise.all
         (clj->js [(-> (js/fetch (str base ".json")) (.then #(.json %)))
                   (-> (js/fetch (str base ".mp3"))
                       (.then (fn [r] (if (.-ok r) (.blob r) (throw (js/Error. (str "speech " (.-status r))))))))]))
        (.then (fn [[d blob]]
                 (let [u (js/URL.createObjectURL blob)]
                   (reset! speech-blob-url u)
                   [d (js/Audio. u)]))))))

(defn- listen! [from]
  (if-let [base (:audio page-meta)]
    (-> (speech-audio base)
        (.then (fn [[data a]]
                 (if (speech-ok? data)
                   (let [times (js->clj (.-times data))]
                     (swap! state assoc :audio a :times times)
                     (set! (.-onended a) (fn [_] (finish!)))
                     (watch-audio! a)
                     (apply-rate!)
                     (set! (.-currentTime a) (max 0 (- (first (nth times from)) 0.05)))
                     ;; the "playing" event starts the lighting. If the
                     ;; browser declines to play, the reader stops and says so.
                     (-> (.play a)
                         (.catch (fn [e]
                                   (js/console.warn "reader: the speech did not start," (str e))
                                   (stop!) (sync-buttons!)
                                   (note! "The speech did not start in this browser. Press Listen again, or use Words or Guide.")))))
                   (browser-speak! from))))
        (.catch (fn [e]
                  (js/console.warn "reader: rendered speech unavailable, using the browser's speech," (str e))
                  (browser-speak! from))))
    (browser-speak! from)))

;; ---------------------------------------------------------------- modes

;; THE PLACE REACHED BELONGS TO THE ARTICLE, as in Mahodara where only the
;; place reached is kept per session. Stopping, leaving the page, and every
;; fifteen seconds of reading keep it, and the next visit begins there.

(defn save-place! []
  (let [i (:i @state)]
    (when (>= i 0)
      (update-store! assoc-in [:places (keyword (:slug page-meta))] i))))

(defn stop! []
  (let [{:keys [timer audio]} @state]
    (when timer (js/clearTimeout timer))
    (when audio (.pause audio))
    (when (.-speechSynthesis js/window) (.cancel js/speechSynthesis))
    (swap! state assoc :mode nil :timer nil)
    (some-> (js/document.getElementById "guide-band") .-style (.setProperty "display" "none"))
    (show-rate! nil)
    (save-place!)
    (.remove (.-classList js/document.body) "reading")))

(defn sync-buttons! []
  (doseq [b (js/Array.from (js/document.querySelectorAll ".reader button[data-act]"))]
    (let [act (.getAttribute b "data-act")]
      (case act
        "drawer" nil
        (.setAttribute b "aria-pressed"
                       (str (case act
                              "listen" (= :listen (:mode @state))
                              "words" (= :words (:mode @state))
                              "guide" (= :guide (:mode @state))
                              false)))))))

;; READING PROFILES (the review, 2026-10-02). Standard, Spacious, Dyslexia
;; and Low vision, each a set of CSS values in reader.css under
;; [data-profile]. The first store's "Wider spacing" becomes Spacious.

(defn profile-of [store]
  (or (:profile store) (when (= "wide" (:spacing store)) "spacious") "standard"))

(defn apply-profile! [p]
  (if (= p "standard")
    (.removeAttribute js/document.documentElement "data-profile")
    (.setAttribute js/document.documentElement "data-profile" p))
  (doseq [b (js/Array.from (js/document.querySelectorAll "#profiles button"))]
    (.setAttribute b "aria-pressed" (str (= p (.getAttribute b "data-profile"))))))

(defn finish!
  "The end of the article. Nothing is lit and the kept place is let go,
  so the next visit begins at the top."
  []
  (light! -1)
  (swap! state assoc :mode nil)
  (update-store! update :places dissoc (keyword (:slug page-meta)))
  (.remove (.-classList js/document.body) "reading")
  (sync-buttons!))

(defn press!
  "THE PLAY BUTTON (Hanjo, for Mahodara). A circle before it is pressed.
  Pressed, it fills at once, and a moment later it is the pause button,
  with no animation between, so the press is seen and then the change."
  [b then]
  (.add (.-classList b) "pressing")
  (js/setTimeout (fn [] (.remove (.-classList b) "pressing") (then)) 140))

(defn start!
  ([mode] (start! mode (let [i (:i @state)]
                         (cond (>= i 0) i
                               (< (.-scrollY js/window) 200) 0
                               :else (first-visible-word)))))
  ([mode from]
   (stop!)
   (light-set! [])
   (doseq [p (js/Array.from (js/document.querySelectorAll ".w.place"))]
     (.remove (.-classList p) "place"))
   (swap! state assoc :mode mode :i (dec from))
   (.add (.-classList js/document.body) "reading")
   (case mode
     :words (do (swap! state assoc :u (dec (unit-at from))) (step!))
     :guide (do (find-lines!) (swap! state assoc :line (dec (line-at from))) (guide-step!))
     :listen (listen! from))
   (sync-buttons!)))

(defn toggle! [mode]
  (if (= mode (:mode @state)) (do (stop!) (sync-buttons!)) (start! mode)))

(defn- fact-id []
  (str (.now js/Date) "-" (.slice (.toString (js/Math.random) 36) 2 10)))

(defn add-fact!
  "Adds one fact to the record and keeps the store."
  [attr value]
  (update-store! update :facts (fnil conj [])
                 {:id (fact-id) :attr attr :slug (:slug article)
                  :inst (.now js/Date) :value value}))

(defn set-pace!
  "Sets this article's pace by hand. It is kept for this article, and
  articles of similar difficulty begin from it."
  [wpm]
  (let [wpm (clamp (js/Math.round wpm) min-wpm max-wpm)
        store (add-fact! :manual {:wpm wpm :sub (:sub article) :tags (:tags article)
                                       :effort (:effort article)})]
    (show-pace! wpm)
    (note! (explain [wpm :own] store))
    (apply-rate!)))

;; ---------------------------------------------------------------- measuring natural pace
;; PARAGRAPHS FINISHED OVER TIME READING. Once a second, while no mode
;; runs, the page is visible, and the person scrolled, moved or pressed a
;; key in the last 10 seconds, that second is counted as reading. A
;; paragraph or list item is finished when it has passed above a quarter
;; of the screen, and its words are counted then, once. When at least 60
;; words have been finished over at least 15 seconds of reading, words
;; over minutes becomes one :measured fact, kept only between 80 and 600
;; words a minute (faster is skimming or a jump, slower is a pause), and
;; the count starts again. The first such stretch on each page is not
;; kept, as it holds the time spent before the first paragraph was
;; finished. reader.pace takes the median of the latest 30.

(defonce measure (atom {:last-active 0 :ms 0 :words 0 :done #{} :warm false}))

(defn- paragraphs []
  (js/Array.from (js/document.querySelectorAll ".post-body p[data-w0], .post-body li[data-w0]")))

(defn- word-count [el] (.-length (.querySelectorAll el ".w")))

(defn- tick! []
  (let [{:keys [last-active ms words done] :as m} @measure
        now (.now js/Date)
        h (.-innerHeight js/window)]
    (when (and (nil? (:mode @state))
               (= "visible" (.-visibilityState js/document))
               (< (- now last-active) 10000))
      (let [finished (for [p (paragraphs)
                           :let [k (.getAttribute p "data-w0")]
                           :when (and (not (done k))
                                      (< (.-bottom (.getBoundingClientRect p)) (* 0.25 h)))]
                       [k (word-count p)])
            ms (+ ms 1000)
            words (+ words (reduce + 0 (map second finished)))
            done (into done (map first finished))
            wpm (/ words (/ ms 60000))]
        (cond
          ;; a jump down the page, not reading
          (> wpm 600) (reset! measure (assoc m :ms 0 :words 0 :done done))
          (and (>= words 60) (>= ms 15000))
          (do (reset! measure (assoc m :ms 0 :words 0 :done done :warm true))
              (when (and (:warm m) (>= wpm 80))
                (let [store (add-fact! :measured {:wpm (js/Math.round wpm) :effort (:effort article)})
                      [v why] (pace-for store)]
                  (when-not (= :own why)
                    (draw-choices! store)
                    (show-pace! v)
                    (note! (explain [v why] store))))))
          :else (reset! measure (assoc m :ms ms :words words :done done)))))))

;; ---------------------------------------------------------------- start

(defn- live-repl! []
  (set! (.-SCITTLE_NREPL_WEBSOCKET_PORT js/window) (or (.-READER_REPL_PORT js/window) 1340))
  (let [s (js/document.createElement "script")]
    (set! (.-src s) "assets/js/scittle.nrepl.js")
    (.appendChild js/document.body s)))

(defn init! []
  (when (and page-meta (not (.-READER_STARTED js/window)))
    (set! (.-READER_STARTED js/window) true)
    (let [n (wrap-words!)
          store (load-store)
          [wpm why] (pace-for store)
          bar (js/document.querySelector ".reader-in")
          pace (js/document.getElementById "pace")]
      (reset! units-of (wd/units (map #(.-textContent %) @words)
                                 (map #(.closest % block-sel) @words)))
      (reset! mean-weight (let [ws (map #(weight (.-textContent %)) @words)]
                            (if (seq ws) (/ (reduce + ws) (count ws)) 1)))
      (apply-profile! (profile-of store))
      (draw-choices! store)
      (show-pace! wpm)
      (note! (explain [wpm why] store))
      ;; the place this article was left at, shown with a quiet underline
      (when-let [place (get-in store [:places (keyword (:slug page-meta))])]
        (when (< 0 place n)
          (swap! state assoc :i place)
          (.add (.-classList (nth @words place)) "place")
          (note! (str (explain [wpm why] store) " Reading continues where you left it."))))
      (.addEventListener pace "input"
                         (fn [_] (show-pace! (.-value pace)) (apply-rate!)))
      (.addEventListener pace "change" (fn [_] (set-pace! (js/parseInt (.-value pace) 10))))
      (.addEventListener bar "click"
                         (fn [e]
                           (if-let [c (.closest (.-target e) "#pace-choices button")]
                             (set-pace! (js/parseInt (.getAttribute c "data-wpm") 10))
                             (if-let [pb (.closest (.-target e) "#profiles button")]
                               (let [p (.getAttribute pb "data-profile")]
                                 (apply-profile! p)
                                 (update-store! assoc :profile p))
                             (when-let [b (.closest (.-target e) "button[data-act]")]
                               (case (.getAttribute b "data-act")
                                 "listen" (if (= :listen (:mode @state))
                                            (do (stop!) (sync-buttons!))
                                            (press! b #(start! :listen)))
                                 "words" (toggle! :words)
                                 "guide" (toggle! :guide)
                                 "drawer" (let [d (js/document.getElementById "reader-drawer")
                                                open? (.hasAttribute d "hidden")]
                                            (if open? (.removeAttribute d "hidden") (.setAttribute d "hidden" ""))
                                            (.setAttribute b "aria-expanded" (str open?)))
                                 nil))))))
      ;; A PRESSED WORD IS GONE TO (Hanjo, for Mahodara, "I just want to go
      ;; to it"). While reading, the reading moves there. Otherwise it
      ;; becomes the place the next reading begins, unless the press was
      ;; on a link or was choosing text.
      (.addEventListener js/document "click"
                         (fn [e]
                           (when-let [w (.closest (.-target e) ".w")]
                             (let [i (js/parseInt (.getAttribute w "data-i") 10)
                                   choosing? (not (str/blank? (str (.getSelection js/window))))]
                               (cond
                                 (:mode @state) (do (start! (:mode @state) i) (breathe! w))
                                 (or choosing? (.closest w "a")) nil
                                 :else (do (doseq [p (js/Array.from (js/document.querySelectorAll ".w.place"))]
                                             (.remove (.-classList p) "place"))
                                           (swap! state assoc :i i)
                                           (.add (.-classList w) "place")
                                           (breathe! w)
                                           (save-place!)))))))
      (.addEventListener js/window "pagehide" (fn [_] (save-place!)))
      (js/setInterval #(when (:mode @state) (save-place!)) 15000)
      (.addEventListener js/document "keydown"
                         (fn [e] (swap! measure assoc :last-active (.now js/Date))
                           (when (and (= "Escape" (.-key e)) (:mode @state)) (stop!) (sync-buttons!))))
      (doseq [ev ["scroll" "wheel" "touchmove" "mousemove"]]
        (.addEventListener js/window ev (fn [_] (swap! measure assoc :last-active (.now js/Date)))
                           (clj->js {:passive true})))
      (js/setInterval tick! 1000)
      (pull-from-account!
       (fn [store]
         (let [[v why] (pace-for store)]
           (draw-choices! store)
           (show-pace! v)
           (note! (str (explain [v why] store) " Kept with your account."))
           (apply-profile! (profile-of store))
           (sync-buttons!))))
      (sync-buttons!)
      (.removeAttribute bar "hidden")
      (when (str/includes? (.-search js/location) "repl") (live-repl!))
      (js/console.log (str "reader: " n " words, pace " wpm " (" (name why) ")")))))

(init!)
