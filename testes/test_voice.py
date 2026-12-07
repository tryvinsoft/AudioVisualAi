"""Narração por roteiro com rede simulada; nenhum fornecedor é chamado."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from core.studio.adapters import AdapterError, services, voice


class VoiceTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.project = self.base / "projeto"
        self.project.mkdir()
        self.out = self.base / "voz"
        env = patch.dict(os.environ, {"FISH_API_KEY": "segredo", "ELEVENLABS_API_KEY": "segredo"})
        env.start()
        self.addCleanup(env.stop)
        for name in ("validate_project", "require_approval"):
            p = patch.object(voice, name)
            setattr(self, name, p.start())
            self.addCleanup(p.stop)
        self.calls = []

    def fake(self, provider, text, voice_id, output, **kwargs):
        self.calls.append(text)
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "sine=duration=0.5", str(output)], check=True)
        return output

    def run_generate(self, lines=("Olá", "Tchau"), side_effect=None, **kwargs):
        options = {"max_usd": 1, "allow_paid": True, **kwargs}
        with patch.object(services, "synthesize", side_effect=side_effect or self.fake):
            return voice.generate(self.project, "fish", list(lines), "abc", self.out, **options)

    def test_estimate_uses_each_provider_unit(self):
        self.assertEqual(voice.estimate("fish", ["Olá"])["units"], 4)
        self.assertEqual(voice.estimate("elevenlabs", ["Olá"])["units"], 3)
        self.assertEqual(voice.estimate("elevenlabs", ["a" * 1000])["estimated_usd"], .08)
        # Cobrança real observada: o modelo "free" não pode passar por teto zero.
        self.assertEqual(voice.estimate("fish", ["a" * 1000], "s3-pro-free")["estimated_usd"], .015)
        self.assertEqual(voice.estimate("fish", ["a" * 1000])["estimated_usd"], .03)
        with self.assertRaises(ValueError):
            voice.estimate("elevenlabs", ["a"], "sem-preco")

    def test_env_file_loads_only_voice_names_and_keeps_environment(self):
        path = self.base / "chaves"
        path.write_text("FISH_API_KEY=outra\nexport FISH_VOICE_ID='voz1'\nPUBLORA_API_KEY=nao\n# x\n")
        with patch.dict(os.environ, {"FISH_VOICE_ID": ""}):
            os.environ.pop("PUBLORA_API_KEY", None)
            voice.load_env(path)
            self.assertEqual(os.environ["FISH_API_KEY"], "segredo")
            self.assertEqual(os.environ["FISH_VOICE_ID"], "voz1")
            self.assertNotIn("PUBLORA_API_KEY", os.environ)

    def test_missing_or_malformed_key_never_leaks(self):
        with patch.object(services, "_open") as network:
            for value in ("", "seg\nredo"):
                with patch.dict(os.environ, {"FISH_API_KEY": value}), self.assertRaises(AdapterError) as caught:
                    voice.status("fish")
                self.assertNotIn("redo", str(caught.exception))
            network.assert_not_called()

    def test_status_is_read_only_and_omits_account_ids(self):
        with patch.object(services, "_json_request", return_value={"credit": "5", "user_id": "privado"}) as get:
            result = voice.status("fish")
        self.assertEqual(result["credit"], "5")
        self.assertNotIn("privado", json.dumps(result))
        self.assertEqual(get.call_args.args[0], "https://api.fish.audio/wallet/self/api-credit")
        with patch.object(services, "_json_request", return_value={"character_count": 10, "character_limit": 100}):
            self.assertEqual(voice.status("elevenlabs")["remaining"], 90)

    def test_voice_lists_are_normalized(self):
        fish = {"items": [{"_id": "f1", "title": "Ana", "type": "tts"}, {"_id": "x", "type": "svc"}]}
        with patch.object(services, "_json_request", return_value=fish) as get:
            self.assertEqual([v["voice_id"] for v in voice.voices("fish", "ana")["voices"]], ["f1"])
        self.assertIn("language=pt&title=ana", get.call_args.args[0])
        with patch.dict(os.environ, {"FISH_API_KEY": ""}), patch.object(services, "_json_request", return_value=fish) as get:
            voice.voices("fish")
        self.assertEqual(get.call_args.args[1], {})
        self.assertNotIn("licensed", get.call_args.args[0])
        with patch.object(services, "_json_request", return_value=fish) as get:
            voice.voices("fish", licensed=True)
        self.assertIn("licensed=true", get.call_args.args[0])
        with self.assertRaises(ValueError):
            voice.voices("elevenlabs", licensed=True)
        with patch.object(services, "_json_request", return_value={"voices": [{"voice_id": "e1", "name": "Bia"}]}):
            self.assertEqual(voice.voices("elevenlabs")["voices"][0]["voice_id"], "e1")

    def test_guards_block_before_synthesis(self):
        for options in ({"allow_paid": False}, {"max_usd": None}, {"max_usd": float("nan")}, {"max_usd": 0},
                        {"max_usd": 0, "model": "s3-pro-free"}):
            with self.assertRaises((AdapterError, ValueError)):
                self.run_generate(**options)
        self.require_approval.side_effect = ValueError("sem aprovação")
        with self.assertRaises(ValueError):
            self.run_generate()
        self.assertEqual(self.calls, [])

    def test_rerun_after_failure_does_not_pay_twice(self):
        def fail_second(provider, text, *args, **kwargs):
            if text == "Tchau":
                raise AdapterError("falha")
            return self.fake(provider, text, *args, **kwargs)
        with self.assertRaises(AdapterError):
            self.run_generate(side_effect=fail_second)
        result = self.run_generate()
        self.assertEqual(self.calls, ["Olá", "Tchau"])
        self.assertEqual((result["generated"], result["reused"]), (1, 1))
        self.assertEqual(len(result["durations_seconds"]), 2)
        self.assertTrue((self.out / "v2.wav").is_file())
        self.assertNotIn("segredo", (self.out / "voz.json").read_text())

    def test_conversion_failure_keeps_paid_audio(self):
        with patch.object(voice, "_to_wav", side_effect=AdapterError("ffmpeg")), self.assertRaises(AdapterError):
            self.run_generate()
        self.assertEqual(self.run_generate(max_usd=0)["generated"], 0)
        self.assertEqual(len(self.calls), 2)

    def test_changed_text_or_voice_requires_new_folder(self):
        self.run_generate()
        with self.assertRaises(ValueError):
            self.run_generate(("Outro", "Tchau"))
        with self.assertRaises(ValueError):
            self.run_generate(model="drama-3")
        self.assertEqual(len(self.calls), 2)


if __name__ == "__main__":
    unittest.main()
