# Source audit for the expanded holdout

The four PDFs retain the exact publisher bytes. The case manifest records download URLs, checksums, reference derivations and license for each edition. The IMSLP file sizes and SHA-1 digests were independently checked against its public file metadata API. Keep reprints, scans, photos, transpositions, and other variants with their declared composition and edition family. Upstream model training membership is unknown.

| Edition | PDF pages | Music-bearing pages | Written bars | Timed events | Reference provenance |
| --- | ---: | ---: | ---: | ---: | --- |
| Stephen W. Beatty, *Solo for Flute*, Op. 1968 | 7 | 5 | 146 | 1,390 | Composer’s unmodified MusicXML, P1 |
| Johan Foltmar, *Flute Sonata in G major*, flute part | 3 | 3 | 143 | 983 | Iain Sneddon’s edition, extracted P1 |
| G. F. Handel, *Fugue in F major*, HWV 611, bass clarinet part | 2 | 2 | 66 | 287 | Ned Gerhart’s arrangement, extracted P5 |
| Ernesto Cavallini, *Caprice No. 7*, clarinet | 2 | 2 | 71 | 843 | Garrett Fitzgerald’s published LilyPond and companion MIDI |

## Beatty

Stephen W. Beatty published this Sibelius 8.5.1 edition under CC BY 4.0. The original file includes two front-matter pages without musical notation. The five music pages contain 287, 309, 293, 310 and 65 pitched noteheads. PDF vector staff positions and XML match for all 1,264 heads, including 45 notes under two printed ottava spans. The reference retains 126 rests, 168 tie spans, 4/4 with a neutral key signature, and the printed quarter note = 90. Extract the unmodified `1968 Solo for Flute.xml` member of the composer’s MXL. [Edition and downloads](https://imslp.org/wiki/Solo_for_Flute,_Op.1968_(Beatty,_Stephen_W.)) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

## Foltmar

Iain Sneddon edited this three-movement sonata for Lieding Publications using Sibelius 25.4. The separately published flute PDF and full-score MXL were exported on the same day. Distribute the extracted P1 reference under the edition’s CC BY-SA 4.0 license. Its solo PDF uses G clef on line 2 and one sharp, with printed meters 2/4, common time and 6/8. The second movement has a one-eighth pickup and a complementary short final measure. The three pages contain 326, 370 and 282 pitched heads, including four grace notes in Allegretto bar 32. All 143 bar counts were verified independently and all 978 written diatonic pitches agreed with PDF glyph positions. The solo PDF retains 28 printed trill indications that the exporter represents as `other-direction` text.

Extract P1 and its score-part definition from the publisher ZIP’s nested MXL, and remove the full-score credits. The PDF prints three tempo words. Mark the export’s companion numeric metronome entries 100, 60 and 120 unprinted, retaining their values. The PDF shows short under-slurs joining the first two notes of Allegretto bars 6, 8 and 10. Restore each missing XML stop at the second note, before the separate over-slur that starts at note 3. These source-backed corrections were made before recognition. [Edition and downloads](https://imslp.org/wiki/Flute_Sonata_in_G_major_(Foltmar,_Johan)) · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)

## Handel

Ned Gerhart published the two-page Dorico 6.1 bass clarinet part under CC BY-SA 4.0. The edition’s `Handel611.musicxml` file describes multiple layouts. Extract only P5 and its score-part definition, and remove full-score credits. The 121 and 124 PDF heads are outlined vector paths. All 245 diatonic positions agree with the P5 XML. The reference retains the printed one-sharp treble-clef part. Its chromatic transposition is −2 with an octave change of −1. Distribute the extracted reference under the same license. [Arrangement and downloads](https://imslp.org/wiki/Fugue_in_F_major,_HWV_611_(Handel,_George_Frideric)) · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)

## Cavallini

Garrett Fitzgerald’s public-domain Mutopia edition uses LilyPond 2.11.49 and the 1909 Carl Fischer score. The 71 bars span 19 systems, with page two starting at bar 40. The printed part uses treble clef, 3/4, a neutral key signature and the tempo words *Allegro assai*. The publication specifies clarinet without a key of transposition. The reference converts the publisher’s editable LilyPond with python-ly 0.9.10. All 841 pitches, onsets and durations matched the companion publisher MIDI. A separate PDF vector audit matched all 841 noteheads and the endpoints of all 420 beam strokes and 220 slurs. It also compared the staccato and staccatissimo glyphs. The reference includes 1,680 beam element tags, 392 articulations, two rests, and the printed final barline. [Edition and downloads](https://www.mutopiaproject.org/cgibin/piece-info.cgi?id=1479)

All four reference inventories and whole-score self-comparisons pass the existing frozen scorer. This audit did not run recognition.

## Archival paper captures

*Marionets Cotillon* is a complete two-system flute tune on printed page 19 in the Charles and Samuel Thompson tutor. Two readers independently transcribed the original scanned pixels and agreed on all 67 notes and 16 complete measures of 6/8. The reference preserves the change of section at measure 9, with the backward repeat at measures 8 and 16. The printed terminal right-side repeat dots have no following tune section. Cropping retains a few traces of adjacent material at the margins. The benchmark neither re-engraves nor retouches the scanned music. [Public-domain archival source](https://archive.org/details/compleattutorfor00char)

Cavallini’s *Caprice, Op. 2, No. 2* occupies the complete printed page 13 of the 1909 Carl Fischer edition, plate 12966. The benchmark PDF retains the original CCITT-encoded page image. The matching public-domain Fitzgerald source is catalogued by Mutopia as Caprice No. 1. The printed title and exact musical match identify the correct source despite that numbering difference. All 13 systems were mapped, with 153 measures and 496 pitched events plus three rests. All pitched onsets, durations and pitches also match the companion MIDI. The reference uses the scan’s title, printed *Allegro mosso*, terminal barline, and split beam in bar 112. The edition leaves clarinet transposition unspecified. Both Cavallini pieces stay in the same split. [1909 score](https://imslp.org/wiki/30_Caprices_for_the_Clarinet,_Opp.1-5_(Cavallini,_Ernesto)) · [Companion source](https://www.mutopiaproject.org/cgibin/piece-info.cgi?id=1463)

### Foltmar printed trills

The flute PDF prints 28 trills, distributed 10, 6 and 12 across its three pages. The publisher’s MusicXML represents them as hidden `other-direction` entries with `Trill` or `(Trill)` text. The reference adds standard `trill-mark` elements at the 28 printed positions and retains those hidden source directions, including the two parenthesized readings.

The audit sorted the original PDF’s 978 notehead glyphs by page, staff and horizontal position. For each `tr` glyph in OpusStd, the nearest notehead in its staff was within 3.26 PDF points horizontally. Every next closest head was at least 8.99 points away. XML order confirmed each exact anchor. In Allegretto bar 32, the direction comes before four grace notes at the same onset as the principal E5. The PDF glyph aligns with E5, so the reference attaches the mark there. The other 27 marks apply to the immediately following pitched notes in the MusicXML.

The original PDF SHA-256 is `07180cad500859f3ac9792f1dd10eae04b74413842f41b4e09481549de20520f`. The normalized MusicXML SHA-256 is `8072b4862086ad46df8cfd0c36d865ab12a9c6c5b841e90316c7e43814b05b9e`. Removing the added marks reproduces the previous reference byte for byte. [Original edition](https://imslp.org/wiki/Flute_Sonata_in_G_major_(Foltmar,_Johan))

### Phone photograph of a postal horn call

The diagnostic uses the first complete call at the top left of the Nagyvázsony Post Museum display. It is labeled “minden hivatalos posta” and “Levél- és kocsiposta.” The historical chart attributes the call to Haydn. Kamody Miklós describes the Haydn attribution and the official use of these calls under nineteenth-century postal regulations. The reference transcribes the public-domain call at its written pitch. Its instrument is postal horn, a brass instrument. [Historical chart, figure 3](https://acta.bibl.u-szeged.hu/67760/1/2001_negy_kereken_007-202.pdf#page=28) · [Kamody, PDF page 86](https://mek.oszk.hu/08000/08074/08074.pdf#page=86)

TricksterWildcat’s photograph was captured on August 20, 2021, at 14:18:03 according to the original EXIF. The 4032 × 2268 JPEG has lens settings of 4.38 mm and f/1.73. Its EXIF has no make or model. Lacuna identifies its example from the same photograph and photographer as a phone photo through museum glass. [Original photograph and credit](https://commons.wikimedia.org/wiki/File:Sheet_music_for_post_signals_at_Nagyv%C3%A1zsony_post_museum.jpg) · [Phone capture description](https://www.lacuna.fm/sheet-music-scanner)

The image-only PDF carries TricksterWildcat’s cropped photograph under CC BY-SA 4.0. The half-open crop coordinates in the original top-left pixel coordinate system are `(960, 535, 2035, 962)`. Only the first call is visible in the crop. The PDF embeds the 1075 × 427 original crop pixels losslessly on a 483.75 × 192.15 point page. The original JPEG SHA-256 is `733f8883e8a0f415b8f5e8bbdf1d0e7c6fac28748dcbedb182739dc92624e251`. [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)

Two independent manual reads agree on 23 pitches and durations and one eighth rest in nine written measures, including the opening pickup. Both systems use treble clef in 3/8 with no key-signature accidentals. The historical chart shows the same long stray stroke through the first beam group of the fourth full measure. It has no separate notehead. The four sixteenth notes and final eighth in that group fill the bar. Upstream recognition training membership is unknown.
