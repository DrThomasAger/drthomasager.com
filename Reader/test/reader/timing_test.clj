(ns reader.timing-test
  "Which word Listen lights, and when it looks again, from reader.timing."
  (:require [clojure.test :refer [deftest is testing]]
            [reader.timing :as t]))

(def lotus [[0.1 0.26] [0.27 0.5] [0.51 0.88] [0.9 1.03] [2.42 2.56]])

(deftest the-word-being-said
  (testing "before the first word nothing is lit"
    (is (= -1 (t/index-at lotus 0.0)))
    (is (= -1 (t/index-at lotus 0.09))))
  (testing "a word is lit from its very start"
    (is (= 0 (t/index-at lotus 0.1)))
    (is (= 1 (t/index-at lotus 0.27))))
  (testing "between two words the earlier stays lit"
    (is (= 3 (t/index-at lotus 1.5))))
  (testing "after the last word the last stays lit"
    (is (= 4 (t/index-at lotus 99))))
  (testing "no times, nothing lit"
    (is (= -1 (t/index-at [] 1.0))))
  (testing "546 words, every start finds its own word"
    (let [many (vec (for [k (range 546)] [(* k 0.4) (+ (* k 0.4) 0.3)]))]
      (is (every? #(= % (t/index-at many (+ 0.0001 (* % 0.4)))) (range 546))))))

(deftest when-to-look-again
  (testing "the wait reaches exactly the next word's start at rate 1"
    (is (== 110 (t/next-wait-ms [[0 1] [1.11 2]] 0 1.0 1))))
  (testing "a faster rate shortens the wait"
    (is (== 55 (t/next-wait-ms [[0 1] [1.11 2]] 0 1.0 2))))
  (testing "a long gap is read again within a quarter second"
    (is (== 250 (t/next-wait-ms [[0 1] [9 10]] 0 1 1))))
  (testing "a word about to begin is read again in 15 ms, not at once"
    (is (== 15 (t/next-wait-ms [[0 1] [2 3]] 0 1.9999 1))))
  (testing "after the last word the wait is a quarter second"
    (is (== 250 (t/next-wait-ms [[0 1] [2 3]] 1 2.5 1))))
  (testing "before the first word, the wait is to the first start"
    (is (== 100 (t/next-wait-ms [[0.1 0.2]] -1 0.0 1))))
  (testing "a rate of zero is read as a tenth, so the wait stays finite"
    (is (== 250 (t/next-wait-ms [[0 1] [1.11 2]] 0 1.0 0)))))
