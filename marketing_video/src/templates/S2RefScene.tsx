import React from 'react';
import { useCurrentFrame, interpolate, spring, useVideoConfig } from 'remotion';
import { ScreenCard } from '../components/ScreenCard';
import { THEME } from '../styles/theme';

export const S2RefScene: React.FC<{ durationInFrames: number }> = ({ durationInFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const showGuests = frame >= 150;
  const pop = spring({ frame: showGuests ? frame - 150 : frame, fps, config: { damping: 14, stiffness: 170 } });
  const shieldPop = interpolate(frame, [200, 225], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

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
        <h2
          dir="rtl"
          style={{
            margin: 0,
            fontFamily: 'Cairo, sans-serif',
            fontSize: '56px',
            fontWeight: 900,
            color: THEME.white,
          }}
        >
          {showGuests ? (
            <>
              ملفّات <span style={{ color: THEME.sky }}>Clients & Revenus TND</span>
            </>
          ) : (
            <>
              قاعدة <span style={{ color: THEME.cyan }}>Chambres & Tarifs TND</span>
            </>
          )}
        </h2>
        <div
          dir="rtl"
          style={{ fontFamily: 'Cairo, sans-serif', fontSize: '26px', fontWeight: 700, color: THEME.muted, marginTop: '6px' }}
        >
          {showGuests ? 'hotel.guest · Suivi séjours & total_spent hors annulations' : 'hotel.room · Single / Double / Suite (140 – 460 DT)'}
        </div>
      </div>

      <div style={{ transform: `scale(${0.92 + 0.08 * pop})` }}>
        {!showGuests ? (
          <ScreenCard
            image="captures/04_rooms.png"
            title="Chambres Conglmen Hotel — Kanban & SearchPanel"
            borderColor={THEME.cyan}
            zoomFrom={1.0}
            zoomTo={1.15}
            originX={42}
            originY={38}
            durationInFrames={150}
            highlight={{ leftPct: 22, topPct: 16, widthPct: 52, heightPct: 48, color: THEME.cyan, label: 'Prix TND & Propreté' }}
          />
        ) : (
          <ScreenCard
            image="captures/05_guests.png"
            title="Clients Conglmen Hotel — Cumul Total TND"
            borderColor={THEME.sky}
            zoomFrom={1.0}
            zoomTo={1.14}
            originX={62}
            originY={42}
            durationInFrames={durationInFrames - 150}
            highlight={{ leftPct: 58, topPct: 20, widthPct: 36, heightPct: 52, color: THEME.gold, label: '6,120.000 DT Total' }}
          />
        )}
      </div>

      {/* Bottom explanatory badges */}
      <div
        style={{
          marginTop: '24px',
          width: '960px',
          display: 'flex',
          gap: '16px',
        }}
      >
        <div
          dir="rtl"
          style={{
            flex: 1,
            padding: '16px 20px',
            borderRadius: '18px',
            backgroundColor: 'rgba(15, 23, 42, 0.9)',
            border: `1.5px solid ${THEME.sky}`,
            fontFamily: 'Cairo, sans-serif',
            fontSize: '23px',
            fontWeight: 800,
            color: THEME.white,
            textAlign: 'center',
          }}
        >
          🔒 Contraintes SQL <span style={{ color: THEME.sky }}>Capacité & Prix ≥ 0</span>
        </div>
        <div
          dir="rtl"
          style={{
            flex: 1,
            padding: '16px 20px',
            borderRadius: '18px',
            backgroundColor: 'rgba(244, 63, 94, 0.14)',
            border: `1.5px solid ${THEME.danger}`,
            fontFamily: 'Cairo, sans-serif',
            fontSize: '23px',
            fontWeight: 800,
            color: '#FDA4AF',
            textAlign: 'center',
            transform: `scale(${0.95 + 0.05 * shieldPop})`,
          }}
        >
          🛡️ <span dir="ltr">@api.ondelete</span> يمنع فسخ بيت محجوزة
        </div>
      </div>
    </div>
  );
};
