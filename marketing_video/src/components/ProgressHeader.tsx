import React from 'react';
import { useCurrentFrame, useVideoConfig } from 'remotion';
import { SceneData } from '../types';
import { THEME } from '../styles/theme';

export const ProgressHeader: React.FC<{ scenes: SceneData[] }> = ({ scenes }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();

  const pct = Math.min(100, Math.max(0, (frame / Math.max(durationInFrames - 1, 1)) * 100));
  const activeIdx = Math.max(
    0,
    scenes.findIndex((s) => frame >= s.startFrame && frame < s.endFrame)
  );
  const current = scenes[activeIdx] || scenes[0];

  return (
    <div style={{ position: 'absolute', top: 0, left: 0, right: 0, zIndex: 80, pointerEvents: 'none' }}>
      {/* Top gradient bar */}
      <div style={{ width: '100%', height: '8px', backgroundColor: 'rgba(255,255,255,0.08)' }}>
        <div
          style={{
            width: `${pct}%`,
            height: '100%',
            background: `linear-gradient(90deg, ${THEME.royal}, ${THEME.cyan}, ${THEME.emerald})`,
            boxShadow: `0 0 14px ${THEME.cyan}`,
          }}
        />
      </div>

      {/* Presentation header pill inside mobile top safe zone */}
      <div
        style={{
          marginTop: '48px',
          padding: '0 44px',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
        }}
      >
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '10px',
            padding: '10px 20px',
            borderRadius: '999px',
            backgroundColor: 'rgba(10, 17, 36, 0.85)',
            border: '1px solid rgba(56, 189, 248, 0.35)',
            boxShadow: '0 6px 24px rgba(0,0,0,0.45)',
          }}
        >
          <span
            style={{
              width: '10px',
              height: '10px',
              borderRadius: '50%',
              backgroundColor: THEME.emerald,
              boxShadow: `0 0 10px ${THEME.emerald}`,
            }}
          />
          <span
            style={{
              fontFamily: 'Cairo, sans-serif',
              fontSize: '22px',
              fontWeight: 900,
              color: THEME.white,
              letterSpacing: '0.4px',
            }}
          >
            HotelFlow · Odoo 19
          </span>
        </div>

        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '12px',
            padding: '10px 20px',
            borderRadius: '999px',
            backgroundColor: 'rgba(10, 17, 36, 0.85)',
            border: '1px solid rgba(255, 255, 255, 0.14)',
          }}
        >
          <span
            dir={/[\u0600-\u06FF]/.test(current?.stepLabel || '') ? 'rtl' : 'ltr'}
            style={{
              fontFamily: 'Cairo, sans-serif',
              fontSize: '21px',
              fontWeight: 800,
              color: THEME.sky,
            }}
          >
            {current?.stepLabel}
          </span>
          <div style={{ display: 'flex', gap: '5px', alignItems: 'center' }}>
            {scenes.map((_, i) => (
              <div
                key={i}
                style={{
                  width: i === activeIdx ? '18px' : '7px',
                  height: '7px',
                  borderRadius: '999px',
                  backgroundColor:
                    i < activeIdx ? THEME.emerald : i === activeIdx ? THEME.cyan : 'rgba(255,255,255,0.2)',
                }}
              />
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};
