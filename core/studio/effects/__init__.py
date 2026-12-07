"""Biblioteca de efeitos: uma implementação, usada pela CLI e pela timeline."""
from .base import CATEGORIES, REGISTRY, Ctx, normalize
from . import text, components, imaging, camera, tracking  # noqa: F401 — registram os efeitos
from .engine import apply_events, catalog, demo_frame, render_effect, track_video

__all__ = ["CATEGORIES", "REGISTRY", "Ctx", "normalize", "apply_events", "catalog", "demo_frame", "render_effect", "track_video"]
