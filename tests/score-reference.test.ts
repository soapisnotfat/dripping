// @vitest-environment jsdom
import 'fake-indexeddb/auto';
import { webcrypto } from 'node:crypto';
import { Blob } from 'node:buffer';
import { expect, it, vi } from 'vitest';
import {
  parseScore,
  setOpeningTempo,
  scorePitchDeclaration,
  soundingEvents,
} from '../src/lib/score';
import {
  newProject,
  exportProject,
  importProject,
  getProject,
  saveProject,
} from '../src/lib/storage';
import { undoProject } from '../src/lib/project';
import {
  scoreReference,
  alignmentMapSignature,
  alignmentMatchesReference,
  reviewedDemoBasis,
  type ScoreReference,
} from '../src/lib/score-reference';
import { tempoMap } from '../src/lib/time';
vi.stubGlobal('crypto', webcrypto);
vi.stubGlobal('Blob', Blob);
const note = (step: string, duration = 1, extra = '') =>
  `<note><pitch><step>${step}</step><octave>5</octave></pitch><duration>${duration}</duration><voice>lead</voice><staff>1</staff>${extra}</note>`;
const attrs =
  '<attributes><divisions>1</divisions><time><beats>3</beats><beat-type>4</beat-type></time><key><fifths>1</fifths></key></attributes>';
