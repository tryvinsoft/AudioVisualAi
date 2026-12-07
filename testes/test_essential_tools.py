"""Integrações locais reais opcionais; nenhuma rede remota nem API paga."""
import argparse
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch
from core.studio.adapters.local_tools import _url,_tool,ROOT
from core.studio.adapters.transcription_cli import register,execute
from scripts.validate_essential_tools import fixture,validate_whisper,validate_ytdlp,word_error_rate


class EssentialContractsTests(unittest.TestCase):
    def test_http_loopback_is_explicit_and_remote_http_stays_blocked(self):
        with self.assertRaises(ValueError):
            _url("http://127.0.0.1/video.mp4")
        self.assertEqual(_url("http://127.0.0.1/video.mp4",True),"http://127.0.0.1/video.mp4")
        with self.assertRaises(ValueError):
            _url("http://example.com/video.mp4",True)

    def test_word_error_rate_is_measured_without_punctuation_bias(self):
        self.assertEqual(word_error_rate("Bom dia","Bom dia!"),0)
        self.assertEqual(word_error_rate("Bom dia","Boa noite"),1)

    def test_transcribe_cli_passes_explicit_backend_options(self):
        parser=argparse.ArgumentParser()
        register(parser.add_subparsers(dest="command"))
        args=parser.parse_args(["transcribe","input.wav","output","--language","pt","--threads","2"])
        with patch("core.studio.adapters.transcription_cli.whisper_cpp_transcribe",return_value=Path("output/transcript.json")) as call:
            self.assertEqual(execute(args)["backend"],"whisper-cpp")
            self.assertEqual(call.call_args.kwargs["language"],"pt")
            self.assertEqual(call.call_args.kwargs["threads"],2)


class EssentialLiveTests(unittest.TestCase):
    @unittest.skipUnless((ROOT/"ferramentas/vendor/whisper.cpp-v1.9.6/build/bin/whisper-cli").is_file() and (ROOT/"ferramentas/models/whisper/ggml-tiny.bin").is_file() and (ROOT/"ferramentas/vendor/test-fixtures/bom-dia-cc0.mp3").is_file(),"Runtime/modelo/fixture locais não instalados")
    def test_real_portuguese_transcription_and_subtitle_outputs(self):
        with tempfile.TemporaryDirectory() as temp:
            value=validate_whisper(Path(temp),fixture())
            self.assertEqual(value["normalized_wer"],0)
            self.assertEqual(value["reference_word_count"],2)
            self.assertTrue(value["segments"])

    @unittest.skipUnless(shutil.which("ffmpeg") and (ROOT/"ferramentas/vendor/yt-dlp-2026.12.06/yt-dlp_linux").is_file(),"Runtime local yt-dlp/FFmpeg ausente")
    def test_real_ytdlp_metadata_and_authorized_loopback_download(self):
        with tempfile.TemporaryDirectory() as temp:
            try:
                value=validate_ytdlp(Path(temp))
            except PermissionError:
                self.skipTest("Sandbox proíbe sockets; executar prova loopback com permissão de rede")
            self.assertTrue(value["passed"])
            self.assertEqual(value["sha256_original"],value["sha256_downloaded"])


if __name__=="__main__":
    unittest.main()
