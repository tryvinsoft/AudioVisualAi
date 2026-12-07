import ctypes.util
from pathlib import Path
import tempfile
import unittest

from scripts.lip_sync_fixture import capture,frame_schedule,phoneme_to_viseme,selected_mark,FPS


class VisemeFixtureTests(unittest.TestCase):
    def test_bilabial_closures_differ_from_vowel_shapes(self):
        self.assertEqual({phoneme_to_viseme(p) for p in ('b','p','m')},{'closed'})
        self.assertEqual(phoneme_to_viseme('a'),'open')
        self.assertEqual(phoneme_to_viseme('u'),'rounded')
        self.assertEqual(phoneme_to_viseme('f'),'labiodental')

    def test_timing_does_not_anticipate_future_phoneme(self):
        marks=[{'time_ms':20},{'time_ms':110},{'time_ms':155}]
        self.assertIsNone(selected_mark(marks,0))
        self.assertEqual(selected_mark(marks,109),0)
        self.assertEqual(selected_mark(marks,110),1)
        frames,metrics=frame_schedule(marks,12)
        for frame,index in enumerate(frames):
            if index is not None:self.assertLessEqual(marks[index]['time_ms'],frame/FPS*1000)
        self.assertLess(metrics['max_start_quantization_ms'],1000/FPS)

    def test_short_landmark_loss_is_reported(self):
        marks=[{'time_ms':0},{'time_ms':1},{'time_ms':2},{'time_ms':3}]
        _,metrics=frame_schedule(marks,3)
        self.assertEqual(metrics['landmarks_shorter_than_display_sampling'],2)

    @unittest.skipUnless(ctypes.util.find_library('espeak-ng'),'Installed libespeak-ng not available')
    def test_live_synthesis_returns_phonemes_and_non_silent_pcm(self):
        with tempfile.TemporaryDirectory() as temp:
            rate,pcm,marks=capture('Bia, meu mapa move a boca.',Path(temp)/'voice.wav')
        self.assertGreater(rate,0)
        self.assertGreater(max(map(abs,pcm)),100)
        self.assertTrue(any(mark['viseme']=='closed' for mark in marks))
        self.assertTrue(any(mark['viseme']=='open' for mark in marks))


if __name__=='__main__':unittest.main()
