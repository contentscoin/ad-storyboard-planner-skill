"""Platform profiles for vertical-first social placements and friends.

A profile carries the format grammar for one placement: aspect ratio, useful
runtimes, how long the hook has to land, whether sound is on by default, and how
on-screen text should be treated. Unknown platforms resolve to ``generic`` with a
warning rather than an error.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Tuple

logger = logging.getLogger(__name__)

KOREAN_TEXT_NOTE = (
    "Keep Korean on-screen copy short. Composite final typography manually or render it with a "
    "Korean-safe text system; do not rely on image generation for long Korean copy."
)

REQUIRED_PROFILE_KEYS: Tuple[str, ...] = (
    "aspect_ratio",
    "recommended_runtime_sec",
    "max_runtime_sec",
    "hook_window_sec",
    "sound_default",
    "caption_policy",
    "safe_area_note",
    "cta_style",
    "text_render_note",
)

PLATFORM_PROFILES: Dict[str, Dict[str, Any]] = {
    "instagram_reels": {
        "aspect_ratio": "9:16",
        "recommended_runtime_sec": [15, 30],
        "max_runtime_sec": 90,
        "hook_window_sec": 2,
        "sound_default": "on",
        "caption_policy": "burned-in captions required; assume many viewers still watch muted",
        "safe_area_note": "keep key subject and text inside the middle 80% vertically; UI covers top and bottom bands",
        "cta_style": "single spoken or on-screen action in the last beat, plus a sticker-safe zone",
        "text_render_note": KOREAN_TEXT_NOTE,
    },
    "youtube_shorts": {
        "aspect_ratio": "9:16",
        "recommended_runtime_sec": [15, 30, 60],
        "max_runtime_sec": 60,
        "hook_window_sec": 2,
        "sound_default": "on",
        "caption_policy": "burned-in captions recommended; title text carries the first impression",
        "safe_area_note": "avoid the bottom 15% where the title and channel row sit",
        "cta_style": "verbal CTA plus one short on-screen line; no multi-step ask",
        "text_render_note": KOREAN_TEXT_NOTE,
    },
    "tiktok": {
        "aspect_ratio": "9:16",
        "recommended_runtime_sec": [15, 30],
        "max_runtime_sec": 60,
        "hook_window_sec": 1,
        "sound_default": "on",
        "caption_policy": "native-style captions; sound and text carry the joke together",
        "safe_area_note": "keep the right 15% clear of the action rail and the bottom 20% clear of the caption block",
        "cta_style": "one native-feeling action; avoid ad-formal CTA language",
        "text_render_note": KOREAN_TEXT_NOTE,
    },
    "youtube_in_stream": {
        "aspect_ratio": "16:9",
        "recommended_runtime_sec": [15, 30, 60],
        "max_runtime_sec": 180,
        "hook_window_sec": 5,
        "sound_default": "on",
        "caption_policy": "captions optional but recommended; audio-led storytelling is viable",
        "safe_area_note": "keep the lower-right clear of the skip control",
        "cta_style": "single end-frame action with brand memory held for the last beat",
        "text_render_note": KOREAN_TEXT_NOTE,
    },
    "meta_feed": {
        "aspect_ratio": "4:5",
        "recommended_runtime_sec": [15, 30],
        "max_runtime_sec": 60,
        "hook_window_sec": 3,
        "sound_default": "off",
        "caption_policy": "captions required; the spot must read fully with sound off",
        "safe_area_note": "keep text out of the top and bottom 10% where feed chrome overlaps",
        "cta_style": "one action matching the feed CTA button label",
        "text_render_note": KOREAN_TEXT_NOTE,
    },
    "generic": {
        "aspect_ratio": "9:16",
        "recommended_runtime_sec": [15, 30, 60],
        "max_runtime_sec": 180,
        "hook_window_sec": 3,
        "sound_default": "on",
        "caption_policy": "captions recommended by default",
        "safe_area_note": "keep key subject and text away from all four edges",
        "cta_style": "one action only",
        "text_render_note": KOREAN_TEXT_NOTE,
    },
}

ALIASES: Dict[str, str] = {
    "reels": "instagram_reels",
    "reel": "instagram_reels",
    "instagram": "instagram_reels",
    "instagram reels": "instagram_reels",
    "instagram_reels": "instagram_reels",
    "ig reels": "instagram_reels",
    "ig": "instagram_reels",
    "릴스": "instagram_reels",
    "인스타 릴스": "instagram_reels",
    "인스타그램": "instagram_reels",
    "shorts": "youtube_shorts",
    "yt shorts": "youtube_shorts",
    "youtube shorts": "youtube_shorts",
    "youtube_shorts": "youtube_shorts",
    "쇼츠": "youtube_shorts",
    "유튜브 쇼츠": "youtube_shorts",
    "tiktok": "tiktok",
    "tik tok": "tiktok",
    "틱톡": "tiktok",
    "youtube": "youtube_in_stream",
    "youtube in stream": "youtube_in_stream",
    "youtube_in_stream": "youtube_in_stream",
    "in-stream": "youtube_in_stream",
    "유튜브": "youtube_in_stream",
    "feed": "meta_feed",
    "meta feed": "meta_feed",
    "meta_feed": "meta_feed",
    "facebook": "meta_feed",
    "피드": "meta_feed",
    "generic": "generic",
}


def resolve_platform(value: object) -> Tuple[str, Dict[str, Any], List[str]]:
    """Resolve a user-supplied platform string to ``(profile_id, profile, warnings)``."""
    warnings: List[str] = []

    if value in (None, ""):
        warnings.append("platform missing; using the generic profile")
        return "generic", PLATFORM_PROFILES["generic"], warnings

    key = str(value).strip().lower()
    profile_id = ALIASES.get(key)
    if profile_id is None and key in PLATFORM_PROFILES:
        profile_id = key
    if profile_id is None:
        warnings.append("platform {!r} is not a known profile; using the generic profile".format(value))
        return "generic", PLATFORM_PROFILES["generic"], warnings

    return profile_id, PLATFORM_PROFILES[profile_id], warnings
