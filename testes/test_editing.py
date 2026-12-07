"""Cortes, edição semântica, folhas de estilo e a produção que nasce deles."""
from array import array
from copy import deepcopy
import math
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
import wave

from core.studio.adapters.whisper_cpp import _words as whisper_words
from core.studio.cutting import HOP, cut_plan, plan_cuts
from core.studio.editing import init_edit
from core.studio.effects.engine import demo_frame, writer
from core.studio.render import render_project
from core.studio.semantic import CONCEPTS, detect, plan_visuals, read_number
from core.studio.sfx import LENGTHS, samples, write_sfx
from core.studio.storage import ROOT, json_text, read_json
from core.studio.styles import check_library, learn_style, load_sheet, override, resolve_style, save_sheet
from core.studio.validation import validate_project


def speak(text, start=0.0, step=.3, p=.9):
    return [{"text": w, "start": round(start + n * step, 3), "end": round(start + (n + 1) * step, 3), "p": p} for n, w in enumerate(text.split())]


def recording(*phrases, tail=1.0):
    """Nível de áudio e palavras para (início, texto)."""
    words = [w for start, text in phrases for w in speak(text, start)]
    levels = [-70.0] * round((words[-1]["end"] + tail) / HOP)
    for w in words:
        for n in range(round(w["start"] / HOP), round(w["end"] / HOP)):
            levels[n] = -18.0
    return levels, words


class CuttingTests(unittest.TestCase):
    def plan(self, *phrases, **rules):
        levels, words = recording(*phrases)
        return plan_cuts(levels, words, 30, rules)

    def said(self, plan):
        return " ".join(w["text"] for w in plan["words"])

    def test_long_pause_leaves_and_speech_is_never_cut(self):
        phrases = ((1, "Hoje vamos falar de edição."), (5, "Cada corte tem motivo."))
        plan = self.plan(*phrases)
        for start, text in phrases:
            end = start + .3 * len(text.split())
            self.assertTrue(any(s["source_in"] <= start * 30 and s["source_out"] >= end * 30 for s in plan["segments"]), text)
        self.assertLess(plan["duration_frames"], 30 * 4)
        self.assertEqual(sum(s["source_out"] - s["source_in"] for s in plan["segments"]) + sum(r["source_out"] - r["source_in"] for r in plan["removed"]), plan["source_frames"])

    def test_pause_threshold_comes_from_the_style(self):
        phrases = ((1, "Primeira ideia completa aqui."), (3, "Segunda ideia bem diferente."))
        self.assertGreater(self.plan(*phrases, pausa_maxima_s=1.5)["duration_frames"], self.plan(*phrases, pausa_maxima_s=.3)["duration_frames"])

    def test_last_take_wins_and_warning_between_takes_leaves(self):
        plan = self.plan((1, "Abra a pasta do projeto no"), (4, "De novo."), (6, "Abra a pasta do projeto novo."), (9, "Agora salve tudo."))
        self.assertEqual(self.said(plan), "Abra a pasta do projeto novo. Agora salve tudo.")
        self.assertIn("tomada-repetida", {r["reason"] for r in plan["removed"]})

    def test_best_take_can_be_an_earlier_one(self):
        phrases = ((1, "Abra a pasta do projeto novo agora."), (5, "Abra a pasta do projeto novo ag-"))
        self.assertIn("agora.", self.said(self.plan(*phrases, tomada_repetida="melhor")))
        self.assertIn("ag-", self.said(self.plan(*phrases, tomada_repetida="ultima")))
        kept = self.plan(*phrases, tomada_repetida="manter")
        self.assertEqual(len(kept["words"]), 14)

    def test_incomplete_word_without_retake_goes_to_review(self):
        plan = self.plan((1, "O resultado foi impress-"), (5, "Vamos para outro assunto."))
        self.assertIn("palavra-incompleta", {r["kind"] for r in plan["review"]})
        self.assertIn("impress-", self.said(plan))

    def test_early_whisper_times_are_realigned_to_measured_speech(self):
        levels, words = recording((1, "Isso economiza seu tempo."), (4, "A bagunça virou sistema."))
        for w in words[4:]:  # O Whisper costuma iniciar o segmento antes da fala.
            w["start"], w["end"] = w["start"] - 1.2, w["end"] - 1.2
        plan = plan_cuts(levels, words, 30)
        second = next(s for s in plan["segments"] if s["source_in"] > 90)
        at = next(w["start"] for w in plan["words"] if w["text"] == "bagunça")
        self.assertAlmostEqual(at, (second["start_frame"] - second["source_in"]) / 30 + 4.3, delta=.12)

    def test_noisy_audio_is_not_cut(self):
        plan = plan_cuts([-30.0 + (n % 3) for n in range(500)], [], 30)
        self.assertEqual(plan["duration_frames"], plan["source_frames"])
        self.assertTrue(plan["warnings"])

    def test_framing_alternates_without_removing_time(self):
        levels, words = recording((.5, " ".join(["palavra"] * 40)))
        frames = [{"nome": "aberto", "escala": 1, "x": .5, "y": .5}, {"nome": "fechado", "escala": 1.3, "x": .5, "y": .4}]
        plan = plan_cuts(levels, words, 30, {"plano_maximo_s": 4}, frames)
        self.assertGreater(len(plan["segments"]), 2)
        self.assertTrue(all(a["source_out"] == b["source_in"] and a["framing"] != b["framing"] for a, b in zip(plan["segments"], plan["segments"][1:])))

    def test_unknown_rule_is_refused(self):
        with self.assertRaises(ValueError):
            self.plan((1, "Uma frase qualquer aqui."), inventada=1)


