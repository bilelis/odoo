import React from 'react';
import { useCurrentFrame, interpolate } from 'remotion';
import { LiveBrowserRig } from '../components/LiveBrowserRig';
import { THEME } from '../styles/theme';

export const S5TapeLiveScene: React.FC<{ durationInFrames: number }> = ({ durationInFrames }) => {
  const frame = useCurrentFrame();

  const phaseLabel =
    frame < 58 ? '1. Grille 14J · Clic Cellule Vide' :
    frame < 122 ? '2. Quick Booking Modal Room 102' :
    frame < 172 ? '3. Side Drawer HF/2026/0003' :
    '4. Vue 7J & Drag-and-Drop (+0.35j)';

  const dragX = interpolate(frame, [168, durationInFrames - 8], [18, 62], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  return (
    <div
      style={{
        position: 'absolute',
        top: '150px',
        bottom: '575px',
        left: '40px',
        right: '40px',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
      }}
    >
      <div style={{ textAlign: 'center', marginBottom: '18px' }}>
        <div
          style={{
            display: 'inline-block',
            padding: '5px 20px',
            borderRadius: '999px',
            backgroundColor: 'rgba(0, 242, 254, 0.16)',
            border: `1.5px solid ${THEME.cyan}`,
            color: THEME.cyan,
            fontFamily: 'Cairo, sans-serif',
            fontSize: '21px',
            fontWeight: 900,
            marginBottom: '8px',
          }}
        >
          {phaseLabel}
        </div>
        <h2 dir="rtl" style={{ margin: 0, fontFamily: 'Cairo, sans-serif', fontSize: '52px', fontWeight: 900, color: THEME.white }}>
          التخطيط التفاعلي <span style={{ color: THEME.cyan }}>Tape Chart OWL 2</span>
        </h2>
      </div>

      <LiveBrowserRig
        title="Room Tape Chart — Timeline Interactive"
        badgeText="OWL 2 LIVE"
        borderColor={THEME.cyan}
        slides={[
          { atFrame: 0, image: 'live/10_tape_chart.png' },
          { atFrame: 58, image: 'live/11_tape_modal.png', flashColor: THEME.cyan },
          { atFrame: 122, image: 'live/12_tape_drawer.png', flashColor: THEME.gold },
          { atFrame: 172, image: 'live/13_tape_moved.png', flashColor: THEME.emerald },
        ]}
        cameraKeys={[
          { frame: 0, scale: 1.04, originX: 50, originY: 50, tiltY: -2.0 },
          { frame: 48, scale: 1.32, originX: 65, originY: 62, tiltY: 1.8 },
          { frame: 62, scale: 1.08, originX: 50, originY: 46, tiltY: -1.4 },
          { frame: 124, scale: 1.32, originX: 96, originY: 68, tiltY: 2.2 },
          { frame: 172, scale: 1.12, originX: 50, originY: 52, tiltY: -1.5 },
          { frame: Math.max(durationInFrames, 200), scale: 1.24, originX: 55, originY: 62, tiltY: 1.0 },
        ]}
        cursorKeys={[
          { frame: 6, x: 40, y: 50 },
          { frame: 55, x: 62, y: 65, click: true, label: 'Quick Book Dec 2!', color: THEME.cyan },
          { frame: 95, x: 11.5, y: 82.5 },
          { frame: 119, x: 42, y: 56, click: true, label: 'Détails Folio!', color: THEME.gold },
          { frame: 168, x: 43.8, y: 30.8, click: true, label: 'Vue 7J + Drag', color: THEME.emerald },
          { frame: 202, x: 56, y: 65 },
        ]}
        highlights={[
          { fromFrame: 15, toFrame: 56, leftPct: 58, topPct: 60, widthPct: 10, heightPct: 10, color: THEME.cyan, label: 'Clic Cellule Vide' },
          { fromFrame: 60, toFrame: 118, leftPct: 9, topPct: 14, widthPct: 82, heightPct: 71, color: THEME.gold, label: 'Room 102 · 160.000 DT' },
          { fromFrame: 124, toFrame: 170, leftPct: 70, topPct: 43, widthPct: 28, heightPct: 54, color: THEME.sky, label: 'HF/2026/0003 · 420 TND' },
        ]}
      />

      {/* Interactive live Drag Bar preview */}
      <div
        style={{
          marginTop: '18px',
          width: '980px',
          padding: '12px 22px',
          borderRadius: '18px',
          backgroundColor: 'rgba(10, 17, 36, 0.92)',
          border: `1.5px solid ${THEME.sky}66`,
          display: 'flex',
          flexDirection: 'column',
          gap: '7px',
        }}
      >
        <div style={{ display: 'flex', justifyContent: 'space-between', fontFamily: 'Cairo, sans-serif', fontSize: '19px', fontWeight: 800, color: THEME.sky }}>
          <span>Décalage +0.35j · Check-Out ◀ | ▶ Check-In même jour</span>
          <span style={{ color: THEME.emerald }}>Drag & Drop Sans Conflit ✓</span>
        </div>
        <div style={{ position: 'relative', height: '38px', borderRadius: '10px', backgroundColor: 'rgba(255,255,255,0.06)' }}>
          <div
            style={{
              position: 'absolute',
              left: `${dragX}%`,
              width: '28%',
              top: '4px',
              bottom: '4px',
              borderRadius: '8px',
              background: `linear-gradient(90deg, ${THEME.sky}, ${THEME.emerald})`,
              boxShadow: `0 0 18px ${THEME.cyan}88`,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              fontFamily: 'Cairo, sans-serif',
              fontSize: '18px',
              fontWeight: 900,
              color: '#042F2E',
            }}
          >
            ⇆ Déplacer Séjour Live
          </div>
        </div>
      </div>
    </div>
  );
};
