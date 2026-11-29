import React from 'react';
import { useCurrentFrame, interpolate } from 'remotion';
import { ScreenCard } from '../components/ScreenCard';
import { THEME } from '../styles/theme';

export const S5TapeScene: React.FC<{ durationInFrames: number }> = ({ durationInFrames }) => {
  const frame = useCurrentFrame();

  const step = frame < 110 ? 0 : frame < 220 ? 1 : 2;
  const highlights = [
    { leftPct: 6, topPct: 43, widthPct: 58, heightPct: 14, color: THEME.cyan, label: 'Vue 7D / 14D / 21D & Filtres' },
    { leftPct: 35, topPct: 61, widthPct: 30, heightPct: 14, color: THEME.gold, label: 'Clic Cellule → + New Booking' },
    { leftPct: 38, topPct: 70, widthPct: 28, heightPct: 16, color: THEME.emerald, label: 'Drag & Drop + Décalage +0.35j' },
  ];

  // Animate interactive drag simulation strip
  const dragX = interpolate(frame, [200, 290], [18, 56], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  return (
    <div
      style={{
        position: 'absolute',
        inset: 0,
        padding: '165px 46px 520px',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
      }}
    >
      <div style={{ textAlign: 'center', marginBottom: '22px' }}>
        <h2 dir="rtl" style={{ margin: 0, fontFamily: 'Cairo, sans-serif', fontSize: '56px', fontWeight: 900, color: THEME.white }}>
          التخطيط المرئي <span style={{ color: THEME.cyan }}>Tape Chart OWL 2</span>
        </h2>
        <div dir="rtl" style={{ fontFamily: 'Cairo, sans-serif', fontSize: '25px', fontWeight: 700, color: THEME.muted, marginTop: '6px' }}>
          حجز بكليك · نصف نهار (+0.35j) للخروج والدخول نفس اليوم · Drag & Drop
        </div>
      </div>

      <ScreenCard
        image="captures/02_tape_chart.png"
        title="Room Tape Chart (OWL 2) — 60% Occupancy"
        borderColor={THEME.cyan}
        zoomFrom={1.04}
        zoomTo={1.22}
        originX={48}
        originY={58}
        durationInFrames={durationInFrames}
        highlight={highlights[step]}
        cursorFrom={{ x: 40, y: 58 }}
        cursorTo={{ x: 64, y: 74 }}
      />

      {/* Interactive Drag-and-Drop mini visualizer strip */}
      <div
        style={{
          marginTop: '22px',
          width: '970px',
          padding: '14px 22px',
          borderRadius: '18px',
          backgroundColor: 'rgba(10, 17, 36, 0.92)',
          border: `1.5px solid ${THEME.sky}55`,
          display: 'flex',
          flexDirection: 'column',
          gap: '8px',
        }}
      >
        <div style={{ display: 'flex', justifyContent: 'space-between', fontFamily: 'Cairo, sans-serif', fontSize: '20px', fontWeight: 800, color: THEME.sky }}>
          <span>Décalage demi-journée +0.35j (Check-Out ◀ | ▶ Check-In)</span>
          <span style={{ color: THEME.emerald }}>FOR UPDATE Vérifié ✓</span>
        </div>
        <div style={{ position: 'relative', height: '42px', borderRadius: '10px', backgroundColor: 'rgba(255,255,255,0.06)' }}>
          <div
            style={{
              position: 'absolute',
              left: `${dragX}%`,
              width: '30%',
              top: '5px',
              bottom: '5px',
              borderRadius: '8px',
              background: `linear-gradient(90deg, ${THEME.sky}, ${THEME.emerald})`,
              boxShadow: `0 0 18px ${THEME.cyan}88`,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              fontFamily: 'Cairo, sans-serif',
              fontSize: '19px',
              fontWeight: 900,
              color: '#042F2E',
            }}
          >
            ⇆ Drag Stay to Free Dates
          </div>
        </div>
      </div>
    </div>
  );
};
