(ns see-post
  "Stage four of C-explain. The whole post at 1440 and 390 wide, light and night, in a headful Chromium whose
   window opens at x -4000, left of every screen. For each it reads sideways scroll, page errors, whether every
   diagram drew, whether the four typefaces loaded and whether any sidenote lies over the text, saves the whole
   page, and saves the screen at the top and at every figure. The Blog Template's sample.html is saved beside it.
   Run from this folder with
     clojure -Sdeps \"{:paths [\\\".\\\"]}\" -J-Xmx512m -M:playwright -m see-post"
  (:require [clojure.java.io :as io])
  (:import [com.microsoft.playwright Playwright BrowserType$LaunchOptions Browser$NewContextOptions Page$ScreenshotOptions]
           [java.nio.file Paths]
           [java.util.function Consumer]))

(def here (.getCanonicalPath (io/file ".")))
(def shots (io/file here "shots" "post"))
(def post (io/file here ".." "index.html"))
(def sample (io/file "D:/Claude/Projects/Blog Template/sample.html"))

(defn shot [page name full]
  (let [f (io/file shots (str name ".png"))]
    (.screenshot page (doto (Page$ScreenshotOptions.) (.setPath (Paths/get (str f) (into-array String []))) (.setFullPage (boolean full))))
    (str f)))

(def checks
  "({sideways: document.documentElement.scrollWidth - innerWidth,
     theme: document.documentElement.dataset.theme || 'light',
     figures: document.querySelectorAll('[data-diagram]').length,
     drawn: [...document.querySelectorAll('[data-diagram]')].filter(f => f.querySelector('.slot svg, .slot canvas')).length,
     figureErrors: [...document.querySelectorAll('.slot')].filter(s => /met an error/.test(s.textContent)).length,
     picture: (i => i.complete && i.naturalWidth)(document.querySelector('figure img')),
     initial: document.querySelectorAll('.initial').length,
     typefaces: ['Fraunces', 'Newsreader', 'Inter', 'JetBrains Mono'].filter(f => document.fonts.check('16px \"' + f + '\"')).length,
     notesOverText: (() => { const a = document.querySelector('.page>article').getBoundingClientRect(), wide = matchMedia('(min-width:1150px)').matches
       return wide ? [...document.querySelectorAll('p.sn')].filter(n => n.getBoundingClientRect().left < a.left + 680).length : 0 })(),
     notesOverEachOther: (() => { const b = [...document.querySelectorAll('p.sn')].map(n => n.getBoundingClientRect()).filter(r => r.height)
       return b.filter((r, i) => b.some((q, j) => j > i && r.left < q.right && q.left < r.right && r.top < q.bottom && q.top < r.bottom)).length })()})")

(defn -main [& _]
  (.mkdirs shots)
  (with-open [pw (Playwright/create)]
    (let [browser (.launch (.chromium pw) (doto (BrowserType$LaunchOptions.) (.setHeadless false)
                                            (.setArgs ["--window-position=-4000,0" "--window-size=1440,1000"])))]
      (doseq [[w h] [[1440 900] [390 844]] theme ["light" "night"]]
        (let [ctx (.newContext browser (doto (Browser$NewContextOptions.) (.setViewportSize (int w) (int h)) (.setDeviceScaleFactor 1.0)))
              page (.newPage ctx)
              errors (atom [])
              stem (str "post-" w "-" theme)]
          (.onPageError page (reify Consumer (accept [_ e] (swap! errors conj (str e)))))
          (.navigate page (str (.toURI post) "#" theme))
          (.evaluate page "document.fonts.ready")
          (.waitForTimeout page 5000.0)
          (println w theme (into (sorted-map) (.evaluate page checks)) "page errors" @errors)
          (println (shot page (str stem "-whole") true))
          (println (shot page (str stem "-top") false))
          (doseq [i (range (int (.evaluate page "document.querySelectorAll('article figure').length")))]
            (.evaluate page (str "document.querySelectorAll('article figure')[" i "].scrollIntoView({block: 'center'})"))
            (.waitForTimeout page 500.0)
            (println (shot page (str stem "-figure" (inc i)) false)))
          (.close ctx)))
      (let [ctx (.newContext browser (doto (Browser$NewContextOptions.) (.setViewportSize 1440 900) (.setDeviceScaleFactor 1.0)))
            page (.newPage ctx)]
        (.navigate page (str (.toURI sample)))
        (.evaluate page "document.fonts.ready")
        (.waitForTimeout page 1500.0)
        (println (shot page "sample-1440-light-top" false))
        (.close ctx))
      (.close browser))))
