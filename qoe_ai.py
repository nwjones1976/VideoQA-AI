"""
Quality of Experience (QoE) analysis module.

This module handles the conversion of video quality events into statistical
features and provides anomaly detection capabilities using Isolation Forest.
"""
import math
from dataclasses import dataclass
from typing import List, Dict, Any, Tuple, Optional

import numpy as np
from joblib import dump, load
from sklearn.ensemble import IsolationForest


@dataclass
class QoEWindow:
    """Represents a time window with extracted features and quality metrics."""
    start: float
    end: float
    features: Dict[str, float]
    anomaly_score: float
    is_anomaly: bool


def _overlap(a0: float, a1: float, b0: float, b1: float) -> float:
    """
    Calculate the overlap duration between two time intervals.
    
    Returns the number of seconds that overlap, or 0 if no overlap.
    """
    return max(0.0, min(a1, b1) - max(a0, b0))


def events_to_windows(
    events: List[Dict[str, Any]],
    duration: float,
    window_s: float = 10.0,
    hop_s: float = 10.0,
) -> Tuple[np.ndarray, List[Tuple[float, float]], List[str]]:
    """
    Transform quality events into windowed feature vectors for analysis.

    This function divides the video timeline into fixed-size windows and computes
    statistics about quality events (freezes, black frames, silence) within each window.

    Args:
        events: Quality events from video detectors
        duration: Total video length in seconds
        window_s: Size of each analysis window in seconds
        hop_s: Distance between window starts (use same as window_s for no overlap)

    Returns:
        Feature matrix (n_windows x n_features)
        List of window time ranges as (start, end) tuples
        Names of the computed features
    """
    if duration <= 0:
        raise ValueError("duration must be > 0")

    # Prepare events - ensure all have valid time ranges
    norm = []
    for e in events:
        kind = e.get("kind")
        s = float(e.get("start", 0.0))
        end = e.get("end")
        
        # If no end time, try to get duration from metadata
        if end is None:
            dur = float((e.get("meta") or {}).get("duration", 0.0))
            end = s + dur if dur > 0 else s
        
        end = float(end)
        if end <= s:
            continue
        norm.append({"kind": kind, "start": s, "end": end})

    # Types of quality issues we track
    kinds = ["freeze", "black", "silence"]

    windows: List[Tuple[float, float]] = []
    feats: List[List[float]] = []

    # Slide window across the video timeline
    t = 0.0
    while t < duration:
        w0 = t
        w1 = min(duration, t + window_s)
        windows.append((w0, w1))

        # Compute features for this window
        row = []
        
        # For each event type, calculate total duration and count within window
        for k in kinds:
            total = 0.0
            count = 0.0
            for e in norm:
                if e["kind"] != k:
                    continue
                ov = _overlap(e["start"], e["end"], w0, w1)
                if ov > 0:
                    total += ov
                    count += 1.0
            row.append(total)
            row.append(count)

        # Calculate percentage-based features
        wlen = max(1e-6, w1 - w0)  # Avoid division by zero
        freeze_s = row[0]
        black_s = row[2]
        silence_s = row[4]

        # What percentage of this window had each type of issue?
        row.append(freeze_s / wlen)
        row.append(black_s / wlen)
        row.append(silence_s / wlen)

        # Overall impairment metrics
        impair_s = freeze_s + black_s + silence_s
        row.append(impair_s)
        row.append(impair_s / wlen)

        feats.append(row)
        t += hop_s

    feature_names = [
        "freeze_seconds", "freeze_count",
        "black_seconds", "black_count",
        "silence_seconds", "silence_count",
        "freeze_pct", "black_pct", "silence_pct",
        "impair_seconds", "impair_pct"
    ]

    X = np.array(feats, dtype=np.float32)
    return X, windows, feature_names


def train_isolation_forest(
    X_train: np.ndarray,
    contamination: float = 0.02,
    random_state: int = 42,
) -> IsolationForest:
    """
    Train an anomaly detection model on quality features.
    
    The Isolation Forest algorithm learns what "normal" quality patterns look like
    from the training data, then can identify unusual patterns in new videos.
    
    Args:
        X_train: Feature matrix from training videos
        contamination: Expected percentage of outliers (typically 0.01-0.05)
        random_state: Random seed for reproducible results
        
    Returns:
        Trained model ready for scoring new videos
    """
    model = IsolationForest(
        n_estimators=300,
        contamination=contamination,
        random_state=random_state,
        n_jobs=-1,
    )
    model.fit(X_train)
    return model


def save_model(model: IsolationForest, path: str):
    """Save trained model to disk"""
    dump(model, path)


def load_model(path: str) -> IsolationForest:
    """Load trained model from disk"""
    return load(path)


def score_windows(model: IsolationForest, X: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """
    Evaluate video windows for anomalies using the trained model.
    
    Returns:
        anomaly_score: Higher values indicate more unusual patterns
        is_anomaly: Boolean flags marking detected anomalies
    """
    # The model's decision_function returns higher scores for normal patterns,
    # so we invert it to get anomaly scores
    normal_score = model.decision_function(X)
    anomaly_score = -normal_score
    
    # Binary classification: -1 means anomaly, 1 means normal
    is_anomaly = (model.predict(X) == -1)
    
    return anomaly_score, is_anomaly


def summarize_timeline(
    windows: List[Tuple[float, float]],
    anomaly_score: np.ndarray,
    is_anomaly: np.ndarray,
    top_k: int = 10,
) -> Dict[str, Any]:
    """
    Create a summary of detected quality issues over time.
    
    This groups consecutive problem windows into "incidents" and identifies
    the worst moments in the video.
    
    Args:
        windows: Time ranges for each analysis window
        anomaly_score: Anomaly score for each window
        is_anomaly: Whether each window was flagged as anomalous
        top_k: How many of the worst windows to return
        
    Returns:
        Dictionary with top problematic windows and grouped incidents
    """
    # Find the worst windows
    idx_sorted = np.argsort(-anomaly_score)
    top = []
    for i in idx_sorted[:top_k]:
        top.append({
            "start": float(windows[i][0]),
            "end": float(windows[i][1]),
            "anomaly_score": float(anomaly_score[i]),
            "is_anomaly": bool(is_anomaly[i]),
        })

    # Group consecutive anomaly windows into incidents
    incidents = []
    i = 0
    while i < len(windows):
        if not is_anomaly[i]:
            i += 1
            continue
        
        # Found an anomaly - find where the incident ends
        start = windows[i][0]
        max_score = float(anomaly_score[i])
        j = i
        
        # Keep going while windows are consecutive and anomalous
        while j + 1 < len(windows) and is_anomaly[j + 1] and math.isclose(windows[j][1], windows[j + 1][0], abs_tol=1e-6):
            j += 1
            max_score = max(max_score, float(anomaly_score[j]))
        
        end = windows[j][1]
        incidents.append({
            "start": float(start),
            "end": float(end),
            "max_anomaly_score": max_score,
            "duration": float(end - start)
        })
        i = j + 1

    return {"top_windows": top, "incidents": incidents}
