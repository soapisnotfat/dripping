import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

from expanded import compare_printed_marks, validate_holdout_compositions


class ExpandedTest(unittest.TestCase):
    def test_transposed_copy_cannot_cross_splits(self):
        with tempfile.TemporaryDirectory() as folder:
            directory = Path(folder)
            for name, steps in [('source', ['C', 'D', 'E']), ('copy', ['D', 'E', 'F'])]:
                notes = ''.join(f'<note><pitch><step>{step}</step><alter>{int(step == "F")}</alter>'
                                '<octave>4</octave></pitch></note>' for step in steps)
                (directory / f'{name}.xml').write_text(f'<score-partwise><part><measure>{notes}'
                                                       '</measure></part></score-partwise>')
            existing = dict(id='source', kind='pdf', truth={'file': 'source.xml'})
            held_out = dict(id='copy', family='other', composition='renamed-copy', kind='pdf',
                            truth={'file': 'copy.xml'}, source={'inputKind': 'archive-scan', 'pages': 1})
            with self.assertRaisesRegex(ValueError, 'exact transposed melody'):
                validate_holdout_compositions(directory, [held_out], [(directory, [existing])])

    def test_marks_are_aligned_to_written_note_positions(self):
        score = '<score-partwise><part><measure><attributes><divisions>2</divisions></attributes>'
        first = '<note><duration>1</duration>{}</note>'
        second = '<note><duration>1</duration>{}</note></measure></part></score-partwise>'
        marking = '<notations><ornaments><trill-mark/></ornaments></notations>'
        truth = ET.fromstring(score + first.format('') + second.format(marking))
        reading = ET.fromstring(score + first.format(marking) + second.format(''))
        result = compare_printed_marks(truth, reading)['ornaments']
        self.assertEqual((result['correct'], result['truth'], result['reading']), (0, 1, 1))
        self.assertEqual([row['item']['onset'] for row in result['discrepancies']], ['1/2', '0'])
