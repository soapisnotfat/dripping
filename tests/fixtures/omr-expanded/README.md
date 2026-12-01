# Expanded PDF recognition holdout

This holdout tests complete, independently checked woodwind parts through the compiled SheetScan browser Worker and PDF.js. It includes original digital editions, archival paper captures and paired synthetic degradations. The photographed historical post-horn call is a separate camera-input check on a complete monophonic piece. Its result has a different instrument scope from the woodwind cases.

## Source selection and isolation

The manifest fixes each composition, publication family, capture kind, page count, MusicXML answer, copyright terms and file checksum. The source audit documents how the answers were obtained and checked without recognition. The digital originals, real paper captures and perturbations are grouped by input kind. The two perturbations reuse the same composition, publication family and answer as their digital twins. Compare each perturbation to its twin. Cohort totals count trials and include dependent variants.

Both SDK revisions were selected on disclosed development evidence before this holdout ran. Keep every composition and its editions, page extracts, photos, scans and other variants in the same split. The runner rejects known family, input byte, reference byte and exact transposition-normalized melody overlap with the authored, PDMX and original Sibelius publication cohorts. The model weights and runtime are locked by the SDK pins. Exposure of these public sources in upstream training is unknown.

Freeze the manifest, answer files, evaluator and browser capture code before evaluating a candidate. If any result informs a code or model change, move the affected family to development and use a fresh frozen source family for independent confirmation. Record every input outcome, including exceptions, with the input family and frozen reference denominator.

## Reproduce the paired comparison

Use separate worktrees at the first commit containing `manifest.json`, and copy only `vendor/sheetscan` from the two exact Dripping commits in `pairedSdkPins`. Check `sha256sum vendor/sheetscan/pin.json` against the corresponding manifest entry. Prepare and run each worktree with the same Chromium binary and a separate output directory. The browser runner verifies that the prepared SDK matches the local pin.

```sh
freeze_ref=$(git log --format=%H --diff-filter=A -- tests/fixtures/omr-expanded/manifest.json)
npm run test:omr -- --corpus expanded --base-ref "$freeze_ref" --chromium /usr/bin/chromium
```

The runner saves PDF.js raster hashes, source quality warnings, recognition audit, initial Worker XML, final XML, and written-score comparisons. It reports failures with their expected note counts. A missing output makes precision undefined for that input. Counts of unnotated front matter, rendered pages, skipped music pages and partial-page warnings appear separately. A page with no warning can still have missing notation. Inspect the score ledger and reference alongside the warnings.

Strict event comparison preserves original part, bar, staff, onset, duration, written pitch, playback ties and tuplet ratio. The report also records attacks, grace notes, meter, tempo, form, key, clef, transposition, and separate engraving diagnostics. The expanded report adds explicit note-attached ornaments and articulations at their written positions. Dynamics and free-text expression remain outside those mark counts.

The committed PDF and XML bytes are sufficient to run the test. To regenerate the archive crop and reference, use `prepare-archive.py` with pypdf 6.21.4 and the source URL in the manifest. To rebuild the simulated raster variants, use `prepare-variants.py` with PyMuPDF 1.26.6 and Pillow 13.0.0. Their visual changes model scan skew, camera framing, blur, lighting and compression. The originals remain available for paired comparisons.

## Paired Chromium results

The shipped v20 and locked v26 runs each reported all nine inputs. Both had the same scores and failure outcomes at the fixed four-minute conversion deadline. The two browser processes ran concurrently on a four-vCPU Cloud host. Both retained the same model and runtime hashes. [Versioned result and raster/XML receipts](paired-results.json)

| Input | PDF pages | Initial Worker strict events | Final result on both pins |
| --- | ---: | ---: | --- |
| Beatty digital flute | 7 | Unavailable | Conversion deadline |
| Foltmar digital flute | 3 | Unavailable | Conversion deadline |
| Handel digital bass clarinet | 2 | 285/287 | 285/287 |
| Cavallini Caprice No. 7 digital clarinet | 2 | 843/843 | Invalid final MusicXML |
| Marionets Cotillon archive scan | 1 | Unavailable | Worker returned no music |
| Handel simulated photo | 2 | 221/287 | 14/287 |
| Cavallini Caprice No. 7 simulated scan | 2 | 747/843 | 747/843 |
| Cavallini Op. 2 No. 2 archive scan | 1 | Unavailable | Worker returned no music |
| Nagyvázsony post-horn phone diagnostic | 1 | 22/24 | 22/24, with a meter mismatch |

The four scored inputs matched 1,068 events out of 1,441 references and produced 1,426 events. Another 3,782 reference events belong to the five unscored inputs and remain in the 5,223-event trial denominator. Nine rendered pages have receipts, including the two pages with malformed final XML. Their audits recorded no skipped-page or partial-page warnings. The other 12 expected pages have unknown raster coverage. Two of those pages are unnotated front matter. The independent run returns nonzero when an input fails and keeps its case row and any completed stage artifacts.

The digital Cavallini Worker output matched all 843 events. The final annotation added 198 NUL characters to lyric text, producing invalid XML on both pins. The Dripping importer parses the final XML before attaching the score, so this failure affects application import. The simulated Handel result dropped from 221 strict matches in the initial Worker output to 14 in the rest-repair output. Its written measure count dropped from 66 to 65 at that stage. Strict scoring retains original measure positions, so the measure shift affects later matches. The two archive scans failed during the Worker page merge before a score was returned.

The published freeze commit and the local measurement commit have the same Git tree. The published commit uses the repository’s public commit identity. The reports record both commit IDs and the common tree hash.

### Single-browser deadline repeat

After both primary runs completed, we repeated every initial conversion deadline once on each pin, running one browser at a time in v20 then v26 order. The sources, answers, evaluator, Chromium binary and four-minute deadline were the same. The primary results above retain the original outcomes.

| Input | v20 repeat | v26 repeat |
| --- | --- | --- |
| Beatty digital flute, seven pages | Conversion deadline | Conversion deadline |
| Foltmar digital flute, three pages | 399/983 strict events | 399/983 strict events |

Foltmar rendered all three pages with no recorded coverage warnings. Both readings had 146 measures against 143 in the reference and matched 53 of the 146 compared bars. Both matched 15 of 28 printed ornaments and zero of 23 articulations at their written positions. The Worker XML hashes match across pins. [Single-browser results](deadline-repeats.json)
