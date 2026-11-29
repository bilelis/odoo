import React from 'react';
import { useCurrentFrame, interpolate } from 'remotion';
import { LiveBrowserRig } from '../components/LiveBrowserRig';
import { THEME } from '../styles/theme';

export const S2DashLiveScene: React.FC<{ durationInFrames: number }> = ({ durationInFrames }) => {
  const frame = useCurrentFrame();

  const occCount = Math.round(interpolate(frame, [25, 65], [0, 3], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }));
  const availCount = Math.round(interpolate(frame, [20, 58], [0, 2], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }));
  const inOutCount = Math.round(interpolate(frame, [75, 115], [0, 2], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }));

  const pills = [
    { label: 'Chambres Dispo', val: `${availCount} / 6`, col: THEME.emerald, active: frame >= 20 && frame < 95 },
    { label: 'Occupées', val: `${occCount}`, col: THEME.cyan, active: frame >= 45 && frame < 110 },
    { label: 'Arrivées Aujourd’hui', val: `${inOutCount}`, col: THEME.gold, active: frame >= 95 && frame < 155 },
    { label: 'Étage / Panne', val: '1 HK · 1 MT', col: THEME.danger, active: frame >= 155 },
  ];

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
        <h2 dir="rtl" style={{ margin: 0, fontFamily: 'Cairo, sans-serif', fontSize: '54px', fontWeight: 900, color: THEME.white }}>
          لوحة القيادة <span style={{ color: THEME.gold }}>Dashboard Live</span>
        </h2>
        <div dir="rtl" style={{ fontFamily: 'Cairo, sans-serif', fontSize: '25px', fontWeight: 700, color: THEME.muted, marginTop: '4px' }}>
          كلّ أرقام الأوتيل قدّام عينيك في ثانية وحدة
        </div>
      </div>

      <LiveBrowserRig
        title="Conglmen Hotel — Front Desk Dashboard"
        badgeText="8 KPI EN DIRECT"
        borderColor={THEME.gold}
        slides={[
          { atFrame: 0, image: 'live/01_dash.png' },
          { atFrame: 155, image: 'live/02_rooms.png', flashColor: THEME.emerald },
        ]}
        cameraKeys={[
          { frame: 0, scale: 1.02, originX: 50, originY: 35, tiltY: -2.0 },
          { frame: 38, scale: 1.44, originX: 52, originY: 42, tiltY: 1.5 },
          { frame: 95, scale: 1.46, originX: 62, originY: 64, tiltY: -1.6 },
          { frame: 145, scale: 1.18, originX: 72, originY: 26, tiltY: 2.0 },
          { frame: Math.max(durationInFrames, 180), scale: 1.32, originX: 35, originY: 40, tiltY: -1.0 },
        ]}
        cursorKeys={[
          { frame: 10, x: 19, y: 4 },
          { frame: 42, x: 46, y: 42, click: true, label: 'Click → 2 Dispo', color: THEME.emerald },
          { frame: 92, x: 78, y: 42, click: true, label: '3 Occupied', color: THEME.cyan },
          { frame: 128, x: 48, y: 63, click: true, label: 'Arrivals: 2', color: THEME.gold },
          { frame: 155, x: 41, y: 4, click: true, label: 'Ouvrir Rooms ↗', color: THEME.sky },
          { frame: 190, x: 32, y: 28, click: true, label: 'Room 102 Clean ✓', color: THEME.emerald },
        ]}
        highlights={[
          { fromFrame: 22, toFrame: 92, leftPct: 33, topPct: 35, widthPct: 63, heightPct: 18, color: THEME.emerald, label: 'Dispo & Occupées Live' },
          { fromFrame: 93, toFrame: 148, leftPct: 33, topPct: 55, widthPct: 63, heightPct: 18, color: THEME.gold, label: 'Check-In / Check-Out du Jour' },
          { fromFrame: 158, toFrame: 210, leftPct: 20, topPct: 22, widthPct: 28, heightPct: 18, color: THEME.cyan, label: 'Room 102 · Clean & Ready' },
        ]}
      />

      {/* Animated KPI Ticker Bar below viewport */}
      <div style={{ marginTop: '20px', width: '980px', display: 'flex', gap: '12px' }}>
        {pills.map((p, idx) => (
          <div
            key={idx}
            style={{
              flex: 1,
              padding: '12px 10px',
              borderRadius: '18px',
              backgroundColor: p.active ? `${p.col}22` : 'rgba(10, 17, 36, 0.9)',
              border: `2px solid ${p.active ? p.col : `${p.col}55`}`,
              boxShadow: p.active ? `0 0 24px ${p.col}55` : 'none',
              textAlign: 'center',
              transform: p.active ? 'translateY(-4px) scale(1.03)' : 'scale(1)',
            }}
          >
            <div style={{ fontFamily: 'Cairo, sans-serif', fontSize: '30px', fontWeight: 900, color: p.col, lineHeight: 1.1 }}>
              {p.val}
            </div>
            <div style={{ fontFamily: 'Cairo, sans-serif', fontSize: '17px', fontWeight: 800, color: THEME.white, marginTop: '4px' }}>
              {p.label}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
