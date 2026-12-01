"""Run the authored test set against the SDK pinned in this checkout."""

import argparse
from base64 import b64encode
from collections import defaultdict
from importlib.metadata import version
import json
from pathlib import Path
import platform
import subprocess
import tempfile
from xml.etree import ElementTree as ET

from browser import REPO, launch, read_crops, recognize, serve_sdk
from expanded import compare_printed_marks, validate_holdout_compositions
from suite import FIXTURES, compare_baseline, compare_marks, compare_score, digest, load_manifest

CORPORA = {
    'regression': FIXTURES,
    'woodwind': FIXTURES.with_name('omr-woodwind'),
    'publication': FIXTURES.with_name('omr-publication'),
    'expanded': FIXTURES.with_name('omr-expanded'),
}


def save(path, data):
    pending = path.with_suffix('.tmp')
    pending.write_text(json.dumps(data, indent=2, ensure_ascii=False, default=str) + '\n', encoding='utf-8')
    pending.replace(path)


def load_baseline(path, cases, manifest_hash):
    baseline = json.loads(path.read_bytes())
    if baseline.get('version') != 1 or baseline.get('manifestSha256') != manifest_hash:
        raise ValueError('Baseline does not match the frozen test set manifest')
    if set(baseline['cases']) != set(cases):
        raise ValueError('Baseline must cover every manifest case')
    for case_id, row in baseline['cases'].items():
        discrepancies = row['discrepancies']
        if cases[case_id]['kind'] == 'tuplet-crop' and discrepancies:
            raise ValueError(f'{case_id}: crop controls require exact matches')
        compare_baseline(discrepancies, discrepancies)
    return baseline


def check_frozen_cases(before, before_baseline, after, after_baseline):
    if before['evaluators'] != after['evaluators']:
        raise ValueError('The v1 scoring reference is frozen')
    cases = {case['id']: case for case in after['cases']}
    for case in before['cases']:
        identifier = case['id']
        if cases.get(identifier) != case:
            raise ValueError(f'{identifier}: existing v1 case or reference changed')
        previous = before_baseline['cases'][identifier]['discrepancies']
        proposed = after_baseline['cases'][identifier]['discrepancies']
        if compare_baseline(proposed, previous)['new']:
            raise ValueError(f'{identifier}: proposed baseline introduces new allowed discrepancies')


def check_pr_base(ref, baseline, fixtures=FIXTURES):
    def git(*args):
        return subprocess.check_output(['git', *args], cwd=REPO)

    commit = git('rev-parse', '--verify', '--end-of-options', f'{ref}^{{commit}}').decode().strip()
    prefix = fixtures.relative_to(REPO).as_posix()
    if baseline is None:
        manifest = f'{prefix}/manifest.json'
        if not git('ls-tree', commit, '--', manifest):
            raise ValueError('The freeze revision must contain the publication holdout')
        frozen_manifest = git('show', f'{commit}:{manifest}')
        if frozen_manifest != (REPO / manifest).read_bytes():
            raise ValueError('The publication holdout manifest is frozen')
        frozen_files = ['suite.py']
        if json.loads(frozen_manifest).get('freezeReporting') is True:
            frozen_files += ['run.py', 'browser.py', 'browser-capture.js', 'expanded.py']
        for name in frozen_files:
            path = f'tests/omr/{name}'
            if git('show', f'{commit}:{path}') != (REPO / path).read_bytes():
                raise ValueError(f'The publication holdout evaluator is frozen: {path}')
        return
    if not git('ls-tree', commit, '--', f'{prefix}/baseline.json'):
        return  # First version of the suite in this repository.
    previous_manifest = git('show', f'{commit}:{prefix}/manifest.json')
    previous_baseline = json.loads(git('show', f'{commit}:{prefix}/baseline.json'))
    if digest(previous_manifest) != previous_baseline['manifestSha256']:
        raise ValueError('PR base has an inconsistent OMR manifest and baseline')
    check_frozen_cases(json.loads(previous_manifest), previous_baseline,
                       json.loads((fixtures / 'manifest.json').read_bytes()), baseline)


