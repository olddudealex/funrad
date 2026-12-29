import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from gui.wrapped_text import wrap_text, edited_text


class WrappedTextTests(unittest.TestCase):
    def test_wrap_preserves_paragraphs_spaces_and_long_references(self):
        text = 'Operating conditions:  5 V supply, 50 ohm load.\n\nhttps://example.com/a/very/long/reference'
        display, breaks = wrap_text(text, 15)
        self.assertTrue(breaks)
        self.assertEqual(text, edited_text(display, breaks, display))
        self.assertIn('\n\n', display)

    def test_edit_preserves_new_paragraph_and_removes_soft_breaks(self):
        text = 'Operating conditions: 5 V supply and 50 ohm load.'
        display, breaks = wrap_text(text, 20)
        edited = display.replace('5 V', '3 V') + '\nMeasured at room temperature.'
        self.assertEqual(text.replace('5 V', '3 V') + '\nMeasured at room temperature.',
                         edited_text(display, breaks, edited))

    def test_paste_replaces_text_without_changing_user_newlines(self):
        display, breaks = wrap_text('old description with long words', 10)
        pasted = 'New description\nSecond paragraph'
        self.assertEqual(pasted, edited_text(display, breaks, pasted))


if __name__ == '__main__':
    unittest.main()
