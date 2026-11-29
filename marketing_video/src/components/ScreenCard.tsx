import React from 'react';
import { Img, staticFile, useCurrentFrame, interpolate } from 'remotion';
import { THEME } from '../styles/theme';

interface HighlightBox {
  leftPct: number;
  topPct: number;
  widthPct: number;
  heightPct: number;
  color?: string;
  label?: string;
}

interface ScreenCardProps {
  image: string;
  title?: string;
  borderColor?: string;
  zoomFrom?: number;
  zoomTo?: number;
  originX?: number;
  originY?: number;
  durationInFrames: number;
  highlight?: HighlightBox;
  cursorFrom?: { x: number; y: number };
  cursorTo?: { x: number; y: number };
}

export const ScreenCard: React.FC<ScreenCardProps> = ({
  image,
  title = 'Conglmen Hotel — Odoo 19 Community',
  borderColor = THEME.sky,
  zoomFrom = 1.0,
  zoomTo = 1.12,
  originX = 50,
  originY = 45,
  durationInFrames,
  highlight,
  cursorFrom,
  cursorTo,
}) => {
  const frame = useCurrentFrame();
  const scale = interpolate(frame, [0, Math.max(durationInFrames, 1)], [zoomFrom, zoomTo], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  const pulse = 0.65 + 0.35 * Math.sin(frame * 0.25);

  const cursorX =
    cursorFrom && cursorTo
      ? interpolate(frame, [15, Math.max(durationInFrames - 25, 30)], [cursorFrom.x, cursorTo.x], {
          extrapolateLeft: 'clamp',
          extrapolateRight: 'clamp',
        })
      : null;
  const cursorY =
    cursorFrom && cursorTo
      ? interpolate(frame, [15, Math.max(durationInFrames - 25, 30)], [cursorFrom.y, cursorTo.y], {
          extrapolateLeft: 'clamp',
          extrapolateRight: 'clamp',
        })
      : null;

  return (
    <div
      style={{
        width: '970px',
        borderRadius: '26px',
        overflow: 'hidden',
        backgroundColor: '#0F172A',
        border: `2.5px solid ${borderColor}`,
        boxShadow: `0 0 36px ${borderColor}44, 0 24px 60px rgba(0, 0, 0, 0.85)`,
      }}
    >
      {/* Window chrome */}
      <div
        style={{
          height: '44px',
          padding: '0 18px',
          backgroundColor: '#0B1325',
          borderBottom: '1px solid rgba(255,255,255,0.08)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
        }}
      >
        <div style={{ display: 'flex', gap: '8px' }}>
          <span style={{ width: '12px', height: '12px', borderRadius: '50%', backgroundColor: '#F43F5E' }} />
          <span style={{ width: '12px', height: '12px', borderRadius: '50%', backgroundColor: '#F59E0B' }} />
          <span style={{ width: '12px', height: '12px', borderRadius: '50%', backgroundColor: '#10B981' }} />
        </div>
        <span
          style={{
            fontFamily: 'Cairo, sans-serif',
            fontSize: '18px',
            fontWeight: 700,
            color: THEME.muted,
          }}
        >
          {title}
        </span>
        <span style={{ fontSize: '16px', fontWeight: 800, color: borderColor, fontFamily: 'Cairo, sans-serif' }}>
          TND
        </span>
      </div>

      {/* Screen viewport */}
      <div
        style={{
          position: 'relative',
          width: '970px',
          height: '530px',
          overflow: 'hidden',
          backgroundColor: '#FFFFFF',
        }}
      >
        <div
          style={{
            width: '100%',
            height: '100%',
            transform: `scale(${scale})`,
            transformOrigin: `${originX}% ${originY}%`,
          }}
        >
          <Img
            src={staticFile(image)}
            style={{ width: '100%', height: '100%', objectFit: 'cover', objectPosition: 'top center' }}
          />

          {highlight && (
            <div
              style={{
                position: 'absolute',
                left: `${highlight.leftPct}%`,
                top: `${highlight.topPct}%`,
                width: `${highlight.widthPct}%`,
                height: `${highlight.heightPct}%`,
                border: `4px solid ${highlight.color || THEME.gold}`,
                borderRadius: '14px',
                backgroundColor: `${highlight.color || THEME.gold}1A`,
                boxShadow: `0 0 28px ${highlight.color || THEME.gold}`,
                opacity: pulse,
              }}
            >
              {highlight.label && (
                <div
                  style={{
                    position: 'absolute',
                    top: '-34px',
                    left: '8px',
                    padding: '2px 12px',
                    borderRadius: '8px',
                    backgroundColor: highlight.color || THEME.gold,
                    color: '#000',
                    fontFamily: 'Cairo, sans-serif',
                    fontSize: '18px',
                    fontWeight: 900,
                    whiteSpace: 'nowrap',
                  }}
                >
                  {highlight.label}
                </div>
              )}
            </div>
          )}

          {cursorX !== null && cursorY !== null && (
            <svg
              width="42"
              height="42"
              viewBox="0 0 32 32"
              style={{
                position: 'absolute',
                left: `${cursorX}%`,
                top: `${cursorY}%`,
                filter: 'drop-shadow(0 4px 10px rgba(0,0,0,0.85))',
                zIndex: 20,
              }}
            >
              <path
                d="M6 3 L26 16 L16 19 L12 29 Z"
                fill="#FFD700"
                stroke="#050814"
                strokeWidth="2.4"
              />
            </svg>
          )}
        </div>
      </div>
    </div>
  );
};
