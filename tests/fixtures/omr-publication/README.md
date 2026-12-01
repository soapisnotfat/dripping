# Sibelius publication holdout

These two complete one-page parts come from Mark Feezell’s *Christmas Carols, Volume 1*. Sibelius engraved the original pages with the Opus music font. This adds a publication and engraving workflow distinct from the generated controls and the Verovio-rendered PDMX cohort. Feezell dedicates the arrangements to the public domain under CC0 1.0 in the PDF footers and the companion MusicXML. [Publication and downloads](https://drfeezell.com/christmas-carols-volume-1-band-or-orchestra-with-optional-choir/) · [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)

| Complete part | Written bars | Timed events | Source coverage |
| --- | ---: | ---: | --- |
| The First Noel, soprano saxophone | 25 | 73 | Treble clef, B-flat transposition, 3/4 pickup, slurs and beams |
| It Came Upon the Midnight Clear, bassoon | 17 | 52 | Bass clef, 6/8 pickup, slurs, ties and beams |

Selection used the first published soprano saxophone part and the first compound-meter bassoon part. Both cases stay in the same publication family, including any page extracts, scans or reprints. Keep that family out of training, tuning and development fixtures. Upstream model training membership for these scores is unknown.

## References

The references extract single parts and exact measure ranges from Feezell’s MusicXML. The standalone bassoon file supplies its inherited divisions and clef. Both references carry the printed metronome directions from the conductor’s part. The original bassoon export uses a hidden 5/8 declaration to represent the short last bar that complements its pickup. The standalone reference retains the printed 6/8 and the exact durations of both bars. The manifest records checksums for the original downloads, extracted inputs and references.

The one-page extracts match the corresponding original PDF pages pixel for pixel in PyMuPDF at 72 and 144 dpi. The independent source audit verified all 125 notes and all 27 slur and tie spans before recognition. [Source audit](source-audit.md)

To reconstruct the assets with Python 3.12 and pypdf 6.21.4, download the source ZIP, soprano sax PDF and bassoon PDF recorded in the manifest. Pass them to `extract.py` in that order. Validate the resulting checksums against the manifest.

## Evaluation protocol

Use the authored regression and existing woodwind cohorts for development checks. Freeze the exact candidate SDK pin, runner and this manifest before opening any recognition results. Choose the candidate using development evidence. The publication runner checks its declared families and file hashes against both development cohorts, and verifies the holdout manifest and scoring suite against the freeze revision.

```sh
freeze_ref=$(git log --format=%H --diff-filter=A -- tests/fixtures/omr-publication/manifest.json)
npm run test:omr -- --corpus publication --base-ref "$freeze_ref"
```

For a paired comparison, use separate clean worktrees for the shipped and candidate SDK commits. Apply this holdout’s freeze commit to each worktree if it is missing, prepare each checkout’s SDK, and run the same command with the same freeze revision and Chromium version. Use distinct output directories. The runner checks the prepared SDK against the pin in its own checkout and records the pin checksum in each report.

The report records every case, including recognition and scoring failures. It retains the initial Worker XML, final XML, raster hashes, audit, per-score results and the discrepancy ledger. A completed evaluation has status `complete`, regardless of accuracy. Report both per-score and cohort totals with the frozen pin and browser version. The evaluator records strict timed events, attacks and notation separately.

If results inform a change, move that publication family into development before evaluating the next candidate on a fresh holdout. These two scores add soprano saxophone, bass clef and a different notation font. Results apply to this publication family. More publishers, instruments and scan qualities remain to be measured.
