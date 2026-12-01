import type { Asset, Project } from './types';
import { clone, uid } from './types';
import { getAsset } from './storage';
import { parseScore } from './score';
import { tempoMap } from './time';
import { scoreTempoProject } from './score-time';
import type { PreparedScore } from './pdf-import';
export async function pdfFiles(project: Project): Promise<File[]> {
  const ids = project.pdfSource?.assetIds || project.scoreConversion?.originalAssetIds || [];
  return Promise.all(
    ids.map(async (id) => {
      const asset = await getAsset(id);
      if (asset.projectId !== project.id) throw Error('PDF project mismatch');
      return new File([asset.blob], asset.name, { type: 'application/pdf' });
    }),
  );
}

export type PdfSourceRegion = { left: number; top: number; width: number; height: number };
export type PdfRecognitionGaps = {
  skipped: number[];
  partial: number[];
  regions: ReadonlyMap<number, PdfSourceRegion[]>;
};

function staffRegions(boxes: unknown, raster: unknown): PdfSourceRegion[] {
  const { width, height } = (raster ?? {}) as { width?: unknown; height?: unknown };
  if (
    !Array.isArray(boxes) ||
    typeof width !== 'number' ||
    !Number.isFinite(width) ||
    width <= 0 ||
    typeof height !== 'number' ||
    !Number.isFinite(height) ||
    height <= 0
  )
    return [];
  return boxes.flatMap((box: unknown) => {
    if (!Array.isArray(box)) return [];
    const bounds: unknown[] = box.slice(0, 4);
    if (
      bounds.length !== 4 ||
      !bounds.every((n): n is number => typeof n === 'number' && Number.isFinite(n))
    )
      return [];
    const [left, top, right, bottom] = bounds;
    if (left < 0 || top < 0 || right > width || bottom > height || left >= right || top >= bottom)
      return [];
    // The preview can use a smaller raster of the same PDF page.
    return [
      {
        left: left / width,
        top: top / height,
        width: (right - left) / width,
        height: (bottom - top) / height,
      },
    ];
  });
}

export async function pdfRecognitionGaps(
  projectId: string,
  auditAssetId: string,
): Promise<PdfRecognitionGaps> {
  const asset = await getAsset(auditAssetId);
  if (asset.projectId !== projectId) throw Error('PDF conversion audit project mismatch');
  const audit: { pages?: unknown[]; recognition?: { metadata?: unknown[] } } | null = JSON.parse(
    await asset.blob.text(),
  );
  const regions = new Map<number, PdfSourceRegion[]>();
  if (!Array.isArray(audit?.pages) || !Array.isArray(audit.recognition?.metadata))
    return { skipped: [], partial: [], regions };
  const skipped = new Set<number>(),
    partial = new Set<number>();
  for (const record of audit.recognition.metadata) {
    const item = record as {
      kind?: string;
      status?: string;
      source?: string;
      page?: number;
      unmatched?: unknown;
    } | null;
    if (
      item?.source !== 'horizontal-five-line-image' ||
      typeof item.page !== 'number' ||
      !Number.isInteger(item.page) ||
      item.page < 0 ||
      item.page >= audit.pages.length
    )
      continue;
    // The staff-evidence fallback runs only when the Worker returned no layout for the page.
    if (item.kind === 'staff-evidence') skipped.add(item.page + 1);
    if (item.kind === 'staff-coverage' && item.status === 'partial') {
      const page = item.page + 1;
      partial.add(page);
      const boxes = staffRegions(item.unmatched, audit.pages[item.page]);
      if (boxes.length) regions.set(page, [...(regions.get(page) ?? []), ...boxes]);
    }
  }
  for (const page of skipped) regions.delete(page);
  return {
    skipped: [...skipped].sort((a, b) => a - b),
    partial: [...partial].filter((page) => !skipped.has(page)).sort((a, b) => a - b),
    regions,
  };
}

export function attachPdfScore(
  project: Project,
  sourceId: string,
  result: PreparedScore,
): { project: Project; assets: Asset[] } | null {
  const source = project.pdfSource;
  if (!source || source.id !== sourceId || source.state !== 'pending' || project.scoreXml)
    return null;
  const p = clone(project),
    score = parseScore(result.xml),
    xmlId = uid(),
    auditId = uid();
  p.scoreXml = result.xml;
  p.score = score;
  p.scoreMap = tempoMap(score);
  p.scoreAssetId = xmlId;
  p.pdfSource = { ...source, state: 'complete', error: undefined };
  p.scoreConversion = {
    ...result.provenance,
    originalAssetIds: [...source.assetIds],
    musicxmlAssetId: xmlId,
    auditAssetId: auditId,
  };
  p.assetIds = [...new Set([...p.assetIds, xmlId, auditId])];
  return {
    project: scoreTempoProject(p),
    assets: [
      {
        id: xmlId,
        projectId: p.id,
        name: result.musicxml.name,
        type: result.musicxml.type,
        blob: result.musicxml,
      },
      {
        id: auditId,
        projectId: p.id,
        name: 'score-conversion.json',
        type: 'application/json',
        blob: result.audit,
      },
    ],
  };
}
export function pdfFailure(
  error: unknown,
): NonNullable<NonNullable<Project['pdfSource']>['error']> {
  const detail = error as {
    message?: string;
    code?: string;
    resourceURL?: string;
    attempts?: number;
  };
  return {
    message: String(detail?.message || error).slice(0, 4000),
    code: typeof detail?.code === 'string' ? detail.code : undefined,
    resourceURL: typeof detail?.resourceURL === 'string' ? detail.resourceURL : undefined,
    attempts: Number.isInteger(detail?.attempts) ? detail.attempts : undefined,
  };
}