class SemanticTests(unittest.TestCase):
    def plan(self, text, **kwargs):
        words = speak(text)
        return plan_visuals(words, 30, round(words[-1]["end"] * 30) + 60, **kwargs)

    def effects(self, text, **kwargs):
        return [v["efeito"] for v in self.plan(text, **kwargs)["insercoes"]]

    def test_numbers_in_portuguese(self):
        for text, value in (("trinta", 30), ("cento e vinte e cinco", 125), ("dois mil e quinhentos", 2500), ("1.250,50", 1250.5), ("três milhões", 3e6), ("30%", 30)):
            with self.subTest(text):
                self.assertEqual(read_number(speak(text), 0)[0], value)

    def test_meaning_selects_the_visual_at_the_spoken_moment(self):
        for text, effect, word in (("Você cria uma pasta para isso", "pasta-animada", "pasta"), ("Isso reduz trinta por cento do trabalho", "contador", "trinta"),
                                   ("A bagunça virou sistema.", "transformacao", "bagunça"), ("Abra o aplicativo agora mesmo", "janela-de-app", "aplicativo")):
            with self.subTest(text):
                item = next(v for v in self.plan(text)["insercoes"] if v["efeito"] == effect)
                spoken = next(w["start"] for w in speak(text) if w["text"] == word)
                self.assertAlmostEqual(item["start_frame"] / 30, spoken, delta=.15)
                self.assertTrue(item["motivo"])

    def test_steps_enter_when_each_one_is_said(self):
        item = next(v for v in self.plan("Primeiro grave a voz, depois corte as pausas, e por fim revise o som.")["insercoes"] if v["efeito"] == "fluxograma")
        self.assertEqual(len(item["opcoes"]["etapas"]), 3)
        self.assertEqual(item["opcoes"]["tempos"], sorted(set(item["opcoes"]["tempos"])))

    def test_silence_when_nothing_concrete_is_said(self):
        self.assertEqual(self.effects("Eu gosto muito de conversar com vocês sobre isso"), [])
        negated = self.plan("Você não precisa de pasta nenhuma")
        self.assertEqual(negated["insercoes"], [])
        self.assertIn("negada", negated["descartadas"][0]["descartado_por"])

    def test_insertions_never_overlap_and_style_limits_them(self):
        text = "Uma pasta com 40 fotos, outra pasta com 50 vídeos e o aplicativo com 60 sons, mais 70 textos e a pasta final."
        result = self.plan(text)["insercoes"]
        self.assertTrue(all(a["end_frame"] <= b["start_frame"] for a, b in zip(result, result[1:])))
        self.assertLessEqual(len(self.plan(text, rules={"maximo_por_minuto": 5})["insercoes"]), 1)
        self.assertNotIn("contador", self.effects(text, rules={"conceitos": [c for c in CONCEPTS if c != "valor"]}))

    def test_agent_cue_is_anchored_and_needs_a_reason(self):
        cue = {"ancora": "conversar", "efeito": "cartao-informativo", "motivo": "Nomeia o tema"}
        text = "Eu gosto muito de conversar com vocês"
        self.assertEqual(self.effects(text, cues=[cue]), ["cartao-informativo"])
        for wrong in ({**cue, "ancora": "ausente"}, {**cue, "motivo": ""}, {**cue, "efeito": "nada"}):
            with self.subTest(wrong), self.assertRaises(ValueError):
                self.plan(text, cues=[wrong])


