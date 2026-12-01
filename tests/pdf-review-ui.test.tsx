// @vitest-environment jsdom
import 'fake-indexeddb/auto';
import { Blob } from 'node:buffer';
import { act } from 'react';
import { createRoot } from 'react-dom/client';
import { expect, it, vi } from 'vitest';
import App from '../src/App';
import { previewPdf, type PreviewPage } from '../src/lib/pdf-import';
import { newProject } from '../src/lib/storage';
import type { Asset, Project } from '../src/lib/types';

const { projects, assets } = vi.hoisted(() => ({
  projects: new Map<string, Project>(),
  assets: new Map<string, Asset>(),
}));
vi.mock('../src/lib/storage', async (original) => ({
  ...(await original<typeof import('../src/lib/storage')>()),
  listProjects: async () => [...projects.values()],
  recoverySessions: async () => [],
  getProject: async (id: string) => structuredClone(projects.get(id)),
  getAsset: async (id: string) => assets.get(id),
  saveProject: async () => {},
}));
vi.mock('../src/lib/transport', () => ({
  transport: { reset: vi.fn(), seek: vi.fn(), pause: vi.fn(() => 0), updateMix: vi.fn() },
}));
vi.mock('../src/components/ScoreView', () => ({ ScoreView: () => null }));
vi.mock('../src/lib/pdf-import', () => ({ previewPdf: vi.fn() }));

function fixture(name: string, fileCount: number) {
  const project = newProject(name);
  project.scoreXml =
    '<score-partwise><part-list><score-part id="P1"><part-name>Test</part-name></score-part></part-list><part id="P1"><measure number="1"><direction><sound tempo="60"/></direction><note><rest/><duration>4</duration></note></measure></part></score-partwise>';
  const asset = (name: string, type: string, content: string) => {
    const id = `${project.id}-${name}`;
    assets.set(id, {
      id,
      projectId: project.id,
      name,
      type,
      blob: new Blob([content]) as unknown as globalThis.Blob,
    });
    return id;
  };
  const source = 'horizontal-five-line-image';
  project.scoreConversion = {
    version: 1,
    engine: 'sheetscan',
    modelVersion: 'v20-page-coverage',
    recognizerVersion: 'test',
    sourceCommit: 'a'.repeat(40),
    bridge: 'jspi',
    createdAt: project.createdAt,
    originalAssetIds: Array.from({ length: fileCount }, (_, index) =>
      asset(`${index}.pdf`, 'application/pdf', '%PDF original'),
    ),
    musicxmlAssetId: asset('score.xml', 'application/xml', project.scoreXml),
    auditAssetId: asset(
      'audit.json',
      'application/json',
      JSON.stringify({
        pages: [{}, { width: 100, height: 200 }, {}, {}],
        recognition: {
          metadata: [
            {
              kind: 'staff-coverage',
              status: 'partial',
              source,
              page: 1,
              unmatched: [[20, 80, 80, 100, 1]],
            },
            { kind: 'staff-evidence', source, page: 3 },
          ],
          tupletsApplied:
            fileCount > 1
              ? [
                  {
                    kind: 'printed-tuplet',
                    page: 1,
                    number: '2',
                    actual: 5,
                    normal: 4,
                    evidence: { box: [60, 140, 70, 160] },
                  },
                ]
              : [],
        },
      }),
    ),
  };
  projects.set(project.id, project);
  return project;
}

