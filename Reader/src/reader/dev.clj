(ns reader.dev
  "The Reader's workshop in one JVM. The built pages on 5577, the reader
  settings service on 4466 and an nREPL on 7895 run together, in place of
  three separate processes (three were stopped on 2026-10-02 when memory
  ran short). This is for the laptop only. The site itself stays static.

  From a shell (Reader folder)
    bb workshop
  From the REPL it opens, or any REPL with src on the classpath
    (reader.dev/go)      (reader.dev/halt)
    (reader.build/build!)  rebuild, the server shows the new files at once"
  (:require [clojure.java.io :as io]
            [clojure.string :as str]
            [nrepl.server :as nrepl]
            [reader.build :as b]
            [reader.prefs :as prefs])
  (:import (com.sun.net.httpserver HttpServer HttpHandler HttpExchange)
           (java.net InetSocketAddress)
           (java.util.zip GZIPOutputStream)
           (java.io ByteArrayOutputStream)))

(defonce system (atom {}))

(def types {"html" "text/html; charset=utf-8" "css" "text/css; charset=utf-8"
            "js" "text/javascript; charset=utf-8" "cljs" "text/plain; charset=utf-8"
            "cljc" "text/plain; charset=utf-8" "edn" "text/plain; charset=utf-8"
            "md" "text/markdown; charset=utf-8" "txt" "text/plain; charset=utf-8"
            "json" "application/json" "xml" "application/rss+xml; charset=utf-8"
            "mp3" "audio/mpeg" "jpg" "image/jpeg" "png" "image/png" "svg" "image/svg+xml"
            "ico" "image/x-icon" "woff2" "font/woff2"})

(def ^:private squeeze #{"html" "css" "js" "cljs" "cljc" "edn" "md" "txt" "json" "xml" "svg"})

(defn- gzip [^bytes b]
  (let [out (ByteArrayOutputStream.)]
    (with-open [z (GZIPOutputStream. out)] (.write z b))
    (.toByteArray out)))

(defn- serve-file [^HttpExchange ex]
  (let [path (str/replace (.getPath (.getRequestURI ex)) #"^/+" "")
        path (if (str/blank? path) "index.html" path)
        f (io/file b/out-dir path)
        ok (and (.isFile f) (.startsWith (.getCanonicalPath f) (.getCanonicalPath b/out-dir)))
        ext (some-> (re-find #"\.(\w+)$" path) second str/lower-case)
        h (.getResponseHeaders ex)]
    (if-not ok
      (do (.sendResponseHeaders ex 404 -1) (.close ex))
      (let [raw (java.nio.file.Files/readAllBytes (.toPath f))
            z? (and (squeeze ext)
                    (some-> (.getFirst (.getRequestHeaders ex) "Accept-Encoding") (str/includes? "gzip")))
            body (if z? (gzip raw) raw)]
        (.set h "Content-Type" (get types ext "application/octet-stream"))
        (.set h "Cache-Control" "no-cache")
        (when z? (.set h "Content-Encoding" "gzip"))
        (.sendResponseHeaders ex 200 (alength ^bytes body))
        (with-open [o (.getResponseBody ex)] (.write o ^bytes body))))))

(defn go
  ([] (go {}))
  ([{:keys [static-port prefs-port nrepl-port]
     :or {static-port 5577 prefs-port 4466 nrepl-port 7895}}]
   (let [s (HttpServer/create (InetSocketAddress. "127.0.0.1" (int static-port)) 0)]
     (.createContext s "/" (reify HttpHandler (handle [_ ex] (try (serve-file ex) (catch Exception _ (.close ex))))))
     (.start s)
     (swap! system assoc :static s)
     (println "pages on http://127.0.0.1:" static-port "/"))
   (swap! system assoc :prefs (prefs/start! {:port prefs-port}))
   (when-not (:nrepl @system)
     (swap! system assoc :nrepl (nrepl/start-server :bind "127.0.0.1" :port nrepl-port))
     (spit (io/file b/reader-dir ".nrepl-port") (str nrepl-port))
     (println "nREPL on 127.0.0.1:" nrepl-port))
   :running))

(defn halt []
  (when-let [s (:static @system)] (.stop ^HttpServer s 0))
  (prefs/stop!)
  (when-let [n (:nrepl @system)] (nrepl/stop-server n))
  (reset! system {})
  :halted)

(defn -main [& _]
  (go)
  @(promise))
