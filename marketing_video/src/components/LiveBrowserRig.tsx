import React from 'react';
import { Img, staticFile, useCurrentFrame, useVideoConfig, interpolate, spring, Easing } from 'remotion';
import { THEME } from '../styles/theme';

export interface LiveSlide {
  atFrame: number;
  image: string;
  flashColor?: string;
  shake?: boolean;
}

export interface CameraKeyframe {
  frame: number;
  scale: number;
  originX: number; // % (0..100)
  originY: number; // % (0..100)
  tiltY?: number;
  tiltX?: number;
}

export interface CursorKeyframe {
  frame: number;
  x: number; // % (0..100)
  y: number; // % (0..100)
  click?: boolean;
  label?: string;
  color?: string;
}

export interface HighlightTarget {
  fromFrame: number;
  toFrame: number;
  leftPct: number;
  topPct: number;
  widthPct: number;
  heightPct: number;
  color?: string;
  label?: string;
}

interface LiveBrowserRigProps {
  title: string;
  badgeText?: string;
  borderColor?: string;
  slides: LiveSlide[];
  cameraKeys: CameraKeyframe[];
  cursorKeys?: CursorKeyframe[];
  highlights?: HighlightTarget[];
  width?: number;
  height?: number;
  children?: React.ReactNode;
}

const SMOOTH_EASE = Easing.bezier(0.25, 1, 0.35, 1);

function interpTrack(frame: number, keys: CameraKeyframe[], prop: keyof CameraKeyframe, fallback: number): number {
  if (!keys.length) return fallback;
  const fArr = keys.map((k) => k.frame);
  const vArr = keys.map((k) => Number(k[prop] ?? fallback));
  if (keys.length === 1) return vArr[0];
  return interpolate(frame, fArr, vArr, {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: SMOOTH_EASE,
  });
}

