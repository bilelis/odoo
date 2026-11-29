import React from 'react';
import { useCurrentFrame, interpolate, Img, staticFile } from 'remotion';
import { THEME } from '../styles/theme';

export const S6OpsScene: React.FC<{ durationInFrames: number }> = ({ durationInFrames }) => {
  const frame = useCurrentFrame();

  const scale1 = interpolate(frame, [0, 160], [1.0, 1.07], { extrapolateRight: 'clamp' });
  const scale2 = interpolate(frame, [160, Math.max(durationInFrames, 161)], [1.0, 1.07], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  const flowNodes = [
    { title: '1. Check-Out', tag: 'Dirty Auto', col: THEME.amber },
    { title: '2. Ordre HK/', tag: 'Check-In Bloqué 🔒', col: THEME.sky },
    { title: '3. Clean ✓', tag: 'Chambre Prête', col: THEME.emerald },
    { title: '4. Ticket MT/', tag: 'Blocage Panne 280 DT', col: THEME.danger },
  ];

  const activeNode = Math.min(3, Math.floor((frame / Math.max(durationInFrames, 1)) * 4));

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
      <div style={{ textAlign: 'center', marginBottom: '20px' }}>
        <h2 dir="rtl" style={{ margin: 0, fontFamily: 'Cairo, sans-serif', fontSize: '54px', fontWeight: 900, color: THEME.white }}>
          تنسيق <span style={{ color: THEME.amber }}>Housekeeping</span> & <span style={{ color: THEME.danger }}>Maintenance</span>
        </h2>
        <div dir="rtl" style={{ fontFamily: 'Cairo, sans-serif', fontSize: '24px', fontWeight: 700, color: THEME.muted, marginTop: '4px' }}>
          الاستقبال، التّنظيف والصّيانة مربوطين لحظة بلحظة
        </div>
      </div>

      {/* Interactive Workflow Pipeline Pills */}
      <div style={{ width: '970px', display: 'flex', gap: '10px', marginBottom: '22px' }}>
        {flowNodes.map((n, i) => {
          const isCur = i <= activeNode;
          return (
            <div
              key={i}
              style={{
                flex: 1,
                padding: '12px 10px',
                borderRadius: '16px',
                backgroundColor: isCur ? `${n.col}22` : 'rgba(15, 23, 42, 0.75)',
                border: `2px solid ${isCur ? n.col : 'rgba(255,255,255,0.12)'}`,
                boxShadow: i === activeNode ? `0 0 22px ${n.col}66` : 'none',
                textAlign: 'center',
              }}
            >
              <div style={{ fontFamily: 'Cairo, sans-serif', fontSize: '21px', fontWeight: 900, color: isCur ? n.col : THEME.muted }}>
                {n.title}
              </div>
              <div dir="rtl" style={{ fontFamily: 'Cairo, sans-serif', fontSize: '18px', fontWeight: 700, color: THEME.white, marginTop: '2px' }}>
                {n.tag}
              </div>
            </div>
          );
        })}
      </div>

      {/* Stacked Live Odoo 19 Kanban Screens: Housekeeping + Maintenance with clean title strips */}
      <div style={{ width: '970px', display: 'flex', flexDirection: 'column', gap: '16px' }}>
        <div
          style={{
            borderRadius: '20px',
            overflow: 'hidden',
            border: `2px solid ${THEME.amber}`,
            boxShadow: `0 0 24px ${THEME.amber}33`,
            backgroundColor: '#0B1325',
          }}
        >
          <div style={{ padding: '7px 16px', display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: '1px solid rgba(255,255,255,0.08)' }}>
            <span style={{ fontFamily: 'Cairo, sans-serif', fontSize: '18px', fontWeight: 900, color: THEME.amber }}>
              Housekeeping · Ordre Auto Check-Out
            </span>
            <span style={{ padding: '2px 10px', borderRadius: '6px', backgroundColor: THEME.amber, color: '#000', fontFamily: 'Cairo, sans-serif', fontSize: '16px', fontWeight: 900 }}>
              HK/2026/0001 · To Clean
            </span>
          </div>
          <div style={{ height: '220px', overflow: 'hidden', backgroundColor: '#fff' }}>
            <Img
              src={staticFile('captures/06_housekeeping.png')}
              style={{ width: '100%', height: '100%', objectFit: 'cover', objectPosition: 'center 22%', transform: `scale(${scale1})` }}
            />
          </div>
        </div>

        <div
          style={{
            borderRadius: '20px',
            overflow: 'hidden',
            border: `2px solid ${THEME.danger}`,
            boxShadow: `0 0 24px ${THEME.danger}33`,
            backgroundColor: '#0B1325',
          }}
        >
          <div style={{ padding: '7px 16px', display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: '1px solid rgba(255,255,255,0.08)' }}>
            <span style={{ fontFamily: 'Cairo, sans-serif', fontSize: '18px', fontWeight: 900, color: '#FDA4AF' }}>
              Maintenance · Blocage Vente Chambre 302
            </span>
            <span style={{ padding: '2px 10px', borderRadius: '6px', backgroundColor: THEME.danger, color: '#fff', fontFamily: 'Cairo, sans-serif', fontSize: '16px', fontWeight: 900 }}>
              MT/2026/0001 · 280.000 DT
            </span>
          </div>
          <div style={{ height: '220px', overflow: 'hidden', backgroundColor: '#fff' }}>
            <Img
              src={staticFile('captures/07_maintenance.png')}
              style={{ width: '100%', height: '100%', objectFit: 'cover', objectPosition: 'center 22%', transform: `scale(${scale2})` }}
            />
          </div>
        </div>
      </div>
    </div>
  );
};
