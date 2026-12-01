# Independent source audit for the published woodwind parts

Mark Feezell’s companion MusicXML and both selected PDF pages carry a CC0 1.0 dedication. The PDF metadata identifies Sibelius and the Adobe Mac PDF Plug-in. The original downloads are both PDF 1.6, letter-sized, ten-page part books. [Publication and source downloads](https://drfeezell.com/christmas-carols-volume-1-band-or-orchestra-with-optional-choir/) · [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)

| Download | SHA-256 |
| --- | --- |
| Soprano sax part book | `df2c943ad6cd6a5b724681a7e58a9b54e4cddd5d98fdd78b563a6f3371252410` |
| Bassoon part book | `0221584ab8d924e29f850f11c04d7879b3cddef4a62d9cb799007744781edcc0` |
| Source ZIP | `76b7c731577bde32a638240fffa0c57e3f1be19959725b193f5d2d12dd675fb0` |
| `christmas-carols-vol-1-band-orchestra.musicxml` member | `538f9a621a57114b925b3f5c6904f73e471c6cc6a8316f7879b4ebfd47182dda` |

| Case | Original page | XML part and one-based measure indexes | Systems | Written bars | Matched notes | Matched curved spans |
| --- | --- | --- | ---: | ---: | ---: | --- |
| The First Noel | Sax page 1 | P6, 1–25 | 4 | 25 | 73/73 | 12/12 slurs |
| It Came Upon the Midnight Clear | Bassoon page 3 | P10, 47–63 | 3 | 17 | 52/52 | 11/11 slurs and 4/4 ties |

Reproduce the structural check using PyMuPDF 1.26.6 and Python’s ElementTree. Sort long horizontal PDF strokes into groups of five staff lines in ascending vertical order. Match full-height vertical strokes to each staff’s top and bottom within 0.02 PDF points and count the notes between them, combining the adjacent strokes at the final double barline. From `Page.get_texttrace()`, select the OpusStd notehead glyphs œ and ˙. Assign each glyph origin to its nearest staff center and sort by system and x. The bottom staff line is written E4 in sax and G2 in bassoon. Each half of a staff-line gap is one diatonic step. All glyph origins agreed within one hundredth of a diatonic step. The ordered heights, notehead form and count per written bar all matched the source.

Each note also matched its XML type and dot count. Match each head to its single upright stroke at x or x plus about 6.76 PDF points, with the nearer stem endpoint within 3 points vertically. A flag J or j was at the far stem endpoint within 6 points vertically and 0.3 horizontally, or a four-line filled beam intersected the stem there. The OpusSpecialStd augmentation-dot glyph appeared about 10.23 points to the right of the notehead where specified. For curved spans, use the endpoints of the paired cubic path nearest a notehead on the same staff, weighting horizontal distance 0.7 and vertical distance 0.3 and adding 3.5 points to the notehead origin to approximate its center. The two PDFs contain no local accidental glyphs on the selected parts. Their repeated key signatures contain four sharps and two flats, respectively. This audit used the publisher’s vector PDF and source XML without running recognition.

Carry the P1 opening metronome direction into each separate part. The print shows quarter note = 96 and quarter note = 72, respectively. The bassoon part inherits divisions 256 and the bass clef on line 4. Its standalone PDF shows the two-flat key signature. Its pickup and final bar contain 128 and 640 divisions, totaling one 6/8 bar. The companion XML encodes the last short bar as 5/8 with `print-object="no"`. The PDF has no new meter mark there, so the reference keeps the printed 6/8 meter with the original short-bar durations.

The two excerpts form one publication family. Neither title nor publisher appears in the existing disclosed authored or PDMX woodwind manifests. Upstream recognizer training membership is unknown.
