import React from 'react';
import { useCurrentFrame, spring, useVideoConfig } from 'remotion';
import { LiveBrowserRig } from '../components/LiveBrowserRig';
import { THEME } from '../styles/theme';

export const S7MaintenanceLiveScene: React.FC<{ durationInFrames: number }> = ({ durationInFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const isBlocked = frame >= 48 && frame < 126;
  const isResolved = frame >= 126;
  const activeCol = isResolved ? THEME.emerald : isBlocked ? THEME.danger : THEME.amber;
  const stampPop = spring({ frame: frame - 52, fps, config: { damping: 10, stiffness: 260 } });
  const okPop = spring({ frame: frame - 130, fps, config: { damping: 11, stiffness: 220 } });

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
            backgroundColor: `${activeCol}22`,
            border: `2px solid ${activeCol}`,
            color: activeCol,
            fontFamily: 'Cairo, sans-serif',
            fontSize: '21px',
            fontWeight: 900,
            marginBottom: '8px',
          }}
        >
          {isResolved
            ? '✓ RESOLU · ROOM 102 DÉBLOQUÉE & DISPONIBLE'
            : isBlocked
            ? '🔒 TICKET MT/2026/0004 · BLOCK ROOM ACTIF'
            : '⚡ SIGNALER PANNE & COCHER BLOCK ROOM'}
        </div>
        <h2 dir="rtl" style={{ margin: 0, fontFamily: 'Cairo, sans-serif', fontSize: '52px', fontWeight: 900, color: THEME.white }}>
          حماية الغرف في <span style={{ color: activeCol }}>Maintenance Live</span>
        </h2>
      </div>

      <LiveBrowserRig
        title="Maintenance → MT/2026/0004 (Clim Check Demo)"
        badgeText={isResolved ? 'RÉOUVERTE ✓' : isBlocked ? 'OUT OF ORDER 🔒' : 'CRÉATION TICKET'}
        borderColor={activeCol}
        slides={[
          { atFrame: 0, image: 'live/18_mt_form.png' },
          { atFrame: 48, image: 'live/19_mt_blocked.png', flashColor: THEME.danger, shake: true },
          { atFrame: 126, image: 'live/20_mt_resolved.png', flashColor: THEME.emerald },
        ]}
        cameraKeys={[
          { frame: 0, scale: 1.18, originX: 0, originY: 64, tiltY: -2.0 },
          { frame: 44, scale: 1.18, originX: 0, originY: 64, tiltY: 1.6 },
          { frame: 56, scale: 1.16, originX: 0, originY: 22, tiltY: -1.4 },
          { frame: 116, scale: 1.18, originX: 0, originY: 22, tiltY: -1.2 },
          { frame: 132, scale: 1.22, originX: 98, originY: 16, tiltY: 1.6 },
          { frame: Math.max(durationInFrames, 185), scale: 1.08, originX: 50, originY: 36, tiltY: 0 },
        ]}
        cursorKeys={[
          { frame: 8, x: 18.2, y: 69.0, click: true, label: '☑ Block Room!', color: THEME.danger },
          { frame: 45, x: 13.8, y: 11.4, click: true, label: 'Save → MT/2026/0004', color: THEME.amber },
          { frame: 122, x: 19.5, y: 18.5, click: true, label: 'Mark Resolved & Reopen!', color: THEME.emerald },
          { frame: 175, x: 92.5, y: 18.5 },
        ]}
        highlights={[
          { fromFrame: 4, toFrame: 46, leftPct: 3, topPct: 66, widthPct: 20, heightPct: 9, color: THEME.danger, label: '☑ Block Room Activé' },
          { fromFrame: 50, toFrame: 124, leftPct: 3, topPct: 26, widthPct: 20, heightPct: 10, color: THEME.danger, label: 'Room 102 Isolée (85 DT)' },
          { fromFrame: 128, toFrame: durationInFrames, leftPct: 89, topPct: 15, widthPct: 9, heightPct: 7, color: THEME.emerald, label: 'Resolved ✓' },
        ]}
      >
        {isBlocked && (
          <div
            style={{
              position: 'absolute',
              right: '5%',
              bottom: '10%',
              transform: `scale(${Math.max(stampPop, 0.5)}) rotate(-3deg)`,
              padding: '10px 22px',
              borderRadius: '14px',
              backgroundColor: THEME.danger,
              color: '#fff',
              fontFamily: 'Cairo, sans-serif',
              fontSize: '23px',
              fontWeight: 900,
              boxShadow: '0 8px 26px rgba(244, 63, 94, 0.8)',
              zIndex: 22,
            }}
          >
            🔒 IMPOSSIBLE À VENDRE (PANNE)
          </div>
        )}
        {isResolved && (
          <div
            style={{
              position: 'absolute',
              right: '5%',
              bottom: '10%',
              transform: `scale(${Math.max(okPop, 0.5)})`,
              padding: '10px 22px',
              borderRadius: '14px',
              backgroundColor: THEME.emerald,
              color: '#042F2E',
              fontFamily: 'Cairo, sans-serif',
              fontSize: '23px',
              fontWeight: 900,
              boxShadow: '0 8px 26px rgba(16, 185, 129, 0.8)',
              zIndex: 22,
            }}
          >
            🔓 ROOM 102 DISPONIBLE !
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
          border: `1.5px solid ${activeCol}88`,
          fontFamily: 'Cairo, sans-serif',
          fontSize: '23px',
          fontWeight: 800,
          color: THEME.white,
          textAlign: 'center',
        }}
      >
        {isResolved
          ? '✔ Panne réparée (85.000 DT enregistrés) → Chambre réouverte automatiquement !'
          : 'Room 102 protégée contre toute réservation pendant toute la durée de réparation'}
      </div>
    </div>
  );
};
