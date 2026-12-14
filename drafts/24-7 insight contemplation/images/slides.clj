(ns slides
  "(: Renders every section.frame of slides.html to a 1600 by 900 PNG beside it (:
  clojure -Sdeps '{:paths [\".\"]}' -M:playwright -m slides        the post's images, <id>.png
  clojure -Sdeps '{:paths [\".\"]}' -M:playwright -m slides v      the video's slides with room
                                                                   on the right for the Prompt
                                                                   Doctor, v-<id>.png
  :) thank you :)"
  (:require [clojure.java.io :as io])
  (:import (com.microsoft.playwright Playwright Browser$NewContextOptions ElementHandle$ScreenshotOptions)))

(defn -main [& [variant]]
  (with-open [pw (Playwright/create)]
    (let [b (.launch (.chromium pw))
          page (.newPage (.newContext b (doto (Browser$NewContextOptions.) (.setViewportSize 1600 900))))]
      (.navigate page (str (.toURI (io/file "slides.html"))))
      (.waitForLoadState page)
      (when variant (.evaluate page (str "document.body.classList.add('" variant "')")))
      (.evaluate page "document.fonts.ready")
      (Thread/sleep 1500)
      (doseq [el (.querySelectorAll page "section.frame")]
        (let [id (.getAttribute el "id")
              f (io/file (str (when variant (str variant "-")) id ".png"))]
          (.screenshot el (doto (ElementHandle$ScreenshotOptions.) (.setPath (.toPath f))))
          (println "rendered" (str f))))
      (.close b))))
