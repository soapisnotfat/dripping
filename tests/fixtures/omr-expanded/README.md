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
