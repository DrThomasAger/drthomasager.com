(ns avatar
  "(: The Prompt Doctor on the page, speaking with the post and fun to play with (:

  Hanjo, 2026-10-06, verbatim, \"we always need the talking head with synced
  lips and aeshtetics\" and \"he must be on the wesite and the video and
  extremely fun to play with and animated stylistically\".

  A post asks for him with avatar: prompt-doctor in its front matter. The
  build adds the #pd element, copies Rhubarb's mouth cues for the post's
  narration to audio/<slug>.cues.json, and loads this file with Scittle after
  reader.cljs.

  He speaks whenever the post's narration plays, the reader's Listen or the
  video at the top, both the same narration, so one set of cues serves both.
  Every media element that plays on the page is noticed, and on each frame
  the playing one's time picks his mouth from the cues and his words from the
  reader's word times.

  Play with him. Press him and he bounces, throws Smile faces and says a line
  of the post. Press twice quickly and he spins. Drag him anywhere and he
  stays there. He leans towards the pointer, and when left alone he waves
  now and then. With reduced motion asked for, he only speaks.
  :) thank you :)"
  (:require [clojure.string :as str]))

(def root (js/document.getElementById "pd"))
(def meta-data (some-> (js/document.getElementById "reader-meta") .-textContent js/JSON.parse))
(def base (some-> meta-data .-audio))
(def reduced? (.-matches (js/matchMedia "(prefers-reduced-motion: reduce)")))
(def store-key "dta-prompt-doctor-v1")

(defonce st (atom {:cues #js [] :starts #js [] :times #js [] :shape "X" :said nil
                   :own nil :until nil :line 0 :last-play 0 :last-active (js/Date.now)}))

;; ---------------------------------------------------------------- what is playing

