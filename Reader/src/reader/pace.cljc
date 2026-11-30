(ns reader.pace
  "A reader's pace, kept as a record of facts and worked out from them,
  the same way in the page and anywhere else these facts are read.

  A fact is {:id \"...\" :attr :manual or :measured
             :slug \"article\" :inst <ms since 1970> :value {...}}
    :manual    {:wpm 311 :sub \"Agent Engineering\" :tags [...] :effort 1.08}
                    set by hand on an article, which always wins there
    :measured  {:wpm 252 :effort 1.08}
                    words of paragraphs finished over seconds spent reading

  Effort is an article's difficulty raised to 0.8, worked out by the build
  (reader.build/difficulties), 1.0 for the median article on the site. A
  harder article is read more slowly, so a measured pace times its effort
  is the reader's pace on a median article, and that divided by another
  article's effort is where that article begins.

  Two records join by taking every fact either has, once by :id, so the
  browser's record and the account's can be joined in any order, any
  number of times, with the same result.")

(def default-wpm 238)   ; average silent reading of English non-fiction
(def min-wpm 100)
(def max-wpm 600)

(defn clamp [x lo hi] (max lo (min hi x)))
(defn- abs* [x] (if (neg? x) (- x) x))
(defn- round* [x] #?(:clj (Math/round (double x)) :cljs (js/Math.round x)))

;; ---------------------------------------------------------------- the record

(defn join
  "Every fact of both records, once each, oldest first."
  [a b]
  (->> (concat a b)
       (reduce (fn [m f] (if (contains? m (:id f)) m (assoc m (:id f) f))) {})
       vals
       (sort-by :inst)
       vec))

(defn compact
  "What the browser keeps. Every article's latest hand-set pace and the
  latest 60 measurements. The account may keep everything."
  [facts]
  (let [manual (->> facts (filter #(= :manual (:attr %)))
                    (group-by :slug) vals (map #(last (sort-by :inst %))))
        measured (->> facts (filter #(= :measured (:attr %)))
                      (sort-by :inst) (take-last 60))]
    (vec (sort-by :inst (concat manual measured)))))

;; ---------------------------------------------------------------- the projection

(defn- median [xs]
  (let [v (vec (sort xs)) n (count v)]
    (when (pos? n)
      (if (odd? n) (v (quot n 2)) (/ (+ (v (dec (quot n 2))) (v (quot n 2))) 2)))))

(defn natural
  "The reader's pace on a median article, the median of the latest 30
  measurements once there are 3, before that the pace carried over from
  the first store if there is one, else nil."
  [facts]
  (let [all (->> facts (filter #(= :measured (:attr %))) (sort-by :inst))
        ms (take-last 30 (remove #(get-in % [:value :seed]) all))
        seed (last (filter #(get-in % [:value :seed]) all))
        at-median #(* (get-in % [:value :wpm]) (or (get-in % [:value :effort]) 1))]
    (cond (>= (count ms) 3) (median (map at-median ms))
          seed (at-median seed))))

(defn similarity
  "How alike two articles are for reading. 0.7 from how close their
  difficulty is (no credit beyond half a point apart), 0.3 from the same
  subcategory and shared tags."
  [a b]
  (let [ea (or (:effort a) 1) eb (or (:effort b) 1)
        close (max 0 (- 1 (/ (abs* (- ea eb)) 0.5)))
        ta (set (:tags a)) tb (set (:tags b))
        u (count (into ta tb))
        tags (if (zero? u) 0 (/ (count (filter ta tb)) u))]
    (+ (* 0.7 close)
       (* 0.3 (+ (* 0.5 (if (= (:sub a) (:sub b)) 1 0)) (* 0.5 tags))))))

(defn current
  "Where this article begins, as [wpm reason], reason one of :own
  :similar :measured :default. `article` is {:slug :sub :tags :effort}."
  [facts article]
  (let [base (or (natural facts) default-wpm)
        effort (or (:effort article) 1)
        manual (->> facts (filter #(= :manual (:attr %)))
                    (group-by :slug)
                    (map (fn [[s fs]] [s (last (sort-by :inst fs))]))
                    (into {}))
        own (get manual (:slug article))]
    (if own
      [(get-in own [:value :wpm]) :own]
      (let [near (for [[s f] manual
                       :let [v (:value f)
                             sim (similarity v article)
                             ;; how far this reader set that article from
                             ;; where it would have begun
                             ratio (/ (:wpm v) (/ base (or (:effort v) 1)))]
                       :when (>= sim 0.5)]
                   [sim ratio])
            w (reduce + (map first near))]
        (if (pos? w)
          [(round* (clamp (* (/ base effort) (/ (reduce + (map (fn [[s r]] (* s r)) near)) w))
                          min-wpm max-wpm))
           :similar]
          [(round* (clamp (/ base effort) min-wpm max-wpm))
           (if (natural facts) :measured :default)])))))

(defn choices
  "Five paces around where this article begins on its own merits, the
  reader's natural pace adjusted for this article."
  [facts article]
  (let [base (/ (or (natural facts) default-wpm) (or (:effort article) 1))]
    (vec (distinct (map #(round* (clamp (* base %) min-wpm max-wpm)) [0.75 1 1.25 1.5 2])))))

(defn natural-here
  "The middle choice, this reader's natural pace on this article."
  [facts article]
  (round* (clamp (/ (or (natural facts) default-wpm) (or (:effort article) 1)) min-wpm max-wpm)))

;; ---------------------------------------------------------------- from the first store

(defn from-v1
  "Facts from the browser store as it was before the record (dta-reader-v1),
  so nobody's settings are lost."
  [{:keys [base articles t]}]
  (vec (concat
        (when base
          [{:id "v1-base" :attr :measured :slug nil :inst (or t 0)
            :value {:wpm base :effort 1 :seed true}}])
        (for [[slug a] articles]
          {:id (str "v1-" (name slug)) :attr :manual :slug (name slug)
           :inst (or (:t a) t 0)
           :value {:wpm (:wpm a) :sub (:sub a) :tags (:tags a) :effort 1}}))))
