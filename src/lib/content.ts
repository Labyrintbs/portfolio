import fs from 'node:fs';
import path from 'node:path';
import yaml from 'js-yaml';

export type Lang = 'en' | 'fr';

export interface LocalizedText {
  en: string;
  fr: string;
}

export interface ProjectMetric {
  label: LocalizedText;
  value: string;
}

export interface ProjectLinks {
  github: string | null;
  demo: string | null;
}

export interface ProjectItem {
  slug: string;
  tier: 'flagship' | 'secondary';
  dates: string;
  role: LocalizedText;
  domains: string[];
  skills: string[];
  title: LocalizedText;
  summary_hr: LocalizedText;
  summary_tech: LocalizedText;
  details: {
    en: string[];
    fr: string[];
  };
  metrics: ProjectMetric[];
  links: ProjectLinks;
  attribution?: LocalizedText | null;
}

export interface ExperienceItem {
  slug: string;
  company: string;
  location: string;
  dates: string;
  role: LocalizedText;
  domains: string[];
  skills: string[];
  highlights_brief: {
    en: string[];
    fr: string[];
  };
  highlights: {
    en: string[];
    fr: string[];
  };
}

export interface CatalogData {
  profile: {
    name: string;
    domain: string;
    github: string;
    linkedin: string;
    location: LocalizedText;
    headline: LocalizedText;
    summary: LocalizedText;
  };
  projects: ProjectItem[];
  experience: ExperienceItem[];
}

export interface UpdateEntry {
  date: LocalizedText;
  published?: boolean;
  tag: string;
  text: LocalizedText;
  link?: {
    label: LocalizedText;
    href: string;
  } | null;
  media?: {
    type: 'image' | 'video';
    src: string;
    alt?: string;
    duration?: string;
  } | null;
}

export interface UpdatesData {
  featured_slot: {
    enabled?: boolean;
    mode: 'synthetic_3d' | 'video';
    label: LocalizedText;
    caption: LocalizedText;
    video_src: string | null;
    video_poster: string | null;
  };
  updates: UpdateEntry[];
}

const rootDir = process.cwd();

export function loadCatalog(): CatalogData {
  const raw = fs.readFileSync(path.join(rootDir, 'content/projects.yaml'), 'utf-8');
  return yaml.load(raw) as CatalogData;
}

export function loadUpdates(): UpdatesData {
  const raw = fs.readFileSync(path.join(rootDir, 'content/updates.yaml'), 'utf-8');
  const data = yaml.load(raw) as UpdatesData;
  return {
    ...data,
    updates: data.updates.filter((u) => u.published !== false),
  };
}

export function getProjectImages(slug: string): Array<{ src: string; caption: LocalizedText }> {
  if (slug === 'prat-3d-registration') {
    return [
      {
        src: '/images/prat/cross_pipeline.png',
        caption: {
          en: 'Coarse-to-fine cross-modality 3D registration pipeline (mm→m normalization, voxel downsampling, FPFH/SpinNet/Combine, RANSAC, ICP).',
          fr: 'Pipeline grossier-à-fin de recalage 3D inter-modalités (normalisation mm→m, voxel, FPFH/SpinNet/Combine, RANSAC, ICP).',
        },
      },
      {
        src: '/images/prat/b2g_spinnet.png',
        caption: {
          en: 'Fragment B2G (K=5%): SpinNet succeeds cleanly with 100% reliability across seeds.',
          fr: 'Fragment B2G (K=5 %) : SpinNet réussit avec 100 % de fiabilité sur toutes les graines.',
        },
      },
      {
        src: '/images/prat/b2g_fpfh.png',
        caption: {
          en: 'Fragment B2G (K=5%): FPFH fails to align under sparse cross-modality sampling.',
          fr: 'Fragment B2G (K=5 %) : FPFH échoue sous échantillonnage clairsemé inter-modalités.',
        },
      },
      {
        src: '/images/prat/computation_time.png',
        caption: {
          en: 'Runtime breakdown across descriptors: FPFH is ~6.6× faster when it succeeds; naive Combine explodes RANSAC time.',
          fr: 'Décomposition du temps de calcul : FPFH est ~6,6× plus rapide quand il réussit ; Combine fait exploser RANSAC.',
        },
      },
    ];
  }
  return [];
}

export function localizePath(lang: Lang, subPath: string): string {
  const clean = subPath.startsWith('/') ? subPath : `/${subPath}`;
  if (lang === 'en') return clean;
  return clean === '/' ? '/fr/' : `/fr${clean}`;
}
