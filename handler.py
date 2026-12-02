"""Runpod Serverless worker for Framera AI Odyssey 1 Ultra.

One prompt becomes a finished film up to a minute long, with the same characters in
every shot, dialogue, sound and music. The worker is a light CPU client: the film is
made by the Framera API with your own Framera API key, so no GPU is needed here.
"""

from __future__ import annotations

import os
import time
from typing import Any

import requests
import runpod

API = os.environ.get("FRAMERA_API_BASE", "https://api.framera.ai").rstrip("/")
POLL_SECONDS = 10
RESOLUTIONS = ("480p", "720p", "1080p")
ASPECT_RATIOS = ("16:9", "9:16", "1:1", "21:9", "4:3", "3:4")
DURATIONS = tuple(range(5, 61, 5))


class InputError(ValueError):
    """The job input is not valid; the message is shown to the caller."""


def film_body(job_input: dict[str, Any]) -> dict[str, Any]:
    """The Framera create-film body from a Runpod job input. Raises InputError."""
    prompt = str(job_input.get("prompt") or "").strip()
    if not prompt:
        raise InputError("prompt is required: who is in it, where it happens, what changes, and the mood.")
    duration = int(job_input.get("duration_seconds", 10))
    if duration not in DURATIONS:
        raise InputError("duration_seconds must be 5 to 60 in steps of 5.")
    resolution = str(job_input.get("resolution", os.environ.get("DEFAULT_RESOLUTION", "720p")))
    if resolution not in RESOLUTIONS:
        raise InputError(f"resolution must be one of {', '.join(RESOLUTIONS)}.")
    ratio = str(job_input.get("aspect_ratio", "16:9"))
    if ratio not in ASPECT_RATIOS:
        raise InputError(f"aspect_ratio must be one of {', '.join(ASPECT_RATIOS)}.")
    body: dict[str, Any] = {
        "prompt": prompt,
        "durationSeconds": duration,
        "resolution": resolution,
        "aspectRatio": ratio,
        "sound": bool(job_input.get("sound", True)),
    }
    if job_input.get("image"):
        body["image"] = str(job_input["image"])
    if job_input.get("end_image"):
        body["endImage"] = str(job_input["end_image"])
    return body


def api_key(job_input: dict[str, Any]) -> str:
    key = str(job_input.get("api_key") or os.environ.get("FRAMERA_API_KEY") or "").strip()
    if not key:
        raise InputError("Set FRAMERA_API_KEY on the endpoint (create a key at https://developer.framera.ai).")
    return key


def call(method: str, path: str, key: str | None = None, body: dict[str, Any] | None = None) -> dict[str, Any]:
    headers = {"User-Agent": "framera-runpod-hub/1.0.0"}
    if key:
        headers["Authorization"] = f"Bearer {key}"
    res = requests.request(method, f"{API}{path}", json=body, headers=headers, timeout=60)
    data = res.json() if res.content else {}
    if not res.ok:
        message = (data.get("error") or {}).get("message") if isinstance(data, dict) else None
        raise RuntimeError(message or f"Framera API error {res.status_code}")
    return data


def result_of(job: dict[str, Any]) -> dict[str, Any]:
    video = next((o.get("url") for o in job.get("outputs") or [] if o.get("type") == "video"), None)
    return {
        "job_id": job.get("id"),
        "status": job.get("status"),
        "video_url": video,
        "price_usd": (job.get("price") or {}).get("amount"),
        "error": (job.get("error") or {}).get("message"),
    }


def handler(job: dict[str, Any]) -> dict[str, Any]:
    job_input = job.get("input") or {}
    action = str(job_input.get("action", "film"))
    try:
        if action not in ("film", "quote", "status", "info"):
            raise InputError("action must be film, quote, status or info.")
        if action == "info":
            health = call("GET", "/health")
            return {
                "model": "odyssey-1-ultra",
                "api": API,
                "api_status": health.get("status", "ok"),
                "durations": list(DURATIONS),
                "resolutions": list(RESOLUTIONS),
                "aspect_ratios": list(ASPECT_RATIOS),
            }
        key = api_key(job_input)
        if action == "status":
            job_id = str(job_input.get("job_id") or "").strip()
            if not job_id:
                raise InputError("job_id is required for action status.")
            return result_of(call("GET", f"/v1/jobs/{job_id}", key))
        body = film_body(job_input)
        if action == "quote":
            quote = call("POST", "/v1/quotes", key, {"product": "video", "body": body})
            return {"price_usd": (quote.get("price") or {}).get("amount")}

        created = call("POST", "/v1/videos", key, body)
        if not job_input.get("wait", True):
            return result_of(created)
        current = created
        while current.get("status") not in ("succeeded", "failed", "cancelled"):
            time.sleep(POLL_SECONDS)
            try:
                current = call("GET", f"/v1/jobs/{created['id']}", key)
            except (requests.RequestException, RuntimeError):
                continue
            runpod.serverless.progress_update(job, f"Framera film {current.get('status')}")
        result = result_of(current)
        if current.get("status") != "succeeded":
            return {"error": result["error"] or "The film could not be made. A film that fails is never charged.", **result}
        return result
    except InputError as err:
        return {"error": str(err)}
    except (requests.RequestException, RuntimeError) as err:
        return {"error": str(err)}


if __name__ == "__main__":
    runpod.serverless.start({"handler": handler})
