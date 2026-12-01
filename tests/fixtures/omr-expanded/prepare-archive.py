"""Extract the complete Marionets Cotillon from the locked Internet Archive PDF."""

import argparse
from hashlib import sha256
from pathlib import Path
from xml.etree import ElementTree as ET

from pypdf import PdfReader, PdfWriter
from pypdf.generic import RectangleObject

ARCHIVE_SHA256 = 'c19542ceda72bf030c376911c2e90b0bd608d8d8a4138037d0c1d33701010232'

# Durations are in eighth notes. Commas join notes under one printed beam.
OPENING = (
    'G4:2 B4:1 D5:1,B4:1,D5:1',
    'E5:1,C5:1,E5:1 D5:3',
    'C5:1,A4:1,C5:1 B4:1,G4:1,B4:1',
    'A4:1,F4:1,A4:1 G4:2 D4:1',
)
ENDING = (
    'B4:3 B4:3',
    'B4:1,A4:1,B4:1 C5:3',
    'B4:2 C5:1 D5:2 C5:1',
    'B4:2 A4:1 G4:2 D4:1',
)
MEASURES = (*OPENING, *OPENING[:3], 'A4:1,F4:1,A4:1 G4:3',
            *ENDING, *ENDING[:3], 'B4:1,C5:1,A4:1 G4:3')


def add(parent, tag, value=None, **attributes):
    node = ET.SubElement(parent, tag, attributes)
    if value is not None:
        node.text = str(value)
    return node


def write_reference(path):
    score = ET.Element('score-partwise', version='4.0')
    add(score, 'movement-title', 'Marionets Cotillon')
    part_list = add(score, 'part-list')
    add(add(part_list, 'score-part', id='P1'), 'part-name', 'German flute')
    part = add(score, 'part', id='P1')
    for number, written in enumerate(MEASURES, 1):
        measure = add(part, 'measure', number=str(number))
        if number == 1:
            attributes = add(measure, 'attributes')
            add(attributes, 'divisions', 2)
            add(add(attributes, 'key'), 'fifths', 1)
            meter = add(attributes, 'time')
            add(meter, 'beats', 6)
            add(meter, 'beat-type', 8)
            clef = add(attributes, 'clef')
            add(clef, 'sign', 'G')
            add(clef, 'line', 2)
        if number == 9:
            add(add(measure, 'barline', location='left'), 'repeat', direction='forward')
        for group in written.split():
            notes = group.split(',')
            for index, token in enumerate(notes):
                (step, octave), duration_text = token.split(':')
                duration = int(duration_text)
                note = add(measure, 'note')
                pitch = add(note, 'pitch')
                add(pitch, 'step', step)
                if step == 'F':
                    add(pitch, 'alter', 1)
                add(pitch, 'octave', octave)
                add(note, 'duration', duration)
                add(note, 'type', 'eighth' if duration == 1 else 'quarter')
                if duration == 3:
                    add(note, 'dot')
                if len(notes) > 1:
                    beam = 'begin' if index == 0 else 'end' if index == len(notes) - 1 else 'continue'
                    add(note, 'beam', beam, number='1')
        if number in (8, 16):
            add(add(measure, 'barline', location='right'), 'repeat', direction='backward')
    ET.indent(score)
    ET.ElementTree(score).write(path, encoding='utf-8', xml_declaration=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    if sha256(args.archive.read_bytes()).hexdigest() != ARCHIVE_SHA256:
        parser.error('Internet Archive PDF checksum differs from the audited source')
    writer = PdfWriter()
    page = writer.add_page(PdfReader(args.archive).pages[24])
    # Page 25 of the archive is printed page 19. Coordinates are in PDF points.
    page.cropbox = RectangleObject((30, 224, 621, 308.8))
    writer.write(args.output / 'marionets-cotillon.pdf')
    write_reference(args.output / 'marionets-cotillon.musicxml')


if __name__ == '__main__':
    main()