def record_case(report, output, case, observed, discrepancies, baseline):
    row = {**case, **observed, 'status': 'evaluated'}
    if baseline is not None:
        gate = compare_baseline(discrepancies, baseline['discrepancies'])
        row.update(gate=gate, status='regression' if gate['new'] else 'pass')
    report['cases'][case['id']] = row
    save(output / 'report.json', report)
    if baseline is None:
        print(f'{case["id"]}: evaluated, {sum(item["count"] for item in discrepancies)} discrepancies', flush=True)
    else:
        print(f'{case["id"]}: {row["status"]}, {len(gate["new"])} new and '
              f'{len(gate["resolved"])} resolved discrepancies', flush=True)


def check_holdout_separation(holdout, development):
    def inventory(cases):
        return (
            {case['family'] for case in cases},
            {case[key]['sha256'] for case in cases for key in ('source', 'truth') if key in case},
        )

    families, files = inventory(holdout)
    known_families, known_files = inventory(development)
    if families & known_families or files & known_files:
        raise ValueError('Publication holdout shares a source family or file with a regression cohort')


def failed_case(report, output, case, error, **observed):
    row = {**case, **observed, 'status': 'failed', 'error': str(error)}
    report['cases'][case['id']] = row
    save(output / 'report.json', report)
    print(f'{case["id"]}: {error}', flush=True)


def run(cases, report, baseline, output, sdk_root, pin, executable, shared, fixtures):
    from playwright.sync_api import sync_playwright

    known = baseline['cases'] if baseline is not None else {}
    with serve_sdk(sdk_root) as origin, sync_playwright() as playwright:
        chromium = launch(playwright, executable)
        report['browser'] = chromium.version
        try:
            crop_cases = [case for case in cases.values() if case['kind'] == 'tuplet-crop']
            if crop_cases:
                inputs = [dict(id=case['id'], staffBoxes=case['staffBoxes'],
                               png=b64encode((fixtures / case['source']['file']).read_bytes()).decode())
                          for case in crop_cases]
                try:
                    marks, modules = read_crops(chromium, origin, sdk_root, pin, inputs)
                    readings = {item['id']: item['marks'] for item in marks}
                    if len(marks) != len(crop_cases) or set(readings) != {case['id'] for case in crop_cases}:
                        raise ValueError('Crop probe did not report each input exactly once')
                    report['cropModules'] = modules
                except Exception as error:
                    for case in crop_cases:
                        failed_case(report, output, case, error)
                else:
                    for case in crop_cases:
                        observed = readings[case['id']]
                        try:
                            discrepancies = compare_marks(case['marks'], observed)
                            record_case(report, output, case, dict(observedMarks=observed, discrepancies=discrepancies),
                                        discrepancies, known.get(case['id']))
                        except Exception as error:
                            failed_case(report, output, case, error)

            for case in cases.values():
                if case['kind'] != 'pdf':
                    continue
                identifier = case['id']
                dest = output / identifier
                dest.mkdir()
                print(f'Recognizing {identifier}', flush=True)
                try:
                    stages, receipt = recognize(chromium, origin, pin, fixtures / case['source']['file'], dest, shared)
                except Exception as error:
                    failed_case(report, output, case, error, failureStage='conversion')
                    continue
                try:
                    truth = ET.parse(fixtures / case['truth']['file']).getroot()
                    comparisons = {}
                    for name, xml in stages.items():
                        reading = ET.fromstring(xml)
                        comparisons[name] = compare_score(truth, reading)
                        if fixtures == CORPORA['expanded']:
                            comparisons[name]['printedMarks'] = compare_printed_marks(truth, reading)
                    discrepancies = comparisons['final']['discrepancies']
                    data = dict(browserRun=receipt, comparisons=comparisons)
                    record_case(report, output, case, data, discrepancies, known.get(identifier))
                except Exception as error:
                    failed_case(report, output, case, error, failureStage='scoring', browserRun=receipt)
        finally:
            chromium.close()


