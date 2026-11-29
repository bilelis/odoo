import React from 'react';
import { useCurrentFrame, interpolate, spring, useVideoConfig } from 'remotion';
import { ScreenCard } from '../components/ScreenCard';
import { THEME } from '../styles/theme';

export const S1HookScene: React.FC<{ durationInFrames: number }> = ({ durationInFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const slashW = interpolate(frame, [20, 42], [0, 105], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const afterPop = spring({ frame: frame - 110, fps, config: { damping: 12, stiffness: 180 } });
  const showAfter = frame >= 110;
  const shake = frame >= 40 && frame <= 55 ? Math.sin(frame * 3.1) * 8 : 0;

  return (
    <div
      style={{
        position: 'absolute',
        top: '140px',
        bottom: '575px',
        left: '46px',
        right: '46px',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        transform: `translateX(${shake}px)`,
      }}
    >
      {/* Frame 0 Immediate Hook Headline */}
      <div style={{ textAlign: 'center', marginBottom: '26px' }}>
        <div
          dir="rtl"
          style={{
            display: 'inline-block',
            padding: '6px 20px',
            borderRadius: '999px',
            backgroundColor: showAfter ? 'rgba(16, 185, 129, 0.16)' : 'rgba(244, 63, 94, 0.18)',
            border: `1.5px solid ${showAfter ? THEME.emerald : THEME.danger}`,
            color: showAfter ? THEME.emerald : THEME.danger,
            fontFamily: 'Cairo, sans-serif',
            fontSize: '26px',
            fontWeight: 900,
            marginBottom: '12px',
          }}
        >
          {showAfter ? 'AFTER · HOTELFLOW ODOO 19 ✅' : 'BEFORE · EXCEL & PAPIER ❌'}
        </div>
        <h1
          dir="rtl"
          style={{
            margin: 0,
            fontFamily: 'Cairo, sans-serif',
            fontSize: '64px',
            fontWeight: 900,
            lineHeight: 1.15,
            color: THEME.white,
            textShadow: '0 6px 30px rgba(0,0,0,0.85)',
          }}
        >
          {showAfter ? (
            <>
              سيستام <span style={{ color: THEME.cyan }}>أوتوماتيك 100%</span>
            </>
          ) : (
            <>
              علاش أوتيلات تخسر <span style={{ color: THEME.danger }}>فلوس؟</span>
            </>
          )}
        </h1>
      </div>

      {/* Side-by-side or dynamic flip card like reference #1 & #6 */}
      {!showAfter ? (
        <div
          style={{
            width: '940px',
            borderRadius: '28px',
            backgroundColor: 'rgba(30, 12, 24, 0.9)',
            border: `2.5px solid ${THEME.danger}`,
            boxShadow: `0 0 44px ${THEME.danger}44`,
            padding: '38px 36px',
            display: 'flex',
            flexDirection: 'column',
            gap: '24px',
            position: 'relative',
          }}
        >
          {[
            { icon: '⚠️', t: 'Double Booking', sub: 'زوج كليونات محجوزين في نفس البيت' },
            { icon: '💸', t: 'Tarifs & Factures', sub: 'أغلاط في الحساب وتغيير السوم بعد الحجز' },
            { icon: '🧹', t: 'Zero Sync Étage', sub: 'الريسيبسيون ما يعرفش البيت Dirty ولا Maintenance' },
          ].map((row, idx) => {
            const appear = interpolate(frame, [idx * 14, idx * 14 + 12], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
            return (
              <div
                key={idx}
                style={{
                  opacity: appear,
                  transform: `translateY(${(1 - appear) * 18}px)`,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  padding: '22px 26px',
                  borderRadius: '18px',
                  backgroundColor: 'rgba(244, 63, 94, 0.10)',
                  border: '1.5px solid rgba(244, 63, 94, 0.35)',
                }}
              >
                <span style={{ fontSize: '42px' }}>{row.icon}</span>
                <div style={{ textAlign: 'right', flex: 1, marginLeft: '20px' }} dir="rtl">
                  <div style={{ fontFamily: 'Cairo, sans-serif', fontSize: '34px', fontWeight: 900, color: '#FCA5A5' }}>
                    {row.t}
                  </div>
                  <div style={{ fontFamily: 'Cairo, sans-serif', fontSize: '25px', fontWeight: 700, color: '#E2E8F0' }}>
                    {row.sub}
                  </div>
                </div>
              </div>
            );
          })}

          {slashW > 0 && (
            <div
              style={{
                position: 'absolute',
                top: '50%',
                left: '-15px',
                width: `${slashW}%`,
                height: '10px',
                backgroundColor: THEME.danger,
                boxShadow: `0 0 24px ${THEME.danger}`,
                transform: 'rotate(-8deg)',
                transformOrigin: 'left center',
                borderRadius: '8px',
              }}
            />
          )}
        </div>
      ) : (
        <div style={{ transform: `scale(${Math.max(afterPop, 0.7)})`, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '20px' }}>
          <ScreenCard
            image="captures/01_dashboard.png"
            title="HotelFlow — Odoo 19 Community (Conglmen Hotel)"
            borderColor={THEME.emerald}
            zoomFrom={1.02}
            zoomTo={1.12}
            durationInFrames={durationInFrames - 110}
          />
          <div
            dir="rtl"
            style={{
              display: 'flex',
              gap: '18px',
              justifyContent: 'center',
              width: '940px',
            }}
          >
            {['6 Modèles Odoo 19', 'Verrou PostgreSQL', 'Tape Chart OWL 2'].map((chip, i) => (
              <div
                key={i}
                style={{
                  flex: 1,
                  textAlign: 'center',
                  padding: '14px 12px',
                  borderRadius: '16px',
                  backgroundColor: 'rgba(16, 185, 129, 0.14)',
                  border: `1.5px solid ${THEME.emerald}`,
                  fontFamily: 'Cairo, sans-serif',
                  fontSize: '23px',
                  fontWeight: 900,
                  color: '#A7F3D0',
                }}
              >
                ✓ {chip}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};
