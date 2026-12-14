(ns measure
  "Stage three of C-explain, the three tests, through Playwright for Java, fitted from
   D:\\Claude\\Projects\\SmileScape\\post\\measure.clj and driven by tests.edn. For each diagram, B is drawn as
   it is, A-all with every instruction under test taken out, and one A for each instruction taken out alone, so
   every instruction has numbers of its own. Each is measured inside the page by metrics.js. B and A-all are
   screenshot at 1440 and 390 in light and night and laid side by side. Numbers go to results.edn and results.md.

   Headful, one browser, its window opened at x -4000, left of every screen.

   Run from this folder with
     clojure -Sdeps \"{:paths [\\\".\\\"]}\" -J-Xmx512m -M:playwright -m measure [key ...]"
  (:require [clojure.edn :as edn]
            [clojure.java.io :as io]
            [clojure.pprint :as pp]
            [clojure.string :as str])
  (:import [com.microsoft.playwright Playwright BrowserType$LaunchOptions Browser$NewContextOptions
            Page$ScreenshotOptions Page$WaitForFunctionOptions Page$AddScriptTagOptions]
           [java.nio.file Paths]))

(def here (.getCanonicalPath (io/file ".")))
(def shots (io/file here "shots" "tests"))
(def metrics (slurp (io/file here "metrics.js")))
(def plan (edn/read-string (slurp (io/file here "tests.edn"))))

(defn url [k theme without shot]
  (str (.toURI (io/file here "index.html")) "?only=" k "&theme=" theme
       "&without=" (str/join "," without) (when shot "&shot")))

(defn ->clj [x]
  (cond (instance? java.util.Map x) (into (sorted-map) (for [[k v] x] [(keyword k) (->clj v)]))
        (instance? java.util.List x) (mapv ->clj x)
        (instance? Double x) (let [d (double x)] (if (== d (Math/rint d)) (long d) d))
        :else x))

(defn open [browser w h u]
  (let [ctx (.newContext browser (doto (Browser$NewContextOptions.) (.setViewportSize (int w) (int h))
                                   (.setDeviceScaleFactor 2.0) (.setTimezoneId (:timezone plan))))
        page (.newPage ctx)]
    (.navigate page u)
    (.waitForFunction page "document.querySelector('.slot svg, .slot canvas')" nil (doto (Page$WaitForFunctionOptions.) (.setTimeout 20000.0)))
    (.evaluate page "document.fonts.ready")
    (.waitForTimeout page 400.0)
    (.addScriptTag page (doto (Page$AddScriptTagOptions.) (.setContent metrics)))
    [ctx page]))

(defn ev [page js & [arg]] (->clj (if arg (.evaluate page js arg) (.evaluate page js))))

;; each measure named in tests.edn, as the call that answers it inside the page
(def calls
  {:labels "Measure.labels()" :weight "Measure.weight()" :draw "k => Measure.firstDraw(k)"
   :pixels "Measure.pixels()" :axis "Measure.axis()" :grid "Measure.grid()"})

(defn measure-one [browser {:keys [k measures]} without]
  (let [want (set measures)
        [ctx page] (open browser 1440 1000 (url k "light" without true))
        m (into {} (for [mk measures :let [js (calls mk)] :when js]
                     (if (= mk :draw) (ev page js k) (ev page js))))
        m (cond-> m (want :contrast) (assoc :contrast-light (ev page "Measure.contrast()")))]
    (.close ctx)
    (let [m (if (want :labels)
              (let [[ctx page] (open browser 390 844 (url k "light" without true))]
                (try (assoc m :labels-390 (ev page "Measure.labels()")) (finally (.close ctx))))
              m)
          m (if (want :contrast)
              (let [[ctx page] (open browser 1440 1000 (url k "night" without true))]
                (try (assoc m :contrast-night (ev page "Measure.contrast()")) (finally (.close ctx))))
              m)]
      (if (want :motion)
        ;; the moving diagram is watched for one whole cycle of its three states, 13.2 s, then 4 s of frames are counted
        (let [[ctx page] (open browser 1440 1000 (url k "light" without false))]
          (try (let [motion (ev page "Measure.motion(4000)")
                     _ (.waitForTimeout page 10000.0)
                     walk (ev page "Measure.walk()")
                     ;; and how much of the drawing a phone's width shows
                     [ctx2 page2] (open browser 390 844 (url k "light" without true))]
                 (try (assoc m :motion motion :walk walk :shown-390 (ev page2 "Measure.shown()")) (finally (.close ctx2))))
               (finally (.close ctx))))
        m))))

