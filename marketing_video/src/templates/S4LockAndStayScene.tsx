import React from 'react';
import { useCurrentFrame, spring, useVideoConfig } from 'remotion';
import { LiveBrowserRig } from '../components/LiveBrowserRig';
import { THEME } from '../styles/theme';

export const S4LockAndStayScene: React.FC<{ durationInFrames: number }> = ({ durationInFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const isCheckInPhase = frame >= 112;
  const slamPop = spring({ frame: frame - 24, fps, config: { damping: 10, stiffness: 250 } });
  const checkOutDone = frame >= 168;

  const badgeColor = !isCheckInPhase ? THEME.danger : checkOutDone ? THEME.emerald : THEME.cyan;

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
            backgroundColor: `${badgeColor}22`,
            border: `2px solid ${badgeColor}`,
            color: badgeColor,
            fontFamily: 'Cairo, sans-serif',
            fontSize: '21px',
            fontWeight: 900,
            marginBottom: '8px',
          }}
        >
          {!isCheckInPhase
            ? '🔒 ANTI-CONFLIT POSTGRESQL FOR UPDATE'
            : checkOutDone
            ? 'COMPLETED ✓ · GEL TARIFAIRE PRÉSERVÉ'
            : 'CHECK-IN GUEST → TARIF GELÉ'}
        </div>
        <h2 dir="rtl" style={{ margin: 0, fontFamily: 'Cairo, sans-serif', fontSize: '52px', fontWeight: 900, color: THEME.white }}>
          {!isCheckInPhase ? (
            <>
              زيرو <span style={{ color: THEME.danger }}>Double Booking</span> بالرّسمي!
            </>
          ) : (
            <>
              Check-In & Check-Out <span style={{ color: THEME.emerald }}>بكليكة برك</span>
            </>
          )}
        </h2>
      </div>

      <LiveBrowserRig
        title={!isCheckInPhase ? 'Validation Error — Conflit Bloqué!' : 'HF/2026/0022 — Cycle Séjour Live'}
        badgeText={!isCheckInPhase ? 'CONFLIT BLOQUÉ 🔒' : 'CYCLE SÉJOUR'}
        borderColor={badgeColor}
        slides={[
          { atFrame: 0, image: 'live/04_res_filled.png' },
          { atFrame: 20, image: 'live/07_res_overlap_error.png', flashColor: THEME.danger, shake: true },
          { atFrame: 112, image: 'live/08_res_checkin.png', flashColor: THEME.cyan },
          { atFrame: 168, image: 'live/09_res_checkout.png', flashColor: THEME.emerald },
        ]}
        cameraKeys={[
          { frame: 0, scale: 1.08, originX: 8, originY: 14, tiltY: -1.6 },
          { frame: 24, scale: 1.08, originX: 50, originY: 48, tiltY: 1.8 },
          { frame: 105, scale: 1.05, originX: 50, originY: 48, tiltY: -1.2 },
          { frame: 118, scale: 1.24, originX: 4, originY: 12, tiltY: 1.6 },
          { frame: Math.max(durationInFrames, 200), scale: 1.14, originX: 95, originY: 16, tiltY: -1.2 },
        ]}
        cursorKeys={[
          { frame: 4, x: 13.8, y: 11.4, click: true, label: 'Save Conflit!', color: THEME.danger },
          { frame: 55, x: 13.0, y: 56.5 },
          { frame: 118, x: 7.5, y: 18.5 },
          { frame: 162, x: 7.5, y: 18.5, click: true, label: 'Check Out Guest!', color: THEME.emerald },
          { frame: 205, x: 92, y: 18.5 },
        ]}
        highlights={[
          { fromFrame: 22, toFrame: 110, leftPct: 10, topPct: 36, widthPct: 81, heightPct: 26, color: THEME.danger, label: 'CONFLIT HF/2026/0020 DÉTECTÉ !' },
          { fromFrame: 116, toFrame: 162, leftPct: 76, topPct: 15, widthPct: 12, heightPct: 7, color: THEME.cyan, label: 'Checked In' },
          { fromFrame: 170, toFrame: durationInFrames, leftPct: 86, topPct: 15, widthPct: 12, heightPct: 7, color: THEME.emerald, label: 'Completed ✓' },
        ]}
      >
        {!isCheckInPhase && frame >= 24 && (
          <div
            style={{
              position: 'absolute',
              right: '4%',
              bottom: '12%',
              transform: `scale(${Math.max(slamPop, 0.4)}) rotate(-3deg)`,
              padding: '10px 22px',
              borderRadius: '14px',
              backgroundColor: THEME.danger,
              color: '#fff',
              fontFamily: 'Cairo, sans-serif',
              fontSize: '23px',
              fontWeight: 900,
              boxShadow: '0 8px 30px rgba(244, 63, 94, 0.85)',
              zIndex: 22,
            }}
          >
            ⛔ BLOQUÉ AUTOMATIQUEMENT
          </div>
        )}
      </LiveBrowserRig>

      {/* Bottom explanation strip */}
      <div
        dir="rtl"
        style={{
          marginTop: '18px',
          width: '980px',
          padding: '14px 24px',
          borderRadius: '20px',
          backgroundColor: 'rgba(10, 17, 36, 0.92)',
          border: `1.5px solid ${badgeColor}88`,
          fontFamily: 'Cairo, sans-serif',
          fontSize: '23px',
          fontWeight: 800,
          color: THEME.white,
          textAlign: 'center',
        }}
      >
        {!isCheckInPhase
          ? 'قفل PostgreSQL يمنع أي ريزيرفاسيون متداخلة على Room 102 في نفس التواريخ'
          : checkOutDone
          ? '✔ HF/2026/0022 → Completed · البيت تتعدّى وحدها للـHousekeeping!'
          : '● Check-In → الغرفة تولّي Occupied والـChatter يسجّل كلّ حركة'}
      </div>
    </div>
  );
};
