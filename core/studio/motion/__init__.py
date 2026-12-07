"""Backend de motion graphics independente de Codex/Claude."""
from .renderer import normalize_spec, render_motion_clip, render_motion_frame

__all__=["normalize_spec","render_motion_clip","render_motion_frame"]