(defonce playing (atom #{}))

(defn- watch-media!
  "Every audio or video element that plays on the page is remembered, the
  reader's Listen audio as well, which is never put in the page."
  []
  (let [proto (.-prototype js/HTMLMediaElement)
        play (.-play proto)]
    (when-not (.-pdWatched proto)
      (set! (.-pdWatched proto) true)
      (set! (.-play proto)
            (fn [& args]
              (this-as m
                (swap! playing conj m)
                (.apply play m (clj->js args))))))))

(defn- narration? [m]
  (let [src (str (.-currentSrc m) (.-src m))]
    (or (.contains (.-classList m) "post-video")
        (and base (str/includes? src (str/replace base #"^audio/" ""))))))

(defn active-media
  "His own line while it plays, otherwise whichever narration is playing.
  His own line is let go the moment it pauses or another narration starts."
  []
  (let [own (:own @st)
        other (first (filter #(and (not= % own) (narration? %) (not (.-paused %)) (not (.-ended %))) @playing))]
    (when (and own (or (.-paused own) (.-ended own) other))
      (when-not (.-paused own) (.pause own))
      (swap! st assoc :own nil :until nil))
    (or (:own @st) other)))

;; ---------------------------------------------------------------- the cues and the words

(defn- search
  "Index of the last start at or before t in a sorted array."
  [^js arr t]
  (loop [lo 0 hi (dec (.-length arr))]
    (if (> lo hi) (max 0 hi)
        (let [mid (quot (+ lo hi) 2)]
          (if (<= (aget arr mid) t) (recur (inc mid) hi) (recur lo (dec mid)))))))

(defn shape-at [t]
  (let [{:keys [cues starts]} @st]
    (if (zero? (.-length cues)) "X"
        (let [c (aget cues (search starts t))]
          (if (< t (aget c 1)) (aget c 2) "X")))))

(defn word-index [t]
  (let [times (:times @st)]
    (when (pos? (.-length times))
      (loop [lo 0 hi (dec (.-length times))]
        (if (> lo hi) (max 0 hi)
            (let [mid (quot (+ lo hi) 2)]
              (if (<= (aget (aget times mid) 0) t) (recur (inc mid) hi) (recur lo (dec mid)))))))))

(defn word-text [i]
  (some-> (js/document.querySelector (str ".w[data-i=\"" i "\"]")) .-textContent))

;; ---------------------------------------------------------------- drawing him

(def mouths (into {} (for [img (array-seq (.querySelectorAll root ".pd-m"))]
                       [(.getAttribute img "data-shape") img])))

(defn show-shape! [s]
  (when (not= s (:shape @st))
    (some-> (mouths (:shape @st)) .-classList (.remove "on"))
    (some-> (mouths s) .-classList (.add "on"))
    (swap! st assoc :shape s)))

(def bubble (.querySelector root ".pd-bubble"))

(defn say-words! [i]
  (when (and i (not= i (:said @st)))
    (swap! st assoc :said i)
    ;; from the start of the sentence being said, at most twelve words back
    (let [from (loop [j i n 0]
                 (if (or (zero? j) (>= n 11)
                         (re-find #"[.?!][\"'”’)\]]*$" (str (word-text (dec j)))))
                   j (recur (dec j) (inc n))))
          ws (keep word-text (range from (inc i)))]
      (set! (.-textContent bubble) (str/join " " ws)))))

;; ---------------------------------------------------------------- one fluid motion
;; Everything that moves him is computed here once a frame and written as one
;; transform, so nothing competes. Sway and breath are overlapping slow waves,
;; the lean follows the pointer through a spring, and while he speaks a small
;; nod follows how open his mouth is, smoothed so it never jumps.

(declare tilt)

(def mo #js {:lx 0 :ly 0 :tx 0 :ty 0 :open 0 :nod 0 :prev nil})

(def openness {"X" 0 "A" 0.05 "B" 0.3 "C" 0.6 "D" 1 "E" 0.65 "F" 0.4 "G" 0.3 "H" 0.6})

(defn- ease [x target k dt] (+ x (* (- target x) (- 1 (js/Math.exp (- (* k dt)))))))

(defn move! [now]
  (let [prev (or (.-prev mo) now)
        dt (min 0.05 (/ (- now prev) 1000))
        t (/ now 1000)
        tau (* 2 js/Math.PI)]
    (set! (.-prev mo) now)
    (set! (.-lx mo) (ease (.-lx mo) (.-tx mo) 6 dt))
    (set! (.-ly mo) (ease (.-ly mo) (.-ty mo) 6 dt))
    (set! (.-open mo) (ease (.-open mo) (get openness (:shape @st) 0) 14 dt))
    (set! (.-nod mo) (ease (.-nod mo) (.-open mo) 5 dt))
    (when-not reduced?
      (let [sway (+ (* 1.3 (js/Math.sin (/ (* tau t) 5.3))) (* 0.45 (js/Math.sin (+ 1.1 (/ (* tau t) 2.3)))))
            bob (+ (* 2.6 (js/Math.sin (/ (* tau t) 3.4))) (* 0.8 (js/Math.sin (+ 0.6 (/ (* tau t) 1.7)))))
            breathe (+ 1 (* 0.009 (js/Math.sin (/ (* tau t) 3.4))))
            nod (* 3.2 (.-nod mo))
            lx (.-lx mo) ly (.-ly mo)]
        (set! (.. tilt -style -transform)
              (str "translateY(" (- bob nod) "px) rotate(" (+ sway (* 4 lx)) "deg) rotateY(" (* 22 lx) "deg) rotateX("
                   (- (* -14 ly) (* 2.5 (.-nod mo))) "deg) scale(" breathe ")"))))))

(defn tick! [now]
  (move! now)
  (let [m (active-media)]
    (if m
      (let [t (.-currentTime m)]
        (when-let [u (:until @st)]
          (when (and (= m (:own @st)) (>= t u))
            (.pause m) (swap! st assoc :own nil :until nil)))
        (show-shape! (shape-at t))
        (say-words! (word-index t))
        (.add (.-classList root) "talking")
        (swap! st assoc :last-active (js/Date.now)))
      (do (show-shape! "X")
          (.remove (.-classList root) "talking")
          (swap! st assoc :said nil))))
  (js/requestAnimationFrame tick!))

;; ---------------------------------------------------------------- his lines

(def lines
  ["Here is the good news, and it is the heart of this post."
   "You may already be doing it."
   "In the seen will be merely the seen."
   "Contemplation does not stop when the session stops."
   "It is the straightforward mind, and it goes wherever you go."
   "The looking is yours."
   "May this benefit all beings."])

;; letters of Latin, Latin-1 and Latin Extended (ā ṭ ṅ), since a page regex has no \p{L}
(defn- norm [s] (str/lower-case (str/replace (str s) #"[^A-Za-z0-9À-ɏḀ-ỿ]" "")))

(defonce spans (atom nil))

(defn- page-words []
  (or @spans
      (reset! spans (mapv #(norm (.-textContent %)) (array-seq (js/document.querySelectorAll ".w[data-i]"))))))

(defn find-line
  "[start end] in seconds of a line of the post in the narration."
  [line]
  (let [ws (page-words) p (mapv norm (str/split line #"\s+")) n (count p) times (:times @st)]
    (when-let [i (first (for [i (range (inc (- (count ws) n))) :when (= (subvec ws i (+ i n)) p)] i))]
      [(aget (aget times i) 0) (aget (aget times (+ i n -1)) 1)])))

(defn say-line! [line]
  (when-let [[a b] (and base (find-line line))]
    (let [m (or (:own-el @st) (let [x (js/Audio. (str base ".mp3"))] (swap! st assoc :own-el x) x))]
      (doseq [x @playing] (when (and (not= x m) (not (.-paused x))) (.pause x)))
      (set! (.-currentTime m) a)
      (swap! st assoc :own m :until (+ b 0.12))
      (.play m))))

(defn next-line! []
  (let [i (:line @st)]
    (swap! st update :line #(mod (inc %) (count lines)))
    (say-line! (nth lines i))))

;; ---------------------------------------------------------------- play

(def fig (.querySelector root ".pd-fig"))
(def tilt (.querySelector root ".pd-tilt"))
(def fx (.querySelector root ".pd-fx"))

(defn- once-class! [el cls ms]
  (.remove (.-classList el) cls)
  (.-offsetWidth el)
  (.add (.-classList el) cls)
  (js/setTimeout #(.remove (.-classList el) cls) ms))

(def faces ["(:" ":)" "(-:" ":-)" "☸" "✦" "✧" "(: :)"])

(defn sparkle! [n]
  (when-not reduced?
    (dotimes [_ n]
      (let [s (js/document.createElement "span")
            a (* 2 js/Math.PI (js/Math.random))
            d (+ 60 (* 70 (js/Math.random)))]
        (set! (.-className s) "pd-spark")
        (set! (.-textContent s) (rand-nth faces))
        (.setProperty (.-style s) "--dx" (str (* d (js/Math.cos a)) "px"))
        (.setProperty (.-style s) "--dy" (str (- (* d (js/Math.sin a)) 40) "px"))
        (.setProperty (.-style s) "--r" (str (- (* 80 (js/Math.random)) 40) "deg"))
        (.appendChild fx s)
        (js/setTimeout #(.remove s) 1100)))))

(defn poke! []
  (once-class! fig "boing" 650)
  (sparkle! 9)
  (next-line!))

(defn spin! []
  (once-class! fig "spin" 900)
  (sparkle! 16)
  (say-line! "May this benefit all beings."))

(defn lean!
  "Where the pointer is sets where he wants to lean. move! takes him there
  through a spring."
  [e]
  (let [r (.getBoundingClientRect root)
        cx (+ (.-left r) (/ (.-width r) 2)) cy (+ (.-top r) (/ (.-height r) 2))]
    (set! (.-tx mo) (max -0.6 (min 0.6 (/ (- (.-clientX e) cx) (.-innerWidth js/window)))))
    (set! (.-ty mo) (max -0.6 (min 0.6 (/ (- (.-clientY e) cy) (.-innerHeight js/window)))))))

(defn- save-place! [x y]
  (try (.setItem js/localStorage store-key (js/JSON.stringify #js {:x x :y y})) (catch :default _ nil)))

(defn- place! [x y]
  (let [w (.-offsetWidth root) h (.-offsetHeight root)
        x (max 4 (min x (- (.-innerWidth js/window) w 4)))
        y (max 4 (min y (- (.-innerHeight js/window) h 4)))]
    (set! (.. root -style -left) (str x "px"))
    (set! (.. root -style -top) (str y "px"))
    (set! (.. root -style -right) "auto")
    (set! (.. root -style -bottom) "auto")
    [x y]))

(defn wire! []
  (let [drag (atom nil) last-up (atom 0)]
    (.addEventListener root "pointerdown"
                       (fn [e]
                         (.preventDefault e)
                         (.setPointerCapture root (.-pointerId e))
                         (let [r (.getBoundingClientRect root)]
                           (reset! drag {:x0 (.-clientX e) :y0 (.-clientY e) :l (.-left r) :t (.-top r) :moved false}))))
    (.addEventListener root "pointermove"
                       (fn [e]
                         (when-let [{:keys [x0 y0 l t moved]} @drag]
                           (let [dx (- (.-clientX e) x0) dy (- (.-clientY e) y0)]
                             (when (or moved (> (+ (* dx dx) (* dy dy)) 36))
                               (swap! drag assoc :moved true)
                               (.add (.-classList root) "dragging")
                               (place! (+ l dx) (+ t dy)))))))
    (.addEventListener root "pointerup"
                       (fn [_]
                         (let [{:keys [moved]} @drag]
                           (reset! drag nil)
                           (.remove (.-classList root) "dragging")
                           (if moved
                             (let [r (.getBoundingClientRect root)] (save-place! (.-left r) (.-top r)) (once-class! fig "boing" 650))
                             (let [now (js/Date.now)]
                               (if (< (- now @last-up) 320) (spin!) (poke!))
                               (reset! last-up now))))))
    (.addEventListener root "keydown"
                       (fn [e] (when (#{"Enter" " "} (.-key e)) (.preventDefault e) (poke!))))
    (.addEventListener js/window "pointermove" lean! #js {:passive true})
    (.addEventListener js/window "resize"
                       (fn [_] (when (seq (.. root -style -left))
                                 (place! (js/parseFloat (.. root -style -left)) (js/parseFloat (.. root -style -top))))))
    ;; left alone a while, he waves
    (js/setInterval (fn []
                      (when (and (not reduced?) (not (active-media))
                                 (> (- (js/Date.now) (:last-active @st)) 18000))
                        (swap! st assoc :last-active (js/Date.now))
                        (once-class! fig "wave" 1300)
                        (sparkle! 4)))
                    4000)))

(defn load! []
  (try
    (when-let [p (some-> (.getItem js/localStorage store-key) js/JSON.parse)]
      (place! (.-x p) (.-y p)))
    (catch :default _ nil))
  (when base
    (-> (js/fetch (str base ".cues.json")) (.then #(.json %))
        (.then (fn [cs]
                 (swap! st assoc :cues cs :starts (.map cs (fn [c] (aget c 0)))))))
    (-> (js/fetch (str base ".json")) (.then #(.json %))
        (.then (fn [d] (swap! st assoc :times (.-times d)))))))

(watch-media!)
(wire!)
(load!)
(.add (.-classList root) "ready")
(js/requestAnimationFrame tick!)
