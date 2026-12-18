import type { ArtifactAnchor } from './evidenceTypes';

const KIND_LABELS: Record<ArtifactAnchor['kind'], string> = {
  commit: 'Commit',
  run: 'Actions run',
  file: 'File',
  range: 'Range',
};

export const artifactAnchorLabel = (anchor: ArtifactAnchor): string =>
  `${KIND_LABELS[anchor.kind] ?? anchor.kind} ${anchor.ref}`;
