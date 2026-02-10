"""
Video quality detection using FFmpeg filters.

This module wraps FFmpeg's freezedetect, blackdetect, and silencedetect filters
to identify common video quality issues.
"""
import json
import re
import subprocess
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import List, Dict, Any, Optional


@dataclass
class DetectorEvent:
    """
    Represents a single quality issue detected in the video.
    
    Attributes:
        kind: Type of issue - "freeze", "black", or "silence"
        start: When the issue begins (seconds)
        end: When the issue ends (seconds)
        meta: Additional information like duration
    """
    kind: str
    start: float
    end: Optional[float] = None
    meta: Optional[Dict[str, Any]] = None


def run_ffmpeg_detector(
    input_file: str,
    freeze_threshold: float = 0.5,
    freeze_noise: float = 0.001,
    black_threshold: float = 0.02,
    silence_threshold: str = "-50dB",
    silence_duration: float = 0.5,
) -> List[DetectorEvent]:
    """
    Analyse video for quality issues using FFmpeg.
    
    Args:
        input_file: Path to the video file
        freeze_threshold: Minimum freeze duration to detect (seconds)
        freeze_noise: How much pixel change to tolerate in freeze detection
        black_threshold: Darkness level for black frame detection (0=pure black, 1=white)
        silence_threshold: Audio level for silence detection (typically -50dB to -30dB)
        silence_duration: Minimum silence duration to detect (seconds)
        
    Returns:
        List of detected quality issues
    """
    # Build the FFmpeg filter chain
    # We chain three filters: freezedetect -> blackdetect -> silencedetect
    filter_str = (
        f"[0:v]freezedetect=n={freeze_noise}:d={freeze_threshold}[v1];"
        f"[v1]blackdetect=d={freeze_threshold}:pix_th={black_threshold}[v2];"
        f"[0:a]silencedetect=n={silence_threshold}:d={silence_duration}[a1]"
    )
    
    cmd = [
        "ffmpeg",
        "-i", input_file,
        "-filter_complex", filter_str,
        "-map", "[v2]",
        "-map", "[a1]",
        "-f", "null",
        "-"
    ]
    
    try:
        result = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=3600  # 1 hour timeout
        )
        stderr = result.stderr
    except subprocess.TimeoutExpired:
        raise RuntimeError("FFmpeg timed out")
    except FileNotFoundError:
        raise RuntimeError("FFmpeg not found. Please install FFmpeg and add it to PATH")
    
    return parse_detector_log(stderr)


