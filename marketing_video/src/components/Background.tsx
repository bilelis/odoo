import React, { useMemo } from 'react';
import { useCurrentFrame, interpolate } from 'remotion';
import { THEME } from '../styles/theme';

export const Background: React.FC<{ accent?: string }> = ({ accent = THEME.sky }) => {
  const frame = useCurrentFrame();

  const glowX = interpolate(frame, [0, 700, 1400, 2250], [25, 75, 35, 25]);
  const glowY = interpolate(frame, [0, 700, 1400, 2250], [22, 55, 30, 22]);

  const particles = useMemo(() => {
    return Array.from({ length: 24 }).map((_, i) => ({
      x: (i * 137.5) % 100,
      y: (i * 89.7) % 100,
      size: 3 + (i % 5),
      speed: 0.08 + (i % 4) * 0.05,
      alpha: 0.14 + (i % 4) * 0.09,
    }));
  }, []);

  return (
    <div
      style={{
        position: 'absolute',
        inset: 0,
        backgroundColor: THEME.bgDark,
        backgroundImage: `
          radial-gradient(circle at ${glowX}% ${glowY}%, ${accent}24 0%, transparent 52%),
          radial-gradient(circle at 82% 78%, ${THEME.royal}2A 0%, transparent 48%),
          linear-gradient(155deg, ${THEME.bgDark} 0%, ${THEME.bgDeep} 100%)
        `,
        overflow: 'hidden',
      }}
    >
      <div
        style={{
          position: 'absolute',
          inset: 0,
          backgroundImage: `
            linear-gradient(to right, rgba(56, 189, 248, 0.055) 1px, transparent 1px),
            linear-gradient(to bottom, rgba(56, 189, 248, 0.055) 1px, transparent 1px)
          `,
          backgroundSize: '72px 72px',
        }}
      />
      {particles.map((p, idx) => {
        const yPos = ((p.y - frame * p.speed) % 100 + 100) % 100;
        return (
          <div
            key={idx}
            style={{
              position: 'absolute',
              left: `${p.x}%`,
              top: `${yPos}%`,
              width: `${p.size}px`,
              height: `${p.size}px`,
              borderRadius: '50%',
              backgroundColor: accent,
              opacity: p.alpha,
              boxShadow: `0 0 10px ${accent}`,
            }}
          />
        );
      })}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          boxShadow: 'inset 0 0 180px rgba(0,0,0,0.82)',
          pointerEvents: 'none',
        }}
      />
    </div>
  );
};
