(ns talking
  "(: The video with the Prompt Doctor speaking it, his mouth held for exactly each of Rhubarb's cues (:

  Hanjo, 2026-10-06, verbatim, \"we always need the talking head with synced
  lips and aeshtetics\" and \"he must be on the wesite and the video and
  extremely fun to play with and animated stylistically\".

  From this folder, after video.clj (slides.txt) and Rhubarb (talk\\cues.json)
      clojure -Sdeps '{:paths [\".\"]}' -M -m talking

  1. His oval, a dark disc with a gold rim, drawn to the oval his portrait is
     masked to (Prompt Plateaus dev\\lipsync.clj, shape-images!).
  2. His nine mouths from Prompt Plateaus talk\\mouths, one held for each cue.
  3. One ffmpeg pass, the slides with room on the right, his oval, and him
     swaying and breathing by lipsync.clj's own motion (5 px sway every
     5.3 s, 4 px breath every 3.4 s).
  4. Frames sampled across the whole video, the mouth read back from each
     and set against the cue at that moment.
  :) thank you :)"
  (:require [clojure.java.io :as io]
            [clojure.string :as str]
            [jsonista.core :as json])
  (:import (java.awt.image BufferedImage)
           (java.awt Color RenderingHints BasicStroke)
           (java.awt.geom Ellipse2D$Double)
           (javax.imageio ImageIO)))

(def mouths-dir "C:/Users/hanjo/Claude/Projects/amenti/Pheonix/amenti/Prompt Plateaus/talk/mouths")
(def narration "C:/Users/hanjo/Claude/Projects/DrThomasAger/Reader/out/audio/an-introduction-to-24-7-insight-contemplation-into-the-nature-of-reality-are-you-already-doing-this-ancient-lost-secret-technique.mp3")
(def out "An Introduction to 24-7 Insight Contemplation.mp4")

(def size 430)                     ; his square on the 1920 by 1080 frame
(def scale (/ size 640.0))
(def x0 (- 1920 size 46))
(def y0 (- 1080 size 14))

(defn cues []
  (mapv (fn [c] {:start (get c "start") :end (get c "end") :value (get c "value")})
        (get (json/read-value (io/file "talk/cues.json")) "mouthCues")))

(defn ring! []
  (let [img (BufferedImage. size size BufferedImage/TYPE_INT_ARGB)
        g (.createGraphics img)
        e (Ellipse2D$Double. (* scale 113) (* scale 123) (* scale 414) (* scale 514))]
    (.setRenderingHint g RenderingHints/KEY_ANTIALIASING RenderingHints/VALUE_ANTIALIAS_ON)
    (.setColor g (Color. 0x1b 0x18 0x14 235)) (.fill g e)
    (.setColor g (Color. 0xd9 0xa4 0x41)) (.setStroke g (BasicStroke. (float 4.5))) (.draw g e)
    (.dispose g)
    (ImageIO/write img "png" (io/file "talk/ring.png"))
    "talk/ring.png"))

(defn head-list! [cs]
  (spit "talk/head.txt"
        (str (str/join "\n" (for [{:keys [start end value]} cs]
                              (str "file '" mouths-dir "/mouth-" value ".png'\nduration " (format "%.3f" (- end start)))))
             "\nfile '" mouths-dir "/mouth-X.png'\n"))
  "talk/head.txt")

(defn sway [t] [(* 5 (Math/sin (/ (* 2 Math/PI t) 5.3))) (* 4 (Math/sin (/ (* 2 Math/PI t) 3.4)))])

