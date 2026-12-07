"""Contratos e limites das integrações; nenhum fornecedor pago é chamado."""

import io
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import urllib.error

from core.studio.adapters import (
    AdapterError, eleven_tts_spec, fish_tts_spec, synthesize,
    eleven_voices, openverse_search, whisper_transcribe, ytdlp_download, ytdlp_metadata,
)
from core.studio.adapters import local_tools, services


class Response(io.BytesIO):
    def __init__(self, data, content_type="application/json"):
        super().__init__(data)
        self.headers = {"Content-Type": content_type}


class AdapterTests(unittest.TestCase):
    def test_specs_are_offline_and_do_not_read_credentials(self):
        with patch.dict(os.environ, {"FISH_API_KEY": "private-secret"}):
            spec = fish_tts_spec("Olá", "voice123")
        self.assertEqual(spec["url"], "https://api.fish.audio/v1/tts")
        self.assertEqual(spec["body"]["reference_id"], "voice123")
        self.assertEqual(spec["headers"]["model"], "s3-pro")
        self.assertNotIn("private-secret", json.dumps(spec))
        eleven = eleven_tts_spec("Oi", "abc")
        self.assertEqual(eleven["body"]["model_id"], "eleven_multilingual_v2")
        self.assertIn("/v1/text-to-speech/abc?", eleven["url"])

    def test_invalid_specs_and_character_limits(self):
        for fn in (fish_tts_spec, eleven_tts_spec):
            with self.assertRaises(ValueError):
                fn("longer", "abc", max_chars=2)
            with self.assertRaises(ValueError):
                fn("text", "../../other")
        with self.assertRaises(ValueError):
            fish_tts_spec("Oi", "abc", model="invented")

    def test_paid_call_blocked_before_network(self):
        with patch.object(services, "_open") as network:
            with self.assertRaises(AdapterError):
                synthesize("fish", "Oi", "abc", "unused.mp3")
            network.assert_not_called()

    def test_existing_output_blocks_paid_request(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "voice.mp3"
            output.write_bytes(b"original")
            with patch.dict(os.environ, {"FISH_API_KEY": "secret"}), patch.object(services, "_open") as network:
                with self.assertRaises(FileExistsError):
                    synthesize("fish", "Oi", "abc", output, allow_paid=True)
                network.assert_not_called()
            self.assertEqual(output.read_bytes(), b"original")

    def test_audio_stream_saved_and_auth_not_part_of_spec(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "voice.mp3"
            def fake_open(request, timeout):
                self.assertEqual(request.get_header("Authorization"), "Bearer secret")
                self.assertEqual(request.get_header("Model"), "s3-pro")
                return Response(b"ID3fixture", "audio/mpeg")
            with patch.dict(os.environ, {"FISH_API_KEY": "secret"}), patch.object(services, "_open", side_effect=fake_open):
                self.assertEqual(synthesize("fish", "Oi", "abc", output, allow_paid=True), output)
            self.assertEqual(output.read_bytes(), b"ID3fixture")

    def test_empty_or_wrong_content_removes_partial_output(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "voice.mp3"
            for body, mime in ((b"", "audio/mpeg"), (b"error", "application/json")):
                with patch.dict(os.environ, {"ELEVENLABS_API_KEY": "secret"}), patch.object(services, "_open", return_value=Response(body, mime)):
                    with self.assertRaises(AdapterError):
                        synthesize("elevenlabs", "Oi", "abc", output, allow_paid=True)
                self.assertFalse(output.exists())

    def test_http_error_does_not_leak_key_or_body(self):
        error = urllib.error.HTTPError("https://secret.invalid/?token=secret", 401, "secret", {}, io.BytesIO(b"secret"))
        with patch("urllib.request.OpenerDirector.open", side_effect=error):
            with self.assertRaises(AdapterError) as caught:
                services._open(object(), 10)
        self.assertNotIn("secret", str(caught.exception))
        self.assertIn("401", str(caught.exception))

    def test_redirect_is_never_forwarded(self):
        self.assertIsNone(services._NoRedirect().redirect_request(None, None, 302, "redirect", {}, "https://other.invalid"))

    def test_voice_search_uses_account_and_preserves_pagination(self):
        fixture = {"voices": [{"voice_id": "actual-id", "name": "Mario - Excited"}], "has_more": True, "next_page_token": "cursor"}
        with patch.dict(os.environ, {"ELEVENLABS_API_KEY": "secret"}), patch.object(services, "_json_request", return_value=fixture) as fetch:
            result = eleven_voices("Mario - Excited")
        self.assertEqual(result["voices"][0]["voice_id"], "actual-id")
        self.assertTrue(result["has_more"])
        self.assertIn("Mario+-+Excited", fetch.call_args.args[0])
        self.assertEqual(fetch.call_args.args[1], {"xi-api-key": "secret"})

    def test_openverse_validates_kind_and_preserves_license(self):
        fixture = {"results": [{"id": "x", "license": "by", "license_version": "4.0", "foreign_landing_url": "https://source.invalid"}]}
        with patch.object(services, "_json_request", return_value=fixture) as fetch:
            result = openverse_search("door slam", kind="audio", page_size=2)
        self.assertEqual(result["results"][0]["license"], "by")
        self.assertIn("/v1/audio/?q=door+slam&page_size=2", fetch.call_args.args[0])
        with self.assertRaises(ValueError):
            openverse_search("x", kind="video")
        with self.assertRaises(ValueError):
            openverse_search("x", page_size=100)

    def test_invalid_json_does_not_pass_as_result(self):
        for data in (b"not json", b"[]"):
            with patch.object(services, "_open", return_value=Response(data)):
                with self.assertRaises(AdapterError):
                    services._json_request("https://api.openverse.org/v1/audio/")

    def test_metadata_uses_no_shell_and_no_config(self):
        completed = subprocess.CompletedProcess([], 0, '{"id":"video"}', "")
        with patch.object(local_tools.shutil, "which", return_value="/usr/bin/yt-dlp"), patch.object(local_tools.subprocess, "run", return_value=completed) as run:
            self.assertEqual(ytdlp_metadata("https://example.invalid/video"), {"id": "video"})
        args, kwargs = run.call_args
        self.assertIn("--skip-download", args[0])
        self.assertIn("--ignore-config", args[0])
        self.assertEqual(args[0][-2:], ["--", "https://example.invalid/video"])
        self.assertNotIn("shell", kwargs)
        self.assertEqual(kwargs["timeout"], 30)

    def test_download_requires_authorization_and_exclusive_directory(self):
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "download"
            with self.assertRaises(AdapterError):
                ytdlp_download("https://example.invalid/video", target)
            self.assertFalse(target.exists())
            with patch.object(local_tools.shutil, "which", return_value="yt-dlp"):
                target.mkdir()
                with self.assertRaises(FileExistsError):
                    ytdlp_download("https://example.invalid/video", target, authorized=True)

    def test_no_url_schemes_or_credentials_pass_to_subprocess(self):
        for url in ("file:///etc/passwd", "-x", "http://example.invalid", "https://user:password@example.invalid"):
            with self.assertRaises(ValueError):
                ytdlp_metadata(url)

    def test_whisper_requires_existing_checkpoint_and_never_downloads(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            source = base / "original.wav"
            source.write_bytes(b"fixture")
            target = base / "transcripts"
            with patch.object(local_tools.subprocess, "run") as run:
                with self.assertRaises(ValueError):
                    whisper_transcribe(source, "tiny", target)
                run.assert_not_called()
            model = base / "tiny.pt"
            model.write_bytes(b"trusted-checkpoint-fixture")
            def fake_run(command, **kwargs):
                (target / "original.json").write_text('{"text":"Olá"}')
                return subprocess.CompletedProcess(command, 0, "", "")
            with patch.object(local_tools.shutil, "which", return_value="whisper"), patch.object(local_tools.subprocess, "run", side_effect=fake_run) as run:
                result = whisper_transcribe(source, model, target)
            self.assertEqual(result, target / "original.json")
            command = run.call_args.args[0]
            self.assertEqual(command[command.index("--model") + 1], str(model.resolve()))
            self.assertEqual(command[command.index("--device") + 1], "cpu")

    def test_whisper_zero_exit_without_output_is_failure(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            source, model = base / "audio.wav", base / "model.pt"
            source.touch()
            model.touch()
            with patch.object(local_tools.shutil, "which", return_value="whisper"), patch.object(local_tools, "_run", return_value="Skipping audio"):
                with self.assertRaises(AdapterError):
                    whisper_transcribe(source, model, base / "out")

    def test_timeout_and_subprocess_errors_are_sanitized(self):
        for effect in (subprocess.TimeoutExpired(["secret"], 1), OSError("secret")):
            with patch.object(local_tools.subprocess, "run", side_effect=effect):
                with self.assertRaises(AdapterError) as caught:
                    local_tools._run(["tool"], 1)
                self.assertNotIn("secret", str(caught.exception))


if __name__ == "__main__":
    unittest.main()
