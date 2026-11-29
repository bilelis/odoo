import React from 'react';
import { useCurrentFrame, interpolate, spring, useVideoConfig, Img, staticFile } from 'remotion';
import { THEME } from '../styles/theme';

export const S3LockScene: React.FC<{ durationInFrames: number }> = ({ durationInFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const phase2 = frame >= 165;
  const lockPop = spring({ frame: frame - 35, fps, config: { damping: 10, stiffness: 200 } });
  const freezePop = spring({ frame: frame - 185, fps, config: { damping: 11, stiffness: 190 } });
  const redBarH = interpolate(frame, [205, 240], [0, 190], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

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
      <div style={{ textAlign: 'center', marginBottom: '22px' }}>
        <h2
          dir="rtl"
          style={{
            margin: 0,
            fontFamily: 'Cairo, sans-serif',
            fontSize: '54px',
            fontWeight: 900,
            color: THEME.white,
          }}
        >
          {phase2 ? (
            <>
              تجميد السّوم <span style={{ color: THEME.emerald }}>Gel Tarifaire TND</span>
            </>
          ) : (
            <>
              منع التّداخل بـ <span style={{ color: THEME.cyan }}>Verrou PostgreSQL</span>
            </>
          )}
        </h2>
        <div dir="rtl" style={{ fontFamily: 'Cairo, sans-serif', fontSize: '25px', fontWeight: 700, color: THEME.muted, marginTop: '6px' }}>
          {phase2 ? 'حتى كان تبدّل السوم في الكتالوج، سوم الحجز يبقى ثابت' : 'Séquence HF/YYYY/XXXX + SELECT ... FOR UPDATE'}
        </div>
      </div>

      {!phase2 ? (
        /* Interactive Anti-Conflict Timeline Animator */
        <div
          style={{
            width: '960px',
            borderRadius: '26px',
            backgroundColor: 'rgba(10, 17, 36, 0.92)',
            border: `2px solid ${THEME.cyan}`,
            boxShadow: `0 0 36px ${THEME.cyan}33`,
            padding: '28px 30px',
            display: 'flex',
            flexDirection: 'column',
            gap: '22px',
          }}
        >
          {/* Existing confirmed booking */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', fontFamily: 'Cairo, sans-serif', fontSize: '22px', color: THEME.muted, fontWeight: 700 }}>
              <span>Chambre 101 — Single (140 DT)</span>
              <span style={{ color: THEME.sky }}>HF/2026/0003</span>
            </div>
            <div style={{ height: '66px', backgroundColor: 'rgba(255,255,255,0.05)', borderRadius: '14px', position: 'relative', overflow: 'hidden' }}>
              <div
                style={{
                  position: 'absolute',
                  left: '10%',
                  width: '45%',
                  top: '8px',
                  bottom: '8px',
                  borderRadius: '10px',
                  background: `linear-gradient(90deg, ${THEME.royal}, ${THEME.sky})`,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  fontFamily: 'Cairo, sans-serif',
                  fontSize: '23px',
                  fontWeight: 900,
                  color: THEME.white,
                }}
              >
                🔒 Client A · 10 → 15 Nov
              </div>
            </div>
          </div>

          {/* Conflict Attempt (Blocked) */}
          <div style={{ transform: `scale(${0.92 + 0.08 * lockPop})`, padding: '18px 22px', borderRadius: '18px', backgroundColor: 'rgba(244, 63, 94, 0.14)', border: `2px solid ${THEME.danger}` }}>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
              <span style={{ fontFamily: 'Cairo, sans-serif', fontSize: '26px', fontWeight: 900, color: '#FDA4AF' }}>
                Client B · 12 → 17 Nov
              </span>
              <span style={{ padding: '6px 16px', borderRadius: '10px', backgroundColor: THEME.danger, color: '#fff', fontFamily: 'Cairo, sans-serif', fontSize: '21px', fontWeight: 900 }}>
                ❌ BLOQUÉ (Conflit)
              </span>
            </div>
          </div>

          {/* Same-day turnover (Allowed!) */}
          <div style={{ padding: '18px 22px', borderRadius: '18px', backgroundColor: 'rgba(16, 185, 129, 0.14)', border: `2px solid ${THEME.emerald}` }}>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
              <span style={{ fontFamily: 'Cairo, sans-serif', fontSize: '26px', fontWeight: 900, color: '#6EE7B7' }}>
                Client C · 15 → 18 Nov (Même jour)
              </span>
              <span style={{ padding: '6px 16px', borderRadius: '10px', backgroundColor: THEME.emerald, color: '#042F2E', fontFamily: 'Cairo, sans-serif', fontSize: '21px', fontWeight: 900 }}>
                ✓ AUTORISÉ
              </span>
            </div>
          </div>

          {/* Mini live UI strip */}
          <div style={{ height: '190px', borderRadius: '16px', overflow: 'hidden', border: '1px solid rgba(255,255,255,0.12)' }}>
            <Img src={staticFile('captures/03_reservations.png')} style={{ width: '100%', height: '100%', objectFit: 'cover', objectPosition: 'top center' }} />
          </div>
        </div>
      ) : (
        /* Animated Price Freeze Card (test_03 real values: 150x5=750 vs 300x5=1500) */
        <div
          style={{
            width: '960px',
            borderRadius: '26px',
            backgroundColor: 'rgba(10, 17, 36, 0.92)',
            border: `2px solid ${THEME.emerald}`,
            boxShadow: `0 0 36px ${THEME.emerald}33`,
            padding: '32px 34px',
            transform: `scale(${0.92 + 0.08 * freezePop})`,
          }}
        >
          <div dir="rtl" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '26px' }}>
            <span style={{ fontFamily: 'Cairo, sans-serif', fontSize: '30px', fontWeight: 900, color: THEME.white }}>
              تجربة واقعية: 5 ليالي محجوزة بـ 150 DT
            </span>
            <span style={{ padding: '6px 16px', borderRadius: '10px', backgroundColor: THEME.gold, color: '#000', fontFamily: 'Cairo, sans-serif', fontSize: '20px', fontWeight: 900 }}>
              catalogue → 300 DT/nuit
            </span>
          </div>

          <div style={{ display: 'flex', gap: '36px', alignItems: 'flex-end', justifyContent: 'center', height: '270px', padding: '16px 20px', backgroundColor: 'rgba(255,255,255,0.03)', borderRadius: '20px' }}>
            <div style={{ textAlign: 'center', width: '260px' }}>
              <div style={{ fontFamily: 'Cairo, sans-serif', fontSize: '34px', fontWeight: 900, color: THEME.emerald, marginBottom: '8px' }}>
                750 DT 🔒
              </div>
              <div style={{ height: '115px', borderRadius: '16px 16px 4px 4px', background: `linear-gradient(180deg, ${THEME.emerald}, #047857)`, boxShadow: `0 0 24px ${THEME.emerald}66` }} />
              <div dir="rtl" style={{ fontFamily: 'Cairo, sans-serif', fontSize: '22px', fontWeight: 800, color: '#A7F3D0', marginTop: '10px' }}>
                مع HotelFlow (محفوظ)
              </div>
            </div>

            <div style={{ textAlign: 'center', width: '260px' }}>
              <div style={{ fontFamily: 'Cairo, sans-serif', fontSize: '34px', fontWeight: 900, color: THEME.danger, marginBottom: '8px', textDecoration: 'line-through' }}>
                1 500 DT
              </div>
              <div style={{ height: `${Math.max(redBarH, 40)}px`, borderRadius: '16px 16px 4px 4px', background: `linear-gradient(180deg, ${THEME.danger}, #9F1239)` }} />
              <div dir="rtl" style={{ fontFamily: 'Cairo, sans-serif', fontSize: '22px', fontWeight: 800, color: '#FDA4AF', marginTop: '10px' }}>
                بلا تجميد (+100% زيادة)
              </div>
            </div>
          </div>

          <div
            dir="rtl"
            style={{
              marginTop: '24px',
              padding: '16px',
              borderRadius: '14px',
              backgroundColor: 'rgba(16, 185, 129, 0.14)',
              border: `1.5px solid ${THEME.emerald}`,
              textAlign: 'center',
              fontFamily: 'Cairo, sans-serif',
              fontSize: '25px',
              fontWeight: 900,
              color: '#A7F3D0',
            }}
          >
            ✓ التّغيير الجديد يتطبّق كان على الحجوزات الجديدة
          </div>
        </div>
      )}
    </div>
  );
};
