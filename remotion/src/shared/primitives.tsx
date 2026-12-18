import type { ComponentType, ReactNode } from 'react';
import { AbsoluteFill, Img, interpolate, Series, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { theme } from '../theme';

const Backdrop = ({ src }: { src: string }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const scale = interpolate(frame, [0, durationInFrames], [1.04, 1.1], { extrapolateRight: 'clamp' });
  return (
    <AbsoluteFill>
      <Img
        src={staticFile(src)}
        style={{ width: '100%', height: '100%', objectFit: 'cover', opacity: 0.55, transform: `scale(${scale})` }}
      />
      <AbsoluteFill
        style={{ background: `radial-gradient(ellipse at center, ${theme.ink}e6 0%, ${theme.ink}99 55%, ${theme.ink}33 100%)` }}
      />
    </AbsoluteFill>
  );
};

export const SceneBackground = ({ children, backdrop }: { children: ReactNode; backdrop?: string }) => (
  <AbsoluteFill
    style={{
      backgroundColor: theme.ink,
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
    }}
  >
    {backdrop && <Backdrop src={backdrop} />}
    {backdrop ? <div style={{ position: 'relative', width: '100%' }}>{children}</div> : children}
  </AbsoluteFill>
);

export const FadeInOut = ({
  children,
  durationInFrames,
  inFrames = 15,
  outFrames = 15,
  translateY = 24,
}: {
  children: ReactNode;
  durationInFrames: number;
  inFrames?: number;
  outFrames?: number;
  translateY?: number;
}) => {
  const frame = useCurrentFrame();
  const opacity = interpolate(
    frame,
    [0, inFrames, durationInFrames - outFrames, durationInFrames],
    [0, 1, 1, 0],
    { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' },
  );
  const y = interpolate(frame, [0, inFrames], [translateY, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  return (
    <div style={{ opacity, transform: `translateY(${y}px)`, textAlign: 'center' }}>
      {children}
    </div>
  );
};

export const Kicker = ({ children }: { children: ReactNode }) => (
  <p
    style={{
      fontFamily: theme.mono,
      fontSize: 22,
      letterSpacing: 6,
      textTransform: 'uppercase',
      color: theme.inkFaint,
      marginBottom: 28,
    }}
  >
    {children}
  </p>
);

export const Big = ({ children }: { children: ReactNode }) => (
  <h1
    style={{
      fontFamily: theme.serif,
      fontStyle: 'italic',
      fontWeight: 500,
      fontSize: 64,
      lineHeight: 1.25,
      color: theme.paper,
      maxWidth: 1100,
      margin: '0 auto',
    }}
  >
    {children}
  </h1>
);

export const TermCard = ({
  index,
  total,
  term,
  definition,
  emphasized,
  durationInFrames,
  backdrop,
}: {
  index: number;
  total: number;
  term: string;
  definition: string;
  emphasized?: boolean;
  durationInFrames: number;
  backdrop?: string;
}) => (
  <SceneBackground backdrop={backdrop}>
    <FadeInOut durationInFrames={durationInFrames}>
      <div style={{ display: 'flex', gap: 10, justifyContent: 'center', marginBottom: 32 }}>
        {Array.from({ length: total }).map((_, i) => (
          <div
            key={i}
            style={{
              width: 46,
              height: 4,
              borderRadius: 2,
              backgroundColor: i === index ? theme.accent : 'rgba(249,247,241,0.2)',
            }}
          />
        ))}
      </div>
      <h2
        style={{
          fontFamily: theme.sans,
          fontWeight: 600,
          fontSize: emphasized ? 96 : 76,
          textTransform: 'uppercase',
          letterSpacing: 4,
          color: emphasized ? theme.accent : theme.paper,
          margin: 0,
        }}
      >
        {term}
      </h2>
      <p
        style={{
          fontFamily: theme.serif,
          fontStyle: 'italic',
          fontSize: 32,
          color: theme.inkMuted,
          maxWidth: 820,
          margin: '28px auto 0',
          lineHeight: 1.4,
        }}
      >
        {definition}
      </p>
    </FadeInOut>
  </SceneBackground>
);

export const useProgress = () => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  return frame / durationInFrames;
};

export const ProgressRail = () => {
  const progress = useProgress();
  return (
    <AbsoluteFill style={{ justifyContent: 'flex-end', pointerEvents: 'none' }}>
      <div style={{ height: 3, backgroundColor: 'rgba(249,247,241,0.08)' }}>
        <div
          style={{
            height: '100%',
            width: `${progress * 100}%`,
            backgroundColor: theme.accent,
          }}
        />
      </div>
    </AbsoluteFill>
  );
};

export type SceneSpec = { durationInFrames: number; Component: ComponentType };

export const SeriesWithProgress = ({ scenes }: { scenes: SceneSpec[] }) => (
  <>
    <Series>
      {scenes.map(({ durationInFrames, Component }, i) => (
        <Series.Sequence key={i} durationInFrames={durationInFrames}>
          <Component />
        </Series.Sequence>
      ))}
    </Series>
    <ProgressRail />
  </>
);
