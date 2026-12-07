"""Adaptadores opcionais, independentes do agente e sem dependências Python externas."""

from .services import (
    AdapterError,
    eleven_tts_spec,
    eleven_voices,
    fish_tts_spec,
    openverse_search,
    synthesize,
)
from .local_tools import (
    installed_tools,
    whisper_transcribe,
    ytdlp_download,
    ytdlp_metadata,
)
from .whisper_cpp import whisper_cpp_transcribe

__all__ = [
    "AdapterError", "fish_tts_spec", "eleven_tts_spec", "synthesize",
    "eleven_voices", "openverse_search", "installed_tools",
    "whisper_transcribe", "whisper_cpp_transcribe", "ytdlp_metadata", "ytdlp_download",
]
