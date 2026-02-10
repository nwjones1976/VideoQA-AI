"""
Video quality analysis and report generation.

This script processes video files to detect quality issues and generate
detailed reports suitable for quality monitoring and machine learning.
"""
import argparse
import json
import sys
from pathlib import Path
from dataclasses import asdict
from typing import Dict, Any

from video_detector import run_ffmpeg_detector, get_video_info, DetectorEvent
from qoe_ai import events_to_windows


def summarize_events(events: list[DetectorEvent]) -> Dict[str, Any]:
    """
    Compile statistics from detected quality events.
    
    Groups events by type and calculates counts and total durations.
    """
    by_kind = {"freeze": [], "black": [], "silence": []}
    
    for e in events:
        if e.kind in by_kind:
            by_kind[e.kind].append(e)
    
    summary = {}
    for kind, evts in by_kind.items():
        if not evts:
            summary[kind] = {
                "count": 0,
                "total_duration": 0.0,
                "events": []
            }
            continue
        
        total_dur = sum((e.meta or {}).get("duration", 0.0) for e in evts)
        summary[kind] = {
            "count": len(evts),
            "total_duration": round(total_dur, 3),
            "events": [
                {
                    "start": e.start,
                    "end": e.end,
                    "duration": (e.meta or {}).get("duration", 0.0)
                }
                for e in evts
            ]
        }
    
    return summary


def calculate_qoe_score(summary: Dict[str, Any], duration: float) -> Dict[str, Any]:
    """
    Calculate a quality score using heuristic rules.
    
    This provides a quick quality assessment (0-100) before running the ML model.
    The score considers both the severity and frequency of quality issues.
    """
    if duration <= 0:
        return {"score": 0, "grade": "N/A", "details": "Invalid duration"}
    
    # Calculate what percentage of the video had each type of issue
    freeze_pct = (summary["freeze"]["total_duration"] / duration) * 100
    black_pct = (summary["black"]["total_duration"] / duration) * 100
    silence_pct = (summary["silence"]["total_duration"] / duration) * 100
    
    # Start with perfect score and deduct points for issues
    # Different issue types have different severity weights
    score = 100.0
    score -= freeze_pct * 5   # Video freezes are critical
    score -= black_pct * 4    # Black frames are severe
    score -= silence_pct * 3  # Silence is moderate
    
    # Also penalize for number of incidents (frequent brief issues are bad too)
    score -= summary["freeze"]["count"] * 0.5
    score -= summary["black"]["count"] * 0.3
    score -= summary["silence"]["count"] * 0.2
    
    score = max(0.0, min(100.0, score))
    
    # Assign letter grade based on score
    if score >= 90:
        grade = "EXCELLENT"
    elif score >= 75:
        grade = "GOOD"
    elif score >= 60:
        grade = "FAIR"
    elif score >= 40:
        grade = "POOR"
    else:
        grade = "CRITICAL"
    
    return {
        "score": round(score, 2),
        "grade": grade,
        "details": {
            "freeze_impact_pct": round(freeze_pct, 3),
            "black_impact_pct": round(black_pct, 3),
            "silence_impact_pct": round(silence_pct, 3),
        }
    }


