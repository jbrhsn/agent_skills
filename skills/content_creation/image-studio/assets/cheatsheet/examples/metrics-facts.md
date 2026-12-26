# Facts for: classification metrics

Reader: someone with a confusion matrix open who forgot which formula answers which question.

## Sources
- S1: https://scikit-learn.org/stable/modules/model_evaluation.html

## Questions
- Q1 How do I calculate precision? > F2
- Q2 How do I calculate recall? > F3
- Q3 How do I calculate F1? > F4
- Q4 How do I calculate accuracy? > F5
- Q5 What do TP, FP, FN and TN mean? > F1
- Q6 When do I look at precision? > F6
- Q7 When do I look at recall? > F7
- Q8 When can I trust accuracy? > F8

## Facts
- F1 [calc] the pond holds 20 things. In the net: 6 fish (TP), 2 boots (FP). Outside: 4 fish (FN), 8 boots (TN)
- F2 [K calc] precision `TP / (TP + FP)`, here `6 / (6 + 2)` = 75%
- F3 [K calc] recall `TP / (TP + FN)`, here `6 / (6 + 4)` = 60%
- F4 [K calc] F1 `2TP / (2TP + FP + FN)`, here `12 / (12 + 2 + 4)` = 67%
- F5 [K calc] accuracy `(TP + TN) / all`, here `(6 + 8) / 20` = 70%
- F6 [K] use precision when a false alarm costs a lot
- F7 [K] use recall when a miss costs a lot
- F8 [K] use accuracy when the classes are about equal in size

## Left out
- Specificity, ROC, AUC, more than two classes
