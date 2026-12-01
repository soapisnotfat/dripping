"""Composition separation and additional printed marks for the expanded holdout."""

from collections import Counter
from fractions import Fraction
from pathlib import Path
import re
from xml.etree import ElementTree as ET

from suite import difference

PITCH_CLASS = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
INPUT_KINDS = {'digital-pdf', 'archive-scan', 'flatbed-scan', 'phone-photo',
               'simulated-scan', 'simulated-photo'}


def melody(directory, case):
    root = ET.parse(Path(directory) / case['truth']['file']).getroot()
    parts = root.findall('part')
    if len(parts) != 1:
        raise ValueError(f'{case["id"]}: holdout requires one written part')
    notes = [note for note in parts[0].findall('measure/note')
             if note.get('print-object') != 'no' and note.find('grace') is None]
    if any(note.find('chord') is not None for note in notes):
        raise ValueError(f'{case["id"]}: holdout requires one melody')
    pitches = [12 * int(pitch.findtext('octave')) + PITCH_CLASS[pitch.findtext('step')]
               + Fraction(pitch.findtext('alter', '0')) for note in notes
               if (pitch := note.find('pitch')) is not None]
    if not pitches:
        raise ValueError(f'{case["id"]}: reference has no pitched melody')
    return tuple(pitch - pitches[0] for pitch in pitches)


def validate_holdout_compositions(directory, cases, excluded_corpora):
    excluded_ids = set()
    excluded_melodies = set()
    for excluded_directory, excluded_cases in excluded_corpora:
        for case in excluded_cases:
            if case.get('composition'):
                excluded_ids.add(case['composition'])
            if case['kind'] == 'pdf':
                excluded_melodies.add(melody(excluded_directory, case))

    families = {}
    melodies = {}
    for case in cases:
        identifier = case['id']
        composition = case.get('composition', '')
        source = case['source']
        if not re.fullmatch('[a-z0-9]+(?:-[a-z0-9]+)*', composition):
            raise ValueError(f'{identifier}: expected a stable composition identifier')
        if (source.get('inputKind') not in INPUT_KINDS or type(source.get('pages')) is not int
                or source['pages'] < 1):
            raise ValueError(f'{identifier}: expected input kind and positive page count')
        unnotated = source.get('unnotatedPages', [])
        if (not isinstance(unnotated, list)
                or any(type(page) is not int or not 1 <= page <= source['pages'] for page in unnotated)
                or len(set(unnotated)) != len(unnotated)
                or len(unnotated) == source['pages']):
            raise ValueError(f'{identifier}: invalid unnotated page list')
        signature = melody(directory, case)
        if composition in excluded_ids or signature in excluded_melodies:
            raise ValueError(f'{identifier}: composition or exact transposed melody is already disclosed')
        if families.setdefault(composition, case['family']) != case['family']:
            raise ValueError(f'{identifier}: composition variants must share the same source family')
        if melodies.setdefault(signature, composition) != composition:
            raise ValueError(f'{identifier}: identical transposed melodies must share a composition identifier')


def printed_marks(root):
    kinds = ('articulations', 'ornaments')
    marks = {kind: Counter() for kind in kinds}
    for part, part_node in enumerate(root.findall('part'), 1):
        divisions = 1
        for measure, measure_node in enumerate(part_node.findall('measure'), 1):
            cursor = previous = Fraction()
            for item in measure_node:
                if item.tag == 'attributes':
                    divisions = int(item.findtext('divisions', str(divisions)))
                elif item.tag in ('backup', 'forward'):
                    duration = Fraction(item.findtext('duration')) / divisions
                    cursor += duration if item.tag == 'forward' else -duration
                elif item.tag == 'note':
                    chord = item.find('chord') is not None
                    grace = item.find('grace') is not None
                    onset = previous if chord else cursor
                    if not chord and not grace:
                        previous = cursor
                        cursor += Fraction(item.findtext('duration', '0')) / divisions
                    if item.get('print-object') == 'no':
                        continue
                    for kind in kinds:
                        for mark in item.findall(f'notations/{kind}/*'):
                            if mark.get('print-object') != 'no':
                                marks[kind][(part, measure, item.findtext('staff', '1'),
                                             str(onset), grace, mark.tag)] += 1
    return marks


def compare_printed_marks(truth, reading):
    expected, observed = printed_marks(truth), printed_marks(reading)

    def describe(signature):
        return dict(zip(('part', 'measure', 'staff', 'onset', 'grace', 'mark'), signature, strict=True))

    return {kind: dict(correct=(left & observed[kind]).total(), truth=left.total(),
                       reading=observed[kind].total(), discrepancies=difference(kind, left, observed[kind], describe))
            for kind, left in expected.items()}