def parse_detector_log(log: str) -> List[DetectorEvent]:
    """
    Extract quality events from FFmpeg's log output.
    
    FFmpeg writes detection results to stderr. This function parses that output
    to extract freeze, black frame, and silence events.
    
    Args:
        log: The stderr text from FFmpeg
        
    Returns:
        Parsed list of quality events
    """
    events = []
    
    # Regex patterns to match FFmpeg's detector output format
    # Freeze detector reports: freeze_start, freeze_end, freeze_duration
    freeze_start_re = re.compile(r'lavfi\.freezedetect\.freeze_start:\s*([\d.]+)')
    freeze_end_re = re.compile(r'lavfi\.freezedetect\.freeze_end:\s*([\d.]+)')
    freeze_duration_re = re.compile(r'lavfi\.freezedetect\.freeze_duration:\s*([\d.]+)')
    
    # Black detector reports all info on one line
    black_re = re.compile(
        r'black_start:\s*([\d.]+)\s+black_end:\s*([\d.]+)\s+black_duration:\s*([\d.]+)'
    )
    
    # Silence detector reports: silence_start, silence_end, silence_duration
    silence_start_re = re.compile(r'silence_start:\s*([\d.]+)')
    silence_end_re = re.compile(r'silence_end:\s*([\d.]+)')
    silence_duration_re = re.compile(r'silence_duration:\s*([\d.]+)')
    
    lines = log.split('\n')
    
    # Some detectors report events across multiple lines, so we track partial events
    pending_freeze = None
    pending_silence = None
    
    for line in lines:
        # Parse freeze events (reported across multiple lines)
        if 'freezedetect' in line:
            m = freeze_start_re.search(line)
            if m:
                pending_freeze = {"start": float(m.group(1))}
            
            m = freeze_end_re.search(line)
            if m and pending_freeze:
                pending_freeze["end"] = float(m.group(1))
            
            m = freeze_duration_re.search(line)
            if m and pending_freeze:
                duration = float(m.group(1))
                events.append(DetectorEvent(
                    kind="freeze",
                    start=pending_freeze["start"],
                    end=pending_freeze.get("end", pending_freeze["start"] + duration),
                    meta={"duration": duration}
                ))
                pending_freeze = None
        
        # Parse black frame events (all info on one line)
        if 'blackdetect' in line:
            m = black_re.search(line)
            if m:
                events.append(DetectorEvent(
                    kind="black",
                    start=float(m.group(1)),
                    end=float(m.group(2)),
                    meta={"duration": float(m.group(3))}
                ))
        
        # Parse silence events (reported across multiple lines)
        if 'silencedetect' in line:
            m = silence_start_re.search(line)
            if m:
                pending_silence = {"start": float(m.group(1))}
            
            m = silence_end_re.search(line)
            if m and pending_silence:
                pending_silence["end"] = float(m.group(1))
            
            m = silence_duration_re.search(line)
            if m and pending_silence:
                duration = float(m.group(1))
                events.append(DetectorEvent(
                    kind="silence",
                    start=pending_silence["start"],
                    end=pending_silence.get("end", pending_silence["start"] + duration),
                    meta={"duration": duration}
                ))
                pending_silence = None
    
    return events


def get_video_info(input_file: str) -> Dict[str, Any]:
    """
    Extract technical metadata from a video file.
    
    Uses ffprobe to get information about codecs, resolution, duration, bitrates, etc.
    
    Args:
        input_file: Path to the video file
        
    Returns:
        Metadata dictionary with video/audio stream info
    """
    cmd = [
        "ffprobe",
        "-v", "quiet",
        "-print_format", "json",
        "-show_format",
        "-show_streams",
        input_file
    ]
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if result.returncode != 0:
            raise RuntimeError(f"ffprobe failed: {result.stderr}")
        
        data = json.loads(result.stdout)
        
        # Find video and audio streams
        video_stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), None)
        audio_stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), None)
        format_info = data.get("format", {})
        
        # Build basic info dictionary
        info = {
            "duration": float(format_info.get("duration", 0)),
            "size": int(format_info.get("size", 0)),
            "bitrate": int(format_info.get("bit_rate", 0)),
            "format": format_info.get("format_name", "unknown"),
        }
        
        if video_stream:
            info["video"] = {
                "codec": video_stream.get("codec_name", "unknown"),
                "width": video_stream.get("width", 0),
                "height": video_stream.get("height", 0),
                "fps": eval(video_stream.get("r_frame_rate", "0/1")) if "/" in str(video_stream.get("r_frame_rate", "0/1")) else 0,
                "bitrate": int(video_stream.get("bit_rate", 0)) if video_stream.get("bit_rate") else 0,
            }
        
        if audio_stream:
            info["audio"] = {
                "codec": audio_stream.get("codec_name", "unknown"),
                "sample_rate": int(audio_stream.get("sample_rate", 0)),
                "channels": audio_stream.get("channels", 0),
                "bitrate": int(audio_stream.get("bit_rate", 0)) if audio_stream.get("bit_rate") else 0,
            }
        
        return info
        
    except subprocess.TimeoutExpired:
        raise RuntimeError("ffprobe timed out")
    except FileNotFoundError:
        raise RuntimeError("ffprobe not found. Please install FFmpeg and add it to PATH")
    except json.JSONDecodeError:
        raise RuntimeError("Failed to parse ffprobe output")
