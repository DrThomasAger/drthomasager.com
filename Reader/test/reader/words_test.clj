(ns reader.words-test
  "What a word is and how words group for the eye, from reader.words.
  Run with  clojure -J-Xmx512m -M:test  from the Reader folder, or at a REPL
  (require 'reader.words-test :reload) (clojure.test/run-tests 'reader.words-test)"
  (:require [clojure.test :refer [deftest is testing]]
            [clojure.string :as str]
            [reader.words :as w]))

(defn- grouped [sentence]
  (let [t (str/split sentence #" ")]
    (mapv (fn [[a b]] (str/join " " (subvec t a b))) (w/units t (repeat (count t) 0)))))

(deftest splitting-on-the-six-spaces
  (testing "the six white space characters separate words"
    (is (= ["lotus" "bloom" "dawn" "river" "light" "seed"]
           (w/split "lotus bloom\tdawn\nriver\u000Blight\fseed"))))
  (testing "a no-break space stays inside a word, the same in Java and in the browser"
    (is (= ["golden hour"] (w/split "golden hour"))))
  (testing "leading and trailing space make no empty words"
    (is (= ["sunflower"] (w/split "   sunflower \n"))))
  (testing "an empty text node has no words"
    (is (= [] (w/split "")))
    (is (= [] (w/split " \n\t ")))))

(deftest parts-keep-every-character
  (doseq [s ["metta for all beings" "  two  spaces\tand\na line " "single" "(: smile :)"]]
    (is (= s (apply str (w/parts s))) (str "parts rejoin to " (pr-str s)))))

(deftest space-is-recognised
  (is (w/space? " \t\n"))
  (is (not (w/space? "lotus")))
  (is (not (w/space? " lotus "))))

(deftest walking-a-tree
  (let [tree [:article [:p "kind words"] [:aside "a quiet note"] [:p [:em "gentle"] " rain"]]
        adapter {:kind (fn [n] (if (string? n) :text :element))
                 :tag (fn [n] (name (first n)))
                 :children (fn [n] (vec (rest n)))}
        seen (atom [])]
    (w/walk adapter [tree] #(swap! seen conj %))
    (testing "aside is skipped, text nodes come in document order"
      (is (= ["kind words" "gentle" " rain"] @seen)))))

(deftest fixation-units
  (testing "the example sentence groups as the eye reads it"
    (is (= ["An agent" "is a pattern" "of cause" "and effect." "It is" "in the loop."]
           (grouped "An agent is a pattern of cause and effect. It is in the loop."))))
  (testing "a long word stands alone"
    (is (= ["Compassionate" "kindness"] (grouped "Compassionate kindness"))))
  (testing "a short word ending a sentence ends its unit"
    (is (= ["Let it be." "Sunlight"] (grouped "Let it be. Sunlight"))))
  (testing "a comma ends a unit"
    (is (= ["Yes," "the lotus"] (grouped "Yes, the lotus"))))
  (testing "a short last word stays a unit of its own"
    (is (= ["Bright" "joy"] (grouped "Bright joy"))))
  (testing "units cover every word once, in order"
    (let [t (str/split "a b c d e f g h i j k" #" ")
          us (w/units t (repeat (count t) 0))]
      (is (= (range (count t)) (mapcat (fn [[a b]] (range a b)) us)))))
  (testing "a unit never crosses from one block to the next"
    (let [t ["of" "light" "in" "the" "garden"]
          us (w/units t [1 1 1 2 2])]
      (is (every? (fn [[a b]] (apply = (subvec [1 1 1 2 2] a b))) us))))
  (testing "no words, no units"
    (is (= [] (w/units [] [])))))
