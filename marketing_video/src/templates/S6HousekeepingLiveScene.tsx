import React from 'react';
import { useCurrentFrame } from 'remotion';
import { LiveBrowserRig } from '../components/LiveBrowserRig';
import { THEME } from '../styles/theme';

export const S6HousekeepingLiveScene: React.FC<{ durationInFrames: number }> = ({ durationInFrames }) => {
  const frame = useCurrentFrame();

  const stepIdx = frame < 66 ? 0 : frame < 128 ? 1 : 2;
  const states = [
    { t: '1. Check-Out → Dirty', s: 'Ordre HK/2026/0004 créé', col: THEME.amber },
    { t: '2. Start Cleaning', s: 'Nettoyage en cours · Check-In bloqué', col: THEME.sky },
    { t: '3. Clean & Ready ✓', s: 'Room 102 prête à louer !', col: THEME.emerald },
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
        <div
          style={{
            display: 'inline-block',
            padding: '5px 20px',
            borderRadius: '999px',
            backgroundColor: `${states[stepIdx].col}22`,
            border: `1.5px solid ${states[stepIdx].col}`,
            color: states[stepIdx].col,
            fontFamily: 'Cairo, sans-serif',
            fontSize: '21px',
            fontWeight: 900,
            marginBottom: '8px',
          }}
        >
          {states[stepIdx].t}
        </div>
        <h2 dir="rtl" style={{ margin: 0, fontFamily: 'Cairo, sans-serif', fontSize: '52px', fontWeight: 900, color: THEME.white }}>
          تنظيم التّنظيف <span style={{ color: THEME.amber }}>Housekeeping Auto</span>
        </h2>
      </div>

      <LiveBrowserRig
        title="Housekeeping → HK/2026/0004 (Room 102)"
        badgeText="SYNC CHECK-OUT → ÉTAGE"
        borderColor={states[stepIdx].col}
        slides={[
          { atFrame: 0, image: 'live/14_hk_kanban.png' },
          { atFrame: 66, image: 'live/15_hk_form.png', flashColor: THEME.sky },
          { atFrame: 128, image: 'live/17_hk_clean.png', flashColor: THEME.emerald },
        ]}
        cameraKeys={[
          { frame: 0, scale: 1.06, originX: 92, originY: 26, tiltY: -1.8 },
          { frame: 58, scale: 1.32, originX: 94, originY: 28, tiltY: 1.8 },
          { frame: 72, scale: 1.18, originX: 0, originY: 12, tiltY: -1.5 },
          { frame: 120, scale: 1.22, originX: 0, originY: 12, tiltY: -1.2 },
          { frame: 134, scale: 1.22, originX: 98, originY: 14, tiltY: 1.5 },
          { frame: Math.max(durationInFrames, 175), scale: 1.08, originX: 50, originY: 24, tiltY: 0 },
        ]}
        cursorKeys={[
          { frame: 10, x: 52, y: 5 },
          { frame: 62, x: 74, y: 31, click: true, label: 'Ouvrir HK/2026/0004', color: THEME.amber },
          { frame: 96, x: 6.5, y: 18.5, click: true, label: 'Start Cleaning', color: THEME.sky },
          { frame: 125, x: 17.5, y: 18.5, click: true, label: 'Mark Clean & Ready ✓', color: THEME.emerald },
          { frame: 172, x: 86, y: 18.5 },
        ]}
        highlights={[
          { fromFrame: 12, toFrame: 64, leftPct: 58, topPct: 22, widthPct: 35, heightPct: 18, color: THEME.amber, label: 'HK/2026/0004 · To Clean' },
          { fromFrame: 68, toFrame: 126, leftPct: 1, topPct: 16, widthPct: 24, heightPct: 6, color: THEME.sky, label: '1-Clic Nettoyer & Valider' },
          { fromFrame: 130, toFrame: durationInFrames, leftPct: 82, topPct: 15, widthPct: 9, heightPct: 7, color: THEME.emerald, label: 'Clean ✓' },
        ]}
      />

      {/* Interactive 3-step pipeline pills */}
      <div style={{ marginTop: '18px', width: '980px', display: 'flex', gap: '12px' }}>
        {states.map((st, idx) => {
          const done = idx <= stepIdx;
          return (
            <div
              key={idx}
              style={{
                flex: 1,
                padding: '12px 14px',
                borderRadius: '18px',
                backgroundColor: done ? `${st.col}20` : 'rgba(10, 17, 36, 0.85)',
                border: `2px solid ${done ? st.col : 'rgba(255,255,255,0.12)'}`,
                boxShadow: idx === stepIdx ? `0 0 22px ${st.col}55` : 'none',
                textAlign: 'center',
              }}
            >
              <div style={{ fontFamily: 'Cairo, sans-serif', fontSize: '21px', fontWeight: 900, color: done ? st.col : THEME.muted }}>
                {st.t}
              </div>
              <div style={{ fontFamily: 'Cairo, sans-serif', fontSize: '17px', fontWeight: 700, color: THEME.white, marginTop: '2px' }}>
                {st.s}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
