import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from browser import page_coverage
from run import check_pr_base, holdout_summary, holdout_totals


class HoldoutReportingTests(unittest.TestCase):
    def test_page_warnings_exclude_unrelated_and_out_of_range_audit_entries(self):
        source = 'horizontal-five-line-image'
        audit = {'metadata': [
            dict(kind='staff-coverage', status='partial', source=source, page=0),
            dict(kind='staff-evidence', source=source, page=1),
            dict(kind='staff-coverage', status='partial', source=source, page=1),
            dict(kind='staff-evidence', source=source, page=1),
            dict(kind='staff-evidence', source=source, page=4),
            dict(kind='staff-evidence', source=source, page=True),
            dict(kind='staff-coverage', status='partial', source='other', page=2),
            dict(kind='staff-coverage', status='matched', source=source, page=3),
            None,
        ]}
        self.assertEqual(page_coverage(audit, 4),
                         dict(rendered=4, warningPages=dict(skipped=[2], partial=[1])))
        self.assertEqual(page_coverage({}, 2), dict(rendered=2, warningPages=None))

    def test_failure_denominators_and_warning_buckets_are_reported_by_family_and_input(self):
        cases = [
            dict(id='digital', family='one', source={}, provenance={'engraving': {'pages': 4}},
                 inventory={'events': 10}),
            dict(id='scan', family='one', source=dict(inputKind='flatbed-scan', pages=2),
                 inventory={'events': 10}),
            dict(id='photo', family='two', source=dict(inputKind='simulated-photo', pages=3),
                 inventory={'events': 6}),
            dict(id='other', family='two', source=dict(inputKind='digital-pdf'),
                 inventory={'events': 4}),
        ]
        rows = {
            'digital': {
                'comparisons': {'final': {'core': {'events': dict(correct=7, reading=9)}}},
                'browserRun': {'pageCoverage': dict(rendered=3, warningPages=dict(skipped=[1], partial=[2]))},
            },
            'scan': dict(status='failed', failureStage='conversion'),
            'photo': dict(status='failed', failureStage='scoring',
                          browserRun={'pageCoverage': dict(rendered=3, warningPages=None)}),
        }
        summary = holdout_summary(cases, rows)
        overall = summary['overall']
        self.assertEqual(overall['strictEvents'], dict(correct=7, truth=30, reading=9))
        self.assertEqual(overall['unscoredReferenceEvents'], 20)
        self.assertEqual(overall['outcomes'], dict(scored=1, conversionFailed=1, scoringFailed=1, notRun=1))
        self.assertEqual(overall['pages'], dict(expectedKnown=9, unknownExpectedScores=1,
                                              renderedKnown=6, unknownRenderedScores=2, missingRastersKnown=1,
                                              skipped=1, partial=1, withoutRecordedWarning=1,
                                              unknownWarningRenderedPages=3, unnotatedExpected=0,
                                              unnotatedRenderedKnown=0, unnotatedSkipped=0,
                                              unnotatedPartial=0, scoreSkipped=1, scorePartial=1))
        self.assertEqual(summary['byInputKind']['flatbed-scan']['strictEvents']['truth'], 10)
        self.assertEqual(summary['byFamily']['one']['strictEvents']['truth'], 20)
        self.assertEqual(summary['byFamily']['one']['byInputKind']['digital-pdf']['scoredPdfScores'], 1)

    def test_separates_warnings_on_unnotated_pages_from_score_warnings(self):
        case = dict(id='book', source=dict(pages=5, unnotatedPages=[1, 2, 5]), inventory={'events': 10})
        rows = {'book': {'browserRun': {'pageCoverage': dict(rendered=4, warningPages=dict(
            skipped=[1, 3], partial=[2, 4]))}}}
        pages = holdout_totals([case], rows)['pages']
        self.assertEqual((pages['unnotatedExpected'], pages['unnotatedRenderedKnown']), (3, 2))
        self.assertEqual((pages['unnotatedSkipped'], pages['unnotatedPartial']), (1, 1))
        self.assertEqual((pages['scoreSkipped'], pages['scorePartial']), (1, 1))
        self.assertEqual(pages['missingRastersKnown'], 1)

    def test_only_the_expansion_freeze_includes_browser_and_reporting_files(self):
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            fixtures = repo / 'tests/fixtures/omr-publication'
            fixtures.mkdir(parents=True)
            manuscript = fixtures / 'manifest.json'
            sources = repo / 'tests/omr'
            sources.mkdir(parents=True)
            frozen = {f'tests/omr/{name}': b'original' for name in
                      ('suite.py', 'run.py', 'browser.py', 'browser-capture.js', 'expanded.py')}
            for path, content in frozen.items():
                (repo / path).write_bytes(content)
            (sources / 'browser.py').write_bytes(b'changed')

            def git_output(args, **_):
                if args[1] == 'rev-parse':
                    return b'frozen'
                if args[1] == 'ls-tree':
                    return b'present'
                path = args[2].split(':', 1)[1]
                return frozen[path]

            with patch('run.REPO', repo), patch('run.subprocess.check_output', side_effect=git_output):
                for freeze_reporting in (False, True):
                    manifest = json.dumps({'freezeReporting': freeze_reporting}).encode()
                    manuscript.write_bytes(manifest)
                    frozen[str(manuscript.relative_to(repo))] = manifest
                    if freeze_reporting:
                        with self.assertRaisesRegex(ValueError, 'frozen: tests/omr/browser.py'):
                            check_pr_base('frozen', None, fixtures)
                    else:
                        check_pr_base('frozen', None, fixtures)


if __name__ == '__main__':
    unittest.main()
