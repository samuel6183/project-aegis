# Research note: initial synthetic screening evaluation

## Question
Can pre-withdrawal behavioural signals prioritize anomalous requests while preserving legitimate withdrawal access?

A reproducible synthetic experiment generates a latent fraud label first, then draws overlapping behavioural signals conditionally on that label. The generator is deliberately simplified; it is not fitted to exchange records. Training uses seed 101 (12,000 records), calibration seed 202 (5,000), baseline test seed 301 (8,000), and a shifted test seed 303 (8,000). The second test reduces the prevalence of several observable indicators among synthetic fraud cases. Logistic regression uses class-balanced training, with a threshold selected to maximize calibration recall under a 10% false-positive-rate constraint. Baseline policy is fixed. Test records never select the threshold.

| Independent test | Method | Recall | Precision | False-positive rate |
|---|---|---:|---:|---:|
| Baseline | Rule hold or block | 76.21% | 20.35% | 11.22% |
| Baseline | Logistic candidate | 89.66% | 28.79% | 8.34% |
| Shifted | Rule hold or block | 55.31% | 17.36% | 10.65% |
| Shifted | Logistic candidate | 80.06% | 30.29% | 7.45% |

Threshold: 0.46. The rule policy hard-block only has a baseline recall of 25.17%; holds are not prevented losses. Class imbalance explains why even good-looking recall has modest precision. Neither policy covers every scenario; 139 of 311 synthetic positives in shifted data are not flagged by the operational rule policy. These findings are demonstration-only and depend on generator assumptions. No financial savings, measured live fraud performance, causal claims, or real exchange readiness are established.

Next: independent labeled examples, time-based holdout with drift, multi-seed confidence intervals, review workload/latency and cost-sensitive policy evaluation. The research candidate is not wired into enforcement.
