"""
Model training script for video quality analysis.

This script trains an Isolation Forest model on quality reports from videos
that are known to be good. The model learns what "normal" quality looks like
and can then detect anomalies in new videos.
"""
import argparse
import glob
import json
import sys
from pathlib import Path

import numpy as np
from qoe_ai import train_isolation_forest, save_model


def main():
    parser = argparse.ArgumentParser(
        description="Train quality anomaly detection model on baseline videos"
    )
    parser.add_argument(
        "--reports-glob",
        required=True,
        help="Pattern matching quality report files from baseline videos (e.g., 'good_videos\\*_report.json')"
    )
    parser.add_argument(
        "--model-out",
        default="qoe_iforest.joblib",
        help="Where to save the trained model (default: qoe_iforest.joblib)"
    )
    parser.add_argument(
        "--contamination",
        type=float,
        default=0.02,
        help="Expected percentage of outliers in training data, typically 0.01-0.05 (default: 0.02)"
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Print progress messages"
    )
    
    args = parser.parse_args()
    
    # Locate all matching report files
    paths = sorted(glob.glob(args.reports_glob, recursive=True))
    
    if not paths:
        print(f"Error: No report files matched: {args.reports_glob}", file=sys.stderr)
        print("Make sure you've processed videos first with process_video.py", file=sys.stderr)
        return 1
    
    if args.verbose:
        print(f"Found {len(paths)} report files")
        print("Loading features from reports...")
    
    # Collect all feature vectors from the reports
    X_all = []
    feature_names = None
    skipped = 0
    
    for p in paths:
        try:
            with open(p, "r", encoding="utf-8") as f:
                r = json.load(f)
            
            wf = r.get("window_features")
            if not wf:
                if args.verbose:
                    print(f"  Warning: {Path(p).name} has no window_features, skipping")
                skipped += 1
                continue
            
            if feature_names is None:
                feature_names = wf["feature_names"]
            
            for w in wf["windows"]:
                X_all.append(np.array(w["x"], dtype=np.float32))
            
            if args.verbose and len(paths) <= 10:
                print(f"  Loaded: {Path(p).name} ({len(wf['windows'])} windows)")
        
        except Exception as e:
            print(f"  Error loading {Path(p).name}: {e}", file=sys.stderr)
            skipped += 1
            continue
    
    if not X_all:
        print("Error: No features found in reports.", file=sys.stderr)
        print("Ensure reports were generated with process_video.py", file=sys.stderr)
        return 1
    
    if args.verbose:
        print(f"\nLoaded {len(X_all)} total windows")
        if skipped > 0:
            print(f"Skipped {skipped} files with errors")
        print(f"Features: {feature_names}")
        print(f"\nTraining model...")
        print(f"  Algorithm: Isolation Forest")
        print(f"  Trees: 300")
        print(f"  Contamination: {args.contamination}")
    
    # Combine all feature vectors and train
    X = np.stack(X_all, axis=0)
    
    if args.verbose:
        print(f"  Shape: {X.shape[0]} samples × {X.shape[1]} features")
    
    model = train_isolation_forest(X, contamination=args.contamination)
    
    # Persist the model to disk
    save_model(model, args.model_out)
    
    print(f"\n[SUCCESS] Trained model on {X.shape[0]} windows with {X.shape[1]} features")
    print(f"[SUCCESS] Model saved to: {args.model_out}")
    
    if args.verbose:
        print("\nNext steps:")
        print(f"  1. Score a video: python score_report.py <report.json> --model {args.model_out}")
        print(f"  2. Or batch score: python score_report.py test_runs/**/*_report.json --model {args.model_out}")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
