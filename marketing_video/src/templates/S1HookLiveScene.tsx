import React from 'react';
import { useCurrentFrame, useVideoConfig, interpolate, spring } from 'remotion';
import { LiveBrowserRig } from '../components/LiveBrowserRig';
import { THEME } from '../styles/theme';

export const S1HookLiveScene: React.FC<{ durationInFrames: number }> = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const showLive = frame >= 52;
  const slashProgress = interpolate(frame, [26, 44], [0, 115], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const chaosShake = frame < 52 ? Math.sin(frame * 1.9) * (frame > 24 ? 7 : 3) : 0;
  const liveEnter = spring({ frame: frame - 52, fps, config: { damping: 13, stiffness: 220 } });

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
      {/* Dynamic Pattern-Interrupt Header */}
      <div style={{ textAlign: 'center', marginBottom: '22px' }}>
        <div
          style={{
            display: 'inline-block',
            padding: '6px 22px',
            borderRadius: '999px',
            backgroundColor: showLive ? 'rgba(0, 242, 254, 0.16)' : 'rgba(244, 63, 94, 0.2)',
            border: `2px solid ${showLive ? THEME.cyan : THEME.danger}`,
            color: showLive ? THEME.cyan : THEME.danger,
            fontFamily: 'Cairo, sans-serif',
            fontSize: '24px',
            fontWeight: 900,
            marginBottom: '10px',
          }}
        >
          {showLive ? 'AFTER · HOTELFLOW ODOO 19 LIVE ⚡' : 'BEFORE · EXCEL & PAPIER ❌'}
        </div>
        <h1
          dir="rtl"
          style={{
            margin: 0,
            fontFamily: 'Cairo, sans-serif',
            fontSize: '58px',
            fontWeight: 900,
            lineHeight: 1.15,
            color: THEME.white,
            textShadow: '0 6px 28px rgba(0,0,0,0.9)',
          }}
        >
          {showLive ? (
            <>
              أوتيلك يتحكم وحدو في{' '}
              <span dir="ltr" style={{ unicodeBidi: 'isolate', display: 'inline-block', color: THEME.cyan }}>
                Odoo 19
              </span>
            </>
          ) : (
            <>
              مازلت تغرق في{' '}
              <span dir="ltr" style={{ unicodeBidi: 'isolate', display: 'inline-block', color: THEME.danger }}>
                Excel & Double Booking
              </span>
              <span style={{ marginRight: '8px' }}>؟</span>
            </>
          )}
        </h1>
      </div>

      {!showLive ? (
        /* Frame-0 High-Contrast Chaos Card sliced away by neon slash */
        <div
          style={{
            width: '940px',
            padding: '34px 36px',
            borderRadius: '28px',
            backgroundColor: 'rgba(34, 10, 22, 0.94)',
            border: `3px solid ${THEME.danger}`,
            boxShadow: `0 0 50px ${THEME.danger}55`,
            position: 'relative',
            overflow: 'hidden',
            transform: `translateX(${chaosShake}px)`,
            display: 'flex',
            flexDirection: 'column',
            gap: '20px',
          }}
        >
          {[
            { tag: 'CONFLIT #302', msg: 'زوج كليونات محجوزين في نفس البيت!', err: 'PERTE CLIENT' },
            { tag: 'CALCUL MANUEL', msg: 'غلطات في حساب الليالي والسوم بالدينار', err: '0.000 DT !' },
            { tag: 'ZERO SYNC', msg: 'الريسيبسيون ما يعلمش البيت Dirty ولا Panne', err: 'CHAOS ÉTAGE' },
          ].map((item, i) => {
            const slideIn = interpolate(frame, [i * 6, i * 6 + 10], [0, 1], {
              extrapolateLeft: 'clamp',
              extrapolateRight: 'clamp',
            });
            return (
              <div
                key={i}
                style={{
                  opacity: slideIn,
                  transform: `translateX(${(1 - slideIn) * -35}px)`,
                  padding: '20px 24px',
                  borderRadius: '18px',
                  backgroundColor: 'rgba(0,0,0,0.45)',
                  border: `1.5px solid ${THEME.danger}77`,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                }}
              >
                <div style={{ display: 'flex', flexDirection: 'column', gap: '4px' }}>
                  <span style={{ fontFamily: 'Cairo, sans-serif', fontSize: '18px', fontWeight: 900, color: THEME.danger }}>
                    ⚠ {item.tag}
                  </span>
                  <span dir="rtl" style={{ fontFamily: 'Cairo, sans-serif', fontSize: '26px', fontWeight: 800, color: THEME.white }}>
                    {item.msg}
                  </span>
                </div>
                <span
                  style={{
                    padding: '6px 14px',
                    borderRadius: '10px',
                    backgroundColor: THEME.danger,
                    color: '#fff',
                    fontFamily: 'Cairo, sans-serif',
                    fontSize: '18px',
                    fontWeight: 900,
                  }}
                >
                  {item.err}
                </span>
              </div>
            );
          })}

          {/* Diagonal Laser Slash wiping chaos away */}
          <div
            style={{
              position: 'absolute',
              top: '50%',
              left: '-6%',
              width: `${slashProgress}%`,
              height: '12px',
              background: `linear-gradient(90deg, ${THEME.danger}, ${THEME.cyan})`,
              boxShadow: `0 0 28px ${THEME.cyan}`,
              transform: 'rotate(-14deg)',
              borderRadius: '99px',
            }}
          />
        </div>
      ) : (
        /* Fast Moving Live Odoo Walkthrough Teaser! */
        <div style={{ transform: `scale(${0.92 + 0.08 * liveEnter})`, opacity: liveEnter }}>
          <LiveBrowserRig
            title="Conglmen Hotel — Live Pilotage"
            badgeText="TEMPS RÉEL · LIVE"
            borderColor={THEME.cyan}
            slides={[
              { atFrame: 52, image: 'live/01_dash.png', flashColor: THEME.cyan },
              { atFrame: 96, image: 'live/04_res_filled.png', flashColor: THEME.gold },
              { atFrame: 138, image: 'live/10_tape_chart.png', flashColor: THEME.emerald },
            ]}
            cameraKeys={[
              { frame: 52, scale: 1.04, originX: 50, originY: 45, tiltY: -2.2 },
              { frame: 96, scale: 1.24, originX: 62, originY: 54, tiltY: 1.8 },
              { frame: 138, scale: 1.15, originX: 46, originY: 55, tiltY: -1.4 },
              { frame: 185, scale: 1.22, originX: 50, originY: 50, tiltY: 1.0 },
            ]}
            cursorKeys={[
              { frame: 58, x: 70, y: 25 },
              { frame: 85, x: 81, y: 25, click: true, label: '+ New Booking', color: THEME.cyan },
              { frame: 118, x: 68, y: 69, click: true, label: '320.000 DT Auto!', color: THEME.gold },
              { frame: 158, x: 46, y: 56, click: true, label: 'Tape Chart Live', color: THEME.emerald },
            ]}
          />
        </div>
      )}
    </div>
  );
};
