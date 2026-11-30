(ns check-avatar
  "(: The Prompt Doctor on the post's page, played with in Microsoft Edge (:
  With bb serve running in the Reader, from this folder
      clojure -Sdeps '{:paths [\".\"]}' -M:playwright -m check-avatar
  Screenshots go to talk\\avatar-*.png.
  :) thank you :)"
  (:require [clojure.java.io :as io])
  (:import (com.microsoft.playwright Playwright Browser$NewContextOptions Page$ScreenshotOptions
                                     BrowserType$LaunchOptions Page$WaitForSelectorOptions)))

(def url "http://127.0.0.1:5577/an-introduction-to-24-7-insight-contemplation-into-the-nature-of-reality-are-you-already-doing-this-ancient-lost-secret-technique.html")

(defn shot! [page nm]
  (.screenshot page (doto (Page$ScreenshotOptions.) (.setPath (.toPath (io/file (str "talk/avatar-" nm ".png")))))))

(defn shapes-over [page ms]
  (let [seen (atom [])]
    (dotimes [_ (quot ms 80)]
      (swap! seen conj (.evaluate page "document.querySelector('#pd .pd-m.on').dataset.shape"))
      (Thread/sleep 80))
    @seen))

(defn -main [& _]
  (let [fails (atom [])
        check (fn [nm ok detail] (println (if ok "ok  " "FAIL") nm "|" detail) (when-not ok (swap! fails conj nm)))]
    (with-open [pw (Playwright/create)]
      (let [b (.launch (.chromium pw) (doto (BrowserType$LaunchOptions.) (.setChannel "msedge")
                                        (.setArgs ["--autoplay-policy=no-user-gesture-required"])))
            ctx (.newContext b (doto (Browser$NewContextOptions.) (.setViewportSize 1280 860)))
            page (.newPage ctx)
            logs (atom [])]
        (.onConsoleMessage page (reify java.util.function.Consumer (accept [_ m] (when (= "error" (.type m)) (swap! logs conj (.text m))))))
        (.navigate page url)
        (.mouse page) (.move (.mouse page) 300 300)
        (.waitForSelector page "#pd.ready" (doto (Page$WaitForSelectorOptions.) (.setTimeout 30000.0)))
        (.waitForSelector page ".w[data-i]")
        (Thread/sleep 1500)
        (check "he is on the page" true (str "console errors " (pr-str (take 3 @logs))))
        (shot! page "1 on the page")
        ;; ninety frames in a row, the largest step between two of them
        (let [r (.evaluate page "new Promise(done => { const el = document.querySelector('#pd .pd-tilt'); const xs = []; let n = 0;
                   const f = () => { const m = /translateY\\(([-\\d.e]+)px\\) rotate\\(([-\\d.e]+)deg\\)/.exec(el.style.transform);
                     if (m) xs.push([+m[1], +m[2], performance.now()]); if (++n < 90) requestAnimationFrame(f);
                     else { let dy = 0, dr = 0, dt = 0; for (let i = 1; i < xs.length; i++) { dy = Math.max(dy, Math.abs(xs[i][0]-xs[i-1][0])); dr = Math.max(dr, Math.abs(xs[i][1]-xs[i-1][1])); dt = Math.max(dt, xs[i][2]-xs[i-1][2]); }
                            done({frames: xs.length, maxStepPx: dy, maxStepDeg: dr, maxFrameMs: dt}); } };
                   requestAnimationFrame(f); })")
              m (into {} r)]
          (check "his motion moves every frame in small steps" (and (> (long (get m "frames")) 80) (< (double (get m "maxStepPx")) 1.0) (< (double (get m "maxStepDeg")) 0.5))
                 (str m)))

        ;; a poke, he says a line
        (let [r (.boundingBox (.locator page "#pd"))]
          (.click (.mouse page) (+ (.-x r) (/ (.-width r) 2)) (+ (.-y r) (/ (.-height r) 2))))
        (Thread/sleep 400)
        (let [ss (shapes-over page 1800)
              bubble (.evaluate page "document.querySelector('#pd .pd-bubble').textContent")]
          (shot! page "2 poked and speaking")
          (check "a poke makes him speak a line" (and (> (count (distinct ss)) 2) (seq bubble))
                 (str (count (distinct ss)) " mouth shapes " (apply str (distinct ss)) ", bubble \"" bubble "\"")))
        (Thread/sleep 2500)

        ;; the video at the top moves his mouth too
        (.evaluate page "(() => { const v = document.querySelector('video.post-video'); v.muted = true; v.currentTime = 357; v.play(); })()")
        (Thread/sleep 1200)
        (let [ss (shapes-over page 2000)
              bubble (.evaluate page "document.querySelector('#pd .pd-bubble').textContent")
              vt (.evaluate page "document.querySelector('video.post-video').currentTime")]
          (shot! page "3 speaking with the video")
          (check "the video drives his mouth and his words" (and (> (count (distinct ss)) 2) (seq bubble))
                 (str "video at " vt " s, " (count (distinct ss)) " shapes, bubble \"" bubble "\"")))
        (.evaluate page "document.querySelector('video.post-video').pause()")
        (Thread/sleep 600)
        (check "he rests when it stops" (= "X" (.evaluate page "document.querySelector('#pd .pd-m.on').dataset.shape")) "mouth X")

        ;; drag him and he stays
        (let [r (.boundingBox (.locator page "#pd"))
              m (.mouse page)]
          (.move m (+ (.-x r) 80) (+ (.-y r) 80))
          (.down m)
          (doseq [k (range 1 21)] (.move m (- (+ (.-x r) 80) (* k 40)) (- (+ (.-y r) 80) (* k 20))) (Thread/sleep 15))
          (.up m))
        (Thread/sleep 700)
        (let [r (.boundingBox (.locator page "#pd"))]
          (shot! page "4 dragged")
          (.reload page)
          (.move (.mouse page) 400 400)
          (.waitForSelector page "#pd.ready" (doto (Page$WaitForSelectorOptions.) (.setTimeout 30000.0)))
          (Thread/sleep 800)
          (let [r2 (.boundingBox (.locator page "#pd"))]
            (check "dragged, and remembered after a reload" (and (< (Math/abs (- (.-x r) (.-x r2))) 3) (< (.-x r2) 900))
                   (format "at %.0f,%.0f then %.0f,%.0f" (.-x r) (.-y r) (.-x r2) (.-y r2)))))

        ;; press twice, he spins
        (let [r (.boundingBox (.locator page "#pd"))]
          (.click (.mouse page) (+ (.-x r) 88) (+ (.-y r) 88))
          (Thread/sleep 120)
          (.click (.mouse page) (+ (.-x r) 88) (+ (.-y r) 88))
          (Thread/sleep 250)
          (let [spin (.evaluate page "document.querySelector('#pd .pd-fig').classList.contains('spin')")
                sparks (.evaluate page "document.querySelectorAll('#pd .pd-spark').length")]
            (shot! page "5 spinning")
            (check "press twice and he spins with Smile faces" (and spin (pos? (long sparks))) (str "spin " spin ", " sparks " faces in the air"))))
        (.evaluate page "localStorage.removeItem('dta-prompt-doctor-v1')")
        (.close b)))
    (println (if (empty? @fails) "all checks passed" (str "failed " @fails)))))