class StyleTests(unittest.TestCase):
    def test_library_is_valid_and_paths_exist(self):
        result = check_library()
        self.assertGreaterEqual(result["folhas"], 18)
        for path in (ROOT / "biblioteca/folhas-de-estilo").glob("*.json"):
            text = path.read_text()
            for workflow in {v.split('"')[0] for v in text.split('"workflows/')[1:]}:
                self.assertTrue((ROOT / "workflows" / workflow).exists(), f"{path.stem}: workflows/{workflow}")

    def test_parameters_change_by_style_and_by_production(self):
        self.assertGreater(len({json_text(load_sheet(p.stem)["corte"]) for p in (ROOT / "biblioteca/folhas-de-estilo").glob("*.json")}), 8)
        self.assertEqual(resolve_style("podcast-cortes", changes=["corte.pausa_maxima_s=0.9"])["folha"]["corte"]["pausa_maxima_s"], .9)
        for wrong in ("corte.inventado=1", "corte.pausa_maxima_s=muito", "status=validado"):
            with self.subTest(wrong), self.assertRaises(ValueError):
                override(load_sheet("podcast-cortes"), [wrong])

    def test_unreviewed_or_unproven_sheet_is_not_published(self):
        with tempfile.TemporaryDirectory() as temp:
            base, draft = deepcopy(load_sheet("talking-head")), Path(temp) / "r.json"
            base["id"] = "nova-folha"
            draft.write_text(json_text({**base, "gancho": "A INTERPRETAR: gancho"}))
            with self.assertRaisesRegex(ValueError, "gancho"):
                save_sheet(draft, Path(temp) / "x")
            draft.write_text(json_text({**base, "status": "validado", "evidencias": ["teste"]}))
            with self.assertRaisesRegex(ValueError, "aprovação"):
                save_sheet(draft, Path(temp) / "x")
            draft.write_text(json_text(base))
            (Path(temp) / "x").mkdir()
            self.assertTrue(Path(save_sheet(draft, Path(temp) / "x")["sheet"]).is_file())
            with self.assertRaises(FileExistsError):
                save_sheet(draft, Path(temp) / "x")


