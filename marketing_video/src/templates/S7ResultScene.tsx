import React from 'react';
import { useCurrentFrame, spring, useVideoConfig } from 'remotion';
import { THEME } from '../styles/theme';

export const S7ResultScene: React.FC<{ durationInFrames: number }> = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const stats = [
    { val: '0', unit: 'Conflits', sub: 'Double Booking يمنعو قفل PostgreSQL', col: THEME.emerald },
    { val: '60%', unit: 'Occupation', sub: 'معدل إشغال حقيقي (3/5 غرف متاحة)', col: THEME.cyan },
    { val: '7/7', unit: 'Tests Odoo 19', sub: '45 Assertions ناجحين في 0.76 ثانية', col: THEME.gold },
  ];

  const ctaPop = spring({ frame: frame - 190, fps, config: { damping: 12, stiffness: 180 } });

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
      }}
    >
      <div style={{ textAlign: 'center', marginBottom: '26px' }}>
        <div
          style={{
            display: 'inline-block',
            padding: '6px 20px',
            borderRadius: '999px',
            backgroundColor: 'rgba(16, 185, 129, 0.18)',
            border: `1.5px solid ${THEME.emerald}`,
            color: THEME.emerald,
            fontFamily: 'Cairo, sans-serif',
            fontSize: '24px',
            fontWeight: 900,
            marginBottom: '10px',
          }}
        >
          VALIDÉ SUR ODOO 19 COMMUNITY · CONGLMEN HOTEL
        </div>
        <h2 dir="rtl" style={{ margin: 0, fontFamily: 'Cairo, sans-serif', fontSize: '60px', fontWeight: 900, color: THEME.white }}>
          النتيجة <span style={{ color: THEME.emerald }}>المضمونة</span>
        </h2>
      </div>

      {/* Big Impact Result Cards */}
      <div style={{ width: '960px', display: 'flex', flexDirection: 'column', gap: '20px' }}>
        {stats.map((st, idx) => {
          const p = spring({ frame: frame - idx * 24, fps, config: { damping: 12, stiffness: 170 } });
          return (
            <div
              key={idx}
              style={{
                transform: `scale(${Math.max(p, 0.5)})`,
                opacity: p,
                padding: '24px 32px',
                borderRadius: '24px',
                backgroundColor: 'rgba(10, 17, 36, 0.92)',
                border: `2px solid ${st.col}`,
                boxShadow: `0 0 32px ${st.col}33`,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'baseline', gap: '14px' }}>
                <span style={{ fontFamily: 'Cairo, sans-serif', fontSize: '74px', fontWeight: 900, color: st.col, lineHeight: 1 }}>
                  {st.val}
                </span>
                <span style={{ fontFamily: 'Cairo, sans-serif', fontSize: '30px', fontWeight: 900, color: THEME.white }}>
                  {st.unit}
                </span>
              </div>
              <div dir="rtl" style={{ fontFamily: 'Cairo, sans-serif', fontSize: '26px', fontWeight: 800, color: '#E2E8F0', maxWidth: '460px', textAlign: 'right' }}>
                {st.sub}
              </div>
            </div>
          );
        })}
      </div>

      {/* Closing CTA Banner */}
      <div
        dir="rtl"
        style={{
          marginTop: '28px',
          width: '960px',
          padding: '22px 30px',
          borderRadius: '24px',
          background: `linear-gradient(90deg, ${THEME.navy}, ${THEME.royal})`,
          border: `2px solid ${THEME.cyan}`,
          boxShadow: `0 0 36px ${THEME.cyan}44`,
          textAlign: 'center',
          transform: `scale(${0.92 + 0.08 * Math.max(ctaPop, 0)})`,
        }}
      >
        <div style={{ fontFamily: 'Cairo, sans-serif', fontSize: '34px', fontWeight: 900, color: THEME.gold }}>
          HotelFlow — Odoo 19 · Conglmen Hotel (TND)
        </div>
        <div style={{ fontFamily: 'Cairo, sans-serif', fontSize: '25px', fontWeight: 800, color: THEME.white, marginTop: '4px' }}>
          تحبّ تشوف الكود أو الديمو؟ ابعثلنا ميساج أو كومونت! 💬
        </div>
      </div>
    </div>
  );
};