(defn render! []
  (let [cmd ["ffmpeg" "-v" "error" "-y"
             "-f" "concat" "-safe" "0" "-i" "slides-v.txt"
             "-loop" "1" "-i" (ring!)
             "-f" "concat" "-safe" "0" "-i" (head-list! (cues))
             "-i" narration
             "-filter_complex"
             (str "[0:v]scale=1920:1080:flags=lanczos,fps=30[bg];"
                  "[bg][1:v]overlay=" x0 ":" y0 ":shortest=0[r];"
                  "[2:v]fps=30,scale=" size ":" size ":flags=lanczos,format=rgba[h];"
                  "[r][h]overlay=x='" x0 "+5*sin(2*PI*t/5.3)':y='" y0 "+4*sin(2*PI*t/3.4)':eval=frame:eof_action=repeat,format=yuv420p[v]")
             "-map" "[v]" "-map" "3:a"
             "-c:v" "h264_nvenc" "-preset" "p5" "-cq" "21" "-r" "30"
             "-c:a" "aac" "-b:a" "160k" "-ar" "48000" "-shortest" "-movflags" "+faststart" out]
        p (.start (doto (ProcessBuilder. ^java.util.List cmd) (.inheritIO)))]
    (println "ffmpeg exit" (.waitFor p))))

(defn slides-v! []
  (spit "slides-v.txt" (str/replace (slurp "slides.txt") "../images/" "../images/v-")))

;; ---------------------------------------------------------------- the check

(def box {:x 268 :y 232 :w 108 :h 46})   ; his mouth in the 640 frame, lipsync.clj verify!

(defn- lum [^BufferedImage im x y]
  (let [c (.getRGB im (int x) (int y))]
    (+ (bit-and (bit-shift-right c 16) 255) (bit-and (bit-shift-right c 8) 255) (bit-and c 255))))

(defn templates []
  (into {} (for [s ["A" "B" "C" "D" "E" "F" "G" "H" "X"]]
             (let [im (ImageIO/read (io/file mouths-dir (str "mouth-" s ".png")))
                   sm (BufferedImage. size size BufferedImage/TYPE_INT_RGB)
                   g (.createGraphics sm)]
               (.setRenderingHint g RenderingHints/KEY_INTERPOLATION RenderingHints/VALUE_INTERPOLATION_BICUBIC)
               (.drawImage g im 0 0 size size nil) (.dispose g)
               [s sm]))))

(defn frame-at [t]
  (let [f (str "talk/check-" (format "%.2f" t) ".png")]
    (.waitFor (.start (ProcessBuilder. ["ffmpeg" "-v" "error" "-y" "-ss" (format "%.3f" t) "-i" out "-frames:v" "1" f])))
    (ImageIO/read (io/file f))))

(defn check! [n]
  (let [cs (cues) tm (templates)
        bx (Math/round (* scale (:x box))) by (Math/round (* scale (:y box)))
        bw (Math/round (* scale (:w box))) bh (Math/round (* scale (:h box)))
        end (:end (last cs))
        ;; times in the middle of cues long enough to be on screen for two frames
        long-cues (filter #(> (- (:end %) (:start %)) 0.09) cs)
        picks (take n (shuffle (vec long-cues)))
        results (for [{:keys [start end value]} picks
                      :let [t (/ (+ start end) 2)
                            fr (frame-at t)
                            [dx dy] (sway t)
                            ox (Math/round (+ x0 dx)) oy (Math/round (+ y0 dy))
                            ;; every pixel of the mouth box, at the best of the offsets
                            ;; a sub-pixel sway can round to
                            score (fn [s] (let [tpl (tm s)]
                                            (apply min (for [ex [-2 -1 0 1 2] ey [-2 -1 0 1 2]]
                                                         (reduce + (for [y (range by (+ by bh)) x (range bx (+ bx bw))]
                                                                     (Math/abs (- (lum tpl x y) (lum fr (+ ox x ex) (+ oy y ey))))))))))
                            seen (apply min-key score (keys tm))]]
                  {:t t :want value :seen seen})
        rs (vec results)
        ok (count (filter #(= (:want %) (:seen %)) rs))]
    (println "mouth matches its cue in" ok "of" (count rs) "sampled frames")
    (doseq [r (remove #(= (:want %) (:seen %)) rs)] (println "  miss" r))
    rs))

(defn -main [& [arg]]
  (when-not (= arg "check")
    (slides-v!)
    (render!))
  (check! 60))
