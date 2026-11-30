(ns video
  "(: The video of the post, its slides changed at each section by the narration's own word times (:

  With the Reader's site served on 5577 (bb serve in Reader), from this folder
      clojure -Sdeps '{:paths [\".\"]}' -M:playwright -m video

  1. Opens the post in Chromium, waits for the Reader to wrap every word,
     and reads each word with its index, the same index the speech's word
     times use. Screenshots the page and the Listen mode.
  2. Finds where each section begins and lays the slides from ..\\images
     against those times.
  3. Joins the slides and the Reader's narration (Ryan) into a 1920 by 1080
     video with ffmpeg.
  :) thank you :)"
  (:require [clojure.java.io :as io]
            [clojure.string :as str]
            [jsonista.core :as json])
  (:import (com.microsoft.playwright Playwright Browser$NewContextOptions Page$ScreenshotOptions)))

(def slug "an-introduction-to-24-7-insight-contemplation-into-the-nature-of-reality-are-you-already-doing-this-ancient-lost-secret-technique")
(def reader-out "C:/Users/hanjo/Claude/Projects/DrThomasAger/Reader/out")

(def cues
  "Each slide and the words that begin its part of the post."
  [["cover" nil]
   ["s-what" "What insight contemplation is"]
   ["s-why" "Why 24/7"]
   ["s-bahiya" "The shortest teaching of all"]
   ["s-chan" "The Chan masters said it again"]
   ["s-vajra" "The Vajrayāna says it again"]
   ["three-traditions" "Three traditions, three languages,"]
   ["s-already" "Are you already doing this?"]
   ["s-begin" "How to begin"]
   ["whole-day" "Know your posture."]
   ["s-leads" "Where it leads"]
   ["s-end" "May this benefit all beings."]])

(defn page-words []
  (with-open [pw (Playwright/create)]
    (let [b (.launch (.chromium pw))
          page (.newPage (.newContext b (doto (Browser$NewContextOptions.) (.setViewportSize 1280 900))))]
      (.navigate page (str "http://127.0.0.1:5577/" slug ".html"))
      (.waitForSelector page ".w[data-i]")
      (Thread/sleep 1000)
      (.screenshot page (doto (Page$ScreenshotOptions.) (.setPath (.toPath (io/file "page.png")))))
      (let [ws (vec (.evaluate page "[...document.querySelectorAll('.w[data-i]')].map(w => w.textContent)"))]
        (.close b)
        ws))))

(defn find-seq [ws phrase]
  (let [p (str/split phrase #"\s+") n (count p)]
    (first (for [i (range (inc (- (count ws) n))) :when (= (subvec ws i (+ i n)) p)] i))))

(defn -main [& _]
  (let [ws (page-words)
        d (json/read-value (slurp (str reader-out "/audio/" slug ".json")))
        times (get d "times") dur (get d "duration")]
    (println "page words" (count ws) "speech words" (get d "count"))
    (let [starts (vec (for [[img phrase] cues]
                        [img (if phrase
                               (let [i (find-seq ws phrase)]
                                 (when-not i (throw (ex-info (str "not found " phrase) {})))
                                 (- (first (nth times i)) 0.4))
                               0.0)]))
          spans (map (fn [[img t] [_ t2]] [img (max 1.0 (- (or t2 dur) t))]) starts (concat (rest starts) [[nil (+ dur 1.5)]]))
          list-file (io/file "slides.txt")]
      (doseq [[img t] starts] (println (format "%7.1f s  %s" t img)))
      (spit list-file
            (str (str/join "\n" (for [[img secs] spans]
                                  (str "file '../images/" img ".png'\nduration " (format "%.3f" secs))))
                 "\nfile '../images/s-end.png'\n"))
      (let [cmd ["ffmpeg" "-v" "error" "-y" "-f" "concat" "-safe" "0" "-i" "slides.txt"
                 "-i" (str reader-out "/audio/" slug ".mp3")
                 "-vf" "scale=1920:1080:flags=lanczos,format=yuv420p,fps=30"
                 "-c:v" "h264_nvenc" "-preset" "p5" "-cq" "21"
                 "-c:a" "aac" "-b:a" "160k" "-ar" "48000" "-shortest" "-movflags" "+faststart"
                 "An Introduction to 24-7 Insight Contemplation.mp4"]
            p (.start (doto (ProcessBuilder. ^java.util.List cmd) (.inheritIO)))]
        (println "ffmpeg exit" (.waitFor p))))))
