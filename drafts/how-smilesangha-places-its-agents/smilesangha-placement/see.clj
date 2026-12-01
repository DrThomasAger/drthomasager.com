(ns see
  "Stage two of C-explain. Each diagram alone at 1440 and 390 wide, light and night, in a headful Chromium
   whose window opens at x -4000, left of every screen, so nothing appears over the desktop.
   Fitted from D:\\Claude\\Projects\\SmileScape\\post\\see_page.clj.
   Run from this folder with
     clojure -Sdeps \"{:paths [\\\".\\\"]}\" -J-Xmx512m -M:playwright -m see [key ...]"
  (:require [clojure.java.io :as io] [clojure.string :as str])
  (:import [com.microsoft.playwright Playwright BrowserType$LaunchOptions Browser$NewContextOptions Page$ScreenshotOptions Page$WaitForFunctionOptions]
           [java.nio.file Paths]
           [java.util.function Consumer]))

(def here (.getCanonicalPath (io/file ".")))
(def shots (io/file here "shots"))

(defn shot [page name]
  (let [f (io/file shots (str name ".png"))]
    (.screenshot page (doto (Page$ScreenshotOptions.) (.setPath (Paths/get (str f) (into-array String []))) (.setFullPage true)))
    (str f)))

(defn -main [& only]
  (.mkdirs shots)
  (with-open [pw (Playwright/create)]
    (let [browser (.launch (.chromium pw) (doto (BrowserType$LaunchOptions.) (.setHeadless false)
                                            (.setArgs ["--window-position=-4000,0" "--window-size=1440,1000"])))
          ks (or (seq only) ["spots" "grid" "walk" "opening"])]
      (doseq [k ks [w h] [[1440 900] [390 844]] theme ["light" "night"]]
        (let [ctx (.newContext browser (doto (Browser$NewContextOptions.) (.setViewportSize (int w) (int h)) (.setDeviceScaleFactor 1.0)))
              page (.newPage ctx)
              errors (atom [])]
          (.onPageError page (reify Consumer (accept [_ e] (swap! errors conj (str e)))))
          (.navigate page (str (.toURI (io/file here "index.html")) "?only=" k "&theme=" theme "&shot"))
          (.waitForFunction page "document.querySelector('.slot svg, .slot canvas')" nil (doto (Page$WaitForFunctionOptions.) (.setTimeout 20000.0)))
          (.evaluate page "document.fonts.ready")
          (.waitForTimeout page 500.0)
          (println k w theme (shot page (str k "-" w "-" theme))
                   (into {} (.evaluate page "({sideways: document.documentElement.scrollWidth - innerWidth, errs: document.querySelectorAll('.err').length, canvas: [...document.querySelectorAll('.slot canvas')].map(c => [c.width, c.height, c.clientWidth, c.clientHeight, c.style.cssText].join(' ')).join(' | ')})"))
                   "page errors" @errors)
          ;; the other states of the two diagrams that have them, once each at 1440 in the light theme
          (when (and (= w 1440) (= theme "light"))
            (when (= k "walk")
              (doseq [i [0 2]]
                (.evaluate page (str "document.querySelector('.slot canvas')._probe.settle(" i ")"))
                (.waitForTimeout page 200.0)
                (println k "state" i (shot page (str k "-state" i "-1440-light")))))
            (when (= k "grid")
              (println "grid, a lot 308 wide" (into {} (.evaluate page "(({cols, rows, insideNow, insideBefore, pairsNow, pairsBefore}) => ({cols, rows, insideNow, insideBefore, pairsNow, pairsBefore}))(document.querySelector('.slot canvas')._set({n: 8, w: 308, h: 197, spot: 'cushion'}))")))
              (.waitForTimeout page 200.0)
              (println k "wide" (shot page (str k "-wide-1440-light")))))
          (.close ctx)))
      (.close browser))))
