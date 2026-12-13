import unittest
import wave
import yunyi


class VoiceTests(unittest.TestCase):
    def test_reference(self):
        yunyi.check_voice()
        self.assertEqual(yunyi.CONFIG["reference_text"],
                         (yunyi.VOICE / "reference.txt").read_text(encoding="utf8").strip())
        with wave.open(str(yunyi.REF)) as wav:
            self.assertEqual((wav.getnchannels(), wav.getframerate(), wav.getnframes()),
                             (1, 48000, 345600))

    def test_lines(self):
        self.assertEqual(yunyi.segments("云依。\n\n 早安！"), ["云依。", "早安！"])
        text = "我想听一段故事。" * 15
        parts = yunyi.segments(text)
        self.assertTrue(all(0 < len(part) <= 36 for part in parts))
        self.assertEqual("".join(parts), text)

    def test_invalid(self):
        for value in ["", "   ", "，。", "字"*1201]:
            with self.assertRaises(ValueError):
                yunyi.segments(value)


if __name__ == "__main__":
    unittest.main()
