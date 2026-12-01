// @vitest-environment jsdom
import 'fake-indexeddb/auto';
import { expect, it } from 'vitest';
import emitted from './fixtures/pdf-sax-metadata.json';
import { parseScore } from '../src/lib/score';
import { scoreEngraving } from '../src/lib/score-display';
import { addFiles } from '../src/lib/project';
import { newProject } from '../src/lib/storage';
import { attachPdfScore } from '../src/lib/pdf-project';

it.each(emitted.cases)(
  'plays emitted $id at written pitch and preserves its source declaration',
  (fixture) => {
    const score = parseScore(fixture.musicxml);
    expect(score.events.map((event) => event.writtenMidi)).toEqual([72, 74, 76]);
    expect(score.events.map((event) => event.midi)).toEqual([72, 74, 76]);
    const engraving = scoreEngraving({
      scoreXml: fixture.musicxml,
      scoreConversion: { engine: 'sheetscan' } as Parameters<
        typeof scoreEngraving
      >[0]['scoreConversion'],
    });
    const displayed = parseScore(engraving.xml);
    expect(
      displayed.events.map((event) => [event.writtenMidi, event.midi, event.q, event.duration]),
    ).toEqual(
      score.events.map((event) => [event.writtenMidi, event.midi, event.q, event.duration]),
    );
    expect(fixture.musicxml.match(/<transpose>/g)).toHaveLength(1);
  },
);

it.each(emitted.cases)(
  'imports native MusicXML $id with written pitch and exact source XML',
  async (fixture) => {
    const project = await addFiles(
      newProject(fixture.id),
      [
        {
          file: new File([fixture.musicxml], `${fixture.id}.musicxml`, { type: 'application/xml' }),
          role: 'score',
        },
      ],
      () => {},
    );
    expect(project.scoreXml).toBe(fixture.musicxml);
    expect(project.score!.events.map((event) => event.midi)).toEqual([72, 74, 76]);
    expect(scoreEngraving(project).xml).toBe(fixture.musicxml);
  },
);

it('attaches a PDF result at written pitch and retains the generated XML and audit', () => {
  const fixture = emitted.cases.find(({ id }) => id === 'alto-header')!,
    project = newProject('PDF with source transposition');
  project.pdfSource = {
    id: 'pdf-source',
    version: 1,
    state: 'pending',
    assetIds: ['source-pdf'],
    createdAt: project.createdAt,
  };
  project.assetIds = ['source-pdf'];
  const musicxml = new File([fixture.musicxml], 'original.musicxml', { type: 'application/xml' }),
    audit = new Blob(['{"source":"worker"}'], { type: 'application/json' }),
    attached = attachPdfScore(project, 'pdf-source', {
      xml: fixture.musicxml,
      originals: [
        new File(['%PDF-1.7 authored source'], 'original.pdf', { type: 'application/pdf' }),
      ],
      musicxml,
      audit,
      provenance: {
        version: 1,
        engine: 'sheetscan',
        modelVersion: 'fixture-model',
        recognizerVersion: 'fixture-worker',
        sourceCommit: 'a'.repeat(40),
        bridge: 'jspi',
        createdAt: project.createdAt,
      },
    })!;
  expect(attached.project.score!.events.map(({ midi }) => midi)).toEqual([72, 74, 76]);
  expect(attached.project.scoreXml).toBe(fixture.musicxml);
  expect(attached.project.scoreConversion?.originalAssetIds).toEqual(['source-pdf']);
  expect(attached.assets.map(({ blob }) => blob)).toEqual([musicxml, audit]);
});