const xml = `<score-partwise><part-list><score-part id="P1"><part-name>Voice</part-name></score-part><score-part id="P2"><part-name>Other</part-name></score-part></part-list><part id="P1"><measure number="0" implicit="yes">${attrs}<direction><sound tempo="92"/></direction>${note('D')}</measure><measure number="1"><barline><repeat direction="forward"/></barline>${note('E', 3)}</measure><measure number="2">${note('G', 3)}<barline><repeat direction="backward"/></barline></measure></part><part id="P2"><measure number="0" implicit="yes">${attrs}<attributes><transpose><chromatic>-9</chromatic><diatonic>-5</diatonic></transpose></attributes>${note('B')}</measure><measure number="1">${note('C', 3)}</measure><measure number="2">${note('D', 3)}</measure></part></score-partwise>`;
const legacyXml = xml.replace(
  attrs,
  attrs.replace(
    '</attributes>',
    '<transpose id="dripping-notation-P1"><diatonic>-5</diatonic><chromatic>-9</chromatic></transpose></attributes>',
  ),
);
const project = (value = xml) => {
  const p = newProject('Reference');
  p.scoreXml = value;
  p.score = parseScore(value);
  p.scoreMap = tempoMap(p.score);
  return p;
};
it('uses written pitches and the canonical pickup and repeat route for every reference part', async () => {
  const p = project(),
    reference = await scoreReference(p, true);
  expect(reference.parts.map((part) => part.id)).toEqual(['P2']);
  expect(reference.score.route.map((bar) => bar.measure)).toEqual([0, 1, 2, 1, 2]);
  expect(reference.score.events.map((note) => note.q)).toEqual([0, 1, 4, 7, 10]);
  expect(reference.score.events[0]).toMatchObject({
    midi: 83,
    writtenMidi: 83,
    voice: 'lead',
    staff: 1,
    part: 'P2',
  });
  expect(reference.pitch).toBe('xml');
});
it('keeps reference identity through tempo-only changes and invalidates changed notation, pitch, voice or route', async () => {
  const p = project(),
    ref = await scoreReference(p),
    changed = project(setOpeningTempo(xml, 140));
  expect((await scoreReference(changed)).signature).toBe(ref.signature);
  for (const value of [
    legacyXml,
    xml.replace('<step>D</step>', '<step>F</step>'),
    xml.replace('<voice>lead</voice>', '<voice>other</voice>'),
    xml.replace('<repeat direction="backward"/>', ''),
  ])
    expect((await scoreReference(project(value))).signature).not.toBe(ref.signature);
  expect(
    await alignmentMapSignature([
      { q: 0, seconds: -1 },
      { q: 2, seconds: 1 },
    ]),
  ).not.toBe(
    await alignmentMapSignature([
      { q: 0, seconds: 0 },
      { q: 2, seconds: 1 },
    ]),
  );
});
it('keeps the source declaration types available to alignment fingerprints', () => {
  expect(scorePitchDeclaration(xml, 'P1')).toBe('default');
  expect(scorePitchDeclaration(xml, 'P2')).toBe('transpose');
  const concert = xml.replace('<part-list>', '<defaults><concert-score/></defaults><part-list>');
  expect(scorePitchDeclaration(concert, 'P1')).toBe('concert');
  const forPart = xml.replace(
    attrs,
    attrs.replace(
      '</attributes>',
      '<for-part><part-transpose><diatonic>-5</diatonic><chromatic>-9</chromatic></part-transpose></for-part></attributes>',
    ),
  );
  expect(scorePitchDeclaration(forPart, 'P1')).toBe('for-part');
  expect(parseScore(forPart).events[0].midi).toBe(74);
});
it('reopens and restores a legacy shifted project with written pitch and exact stored XML', async () => {
  const p = project(legacyXml),
    snapshot = { tracks: [], selection: null, scoreMap: p.scoreMap, partId: 'P1' };
  p.undo = [
    {
      label: 'notation pitch',
      before: { ...snapshot, scoreXml: xml },
      after: { ...snapshot, scoreXml: legacyXml },
    },
  ];
  for (const note of [...p.score!.events, ...p.score!.measures.flatMap((measure) => measure.notes)])
    if (note.midi !== null) note.midi -= 9;
  expect(p.score!.events[0].midi).toBe(65);
  await saveProject(p);
  const restored = await importProject(await exportProject(p)),
    undone = undoProject(restored);
  for (const value of [(await getProject(p.id))!, restored, undoProject(undone, true)]) {
    expect(value.score!.events[0]).toMatchObject({ writtenMidi: 74, midi: 74 });
    expect(value.score!.measures[0].notes[0].midi).toBe(74);
    expect(value.scoreXml).toBe(legacyXml);
    expect(value.undo).toEqual(p.undo);
  }
  expect(undone.scoreXml).toBe(xml);
  expect(undone.score!.events[0].midi).toBe(74);
  expect(undone.referenceTrackId).toBeUndefined();
});
it('does not merge matching tied pitches belonging to different parts', () => {
  const p = project(),
    base = p.score!.events[0];
  p.score!.events = [
    { ...base, q: 0, duration: 1, part: 'P1', tieStart: true },
    { ...base, q: 1, duration: 1, part: 'P2', tieStop: true },
  ];
  expect(soundingEvents(p.score!)).toHaveLength(2);
});
it('reuses unchanged legacy pitch evidence and rejects a previously shifted fingerprint', async () => {
  const namedXml = xml.replace(
    '<part-name>Voice</part-name>',
    '<part-name>Alto Saxophone</part-name>',
  );
  const written = await scoreReference(project(namedXml)),
    shifted = await scoreReference(project(legacyXml));
  const legacySignature = async (reference: ScoreReference, declaration: string, shift: number) => {
    const content = {
      parts: ['P1'],
      declarations: [declaration],
      route: reference.score.route.map((bar) => [bar.measure, bar.q, bar.duration, bar.pass]),
      notes: reference.score.events.map((note) => [
        note.part,
        note.measure,
        note.q,
        note.duration,
        note.writtenMidi === null ? null : note.writtenMidi + shift,
        note.voice,
        note.staff,
        note.grace,
        note.tieStart,
        note.tieStop,
      ]),
    };
    const digest = await crypto.subtle.digest(
      'SHA-256',
      new TextEncoder().encode(JSON.stringify(content)),
    );
    return Buffer.from(digest).toString('hex');
  };
  const alignment = {
    anchors: [
      { q: 0, seconds: 0 },
      { q: 13, seconds: 8 },
    ],
    method: 'chroma-dtw' as const,
    status: 'accepted' as const,
    warnings: [],
  };
  expect(alignmentMatchesReference(alignment, written)).toBe(false);
  const withRef = {
    ...alignment,
    reference: {
      kind: 'score-part' as const,
      scoreSignature: await legacySignature(written, 'unspecified', 0),
      partIds: ['P1'],
      pitch: 'unspecified' as const,
      sampleRate: 48000,
    },
  };
  expect(alignmentMatchesReference(withRef, written)).toBe(true);
  expect(
    alignmentMatchesReference(
      {
        ...withRef,
        reference: {
          ...withRef.reference,
          scoreSignature: await legacySignature(shifted, 'transpose', -9),
          pitch: 'xml',
        },
      },
      shifted,
    ),
  ).toBe(false);
});
it('round-trips provenance and decoded-source cues through backup, rejecting malformed evidence', async () => {
  const p = project(legacyXml),
    ref = await scoreReference(p),
    alignment = {
      anchors: [
        { q: 0, seconds: -0.3 },
        { q: 13, seconds: 8 },
      ],
      status: 'accepted' as const,
      method: 'chroma-dtw' as const,
      warnings: [],
      reference: {
        kind: 'score-part' as const,
        scoreSignature: ref.signature,
        partIds: ['P1'],
        pitch: 'xml' as const,
        sampleRate: 48000,
      },
      assessment: {
        basis: 'score-notes' as const,
        decision: 'supported' as const,
        supportedFraction: 0.8,
        reasons: [],
        points: [{ q: 1, sourceSample: 9600, midi: [65], support: 0.9, attack: 0.8 }],
      },
    };
  p.tracks = [
    {
      id: 'empty',
      name: 'No source',
      role: 'recording',
      offset: 0,
      volume: 1,
      pan: 0,
      mute: false,
      solo: false,
      color: 0,
      clips: [],
      alignment,
    },
  ];
  const imported = await importProject(await exportProject(p));
  expect(imported.tracks[0].alignment).toEqual(alignment);
  for (const point of [
    { ...alignment.assessment.points[0], sourceSample: -1 },
    { ...alignment.assessment.points[0], q: 99 },
    { ...alignment.assessment.points[0], support: 2 },
  ]) {
    p.tracks[0].alignment!.assessment!.points = [point];
    await expect(importProject(await exportProject(p))).rejects.toThrow('alignment evidence');
  }
});

