"""Reproduce the two standalone parts from the author's frozen downloads."""

from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import sys
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from pypdf import PdfReader, PdfWriter


FIXTURES = Path(__file__).resolve().parent
SOURCE = 'christmas-carols-vol-1-band-orchestra.musicxml'
ZIP_SHA256 = '76b7c731577bde32a638240fffa0c57e3f1be19959725b193f5d2d12dd675fb0'
SAX_PDF_SHA256 = 'df2c943ad6cd6a5b724681a7e58a9b54e4cddd5d98fdd78b563a6f3371252410'
BASSOON_PDF_SHA256 = '0221584ab8d924e29f850f11c04d7879b3cddef4a62d9cb799007744781edcc0'


def require_checksum(path, expected):
    if sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f'Unexpected publication bytes: {path}')


def extract_part(original, pdf, page, part_id, start, end, name, title, composer):
    root = ET.Element('score-partwise', {'version': original.get('version')})
    ET.SubElement(ET.SubElement(root, 'work'), 'work-title').text = title
    identification = deepcopy(original.find('identification'))
    identification.find('creator[@type="composer"]').text = composer
    root.append(identification)
    part_definition = original.find(f'part-list/score-part[@id="{part_id}"]')
    ET.SubElement(root, 'part-list').append(deepcopy(part_definition))

    original_part = original.find(f'part[@id="{part_id}"]')
    part = ET.SubElement(root, 'part', {'id': part_id})
    part.extend(deepcopy(original_part.findall('measure')[start:end]))
    initial = part[0].find('attributes')
    for tag in ('divisions', 'staves', 'clef'):
        if initial.find(tag) is None:
            inherited = next(
                m.find(f'attributes/{tag}') for m in reversed(list(original_part)[:start])
                if m.find(f'attributes/{tag}') is not None
            )
            successors = {
                'divisions': {'key', 'time', 'staves', 'clef', 'staff-details'},
                'staves': {'clef', 'staff-details'},
                'clef': {'staff-details'},
            }[tag]
            index = next((i for i, child in enumerate(initial) if child.tag in successors), len(initial))
            initial.insert(index, deepcopy(inherited))
    # The isolated part prints the key carried over from the previous carol.
    initial.find('key').attrib.pop('print-object', None)
    tempo = original.find('part[@id="P1"]')[start].findall('direction')
    tempo, = [item for item in tempo if item.find('direction-type/metronome') is not None]
    part[0].insert(list(part[0]).index(initial) + 1, deepcopy(tempo))
    part[0].set('implicit', 'yes')
    if part_id == 'P10':
        # Sibelius encodes the final pickup complement as 5/8 in the full score.
        # The isolated part prints no meter change here.
        attributes = part[-1].find('attributes')
        time = attributes.find('time[@print-object="no"]')
        if (time.findtext('beats'), time.findtext('beat-type')) != ('5', '8'):
            raise ValueError('Unexpected hidden pickup bookkeeping meter')
        attributes.remove(time)
        if not len(attributes):
            part[-1].remove(attributes)
        part[-1].set('implicit', 'yes')

    writer = PdfWriter()
    writer.add_page(PdfReader(pdf).pages[page])
    with (FIXTURES / f'{name}.pdf').open('wb') as output:
        writer.write(output)
    ET.indent(root, space='  ')
    (FIXTURES / f'{name}.musicxml').write_bytes(
        ET.tostring(root, encoding='utf-8', xml_declaration=True) + b'\n'
    )


def main():
    source_zip, sax, bassoon = map(Path, sys.argv[1:])
    require_checksum(source_zip, ZIP_SHA256)
    require_checksum(sax, SAX_PDF_SHA256)
    require_checksum(bassoon, BASSOON_PDF_SHA256)
    with ZipFile(source_zip) as archive:
        source = ET.fromstring(archive.read(SOURCE))
    extract_part(source, sax, 0, 'P6', 0, 25, 'first-noel-soprano-sax', 'The First Noel',
                 "Traditional, from Sandys's Christmas Carols (1833), arr. Mark Feezell")
    extract_part(source, bassoon, 2, 'P10', 46, 63, 'midnight-clear-bassoon',
                 'It Came Upon the Midnight Clear', 'Richard S. Willis, arr. Mark Feezell')


if __name__ == '__main__':
    main()
