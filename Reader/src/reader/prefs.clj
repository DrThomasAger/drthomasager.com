(ns reader.prefs
  "Keeps a signed-in person's reader settings with their account.

  The account service (platform\\accounts\\accounts.py) signs people in
  with the cookie smile_account, and keeps the SHA-256 of each session
  token in the sessions table of accounts.db. This service reads that
  table only, to know who is asking, and keeps the reader settings in
  its own Reader\\prefs.db, one JSON document per account. A cookie is
  sent to every port of the same host, so while both run on 127.0.0.1
  the page's request carries the person's sign-in. Online the cookie arrives
  only when the pages and this service share one site, which the plan in
  Reader\\README.md arranges.

    GET /reader/prefs   the settings, or signed_in false when nobody
                        is signed in (answered 200 so browsers log nothing)
    PUT /reader/prefs   replaces the settings with the JSON body

  From a REPL
    (require '[reader.prefs :as p] :reload)
    (p/start! {})        ; 127.0.0.1:4466 against the real accounts.db
    (p/stop!)
  From a shell
    bb prefs"
  (:require [clojure.string :as str]
            [clojure.java.io :as io]
            [jsonista.core :as j])
  (:import (com.sun.net.httpserver HttpServer HttpHandler HttpExchange)
           (java.net InetSocketAddress)
           (java.security MessageDigest)
           (java.sql DriverManager)
           (java.time Instant OffsetDateTime)))

(def reader-dir "C:/Users/hanjo/Claude/Projects/DrThomasAger/Reader")
(def default-accounts-db "C:/Users/hanjo/Claude/Projects/DrThomasAger/platform/accounts/accounts.db")
(def default-prefs-db (str reader-dir "/prefs.db"))

;; Pages allowed to ask, with their sign-in. The live addresses are here
;; already so nothing changes when the Reader is joined into the site.
(def origins #{"http://127.0.0.1:5577" "http://localhost:5577"
               "https://drthomasager.github.io" "https://drthomasager.com"
               "https://www.drthomasager.com"})

(defonce server (atom nil))

(defn- sha256-hex [^String s]
  (let [d (.digest (MessageDigest/getInstance "SHA-256") (.getBytes s "UTF-8"))]
    (apply str (map #(format "%02x" (bit-and % 0xff)) d))))

(defn- cookie [^String header name]
  (some (fn [part] (let [[k v] (str/split (str/trim part) #"=" 2)]
                     (when (= k name) v)))
        (str/split (or header "") #";")))

(defn account-of
  "The account id of a session token, read from accounts.db, or nil when
  the token is unknown, revoked or expired."
  [accounts-db token]
  (when token
    (with-open [c (.createConnection (doto (org.sqlite.SQLiteConfig.) (.setReadOnly true))
                                     (str "jdbc:sqlite:" accounts-db))
                st (.prepareStatement c "select account_id, expires_at, revoked_at from sessions where token_hash=?")]
      (.setString st 1 (sha256-hex token))
      (with-open [rs (.executeQuery st)]
        (when (.next rs)
          (let [expires (.getString rs "expires_at")]
            (when (and (nil? (.getString rs "revoked_at"))
                       (.isAfter (.toInstant (OffsetDateTime/parse expires)) (Instant/now)))
              (.getString rs "account_id"))))))))

(defn- prefs-conn [prefs-db]
  (let [c (DriverManager/getConnection (str "jdbc:sqlite:" prefs-db))]
    (with-open [s (.createStatement c)]
      (.execute s "create table if not exists prefs (account_id text primary key, doc text not null, updated_at text not null)"))
    c))

(defn read-prefs [prefs-db account]
  (with-open [c (prefs-conn prefs-db)
              st (.prepareStatement c "select doc from prefs where account_id=?")]
    (.setString st 1 account)
    (with-open [rs (.executeQuery st)]
      (if (.next rs) (.getString rs "doc") "{}"))))

(defn write-prefs! [prefs-db account doc]
  (with-open [c (prefs-conn prefs-db)
              st (.prepareStatement c (str "insert into prefs values (?,?,?) on conflict(account_id) "
                                           "do update set doc=excluded.doc, updated_at=excluded.updated_at"))]
    (.setString st 1 account)
    (.setString st 2 doc)
    (.setString st 3 (str (Instant/now)))
    (.executeUpdate st)))

(defn- reply! [^HttpExchange ex status ^String body]
  (let [h (.getResponseHeaders ex)
        origin (.getFirst (.getRequestHeaders ex) "Origin")]
    (when (origins origin)
      (.set h "Access-Control-Allow-Origin" origin)
      (.set h "Access-Control-Allow-Credentials" "true")
      (.set h "Access-Control-Allow-Methods" "GET, PUT, OPTIONS")
      (.set h "Access-Control-Allow-Headers" "Content-Type")
      (.set h "Vary" "Origin"))
    (.set h "Content-Type" "application/json; charset=utf-8")
    (.set h "Cache-Control" "no-store")
    (let [b (.getBytes body "UTF-8")]
      (.sendResponseHeaders ex status (if (pos? (alength b)) (alength b) -1))
      (when (pos? (alength b)) (with-open [o (.getResponseBody ex)] (.write o b))))
    (.close ex)))

(defn- handle [{:keys [accounts-db prefs-db]} ^HttpExchange ex]
  (try
    (let [method (.getRequestMethod ex)
          path (.getPath (.getRequestURI ex))]
      (cond
        (not= path "/reader/prefs") (reply! ex 404 "{\"error\":\"not here\"}")
        (= method "OPTIONS") (reply! ex 204 "")
        :else
        (let [token (cookie (.getFirst (.getRequestHeaders ex) "Cookie") "smile_account")
              account (account-of accounts-db token)]
          (cond
            (nil? account) (reply! ex 200 "{\"signed_in\":false}")
            (= method "GET") (reply! ex 200 (read-prefs prefs-db account))
            (= method "PUT")
            (let [body (slurp (.getRequestBody ex) :encoding "UTF-8")
                  parsed (j/read-value body)]
              (if (and (map? parsed) (< (count body) 200000))
                (do (write-prefs! prefs-db account (j/write-value-as-string parsed))
                    (reply! ex 200 "{\"saved\":true}"))
                (reply! ex 400 "{\"error\":\"expected one JSON object\"}")))
            :else (reply! ex 405 "{\"error\":\"GET or PUT\"}")))))
    (catch Exception e
      (reply! ex 500 (j/write-value-as-string {:error (.getMessage e)})))))

(defn start!
  [{:keys [port accounts-db prefs-db]
    :or {port 4466 accounts-db default-accounts-db prefs-db default-prefs-db}}]
  (when @server (.stop ^HttpServer @server 0))
  (let [cfg {:accounts-db accounts-db :prefs-db prefs-db}
        s (HttpServer/create (InetSocketAddress. "127.0.0.1" (int port)) 0)]
    (.createContext s "/" (reify HttpHandler (handle [_ ex] (handle cfg ex))))
    (.start s)
    (reset! server s)
    (println "reader prefs on http://127.0.0.1:" port "/reader/prefs, accounts from" accounts-db)
    s))

(defn stop! []
  (when-let [s @server] (.stop ^HttpServer s 0) (reset! server nil)))

(defn -main [& _]
  (start! {})
  @(promise))