class SoundAndWordsTests(unittest.TestCase):
    def test_sounds_are_audible_unclipped_and_reproducible(self):
        for name in LENGTHS:
            with self.subTest(name):
                values = samples(name)
                self.assertEqual(list(values), list(samples(name)))
                self.assertTrue(.05 < max(map(abs, values)) < 1)

    def test_whisper_tokens_become_words(self):
        token = lambda text, a, b: {"text": text, "offsets": {"from": a, "to": b}, "p": .8}
        words = whisper_words([{"tokens": [token("[_BEG_]", 0, 0), token(" edi", 100, 300), token("ção", 300, 500), token(".", 500, 900), token(" Fim", 900, 1200)]}], 2)
        self.assertEqual([(w["text"], w["start"], w["end"]) for w in words], [("edição.", .1, .5), ("Fim", .9, 1.2)])


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg necessário")
class EditTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)

    def record(self, *phrases, name="gravacao.mp4", freeze=None):
        levels, words = recording(*phrases)
        audio = array("h")
        for n, level in enumerate(levels):
            audio.extend(round(9000 * math.sin(2 * math.pi * 220 * (n * 160 + k) / 16000)) if level > -40 else 0 for k in range(160))
        with wave.open(str(self.dir / "a.wav"), "wb") as out:
            out.setparams((1, 2, 16000, 0, "NONE", ""))
            out.writeframes(audio.tobytes())
        (self.dir / "v.mp4").unlink(missing_ok=True)
        with writer(self.dir / "v.mp4", 270, 480, 30) as write:
            for n in range(round(len(levels) * HOP * 30)):
                t = n / 30
                write(demo_frame(270, 480, freeze[0] if freeze and freeze[0] < t < freeze[1] else t)[0])
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", self.dir / "v.mp4", "-i", self.dir / "a.wav", "-c:v", "copy", "-c:a", "aac", self.dir / name], check=True)
        return self.dir / name, {"words": words}

    def test_recording_becomes_a_reviewable_rendered_project(self):
        video, transcript = self.record((.5, "Abra a pasta do projeto no"), (4, "Abra a pasta do projeto novo."), (7, "Isso reduz 30% do trabalho."), freeze=(6.9, 9))
        before = video.read_bytes()
        demo_frame(270, 480)[2].save(self.dir / "tela.png")
        broll = [{"arquivo": str(self.dir / "tela.png"), "ancora": "projeto", "duracao_s": .5, "origem": "Teste", "licenca": "Própria", "motivo": "Mostra o projeto"}]
        result = init_edit(self.dir, "edicao", "Edição", video, transcript, "Sintética", "Própria", "tutorial-em-passos", changes=["formato.largura=540", "formato.altura=960"], broll=broll)
        project = Path(result["project"])
        self.assertEqual(video.read_bytes(), before)
        validate_project(project)
        timeline = read_json(project / "timeline.json")
        self.assertEqual([timeline["scenes"][0]["start_frame"], timeline["scenes"][-1]["end_frame"]], [0, timeline["duration_frames"]])
        self.assertTrue(all(a["end_frame"] == b["start_frame"] for a, b in zip(timeline["scenes"], timeline["scenes"][1:])))
        self.assertIn("broll01", {s["asset_id"] for s in timeline["scenes"]})
        effects = {e["params"]["effect"] for e in timeline["events"] if e["kind"] == "motion-graphic"}
        self.assertLessEqual({"contador", "legenda-palavra"}, effects)
        counter = next(e for e in timeline["events"] if e["params"].get("effect") == "contador")
        self.assertIn(counter["start_frame"], [e["start_frame"] for e in timeline["events"] if e["kind"] == "sfx"])
        board = (project / "storyboard/STORYBOARD.md").read_text()
        self.assertIn("Não aprovado", board)
        self.assertIn("tomada-repetida", board)
        self.assertIn("congelado", board)
        self.assertEqual(read_json(project / "approvals.json")["approvals"], [])
        output = Path(render_project(project)["output"])
        qc = read_json(output.with_suffix(".qc.json"))
        self.assertTrue(qc["passed"])
        self.assertEqual(int(next(s for s in qc["probe"]["streams"] if s["codec_type"] == "video")["nb_frames"]), timeline["duration_frames"])
        # A fala sai em posição: silêncio medido só nas folgas.
        again = cut_plan(output)
        self.assertLess(sum(r["source_out"] - r["source_in"] for r in again["removed"]), timeline["duration_frames"] * .25)

    def test_masks_and_missing_rights_are_refused_before_creating_files(self):
        video, transcript = self.record((.5, "Abra a pasta do projeto novo."))
        cue = [{"ancora": "projeto", "efeito": "texto-atras", "opcoes": {"texto": "PROJETO"}, "motivo": "Ênfase", "matte_asset": "m"}]
        with self.assertRaisesRegex(ValueError, "Máscara"):
            init_edit(self.dir, "x", "X", video, transcript, "Sintética", "Própria", cues=cue)
        with self.assertRaisesRegex(ValueError, "licença"):
            init_edit(self.dir, "x", "X", video, transcript, "", "Própria")
        self.assertFalse((self.dir / "x").exists())

    def test_style_learning_measures_and_leaves_interpretation_open(self):
        videos = [self.record((.4, "Uma frase de teste número " + str(n)), (3 + n * .3, "Outra frase aqui."), name=f"r{n}.mp4")[0] for n in range(3)]
        with self.assertRaises(ValueError):
            learn_style(videos[:2], self.dir / "e0", "estudo")
        result = learn_style(videos, self.dir / "estudo", "estudo")
        draft = Path(result["draft"])
        self.assertEqual(read_json(draft)["status"], "planejado")
        self.assertEqual(len(result["patterns"]["som.pausa_maxima_s"]["valores"]), 3)
        self.assertNotIn(json_text(read_json(self.dir / "estudo/medidas.json")["referencias"][0]["imagem"]["cores_dominantes"]), draft.read_text())
        with self.assertRaisesRegex(ValueError, "interpretação"):
            save_sheet(draft, self.dir)


if __name__ == "__main__":
    unittest.main()
