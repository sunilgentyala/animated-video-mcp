import hashlib
import json
import math
import uuid

def validate(spec):
    if not isinstance(spec, dict) or set(spec) != {"title", "target_seconds", "scenes"}:
        raise ValueError("Expected title, target_seconds and scenes only")
    def text(value, limit):
        if not isinstance(value, str) or not 1 <= len(value.strip()) <= limit:
            raise ValueError("Invalid text length")
        if any(ord(c) < 32 or ord(c) > 126 for c in value):
            raise ValueError("This renderer currently supports printable ASCII English only")
        return value.strip()
    target = spec["target_seconds"]
    if type(target) is not int or not 180 <= target <= 240:
        raise ValueError("Target must be an integer between 180 and 240 seconds")
    scenes = spec["scenes"]
    if not isinstance(scenes, list) or not 6 <= len(scenes) <= 24:
        raise ValueError("Expected 6-24 scenes")
    clean = []
    for scene in scenes:
        if not isinstance(scene, dict) or set(scene) != {"title", "narration", "tokens"}:
            raise ValueError("Invalid scene fields")
        if not isinstance(scene["tokens"], list) or not 1 <= len(scene["tokens"]) <= 3:
            raise ValueError("Expected 1-3 token labels")
        clean.append({"title": text(scene["title"], 42),
                      "narration": text(scene["narration"], 280),
                      "tokens": [text(v, 14) for v in scene["tokens"]]})
    return {"title": text(spec["title"], 60), "target_seconds": target, "scenes": clean}

def canonical(spec):
    return json.dumps(validate(spec), sort_keys=True, separators=(",", ":"))

def fingerprint(spec):
    return hashlib.sha256(canonical(spec).encode()).hexdigest()

def frame_plan(spec, fps=12):
    spec = validate(spec)
    if type(fps) is not int or not 1 <= fps <= 30:
        raise ValueError("Invalid frame rate")
    total = spec["target_seconds"] * fps
    quotient, remainder = divmod(total, len(spec["scenes"]))
    return [quotient + (i < remainder) for i in range(len(spec["scenes"]))]

def identifier(value):
    if not isinstance(value, str) or str(uuid.UUID(value)) != value:
        raise ValueError("Invalid canonical job ID")
    return value
