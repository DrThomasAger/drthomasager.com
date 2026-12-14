(ns shoot
  "(: Every page of the review, before and after paper.css, at 1440 and 390, in light and night (:
  From this folder
      clojure -Sdeps '{:paths [\".\"]}' -M:playwright -m shoot
  Writes shots\\<page> <width> <theme> <before|after>.png, the top of each page
  and one screen further down. paper.css is added to the page as a style tag,
  so no file of the site or the drafts is changed.
  :) End every page of the review :) thank you"
  (:require [clojure.java.io :as io])
  (:import (com.microsoft.playwright Playwright Browser$NewContextOptions Page$ScreenshotOptions
                                     Page$AddStyleTagOptions)))

(def root "C:/Users/hanjo/Claude/Projects/")
(def pages
  [["home" (str root "DrThomasAger/site/index.html") false]
   ["explore" (str root "DrThomasAger/site/explore.html") true]
   ["site post" (str root "DrThomasAger/site/meet-the-smile-prompt-language.html") false]
   ["history timeline" (str root "DrThomasAger/drafts/the-history-of-smile/index.html") true]
   ["history raw text" (str root "DrThomasAger/drafts/the-history-of-smile/raw-text/index.html") true]
   ["blog template" (str root "Blog Template/sample.html") true]])

(def css (slurp "paper.css"))

(defn shot [b [name path night?] width theme after?]
  (let [ctx (.newContext b (doto (Browser$NewContextOptions.) (.setViewportSize width 900) (.setDeviceScaleFactor 1.0)))
        page (.newPage ctx)]
    (.navigate page (str "file:///" path (when (= theme "night") "#night")))
    (Thread/sleep 900)
    (when after? (.addStyleTag page (doto (Page$AddStyleTagOptions.) (.setContent css))))
    (Thread/sleep 300)
    (doseq [[part y] [["top" 0] ["down" 1100]]]
      (.evaluate page (str "window.scrollTo(0," y ")"))
      (Thread/sleep 400)
      (.screenshot page (doto (Page$ScreenshotOptions.)
                          (.setPath (.toPath (io/file "shots" (str name " " width " " theme " " part " " (if after? "after" "before") ".png")))))))
    (.close ctx)))

(defn -main [& _]
  (with-open [pw (Playwright/create)]
    (let [b (.launch (.chromium pw))]
      (doseq [p pages width [1440 390] theme (if (nth p 2) ["light" "night"] ["light"]) after? [false true]]
        (shot b p width theme after?))
      (.close b)))
  (println "shots written"))
