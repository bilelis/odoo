import React from 'react';
import { useCurrentFrame } from 'remotion';
import { ScreenCard } from '../components/ScreenCard';
import { THEME } from '../styles/theme';

export const S4DashScene: React.FC<{ durationInFrames: number }> = ({ durationInFrames }) => {
  const frame = useCurrentFrame();

  // Sweep highlight over KPI zones smoothly across scene
  const kpis = [
    { label: 'Total Rooms', val: '6', col: THEME.sky },
    { label: 'Available', val: '2', col: THEME.emerald },
    { label: 'Occupied', val: '3', col: THEME.cyan },
    { label: "Arrivals / Out", val: '2 / 1', col: THEME.gold },
    { label: 'To Clean / Maint', val: '1 / 1', col: THEME.danger },
  ];
  const step = Math.floor(frame / 55) % 3;
  const highlights = [
    { leftPct: 6, topPct: 24, widthPct: 88, heightPct: 24, color: THEME.cyan, label: 'KPI Temps Réel (8 cartes)' },
    { leftPct: 6, topPct: 48, widthPct: 88, heightPct: 24, color: THEME.gold, label: 'Arrivées / Départs & Étage' },
    { leftPct: 16, topPct: 14, widthPct: 35, heightPct: 10, color: THEME.emerald, label: '1-Clic → Détails & Tape Chart' },
  ];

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
          لوحة القيادة <span style={{ color: THEME.gold }}>Dashboard KPI Live</span>
        </h2>
        <div dir="rtl" style={{ fontFamily: 'Cairo, sans-serif', fontSize: '25px', fontWeight: 700, color: THEME.muted, marginTop: '6px' }}>
          hotel.dashboard · أرقام الأوتيل الكلّ في صفحة واحدة + Pivot & Graph
        </div>
      </div>

      <ScreenCard
        image="captures/01_dashboard.png"
        title="Conglmen Hotel — Front Desk Operations Dashboard"
        borderColor={THEME.gold}
        zoomFrom={1.0}
        zoomTo={1.12}
        originX={50}
        originY={40}
        durationInFrames={durationInFrames}
        highlight={highlights[step]}
        cursorFrom={{ x: 25, y: 34 }}
        cursorTo={{ x: 68, y: 56 }}
      />

      {/* Animated live KPI ticker bar underneath */}
      <div style={{ marginTop: '24px', width: '970px', display: 'flex', gap: '12px' }}>
        {kpis.map((k, idx) => (
          <div
            key={idx}
            style={{
              flex: 1,
              padding: '14px 8px',
              borderRadius: '16px',
              backgroundColor: 'rgba(10, 17, 36, 0.9)',
              border: `1.5px solid ${k.col}66`,
              textAlign: 'center',
            }}
          >
            <div style={{ fontFamily: 'Cairo, sans-serif', fontSize: '34px', fontWeight: 900, color: k.col, lineHeight: 1.05 }}>
              {k.val}
            </div>
            <div style={{ fontFamily: 'Cairo, sans-serif', fontSize: '18px', fontWeight: 700, color: THEME.muted, marginTop: '4px' }}>
              {k.label}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
