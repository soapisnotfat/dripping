# Browser PDF import

[Back to the project](../README.md) · [Development](development.md) · [Validation record](validation.md)

## Runtime and resources

PDF recognition starts in the workspace after creation, through the pinned SheetScan SDK. Original PDFs and audio first commit together as a durable pending project. A PDF.js raster preview streams pages independently of the recognition models; project configuration remains editable. It runs in browser workers and fetches only static files. There is no score upload, inference API, local program or user installation. Existing MusicXML/MXL import remains available.

The application serves the recognition runtime, OCR language data, and models from its own origin. [`vendor/sheetscan/pin.json`](../vendor/sheetscan/pin.json) records the SDK package (`version`), recognizer (`recognizerVersion`), retained package (`previous.version`), model URL base (`modelBase`), public source, and checksums. See the [validation record](validation.md) for earlier release results.

[`scripts/prepare-sheetscan.mjs`](../scripts/prepare-sheetscan.mjs) stages both package URLs for new and existing lazy-loading tabs, using each manifest and a shared checksum-verified download cache. It decodes the embedded PDF.js worker into a same-origin module without changing its bytes. Ordinary PWA installation excludes the recognition directory; the SDK caches models after PDF import.

Prepared files are generated in ignored `public/vendor/sheetscan/`; verified downloads live in ignored `.cache/sheetscan/`. The production build copies prepared resources into `dist/vendor/sheetscan/`. Models are not committed to Git. See the [storage map](development.md#storage-and-generated-files) for application data versus build resources.

## Project lifecycle

Conversion produces MusicXML in memory. After the normal parser accepts it, only the new score and audit assets attach to the latest revision of that same project/source. Rename, mix and newly added audio are preserved. Switching projects pauses the old job; reloads and pending/failed backups offer explicit Retry without discarding the original PDF. Both pending and complete backups remap source references. Export offers current MusicXML and original PDFs independently. Download percentages describe a resource with a known byte total; page-entry counts and unknown phases do not claim overall completion.

In the recognition notice, select a page number to open that page of the original PDF. When recognition records the printed digit for an automatic tuplet adjustment, select its measure to view the outlined digit in the PDF.

## Browser bootstrap

JSPI is preferred. For a new browser without JSPI, the host service worker can establish COOP/COEP isolation with one bootstrap reload before React mounts or any files can be selected. A session guard prevents loops. Existing controlled tabs and waiting updates stay in the normal explicit save/update flow. The SDK never registers a service worker or reloads the page. Simulated non-JSPI Chrome is a shared-memory bridge test, not a physical Safari/iOS qualification.

## Software and content licenses

Dripping is licensed under [AGPL-3.0-only](../LICENSE). Complete corresponding application source and release history are public at [soapisnotfat/dripping](https://github.com/soapisnotfat/dripping). The browser interface also links to this source.

SheetScan retains its AGPL license and exact corresponding-source link, the homr archive, and the glyph/font notices. The host's PDF.js worker packaging and isolation/caching code are included in the public application source. Other components retain their respective licenses and notices.

The application software license does not relabel imported PDFs, MusicXML, audio or takes. Dripping preserves their contents and existing rights; it adds no AGPL declaration to those user assets.
