# Contributing

For local setup and code navigation, read [development](docs/development.md). For expected behavior, read the [user guide](docs/user-guide.md) and [product scope](docs/product.md).

## Report a problem

Use the [bug report template](.github/ISSUE_TEMPLATE/bug_report.md) when filing a [GitHub issue](https://github.com/soapisnotfat/dripping/issues). For PDF failures, include the displayed error and phase when available.

A small generated score or audio fixture is the most useful reproduction. Do not attach personal recordings, private scores, credentials, or media you do not have permission to share. Browser-emulated mobile results and physical-device results should be identified separately.

## Propose a change

Keep changes focused on one problem. For a large change, describe the intended behavior in an issue before spending time on its implementation. Follow the existing TypeScript/React modules and keep source assets intact when changing project edits, recording, or export behavior.

Run the [development checks](docs/development.md#setup-and-commands) and complete the [pull request template](.github/pull_request_template.md). Check the relevant browser flow when changing user-visible behavior. For documentation-only changes, check the rendered Markdown, links, and commands.

Recognition SDK files, runtime manifests, model pins, and third-party notices in `vendor/` are versioned dependencies. Do not reformat them or change their hashes as part of unrelated work. Generated resources, caches, builds, private scores, audio, and project backups do not belong in contributions.

The application uses [AGPL-3.0-only](LICENSE). Preserve dependency notices and attribution; imported user content retains its existing rights.
