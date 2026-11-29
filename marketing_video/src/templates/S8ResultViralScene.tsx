import React from 'react';
import { useCurrentFrame, spring, useVideoConfig, Img, staticFile, interpolate } from 'remotion';
import { THEME } from '../styles/theme';

export const S8ResultViralScene: React.FC<{ durationInFrames: number }> = ({ durationInFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const stats = [
    { val: '0', unit: 'Double Booking', sub: 'حماية PostgreSQL تامّة على كل بيت وتاريخ', col: THEME.emerald },
    { val: '6,120 DT', unit: 'Suivi TND Live', sub: 'حساب ليالي أوتوماتيك وتجميد الأسعار', col: THEME.cyan },
    { val: '7/7', unit: 'Tests Odoo 19', sub: 'توافق كامل: Réservations · Étage · Panne', col: THEME.gold },
  ];

  // Live sliding filmstrip of real views at top
  const stripX = interpolate(frame, [0, durationInFrames], [0, -280], { extrapolateRight: 'clamp' });
  const ctaPop = spring({ frame: frame - 150, fps, config: { damping: 12, stiffness: 200 } });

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
      <div style={{ textAlign: 'center', marginBottom: '16px' }}>
        <div
          style={{
            display: 'inline-block',
            padding: '5px 20px',
            borderRadius: '999px',
            backgroundColor: 'rgba(16, 185, 129, 0.18)',
            border: `1.5px solid ${THEME.emerald}`,
            color: THEME.emerald,
            fontFamily: 'Cairo, sans-serif',
            fontSize: '22px',
            fontWeight: 900,
            marginBottom: '8px',
          }}
        >
          CONGLMEN HOTEL · VALIDÉ EN PRODUCTION ODOO 19
        </div>
        <h2 dir="rtl" style={{ margin: 0, fontFamily: 'Cairo, sans-serif', fontSize: '56px', fontWeight: 900, color: THEME.white }}>
          أوتيل منظّم <span style={{ color: THEME.emerald }}>100% أوتوماتيك</span>
        </h2>
      </div>

      {/* Live scrolling proof strip across real Odoo modules */}
      <div style={{ width: '980px', overflow: 'hidden', borderRadius: '20px', border: `2px solid ${THEME.cyan}55`, marginBottom: '18px', backgroundColor: '#0A1224', padding: '8px' }}>
        <div style={{ display: 'flex', gap: '12px', transform: `translateX(${stripX}px)` }}>
          {['live/01_dash.png', 'live/10_tape_chart.png', 'live/06_res_confirmed.png', 'live/21_guests.png', 'live/17_hk_clean.png', 'live/20_mt_resolved.png'].map((img, i) => (
            <div key={i} style={{ width: '280px', height: '165px', flexShrink: 0, borderRadius: '12px', overflow: 'hidden', border: '1.5px solid rgba(255,255,255,0.18)' }}>
              <Img src={staticFile(img)} style={{ width: '100%', height: '100%', objectFit: 'cover', objectPosition: 'top center' }} />
            </div>
          ))}
        </div>
      </div>

      {/* Big Impact Metric Cards */}
      <div style={{ width: '980px', display: 'flex', flexDirection: 'column', gap: '14px' }}>
        {stats.map((st, idx) => {
          const p = spring({ frame: frame - idx * 18, fps, config: { damping: 12, stiffness: 200 } });
          return (
            <div
              key={idx}
              style={{
                transform: `scale(${Math.max(p, 0.5)})`,
                opacity: p,
                padding: '18px 28px',
                borderRadius: '22px',
                backgroundColor: 'rgba(10, 17, 36, 0.92)',
                border: `2px solid ${st.col}`,
                boxShadow: `0 0 28px ${st.col}33`,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'baseline', gap: '12px' }}>
                <span style={{ fontFamily: 'Cairo, sans-serif', fontSize: '58px', fontWeight: 900, color: st.col, lineHeight: 1 }}>
                  {st.val}
                </span>
                <span style={{ fontFamily: 'Cairo, sans-serif', fontSize: '26px', fontWeight: 900, color: THEME.white }}>
                  {st.unit}
                </span>
              </div>
              <div dir="rtl" style={{ fontFamily: 'Cairo, sans-serif', fontSize: '23px', fontWeight: 800, color: '#E2E8F0', textAlign: 'right' }}>
                {st.sub}
              </div>
            </div>
          );
        })}
      </div>

      {/* Glowing Closing CTA */}
      <div
        dir="rtl"
        style={{
          marginTop: '20px',
          width: '980px',
          padding: '18px 28px',
          borderRadius: '22px',
          background: `linear-gradient(90deg, ${THEME.navy}, ${THEME.royal})`,
          border: `2.5px solid ${THEME.cyan}`,
          boxShadow: `0 0 36px ${THEME.cyan}55`,
          textAlign: 'center',
          transform: `scale(${0.92 + 0.08 * Math.max(ctaPop, 0)})`,
        }}
      >
        <div style={{ fontFamily: 'Cairo, sans-serif', fontSize: '33px', fontWeight: 900, color: THEME.white, whiteSpace: 'nowrap' }}>
          <span dir="ltr" style={{ unicodeBidi: 'isolate', display: 'inline-block', color: THEME.cyan }}>HotelFlow</span>
          {' — سيستام الأوتيل متاعك على '}
          <span dir="ltr" style={{ unicodeBidi: 'isolate', display: 'inline-block', color: THEME.gold }}>Odoo 19</span>
          {' 🚀'}
        </div>
      </div>
    </div>
  );
};