it('opens streamed PDF pages and the selected source glyph from the import review', async () => {
  const first = fixture('First PDF', 2);
  fixture('Second PDF', 1);
  const previews: { onPage: (page: PreviewPage) => void; signal: AbortSignal }[] = [];
  vi.mocked(previewPdf).mockImplementation(
    (_files, signal, onPage) =>
      new Promise((_resolve, reject) => {
        previews.push({ signal, onPage });
        signal.addEventListener('abort', () => reject(signal.reason), { once: true });
      }),
  );
  vi.stubGlobal('IS_REACT_ACT_ENVIRONMENT', true);
  vi.stubGlobal(
    'requestAnimationFrame',
    vi.fn(() => 0),
  );
  vi.stubGlobal('cancelAnimationFrame', vi.fn());
  vi.stubGlobal(
    'ResizeObserver',
    class {
      observe() {}
      disconnect() {}
    },
  );
  vi.stubGlobal(
    'URL',
    class extends URL {
      static createObjectURL = vi.fn(() => 'blob:preview');
      static revokeObjectURL = vi.fn();
    },
  );
  vi.spyOn(HTMLCanvasElement.prototype, 'getContext').mockReturnValue(null);
  localStorage.setItem('dripping.locale', 'en');
  localStorage.setItem('dripping.lastProject', first.id);
  const host = document.createElement('div');
  document.body.append(host);
  const root = createRoot(host);
  const button = (name: string) =>
    [...host.querySelectorAll('button')].find(
      (element) => (element.getAttribute('aria-label') || element.textContent) === name,
    )!;
  const jump = (page: number) => button(`View original PDF page ${page}`);
  const image = () => host.querySelector('.pdf-preview img');
  const publish = (preview: number, fileIndex: number, page: number) =>
    act(() =>
      previews[preview].onPage({
        fileIndex,
        page,
        pageCount: 2,
        width: 10,
        height: 10,
        png: new ArrayBuffer(0),
      }),
    );

  try {
    await act(async () => root.render(<App />));
    expect(image()).toBeNull();
    await act(async () => jump(4).click());
    expect(button('View recognized score').getAttribute('aria-pressed')).toBe('true');
    expect(host.textContent).toContain('Loading original PDF page 4');
    publish(0, 0, 1);
    publish(0, 0, 2);
    publish(0, 1, 1);
    expect(image()).toBeNull();
    publish(0, 1, 2);
    expect(image()?.getAttribute('alt')).toBe('Original PDF page 4');
    expect(host.querySelector('.pdf-staff-outline')).toBeNull();

    act(() => jump(2).click());
    expect(image()?.getAttribute('alt')).toBe('Original PDF page 2');
    const outline = host.querySelector<HTMLSpanElement>('.pdf-staff-outline')!;
    expect([
      outline.style.left,
      outline.style.top,
      outline.style.width,
      outline.style.height,
    ]).toEqual(['20%', '40%', '60%', '10%']);
    const preview = host.querySelector<HTMLDivElement>('.pdf-preview')!;
    Object.defineProperty(preview, 'clientHeight', { value: 600 });
    Object.defineProperty(image(), 'clientHeight', { value: 1000 });
    const revealGlyph = vi.fn();
    Object.defineProperty(outline, 'scrollIntoView', { value: revealGlyph });
    act(() => image()!.dispatchEvent(new Event('load')));
    expect(preview.scrollTop).toBe(200);
    preview.scrollTop = 0;
    act(() => jump(2).click());
    expect(preview.scrollTop).toBe(200);
    const tuplet = () => button('PDF page 2, measure 2, 5:4 tuplet');
    act(() => tuplet().click());
    expect(outline.style.left).toBe('60%');
    expect(outline.style.top).toBe('70%');
    expect(revealGlyph).toHaveBeenCalledTimes(1);
    act(() => tuplet().click());
    expect(revealGlyph).toHaveBeenCalledTimes(2);
    expect(revealGlyph).toHaveBeenLastCalledWith({ block: 'nearest', inline: 'nearest' });
    act(() => jump(2).click());
    expect(outline.style.top).toBe('40%');
    act(() => button('Next PDF page').click());
    expect(image()?.getAttribute('alt')).toBe('Original PDF page 3');
    expect(host.querySelector('.pdf-staff-outline')).toBeNull();
    act(() => jump(2).click());
    expect(image()?.getAttribute('alt')).toBe('Original PDF page 2');
    expect(previews).toHaveLength(1);

    await act(async () => button('Project library').click());
    await act(async () =>
      host
        .querySelectorAll('.project-card')[1]
        .dispatchEvent(new MouseEvent('click', { bubbles: true })),
    );
    expect(previews[0].signal.aborted).toBe(true);
    expect(image()).toBeNull();
    expect(tuplet()).toBeUndefined();
    await act(async () => button('View original PDF').click());
    publish(1, 0, 1);
    expect(image()?.getAttribute('alt')).toBe('Original PDF page 1');
  } finally {
    act(() => root.unmount());
    host.remove();
    localStorage.clear();
    vi.restoreAllMocks();
    vi.unstubAllGlobals();
  }
});