def process_video_file(
    input_file: str,
    output_json: str = None,
    window_size: float = 10.0,
    hop_size: float = 10.0,
    verbose: bool = False
) -> Dict[str, Any]:
    """
    Analyse a video file and create a detailed quality report.
    
    This is the main processing function that:
    1. Extracts video metadata
    2. Runs quality detectors (freeze, black, silence)
    3. Calculates a heuristic quality score
    4. Generates ML-ready features
    5. Saves results to JSON
    
    Args:
        input_file: Path to video file to analyse
        output_json: Where to save the report (optional)
        window_size: Analysis window duration in seconds
        hop_size: Spacing between windows in seconds
        verbose: Whether to print progress updates
        
    Returns:
        Complete report as a dictionary
    """
    input_path = Path(input_file)
    
    if not input_path.exists():
        raise FileNotFoundError(f"Input file not found: {input_file}")
    
    if verbose:
        print(f"Processing: {input_file}")
        print("Step 1/3: Getting video information...")
    
    # Extract metadata using ffprobe
    video_info = get_video_info(input_file)
    duration = video_info.get("duration", 0.0)
    
    if verbose:
        print(f"  Duration: {duration:.2f}s")
        print(f"  Format: {video_info.get('format', 'unknown')}")
        if "video" in video_info:
            v = video_info["video"]
            print(f"  Video: {v.get('codec')} {v.get('width')}x{v.get('height')} @ {v.get('fps'):.2f}fps")
        if "audio" in video_info:
            a = video_info["audio"]
            print(f"  Audio: {a.get('codec')} {a.get('sample_rate')}Hz {a.get('channels')}ch")
    
    if verbose:
        print("\nStep 2/3: Running quality detectors (this may take a while)...")
    
    # Run FFmpeg analysis to find quality issues
    events = run_ffmpeg_detector(input_file)
    
    if verbose:
        print(f"  Detected {len(events)} events")
    
    # Generate summary statistics and quality score
    summary = summarize_events(events)
    qoe_score = calculate_qoe_score(summary, duration)
    
    if verbose:
        print(f"\nQuality Score: {qoe_score['score']}/100 ({qoe_score['grade']})")
        print(f"  Freezes: {summary['freeze']['count']} ({summary['freeze']['total_duration']:.2f}s)")
        print(f"  Black frames: {summary['black']['count']} ({summary['black']['total_duration']:.2f}s)")
        print(f"  Silence: {summary['silence']['count']} ({summary['silence']['total_duration']:.2f}s)")
    
    if verbose:
        print("\nStep 3/3: Extracting windowed features for ML...")
    
    # Convert events to feature vectors for machine learning
    events_dict = [asdict(e) for e in events]
    X, win_ranges, feature_names = events_to_windows(
        events=events_dict,
        duration=duration,
        window_s=window_size,
        hop_s=hop_size
    )
    
    if verbose:
        print(f"  Created {len(win_ranges)} windows with {len(feature_names)} features each")
    
    # Assemble the complete report
    report = {
        "file": str(input_path.absolute()),
        "video_info": video_info,
        "qoe_score": qoe_score,
        "summary": summary,
        "window_features": {
            "window_s": window_size,
            "hop_s": hop_size,
            "feature_names": feature_names,
            "windows": [
                {
                    "start": float(a),
                    "end": float(b),
                    "x": X[i].tolist()
                }
                for i, (a, b) in enumerate(win_ranges)
            ]
        }
    }
    
    # Save to file if requested
    if output_json:
        output_path = Path(output_json)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)
        if verbose:
            print(f"\nReport saved to: {output_json}")
    
    return report


def main():
    parser = argparse.ArgumentParser(
        description="Analyse video quality and generate ML-ready reports"
    )
    parser.add_argument("input", help="Input video file (TS, MP4, etc.)")
    parser.add_argument(
        "-o", "--output",
        help="Output JSON report path (default: <input>_report.json)"
    )
    parser.add_argument(
        "--window-size",
        type=float,
        default=10.0,
        help="Window size in seconds for feature extraction (default: 10.0)"
    )
    parser.add_argument(
        "--hop-size",
        type=float,
        default=10.0,
        help="Hop size in seconds for windowing (default: 10.0)"
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Print progress messages"
    )
    
    args = parser.parse_args()
    
    # Determine output path
    if args.output:
        output_path = args.output
    else:
        input_path = Path(args.input)
        output_path = str(input_path.with_suffix("")) + "_report.json"
    
    try:
        process_video_file(
            input_file=args.input,
            output_json=output_path,
            window_size=args.window_size,
            hop_size=args.hop_size,
            verbose=args.verbose
        )
        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