(defn shot [page file]
  (.screenshot page (doto (Page$ScreenshotOptions.) (.setPath (Paths/get (str file) (into-array String []))) (.setFullPage true)))
  (str file))

(defn shoot-pair [browser k without]
  (vec (for [[w h] [[1440 1000] [390 900]] theme ["light" "night"] [tag wo] [["A" without] ["B" []]]]
         (let [[ctx page] (open browser w h (url k theme wo true))
               f (io/file shots (str k "-" tag "-" w "-" theme ".png"))]
           (shot page f)
           (.close ctx)
           {:tag tag :w w :theme theme :file (str f)}))))

(defn side-by-side [browser k title files]
  (let [rows (for [w [1440 390] theme ["light" "night"]]
               (let [pick #(:file (first (filter (fn [f] (and (= (:tag f) %) (= (:w f) w) (= (:theme f) theme))) files)))]
                 (str "<tr><td><img src=\"" (.toURI (io/file (pick "A"))) "\"></td><td><img src=\"" (.toURI (io/file (pick "B"))) "\"></td></tr>")))
        html (io/file shots (str k "-compare.html"))]
    (spit html (str "<!doctype html><style>body{margin:0;font:16px sans-serif;background:#ddd}td{vertical-align:top;padding:6px;width:50%}img{width:100%;display:block}th{padding:8px}</style>"
                    "<table><tr><th>A, without " title "</th><th>B, as drawn</th></tr>" (str/join rows) "</table>"))
    (let [ctx (.newContext browser (doto (Browser$NewContextOptions.) (.setViewportSize 1600 1000)))
          page (.newPage ctx)]
      (.navigate page (str (.toURI html)))
      (.waitForTimeout page 800.0)
      (let [f (shot page (io/file shots (str k "-compare.png")))] (.close ctx) f))))

;; the numbers worth a line in results.md, flattened from one measurement
(defn flat [m]
  (into (sorted-map)
        (for [[k v] m, [k2 v2] (if (map? v) (map (fn [[a b]] [(keyword (str (name k) "." (name a))) b]) v) [[k v]])]
          [k2 v2])))

(defn md [results]
  (str "# Stage three results\n\nMeasured " (str (java.time.OffsetDateTime/now)) " in a headful Chromium at two device pixels a CSS pixel, set to " (:timezone plan) ".\n\n"
       (str/join
        (for [{:keys [k test kind B A-all A instructions]} results]
          (let [cols (concat [["B" B] ["A-all" A-all]] (map (fn [[i m]] [(str "A-" i) m]) A))
                ks (sort (set (mapcat (comp keys flat second) cols)))]
            (str "## " test ", " k ", " kind "\n\n"
                 (str/join (for [[i s] instructions] (str "- " i ", " s "\n"))) "\n"
                 "| measure | " (str/join " | " (map first cols)) " |\n|---|"
                 (str/join (repeat (count cols) "---|")) "\n"
                 (str/join (for [mk ks] (str "| " (subs (str mk) 1) " | " (str/join " | " (map #(str (get (flat (second %)) mk "")) cols)) " |\n")))
                 "\n"))))))

(defn -main [& only]
  (.mkdirs shots)
  (with-open [pw (Playwright/create)]
    (let [browser (.launch (.chromium pw) (doto (BrowserType$LaunchOptions.) (.setHeadless false) (.setArgs ["--window-position=-4000,0" "--window-size=1440,1000"])))
          ds (filter #(or (empty? only) (some #{(:k %)} only)) (:diagrams plan))
          results (vec (for [{:keys [k instructions] :as d} ds]
                         (let [all (vec (keys instructions))
                               b (measure-one browser d [])
                               a-all (measure-one browser d all)
                               singles (into (sorted-map) (for [i all] [i (measure-one browser d [i])]))
                               files (shoot-pair browser k all)
                               cmp (side-by-side browser k (str/join ", " (vals instructions)) files)]
                           (println k "measured as B, A-all and" (count singles) "single A")
                           (assoc (select-keys d [:k :test :kind :instructions]) :B b :A-all a-all :A singles :compare cmp))))]
      (with-open [w (io/writer (io/file here "results.edn"))]
        (binding [*out* w] (pp/pprint {:measured-at (str (java.time.OffsetDateTime/now)) :timezone (:timezone plan) :tests results})))
      (spit (io/file here "results.md") (md results))
      (println "written results.edn and results.md")
      (.close browser))))
