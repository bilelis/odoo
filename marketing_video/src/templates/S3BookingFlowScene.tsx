import React from 'react';
import { useCurrentFrame, interpolate } from 'remotion';
import { LiveBrowserRig } from '../components/LiveBrowserRig';
import { THEME } from '../styles/theme';

export const S3BookingFlowScene: React.FC<{ durationInFrames: number }> = ({ durationInFrames }) => {
  const frame = useCurrentFrame();

  // Simulated keystroke typing before crossfade to filled screenshot at f=70
  const typedGuest = 'Amira Mansouri'.slice(
    0,
    Math.round(interpolate(frame, [10, 40], [0, 14], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }))
  );
  const typedRoom = 'Room 102 (Single)'.slice(
    0,
    Math.round(interpolate(frame, [42, 66], [0, 17], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }))
  );

  const stageLabel =
    frame < 70 ? '1. Remplir Client & Chambre' :
    frame < 145 ? '2. Calcul Auto 320.000 DT' :
    frame < 205 ? '3. Save → Ref HF/2026/0020' :
    '4. Confirm Booking ✓';

  const stageColor =
    frame < 70 ? THEME.sky :
    frame < 145 ? THEME.gold :
    frame < 205 ? THEME.cyan :
    THEME.emerald;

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
            backgroundColor: `${stageColor}20`,
            border: `1.5px solid ${stageColor}`,
            color: stageColor,
            fontFamily: 'Cairo, sans-serif',
            fontSize: '21px',
            fontWeight: 900,
            marginBottom: '8px',
          }}
        >
          {stageLabel}
        </div>
        <h2 dir="rtl" style={{ margin: 0, fontFamily: 'Cairo, sans-serif', fontSize: '52px', fontWeight: 900, color: THEME.white }}>
          تعمير الفورمولار والحساب <span style={{ color: THEME.gold }}>أوتوماتيك</span>
        </h2>
      </div>

      <LiveBrowserRig
        title="Reservations → Conglmen Hotel Folio"
        badgeText="WORKFLOW LIVE"
        borderColor={stageColor}
        slides={[
          { atFrame: 0, image: 'live/03_res_empty.png' },
          { atFrame: 70, image: 'live/04_res_filled.png', flashColor: THEME.cyan },
          { atFrame: 152, image: 'live/05_res_saved.png', flashColor: THEME.sky },
          { atFrame: 210, image: 'live/06_res_confirmed.png', flashColor: THEME.emerald },
        ]}
        cameraKeys={[
          { frame: 0, scale: 1.04, originX: 6, originY: 38, tiltY: -2.0 },
          { frame: 25, scale: 1.32, originX: 4, originY: 46, tiltY: 1.4 },
          { frame: 68, scale: 1.32, originX: 4, originY: 46, tiltY: 1.2 },
          { frame: 85, scale: 1.36, originX: 94, originY: 56, tiltY: -2.0 },
          { frame: 142, scale: 1.26, originX: 92, originY: 54, tiltY: -1.6 },
          { frame: 155, scale: 1.26, originX: 2, originY: 12, tiltY: 1.6 },
          { frame: 210, scale: 1.12, originX: 50, originY: 16, tiltY: -1.2 },
          { frame: Math.max(durationInFrames, 260), scale: 1.05, originX: 50, originY: 30, tiltY: 0.5 },
        ]}
        cursorKeys={[
          { frame: 8, x: 20, y: 47.5, click: true, color: THEME.sky },
          { frame: 42, x: 20, y: 53.5, click: true, color: THEME.cyan },
          { frame: 80, x: 67, y: 47.5, click: true, label: 'Dec 17 → Dec 19', color: THEME.gold },
          { frame: 146, x: 13.8, y: 11.4, click: true, label: 'Save!', color: THEME.cyan },
          { frame: 204, x: 7.5, y: 18.5, click: true, label: 'Confirm Booking!', color: THEME.emerald },
          { frame: 245, x: 74, y: 18.5 },
        ]}
        highlights={[
          { fromFrame: 75, toFrame: 142, leftPct: 50, topPct: 56, widthPct: 28, heightPct: 16, color: THEME.gold, label: '160 DT × 2 = 320.000 DT' },
          { fromFrame: 154, toFrame: 200, leftPct: 3, topPct: 26, widthPct: 20, heightPct: 10, color: THEME.cyan, label: 'Séquence HF/2026/0020' },
          { fromFrame: 214, toFrame: durationInFrames, leftPct: 69, topPct: 15, widthPct: 14, heightPct: 7, color: THEME.emerald, label: 'Confirmed ✓' },
        ]}
      >
        {/* Live keystroke typing badge cleanly inside left column */}
        {frame >= 8 && frame < 70 && (
          <div
            style={{
              position: 'absolute',
              left: '16px',
              bottom: '16px',
              padding: '10px 16px',
              borderRadius: '14px',
              backgroundColor: 'rgba(10, 17, 36, 0.94)',
              border: `2px solid ${THEME.cyan}`,
              boxShadow: `0 6px 22px rgba(0,0,0,0.6)`,
              display: 'flex',
              flexDirection: 'column',
              gap: '4px',
              zIndex: 24,
              pointerEvents: 'none',
            }}
          >
            <div style={{ fontFamily: 'Cairo, sans-serif', fontSize: '15px', fontWeight: 800, color: THEME.sky }}>
              Guest: <span style={{ color: '#fff' }}>{typedGuest}|</span>
            </div>
            {frame >= 40 && (
              <div style={{ fontFamily: 'Cairo, sans-serif', fontSize: '15px', fontWeight: 800, color: THEME.gold }}>
                Room: <span style={{ color: '#fff' }}>{typedRoom}|</span>
              </div>
            )}
          </div>
        )}
      </LiveBrowserRig>

      {/* Bottom Formula Calculation Live Chip */}
      <div
        style={{
          marginTop: '18px',
          width: '980px',
          padding: '14px 24px',
          borderRadius: '20px',
          backgroundColor: 'rgba(10, 17, 36, 0.92)',
          border: `2px solid ${stageColor}88`,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
        }}
      >
        <span style={{ fontFamily: 'Cairo, sans-serif', fontSize: '23px', fontWeight: 900, color: THEME.white }}>
          Room 102 · 160.000 DT × 2 nuits
        </span>
        <span style={{ fontFamily: 'Cairo, sans-serif', fontSize: '28px', fontWeight: 900, color: THEME.gold }}>
          = 320.000 DT
        </span>
        <span
          style={{
            padding: '5px 16px',
            borderRadius: '10px',
            backgroundColor: frame >= 210 ? THEME.emerald : 'rgba(56,189,248,0.2)',
            color: frame >= 210 ? '#042F2E' : THEME.cyan,
            fontFamily: 'Cairo, sans-serif',
            fontSize: '20px',
            fontWeight: 900,
          }}
        >
          {frame >= 210 ? 'HF/2026/0020 CONFIRMED ✓' : 'SÉQUENCE AUTO HF/'}
        </span>
      </div>
    </div>
  );
};