it.each(['Piano', 'Flute', 'Violin', 'Voice'])(
  'preserves the zero-transposition default for ordinary %s XML without requiring confirmation',
  async (name) => {
    const value = xml.replace('<part-name>Voice</part-name>', `<part-name>${name}</part-name>`),
      reference = await scoreReference(project(value));
    expect(scorePitchDeclaration(value, 'P1')).toBe('default');
    expect(reference.pitch).toBe('xml');
    expect(reference.score.events[0]).toMatchObject({ writtenMidi: 74, midi: 74 });
  },
);
it('uses written pitch for a named transposing instrument with no pitch declaration', async () => {
  const value = xml.replace(
    '<part-name>Voice</part-name>',
    '<part-name>Alto Saxophone</part-name>',
  );
  expect(scorePitchDeclaration(value, 'P1')).toBe('unspecified');
  const reference = await scoreReference(project(value));
  expect(reference.pitch).toBe('xml');
  expect(reference.score.events[0]).toMatchObject({ writtenMidi: 74, midi: 74 });
});

it('reuses an accepted current manual demo map without claiming automatic whole-note confirmation', async () => {
  const reference = await scoreReference(project()),
    alignment = {
      anchors: [
        { q: 0, seconds: -1 },
        { q: 2, seconds: 1 },
        { q: 13, seconds: 8 },
      ],
      manualPairs: [
        { q: 2, seconds: 1 },
        { q: 6, seconds: 4 },
      ],
      manualAnchors: [2, 6],
      manualMode: 'local' as const,
      method: 'manual' as const,
      status: 'accepted' as const,
      warnings: [],
      reference: {
        kind: 'score-part' as const,
        scoreSignature: reference.signature,
        partIds: ['P1'],
        pitch: 'xml' as const,
        sampleRate: 48000,
      },
      assessment: {
        basis: 'score-notes' as const,
        decision: 'review' as const,
        supportedFraction: 0.7,
        reasons: ['manual-source-correction'],
        unverified: [{ from: 4, to: 5 }],
        points: [],
      },
    };
  expect(reviewedDemoBasis(alignment, reference, 9)).toBe('manual');
  expect(reviewedDemoBasis({ ...alignment, status: 'candidate' }, reference, 9)).toBeNull();
  expect(
    reviewedDemoBasis({ ...alignment, manualPairs: [alignment.manualPairs[0]] }, reference, 9),
  ).toBeNull();
  expect(
    reviewedDemoBasis(
      { ...alignment, reference: { ...alignment.reference, scoreSignature: 'f'.repeat(64) } },
      reference,
      9,
    ),
  ).toBeNull();
  expect(
    reviewedDemoBasis(
      {
        ...alignment,
        anchors: [
          { q: 0, seconds: 1 },
          { q: 2, seconds: 0 },
        ],
      },
      reference,
      9,
    ),
  ).toBeNull();
  expect(reviewedDemoBasis(alignment, reference, 2)).toBeNull();
  const legacy = { ...alignment, manualPairs: undefined, manualMode: undefined };
  expect(reviewedDemoBasis(legacy, reference, 9)).toBe('manual');
  expect(
    reviewedDemoBasis(
      {
        ...legacy,
        manualAnchors: undefined,
        anchors: [
          { q: 0, seconds: 0 },
          { q: 13, seconds: 9 },
        ],
      },
      reference,
      9,
    ),
  ).toBe('manual');
  expect(
    reviewedDemoBasis(
      {
        ...alignment,
        manualPairs: [
          { q: 2, seconds: 1 },
          { q: 2, seconds: 1 },
        ],
      },
      reference,
      9,
    ),
  ).toBeNull();
});
it('round-trips an explicitly manual demo reference basis without turning it into automatic note verification', async () => {
  const p = project(),
    ref = await scoreReference(p),
    anchors = [
      { q: 0, seconds: 0 },
      { q: 13, seconds: 8 },
    ];
  p.tracks = [
    {
      id: 'empty',
      name: 'Empty',
      role: 'recording',
      offset: 0,
      volume: 1,
      pan: 0,
      mute: false,
      solo: false,
      color: 0,
      clips: [],
      alignment: {
        anchors,
        status: 'accepted',
        method: 'chroma-dtw',
        warnings: [],
        reference: {
          kind: 'demo',
          scoreSignature: ref.signature,
          partIds: ['P1'],
          pitch: 'xml',
          sampleRate: 48000,
          demoTrackId: 'manual-demo',
          demoMapSignature: await alignmentMapSignature(anchors),
          demoBasis: 'manual',
        },
        assessment: {
          basis: 'shared-accompaniment',
          decision: 'supported',
          supportedFraction: 0.8,
          reasons: [],
          points: [],
        },
      },
    },
  ];
  const restored = await importProject(await exportProject(p));
  expect(restored.tracks[0].alignment!.reference!.demoBasis).toBe('manual');
  expect(restored.tracks[0].alignment!.assessment!.basis).toBe('shared-accompaniment');
});
