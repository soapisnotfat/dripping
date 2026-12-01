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

## Paired results on the frozen publication holdout

Both SDKs scored both complete parts. The page raster hashes matched across runs. Both inputs come from the same Feezell Sibelius publication and use its companion MusicXML as the reference. This run covers clean digital PDFs from one publication family. Upstream model training membership is unknown.

| Complete part | Scanned pages in each run | Shipped strict events | Candidate strict events | Exact bars in each run |
| --- | ---: | ---: | ---: | ---: |
| The First Noel, soprano saxophone | 1/1 | 73/73 | 73/73 | 25/25 |
| It Came Upon the Midnight Clear, bassoon | 1/1 | 42/52 | 42/52 | 12/17 |
| Total | 2/2 | 115/125 | 115/125 | 37/42 |

Both runs produced 125 timed events, yielding 92.0% strict precision and recall. Each matched 119 of 121 reference attacks from 122 output attacks. Titles, keys, clefs and meters matched on both scores. The soprano sax score preserved quarter note = 96, and the bassoon score lost its printed quarter note = 72. Both SDKs assigned `Voice` to each part and omitted the soprano sax’s B-flat transposition.

| Engraving diagnostic | First Noel matched / reference / output | Midnight Clear matched / reference / output | Total matched / reference / output |
| --- | ---: | ---: | ---: |
| Explicit beam markers | 20 / 22 / 20 | 0 / 3 / 0 | 20 / 25 / 20 |
| Slur spans | 11 / 12 / 12 | 9 / 11 / 12 | 20 / 23 / 24 |
| Engraved tie endpoints | 0 / 0 / 0 | 2 / 8 / 6 | 2 / 8 / 6 |

The candidate matched the shipped pin on the measured outcomes for these two scores, including the engraving counts above.

| Run | SDK source commit | SHA-256 of the SDK pin |
| --- | --- | --- |
| Shipped `v20-page-coverage` | `3d782a84ef943e5b2153ec4368f70e8c6223dae2` | `f7009c0ed566516f38487b31f9daa6b815790721d9166eabd782dbf2a19b05e3` |
| Candidate `v26-tuplet-fragments` | `56f28f93b135876067e84a5aeb98cb807a1f7d9a` | `998bfa83e516975c5f248bc87c8f184fa4737eb637f72ebd9546022c5eda079f` |

Both runs used Chromium `156.0.8078.79` with binary SHA-256 `ce1ff960ce428a4a88b1b1c38516bdf1954a57fc24036161b7a0d8d0f8aec511`, Playwright `1.62.0`, and the same model and runtime payloads. The inputs and scoring were frozen at `09f617e7fbcd6dea2428438f1fd7e3b8aebb6cd0`. The candidate was locked at Dripping `7078b77c5d596118233becb7f4c1dc51a01824ed` before its replay.
