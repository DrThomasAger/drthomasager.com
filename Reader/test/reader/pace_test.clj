(ns reader.pace-test
  "A reader's pace as a record of facts, from reader.pace."
  (:require [clojure.test :refer [deftest is testing]]
            [reader.pace :as p]))

(defn- manual [id slug wpm & {:keys [inst sub tags effort] :or {inst 1 sub "Agent Engineering" tags ["memory"] effort 1}}]
  {:id id :attr :manual :slug slug :inst inst :value {:wpm wpm :sub sub :tags tags :effort effort}})

(defn- measured [id wpm & {:keys [inst effort] :or {inst 1 effort 1}}]
  {:id id :attr :measured :slug "x" :inst inst :value {:wpm wpm :effort effort}})

(def memory {:slug "memory" :sub "Agent Engineering" :tags ["memory"] :effort 1})

(deftest joining-records
  (let [a [(manual "a" "memory" 311 :inst 5) (measured "m1" 250 :inst 2)]
        b [(measured "m1" 250 :inst 2) (measured "m2" 260 :inst 3)]]
    (testing "every fact once"
      (is (= #{"a" "m1" "m2"} (set (map :id (p/join a b))))))
    (testing "order of joining makes no difference"
      (is (= (p/join a b) (p/join b a))))
    (testing "joining again changes nothing"
      (is (= (p/join a b) (p/join (p/join a b) b))))
    (testing "oldest first"
      (is (= [2 3 5] (map :inst (p/join a b)))))))

(deftest compacting
  (let [many (for [i (range 77)] (measured (str "m" i) 240 :inst i))
        hand [(manual "h1" "memory" 300 :inst 1) (manual "h2" "memory" 333 :inst 99)]
        kept (p/compact (concat many hand))]
    (is (= 60 (count (filter #(= :measured (:attr %)) kept))))
    (is (= ["h2"] (map :id (filter #(= :manual (:attr %)) kept))) "latest hand-set pace per article")))

(deftest natural-pace
  (testing "nothing measured, nothing natural"
    (is (nil? (p/natural []))))
  (testing "two measurements are too few"
    (is (nil? (p/natural [(measured "a" 200) (measured "b" 300)]))))
  (testing "the median of three"
    (is (= 250 (p/natural [(measured "a" 200) (measured "b" 250) (measured "c" 400)]))))
  (testing "a harder article's measurement counts as faster on a median article"
    (is (== 264 (p/natural (for [i (range 3)] (measured (str i) 240 :effort 1.1))))))
  (testing "a seed from the first store counts until real measurements arrive"
    (is (= 222 (p/natural [{:id "v1-base" :attr :measured :inst 0 :value {:wpm 222 :effort 1 :seed true}}])))))

(deftest where-an-article-begins
  (testing "a new reader begins at 238"
    (is (= [238 :default] (p/current [] memory))))
  (testing "a pace set by hand on the article wins there"
    (is (= [311 :own] (p/current [(manual "a" "memory" 311)] memory))))
  (testing "the latest hand-set pace wins"
    (is (= [333 :own] (p/current [(manual "a" "memory" 311 :inst 1) (manual "b" "memory" 333 :inst 2)] memory))))
  (testing "a similar article begins from a pace set on its neighbour"
    (let [[wpm why] (p/current [(manual "a" "agency" 300)] memory)]
      (is (= :similar why))
      (is (= 300 wpm))))
  (testing "an article far apart in difficulty and topic is left alone"
    (is (= [238 :default]
           (p/current [(manual "a" "tibet" 150 :sub "Buddhism" :tags ["translation"] :effort 1.6)] memory))))
  (testing "a harder article begins slower"
    (let [[wpm _] (p/current [] (assoc memory :effort 1.2))]
      (is (< wpm 238))))
  (testing "paces stay between 100 and 600"
    (is (= 600 (first (p/current [(manual "a" "agency" 2000)] memory))))
    (is (= 100 (first (p/current [] (assoc memory :effort 9)))))))

(deftest the-five-choices
  (testing "around 238 for a new reader"
    (is (= [179 238 298 357 476] (p/choices [] memory))))
  (testing "the middle choice is the natural pace here"
    (is (= 238 (p/natural-here [] memory)))))

(deftest carrying-the-first-store
  (let [facts (p/from-v1 {:base 260 :t 9 :articles {:ai-agent-vs-subagent {:wpm 333 :t 7 :sub "Agent Engineering" :tags ["x"]}}})]
    (is (= #{"v1-base" "v1-ai-agent-vs-subagent"} (set (map :id facts))))
    (is (= [333 :own] (p/current facts {:slug "ai-agent-vs-subagent"})))
    (is (= 260 (p/natural facts)))))
