"""
Sparse Linear Classifiers for Fast Thread-Safe CPU Execution.
"""
import numpy as np
from sklearn.naive_bayes import MultinomialNB

def _csr_matvec_2d(X, W, b):
    n_samples = X.shape[0]
    n_classes = W.shape[0]
    out = np.empty((n_samples, n_classes), dtype=np.float64)
    for c in range(n_classes):
        out[:, c] = X.dot(W[c]) + b[c]
    return out

class SparseLogisticRegression:
    def __init__(self, C: float = 2.5, lr: float = 0.85, epochs: int = 80):
        self.C = C
        self.lr = lr
        self.epochs = epochs
        self.classes_ = None
        self.W = None
        self.b = None

    def fit(self, X, y):
        X_csr = X.tocsr()
        X_csc = X_csr.T.tocsr()
        y_arr = np.asarray(y)
        self.classes_ = np.unique(y_arr)
        n_samples, n_features = X_csr.shape
        n_classes = len(self.classes_)
        class_to_idx = {c: i for i, c in enumerate(self.classes_)}
        Y = np.zeros((n_samples, n_classes), dtype=np.float64)
        for i, label in enumerate(y_arr):
            Y[i, class_to_idx[label]] = 1.0

        self.W = np.zeros((n_classes, n_features), dtype=np.float64)
        self.b = np.zeros(n_classes, dtype=np.float64)
        reg = 1.0 / (self.C * n_samples)

        for _ in range(self.epochs):
            logits = _csr_matvec_2d(X_csr, self.W, self.b)
            logits -= np.max(logits, axis=1, keepdims=True)
            exp_scores = np.exp(logits)
            probs = exp_scores / np.sum(exp_scores, axis=1, keepdims=True)
            diff = (probs - Y) / n_samples
            for c in range(n_classes):
                grad_w = X_csc.dot(diff[:, c]) + reg * self.W[c]
                self.W[c] -= self.lr * grad_w
                self.b[c] -= self.lr * float(np.sum(diff[:, c]))
        return self

    def predict_proba(self, X):
        X_csr = X.tocsr()
        logits = _csr_matvec_2d(X_csr, self.W, self.b)
        logits -= np.max(logits, axis=1, keepdims=True)
        exp_scores = np.exp(logits)
        return exp_scores / np.sum(exp_scores, axis=1, keepdims=True)

    def predict(self, X):
        probs = self.predict_proba(X)
        return self.classes_[np.argmax(probs, axis=1)]

class SparseLinearSVM:
    def __init__(self, C: float = 1.5, lr: float = 0.55, epochs: int = 90):
        self.C = C
        self.lr = lr
        self.epochs = epochs
        self.classes_ = None
        self.W = None
        self.b = None

    def fit(self, X, y):
        X_csr = X.tocsr()
        X_csc = X_csr.T.tocsr()
        y_arr = np.asarray(y)
        self.classes_ = np.unique(y_arr)
        n_samples, n_features = X_csr.shape
        n_classes = len(self.classes_)
        class_to_idx = {c: i for i, c in enumerate(self.classes_)}
        Y = np.full((n_samples, n_classes), -1.0, dtype=np.float64)
        for i, label in enumerate(y_arr):
            Y[i, class_to_idx[label]] = 1.0

        self.W = np.zeros((n_classes, n_features), dtype=np.float64)
        self.b = np.zeros(n_classes, dtype=np.float64)
        reg = 1.0 / (self.C * n_samples)

        for ep in range(self.epochs):
            scores = _csr_matvec_2d(X_csr, self.W, self.b)
            margins = 1.0 - Y * scores
            active = (margins > 0).astype(np.float64)
            dscores = (-2.0 * Y * margins * active) / n_samples
            step = self.lr / (1.0 + 0.005 * ep)
            for c in range(n_classes):
                grad_w = X_csc.dot(dscores[:, c]) + reg * self.W[c]
                self.W[c] -= step * grad_w
                self.b[c] -= step * float(np.sum(dscores[:, c]))
        return self

    def decision_function(self, X):
        return _csr_matvec_2d(X.tocsr(), self.W, self.b)

    def predict_proba(self, X):
        scores = self.decision_function(X) * 2.2
        scores -= np.max(scores, axis=1, keepdims=True)
        exp_s = np.exp(scores)
        return exp_s / np.sum(exp_s, axis=1, keepdims=True)

    def predict(self, X):
        scores = self.decision_function(X)
        return self.classes_[np.argmax(scores, axis=1)]
