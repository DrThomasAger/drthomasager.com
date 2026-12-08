(ns reader.timing
  "Which spoken word is being said, and when the next one begins, from
  the word times rendered with the speech. Loaded by the page through
  Scittle and tested in Babashka, so the lighting in Listen is checked
  without a browser.

  times is a vector of [start end] in seconds, one per page word, in
  order, as written by reader.build/render-audio!.")

(def min-wait-ms 15)
(def max-wait-ms 250)

(defn- clamp [x lo hi] (max lo (min hi x)))

(defn- round* [x] #?(:clj (Math/round (double x)) :cljs (js/Math.round x)))

(defn index-at
  "The last word whose start is at or before audio time t, or -1 before
  the first word."
  [times t]
  (loop [lo 0 hi (dec (count times)) best -1]
    (if (> lo hi)
      best
      (let [mid (quot (+ lo hi) 2)]
        (if (<= (first (nth times mid)) t)
          (recur (inc mid) hi mid)
          (recur lo (dec mid) best))))))

(defn next-wait-ms
  "Whole milliseconds from audio time t until the word after i begins, at
  the playback rate, kept between 15 and 250, so a seek or a long pause
  is read again within a quarter of a second."
  [times i t rate]
  (let [nxt (when (< (inc i) (count times)) (first (nth times (inc i))))]
    (clamp (if nxt (round* (* 1000 (/ (- nxt t) (max 0.1 rate)))) max-wait-ms)
           min-wait-ms max-wait-ms)))