def score_totals(pdfs, rows):
    scored = [rows[case['id']]['comparisons']['final']['core'] for case in pdfs
              if 'comparisons' in rows.get(case['id'], {})]
    return dict(
        pdfScores=len(pdfs),
        scoredPdfScores=len(scored),
        strictEvents=dict(
            correct=sum(row['events']['correct'] for row in scored),
            truth=sum(case['inventory']['events'] for case in pdfs),
            reading=sum(row['events']['reading'] for row in scored),
        ),
    )


def input_kind(case):
    return case['source'].get('inputKind', 'digital-pdf')


def holdout_totals(pdfs, rows):
    result = score_totals(pdfs, rows)
    result['unscoredReferenceEvents'] = 0
    outcomes = dict(scored=0, conversionFailed=0, scoringFailed=0, notRun=0)
    pages = dict(expectedKnown=0, unknownExpectedScores=0, renderedKnown=0,
                 unknownRenderedScores=0, missingRastersKnown=0, skipped=0,
                 partial=0, withoutRecordedWarning=0, unknownWarningRenderedPages=0,
                 unnotatedExpected=0, unnotatedRenderedKnown=0, unnotatedSkipped=0,
                 unnotatedPartial=0, scoreSkipped=0, scorePartial=0)
    for case in pdfs:
        row = rows.get(case['id'], {})
        if not row or row.get('status') == 'notRun':
            outcome = 'notRun'
        elif 'comparisons' in row:
            outcome = 'scored'
        elif row.get('failureStage') == 'scoring':
            outcome = 'scoringFailed'
        else:
            outcome = 'conversionFailed'
        outcomes[outcome] += 1
        if outcome != 'scored':
            result['unscoredReferenceEvents'] += case['inventory']['events']

        expected = case['source'].get('pages', case.get('provenance', {}).get('engraving', {}).get('pages'))
        unnotated = set(case['source'].get('unnotatedPages', ()))
        pages['unnotatedExpected'] += len(unnotated)
        if type(expected) is int and expected > 0:
            pages['expectedKnown'] += expected
        else:
            pages['unknownExpectedScores'] += 1
            expected = None
        coverage = row.get('browserRun', {}).get('pageCoverage')
        if coverage is None:
            pages['unknownRenderedScores'] += 1
            continue
        rendered = coverage['rendered']
        pages['renderedKnown'] += rendered
        pages['unnotatedRenderedKnown'] += sum(page <= rendered for page in unnotated)
        if expected is not None:
            pages['missingRastersKnown'] += max(0, expected - rendered)
        warnings = coverage['warningPages']
        if warnings is None:
            pages['unknownWarningRenderedPages'] += rendered
        else:
            skipped, partial = warnings['skipped'], warnings['partial']
            unnotated_skipped = len(unnotated.intersection(skipped))
            unnotated_partial = len(unnotated.intersection(partial))
            pages['skipped'] += len(skipped)
            pages['partial'] += len(partial)
            pages['unnotatedSkipped'] += unnotated_skipped
            pages['unnotatedPartial'] += unnotated_partial
            pages['scoreSkipped'] += len(skipped) - unnotated_skipped
            pages['scorePartial'] += len(partial) - unnotated_partial
            pages['withoutRecordedWarning'] += rendered - len(skipped) - len(partial)
    return {**result, 'outcomes': outcomes, 'pages': pages}


