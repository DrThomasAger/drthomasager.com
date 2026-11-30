(ns check-page
  "(: The post's page with its video at the top, seen in Chromium (:
  With bb serve running in the Reader, from this folder
      clojure -Sdeps '{:paths [\".\"]}' -M:playwright -m check-page
  :) thank you :)"
  (:require [clojure.java.io :as io])
  (:import (com.microsoft.playwright Playwright Browser$NewContextOptions Page$ScreenshotOptions
                                     BrowserType$LaunchOptions)))

(def url "http://127.0.0.1:5577/an-introduction-to-24-7-insight-contemplation-into-the-nature-of-reality-are-you-already-doing-this-ancient-lost-secret-technique.html")

(defn -main [& _]
  (with-open [pw (Playwright/create)]
    (let [b (.launch (.chromium pw) (doto (BrowserType$LaunchOptions.) (.setChannel "msedge") (.setArgs ["--autoplay-policy=no-user-gesture-required"])))
          page (.newPage (.newContext b (doto (Browser$NewContextOptions.) (.setViewportSize 1280 900))))]
      (.navigate page url)
      (.waitForSelector page "video.post-video")
      (let [first-in-body (.evaluate page "(() => { const b = document.querySelector('.post-body'); const v = b.querySelector('video'); const firstText = [...b.querySelectorAll('p,h2,li,img')].find(e => e.textContent.trim() || e.tagName==='IMG'); return !!v && (firstText === v.closest('p') || v.compareDocumentPosition(firstText) & Node.DOCUMENT_POSITION_FOLLOWING) ? true : false; })()")
            _ (.evaluate page "(() => { const v = document.querySelector('video.post-video'); v.muted = true; v.play(); return true; })()")
            _ (Thread/sleep 4000)
            st (.evaluate page "(() => { const v = document.querySelector('video.post-video'); return {t: v.currentTime, d: v.duration, w: v.videoWidth, h: v.videoHeight, paused: v.paused}; })()")]
        (println "video before all text in the post:" first-in-body)
        (println "video state:" st)
        (.evaluate page "document.querySelector('video.post-video').pause(); document.querySelector('video.post-video').currentTime = 356")
        (Thread/sleep 1500)
        (.screenshot page (doto (Page$ScreenshotOptions.) (.setPath (.toPath (io/file "page with video.png"))))))
      (.close b))))
