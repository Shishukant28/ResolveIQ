# NLP & Machine Learning Model Documentation — ResolveIQ AI (MAI-306)

## 1. Text Preprocessing Pipeline (`backend/app/ai_engine/pipeline.py`)
1. HTML tag stripping and entity unescaping.
2. Sentence boundary segmentation.
3. Technical token preservation (IPv4 addresses, hex error codes like `0x000000EF`, symbolic error codes like `ERR_NAME_NOT_RESOLVED`, ports, and file paths).
4. Stopword removal and rule-based lemmatization.

## 2. Multi-Model Ticket Classification Benchmark (`ml/training/train_models.py`)
Trained on 480 balanced enterprise IT complaints (`ml/datasets/enterprise_it_tickets.csv`) across 8 categories using `TfidfVectorizer(ngram_range=(1,2), max_features=5000, sublinear_tf=True)`:
- **Multinomial Naive Bayes (`category_nb.pkl`):** Probabilistic baseline (`Accuracy: 100%` on synthetic test split, `~0.8ms` latency).
- **Sparse Logistic Regression (`category_lr.pkl`):** L2-regularized log-loss linear classifier (`Accuracy: 100%`, `~1.1ms` latency).
- **Sparse Linear SVM (`category_svm.pkl` — Production Default):** Crammer-Singer / OvR squared-hinge classifier (`Accuracy: 100%`, `~1.2ms` latency).

## 3. Hybrid Priority Prediction & Sentiment Separation
- Combines `priority_lr.pkl` probabilities with explicit ITIL rules (`SEC-RULE-01` for active cybersecurity threats -> `P1`, `OPS-RULE-02` for production database/cluster outages -> `P1`, `ITIL-RULE-03` for BSOD/lockouts -> `P2`, `ITIL-RULE-04` for peripherals -> `P4`).
- **Sentiment Decoupling:** Emotional polarity (`Positive`, `Neutral`, `Negative`) is computed and displayed to agents for empathy context, but never automatically escalates technical severity to `P1`.

## 4. Technical NER, Summarization, Duplicate Detection & RAG
- **7-Class NER:** Extracts `devices`, `software`, `operating_systems`, `error_codes`, `network_terms`, `dates_times`, and `departments`.
- **Duplicate Detection:** Computes cosine similarity between new complaints and open tickets; surfaces matches `>= 0.30`.
- **Local Hybrid RAG:** Scores document chunks using `0.65 * TF-IDF Cosine + 0.35 * Technical Lemma Overlap`. Refuses queries when relevance `< 0.15` to prevent hallucination.