def holdout_summary(pdfs, rows):
    families, kinds = defaultdict(list), defaultdict(list)
    variants = defaultdict(list)
    for case in pdfs:
        family, kind = case['family'], input_kind(case)
        families[family].append(case)
        kinds[kind].append(case)
        variants[(family, kind)].append(case)
    return dict(
        scope='Descriptive input-case counts. Variants in a source family are dependent.',
        overall=holdout_totals(pdfs, rows),
        byInputKind={kind: holdout_totals(group, rows) for kind, group in sorted(kinds.items())},
        byFamily={family: {**holdout_totals(group, rows),
                           'byInputKind': {kind: holdout_totals(variants[(family, kind)], rows)
                                           for kind in sorted({input_kind(case) for case in group})}}
                  for family, group in sorted(families.items())},
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--chromium', help='Use this executable instead of Playwright Chromium')
    parser.add_argument('--output', type=Path, help='Write results to this new directory')
    parser.add_argument('--shared', action='store_true', help='Use the SDK shared-memory bridge')
    parser.add_argument('--base-ref', help='Check existing references and allowances against this Git revision')
    parser.add_argument('--corpus', choices=CORPORA, default='regression', help='Choose the frozen score set')
    args = parser.parse_args()
    fixtures = CORPORA[args.corpus]
    cases, manifest_hash = load_manifest(fixtures)
    baseline_path = fixtures / 'baseline.json'
    is_expanded = args.corpus == 'expanded'
    is_holdout = args.corpus in ('publication', 'expanded')
    if is_holdout:
        if not args.base_ref:
            parser.error(f'--corpus {args.corpus} requires --base-ref with the holdout freeze revision')
        excluded_names = ('regression', 'woodwind', 'publication') if is_expanded else ('regression', 'woodwind')
        excluded = [(CORPORA[corpus], load_manifest(CORPORA[corpus])[0].values()) for corpus in excluded_names]
        check_holdout_separation(cases.values(), (case for _, group in excluded for case in group))
        if is_expanded:
            validate_holdout_compositions(fixtures, cases.values(), excluded)
    baseline = None if is_holdout else load_baseline(baseline_path, cases, manifest_hash)
    if args.base_ref:
        check_pr_base(args.base_ref, baseline, fixtures)
    pin_path = REPO / 'vendor' / 'sheetscan' / 'pin.json'
    pin = json.loads(pin_path.read_bytes())
    sdk_root = REPO / 'public' / 'vendor' / 'sheetscan'
    if json.loads((sdk_root / pin['version'] / 'pin.json').read_bytes()) != pin:
        raise ValueError('Prepared SDK does not match the current pin. Run npm run test:omr.')
    if args.output:
        output = args.output.resolve()
        output.mkdir(parents=True, exist_ok=False)
    else:
        root = REPO / 'test-results' / 'omr'
        root.mkdir(parents=True, exist_ok=True)
        output = Path(tempfile.mkdtemp(prefix='run-', dir=root))
    print(f'OMR report: {output / "report.json"}', flush=True)
    report = dict(version=1, corpus=args.corpus, manifestSha256=manifest_hash,
                  baselineSha256=None if is_holdout else digest(baseline_path.read_bytes()),
                  pinSha256=digest(pin_path.read_bytes()), sdkVersion=pin['version'],
                  sourceCommit=pin['sourceCommit'], models={model['name']: model['sha256'] for model in pin['models']},
                  runtimeLockSha256=pin['files']['runtime-lock.json'], bridge='shared memory' if args.shared else 'jspi',
                  python=platform.python_version(), platform=platform.platform(), playwright=version('playwright'),
                  status='running', cases={})
    if is_holdout:
        report['freezeCommit'] = subprocess.check_output(
            ['git', 'rev-parse', '--verify', '--end-of-options', f'{args.base_ref}^{{commit}}'], cwd=REPO,
        ).decode().strip()
    save(output / 'report.json', report)
    pdfs = [case for case in cases.values() if case['kind'] == 'pdf']
    try:
        run(cases, report, baseline, output, sdk_root, pin, args.chromium, args.shared, fixtures)
    except Exception as error:
        report['error'] = str(error)
        report['status'] = 'failed'
        if is_holdout:
            for identifier, case in cases.items():
                report['cases'].setdefault(identifier, {**case, 'status': 'notRun'})
            report['totals'] = score_totals(pdfs, report['cases'])
            report['holdoutSummary'] = holdout_summary(pdfs, report['cases'])
        save(output / 'report.json', report)
        raise
    expected_status = 'evaluated' if is_holdout else 'pass'
    passed = set(report['cases']) == set(cases) and all(row['status'] == expected_status for row in report['cases'].values())
    report['status'] = ('complete' if is_holdout else 'pass') if passed else 'failed'
    report['totals'] = score_totals(pdfs, report['cases'])
    if is_holdout:
        report['holdoutSummary'] = holdout_summary(pdfs, report['cases'])
    save(output / 'report.json', report)
    print(f'OMR test set {report["status"]}: {len(report["cases"])}/{len(cases)} cases reported', flush=True)
    return int(not passed)


if __name__ == '__main__':
    raise SystemExit(main())