export const LiveBrowserRig: React.FC<LiveBrowserRigProps> = ({
  title,
  badgeText = 'LIVE ODOO 19',
  borderColor = THEME.cyan,
  slides,
  cameraKeys,
  cursorKeys = [],
  highlights = [],
  width = 980,
  height = 612,
  children,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // Snappy card entrance
  const enter = spring({ frame, fps, config: { damping: 14, stiffness: 200 } });
  const enterY = interpolate(enter, [0, 1], [40, 0]);

  // Camera rig motion
  const camScale = interpTrack(frame, cameraKeys, 'scale', 1);
  const originX = interpTrack(frame, cameraKeys, 'originX', 50);
  const originY = interpTrack(frame, cameraKeys, 'originY', 45);
  const baseTiltY = interpTrack(frame, cameraKeys, 'tiltY', 0);
  const baseTiltX = interpTrack(frame, cameraKeys, 'tiltX', 1.8);
  // Continuous subtle float so shot never feels frozen
  const floatTiltY = baseTiltY + Math.sin(frame * 0.05) * 1.1;
  const floatTiltX = baseTiltX + Math.cos(frame * 0.04) * 0.7;

  // Determine active sequential live state screenshot
  let activeIdx = 0;
  for (let i = 0; i < slides.length; i++) {
    if (frame >= slides[i].atFrame) activeIdx = i;
  }
  const activeSlide = slides[activeIdx];
  const sinceSwap = frame - activeSlide.atFrame;

  // Flash + impact shake when critical UI action triggers (like ValidationError or Confirm)
  const swapFlash =
    activeIdx > 0 && sinceSwap >= 0 && sinceSwap < 12
      ? interpolate(sinceSwap, [0, 12], [0.42, 0])
      : 0;
  const impactShake =
    activeSlide.shake && sinceSwap >= 0 && sinceSwap < 18
      ? Math.sin(sinceSwap * 2.7) * interpolate(sinceSwap, [0, 18], [14, 0])
      : 0;

  // Animated cursor interpolation
  const hasCursor = cursorKeys.length >= 2;
  const curX = hasCursor
    ? interpolate(
        frame,
        cursorKeys.map((c) => c.frame),
        cursorKeys.map((c) => c.x),
        { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: SMOOTH_EASE }
      )
    : null;
  const curY = hasCursor
    ? interpolate(
        frame,
        cursorKeys.map((c) => c.frame),
        cursorKeys.map((c) => c.y),
        { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: SMOOTH_EASE }
      )
    : null;

  // Check active cursor click ripple
  const activeClick = cursorKeys.find((c) => c.click && frame >= c.frame && frame < c.frame + 18);
  const clickDelta = activeClick ? frame - activeClick.frame : -1;
  const cursorPress =
    clickDelta >= 0 && clickDelta < 8 ? interpolate(clickDelta, [0, 3, 8], [1, 0.72, 1]) : 1;

  // Active highlight box
  const activeHL = highlights.find((h) => frame >= h.fromFrame && frame <= h.toFrame);
  const hlOpacity = activeHL
    ? 0.72 + 0.28 * Math.sin(frame * 0.35)
    : 0;

  return (
    <div
      style={{
        width: `${width}px`,
        transform: `perspective(1400px) translateY(${enterY}px) translateX(${impactShake}px) rotateX(${floatTiltX}deg) rotateY(${floatTiltY}deg) scale(${0.92 + 0.08 * enter})`,
        transformStyle: 'preserve-3d',
      }}
    >
      <div
        style={{
          width: '100%',
          borderRadius: '26px',
          overflow: 'hidden',
          backgroundColor: '#0A1224',
          border: `2.5px solid ${activeSlide.shake && sinceSwap < 24 ? THEME.danger : borderColor}`,
          boxShadow: `0 0 42px ${activeSlide.shake && sinceSwap < 24 ? THEME.danger : borderColor}50, 0 28px 65px rgba(0,0,0,0.88)`,
        }}
      >
        {/* Top Live Window Chrome */}
        <div
          style={{
            height: '46px',
            padding: '0 18px',
            backgroundColor: '#0B1325',
            borderBottom: '1px solid rgba(255,255,255,0.1)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <span style={{ width: '12px', height: '12px', borderRadius: '50%', backgroundColor: '#F43F5E' }} />
            <span style={{ width: '12px', height: '12px', borderRadius: '50%', backgroundColor: '#F59E0B' }} />
            <span style={{ width: '12px', height: '12px', borderRadius: '50%', backgroundColor: '#10B981' }} />
            <span
              style={{
                marginLeft: '10px',
                padding: '2px 10px',
                borderRadius: '999px',
                backgroundColor: 'rgba(16, 185, 129, 0.16)',
                border: `1px solid ${THEME.emerald}66`,
                color: THEME.emerald,
                fontFamily: 'Cairo, sans-serif',
                fontSize: '14px',
                fontWeight: 900,
                letterSpacing: '0.5px',
              }}
            >
              ● {badgeText}
            </span>
          </div>
          <span
            style={{
              fontFamily: 'Cairo, sans-serif',
              fontSize: '17px',
              fontWeight: 800,
              color: '#CBD5E1',
            }}
          >
            {title}
          </span>
          <span style={{ fontFamily: 'Cairo, sans-serif', fontSize: '15px', fontWeight: 900, color: borderColor }}>
            Odoo 19
          </span>
        </div>

        {/* Live Animated Viewport */}
        <div
          style={{
            position: 'relative',
            width: `${width}px`,
            height: `${height}px`,
            overflow: 'hidden',
            backgroundColor: '#FFFFFF',
          }}
        >
          <div
            style={{
              position: 'relative',
              width: '100%',
              height: '100%',
              transform: `scale(${camScale})`,
              transformOrigin: `${originX}% ${originY}%`,
            }}
          >
            {/* Pre-mount all step images for zero-flicker sequential transitions */}
            {slides.map((s, i) => {
              const isVisible = i <= activeIdx;
              const isCurrent = i === activeIdx;
              const fade =
                i === 0
                  ? 1
                  : interpolate(frame - s.atFrame, [0, 4], [0, 1], {
                      extrapolateLeft: 'clamp',
                      extrapolateRight: 'clamp',
                    });
              return (
                <Img
                  key={`${s.image}-${i}`}
                  src={staticFile(s.image)}
                  style={{
                    position: 'absolute',
                    inset: 0,
                    width: '100%',
                    height: '100%',
                    objectFit: 'cover',
                    objectPosition: 'top center',
                    opacity: isVisible ? (isCurrent ? fade : 1) : 0,
                  }}
                />
              );
            })}

            {/* State Transition Energy Flash */}
            {swapFlash > 0 && (
              <div
                style={{
                  position: 'absolute',
                  inset: 0,
                  backgroundColor: activeSlide.flashColor || borderColor,
                  opacity: swapFlash,
                  pointerEvents: 'none',
                  zIndex: 12,
                }}
              />
            )}

            {/* Dynamic Region Spotlight */}
            {activeHL && (
              <div
                style={{
                  position: 'absolute',
                  left: `${activeHL.leftPct}%`,
                  top: `${activeHL.topPct}%`,
                  width: `${activeHL.widthPct}%`,
                  height: `${activeHL.heightPct}%`,
                  border: `4px solid ${activeHL.color || THEME.gold}`,
                  borderRadius: '14px',
                  backgroundColor: `${activeHL.color || THEME.gold}1A`,
                  boxShadow: `0 0 26px ${activeHL.color || THEME.gold}`,
                  opacity: hlOpacity,
                  zIndex: 15,
                  pointerEvents: 'none',
                }}
              >
                {activeHL.label && (
                  <div
                    style={{
                      position: 'absolute',
                      top: activeHL.topPct < 18 ? 'calc(100% + 6px)' : '-34px',
                      left: activeHL.leftPct < 6 ? '0px' : '6px',
                      padding: '2px 12px',
                      borderRadius: '8px',
                      backgroundColor: activeHL.color || THEME.gold,
                      color: '#040508',
                      fontFamily: 'Cairo, sans-serif',
                      fontSize: '17px',
                      fontWeight: 900,
                      whiteSpace: 'nowrap',
                      boxShadow: '0 4px 14px rgba(0,0,0,0.4)',
                    }}
                  >
                    {activeHL.label}
                  </div>
                )}
              </div>
            )}

            {/* Click Expanding Ripple Shockwave */}
            {activeClick && (
              <>
                <div
                  style={{
                    position: 'absolute',
                    left: `${activeClick.x}%`,
                    top: `${activeClick.y}%`,
                    width: `${interpolate(clickDelta, [0, 18], [16, 110])}px`,
                    height: `${interpolate(clickDelta, [0, 18], [16, 110])}px`,
                    transform: 'translate(-50%, -50%)',
                    borderRadius: '50%',
                    border: `4px solid ${activeClick.color || THEME.cyan}`,
                    opacity: interpolate(clickDelta, [0, 18], [0.95, 0]),
                    zIndex: 25,
                    pointerEvents: 'none',
                  }}
                />
                {activeClick.label && (
                  <div
                    style={{
                      position: 'absolute',
                      left: `${activeClick.x}%`,
                      top: `${activeClick.y}%`,
                      transform: `translate(-20%, ${interpolate(clickDelta, [0, 18], [-44, -66])}px)`,
                      padding: '3px 12px',
                      borderRadius: '8px',
                      backgroundColor: activeClick.color || THEME.cyan,
                      color: '#040508',
                      fontFamily: 'Cairo, sans-serif',
                      fontSize: '16px',
                      fontWeight: 900,
                      opacity: interpolate(clickDelta, [0, 12, 18], [1, 1, 0]),
                      zIndex: 26,
                      whiteSpace: 'nowrap',
                      pointerEvents: 'none',
                    }}
                  >
                    {activeClick.label}
                  </div>
                )}
              </>
            )}

            {/* Animated Tactical Mouse Pointer */}
            {curX !== null && curY !== null && (
              <svg
                width="44"
                height="44"
                viewBox="0 0 32 32"
                style={{
                  position: 'absolute',
                  left: `${curX}%`,
                  top: `${curY}%`,
                  transform: `translate(-4px, -4px) scale(${cursorPress})`,
                  filter: 'drop-shadow(0 5px 12px rgba(0,0,0,0.85))',
                  zIndex: 30,
                  pointerEvents: 'none',
                }}
              >
                <path
                  d="M6 3 L26 16 L16 19 L12 29 Z"
                  fill="#FFD700"
                  stroke="#050814"
                  strokeWidth="2.5"
                />
              </svg>
            )}
          </div>

          {/* Unscaled HUD Overlay Slot (stamps & floating badges never get sliced off by camera zoom) */}
          {children}
        </div>
      </div>
    </div>
  );
};
