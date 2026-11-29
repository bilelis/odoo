import React, { useMemo } from 'react';
import { useCurrentFrame, spring, useVideoConfig } from 'remotion';
import { WordTiming } from '../types';
import { THEME } from '../styles/theme';

const RED_KEYS = new Set([
  'بالأوراق', 'والـexcel', 'excel', 'يتبلوكا', 'زيرو', 'double', 'booking',
  'دوبل', 'بوكينج', 'dirty', 'بان', 'block', 'room', 'تتكراش',
]);
const GREEN_KEYS = new Set([
  'لايف', 'وحدو', 'ونكونفيرميو', 'بكليكة', 'clean', 'ready', 'تتصلّح',
  'ديسبونيبل', 'طول', 'مكونترولي', 'مضبوطة', 'منظمة', 'أوتوماتيك',
]);
const CYAN_KEYS = new Set([
  'hotelflow', 'بـhotelflow', 'odoo', '19', 'الـdashboard', 'dashboard',
  '102', '320', 'دينار', 'check-in', 'check-out', 'الـtape', 'tape',
  'chart', 'ريزيرفاسيون', 'housekeeping', 'maintenance', 'بالـtnd', 'tnd',
]);

const KEEP_WITH_NEXT = new Set([
  'odoo', 'double', 'tape', 'block', 'clean', 'في', 'كلّ', 'كل', 'من', 'على', 'أو', 'ما', 'و', 'يا', 'بـ', 'أميرة',
]);

/** Render mixed Arabic-prefix + Latin word (e.g., "والـExcel", "بالـTND", "Double Booking!") without Bidi inversion. */
function renderBidiWord(rawWord: string): React.ReactNode {
  const mPrefix = rawWord.match(/^([\u0600-\u06FFـ]+)([A-Za-z0-9].*)$/);
  if (mPrefix) {
    const [, arPart, latPart] = mPrefix;
    const mTrail = latPart.match(/^(.*?)([.,!?؟:،]+)$/);
    return (
      <span dir="rtl" style={{ unicodeBidi: 'isolate' }}>
        <span>{arPart}</span>
        <span dir="ltr" style={{ unicodeBidi: 'isolate', display: 'inline-block' }}>
          {mTrail ? mTrail[1] : latPart}
        </span>
        {mTrail ? <span>{mTrail[2]}</span> : null}
      </span>
    );
  }
  if (/^[A-Za-z0-9@._+\-/]/.test(rawWord)) {
    const mTrail = rawWord.match(/^(.*?)([.,!?؟:،]+)$/);
    return (
      <span dir="rtl" style={{ unicodeBidi: 'isolate' }}>
        <span dir="ltr" style={{ unicodeBidi: 'isolate', display: 'inline-block' }}>
          {mTrail ? mTrail[1] : rawWord}
        </span>
        {mTrail ? <span>{mTrail[2]}</span> : null}
      </span>
    );
  }
  return rawWord;
}

export const Captions: React.FC<{ words: WordTiming[] }> = ({ words }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const chunks = useMemo(() => {
    // Group adjacent pure-Latin tokens inside chunks cleanly & avoid orphaned 1-word tails
    const out: { startFrame: number; endFrame: number; words: WordTiming[]; sceneIndex: number }[] = [];
    let buf: WordTiming[] = [];
    let charCount = 0;

    const flush = () => {
      if (!buf.length) return;
      out.push({
        startFrame: buf[0].startFrame,
        endFrame: buf[buf.length - 1].endFrame,
        words: buf,
        sceneIndex: buf[0].sceneIndex,
      });
      buf = [];
      charCount = 0;
    };

    for (let i = 0; i < words.length; i++) {
      const w = words[i];
      if (buf.length > 0 && w.sceneIndex !== buf[0].sceneIndex) {
        flush();
      }
      const prevLower = buf.length > 0 ? buf[buf.length - 1].word.toLowerCase().replace(/[.,!?؟:،]/g, '') : '';
      const mustKeepPrev = KEEP_WITH_NEXT.has(prevLower);
      if (buf.length >= 3 && !mustKeepPrev) {
        flush();
      } else if (buf.length >= 2 && charCount + w.word.length > 26 && !mustKeepPrev) {
        flush();
      }
      buf.push(w);
      charCount += w.word.length + 1;
      const endsPunct = /[.!؟:،]$/.test(w.word);
      const curLower = w.word.toLowerCase().replace(/[.,!?؟:،]/g, '');
      if (endsPunct && buf.length >= 2 && !KEEP_WITH_NEXT.has(curLower)) {
        flush();
      }
    }
    flush();

    const merged: typeof out = [];
    for (const c of out) {
      if (
        c.words.length === 1 &&
        merged.length > 0 &&
        merged[merged.length - 1].sceneIndex === c.sceneIndex
      ) {
        const prev = merged[merged.length - 1];
        prev.words = [...prev.words, ...c.words];
        prev.endFrame = c.endFrame;
      } else {
        merged.push(c);
      }
    }
    return merged;
  }, [words]);

  const activeChunk = useMemo(
    () => chunks.find((c) => frame >= c.startFrame - 1 && frame <= c.endFrame + 2),
    [chunks, frame]
  );

  if (!activeChunk) return null;

  const chunkPop = spring({
    frame: frame - activeChunk.startFrame,
    fps,
    config: { damping: 14, stiffness: 260 },
  });

  // Render adjacent Latin tokens ("Odoo 19", "Double Booking", "Check-In", "Block Room", "Clean & Ready") as coherent LTR spans
  const renderItems: { key: string; words: WordTiming[] }[] = [];
  for (let i = 0; i < activeChunk.words.length; i++) {
    const w = activeChunk.words[i];
    const isLat = /^[A-Za-z0-9&\-/+]+([.,!?؟:،]?)$/.test(w.word);
    const prev = renderItems[renderItems.length - 1];
    const prevIsLat = prev && /^[A-Za-z0-9&\-/+]+$/.test(prev.words[prev.words.length - 1].word);
    if (isLat && prevIsLat && prev) {
      prev.words.push(w);
    } else {
      renderItems.push({ key: `${w.word}-${i}`, words: [w] });
    }
  }

  return (
    <div
      style={{
        position: 'absolute',
        top: '1345px',
        left: '40px',
        right: '40px',
        display: 'flex',
        justifyContent: 'center',
        alignItems: 'center',
        zIndex: 90,
        pointerEvents: 'none',
        transform: `scale(${0.92 + 0.08 * chunkPop})`,
      }}
    >
      <div
        dir="rtl"
        style={{
          display: 'flex',
          flexWrap: 'wrap',
          justifyContent: 'center',
          alignItems: 'center',
          gap: '10px 16px',
          maxWidth: '990px',
          padding: '15px 30px',
          borderRadius: '26px',
          backgroundColor: 'rgba(5, 8, 20, 0.88)',
          border: '1.5px solid rgba(56, 189, 248, 0.42)',
          boxShadow: '0 16px 42px rgba(0, 0, 0, 0.88)',
        }}
      >
        {renderItems.map((group) => {
          const isMultiLat = group.words.length > 1;
          return (
            <span
              key={group.key}
              dir={isMultiLat ? 'ltr' : undefined}
              style={{
                display: 'inline-flex',
                alignItems: 'center',
                gap: isMultiLat ? '10px' : '0px',
                unicodeBidi: 'isolate',
              }}
            >
              {group.words.map((w, idx) => {
                const isActive = frame >= w.startFrame && frame <= w.endFrame;
                const clean = w.word.toLowerCase().replace(/[.,!?؟:،]/g, '');
                let col = THEME.gold;
                if (RED_KEYS.has(clean)) col = '#FF4D6D';
                else if (GREEN_KEYS.has(clean)) col = THEME.emerald;
                else if (CYAN_KEYS.has(clean)) col = THEME.sky;

                return (
                  <span
                    key={`${w.word}-${idx}`}
                    style={{
                      fontFamily: 'Cairo, sans-serif',
                      fontSize: '50px',
                      fontWeight: 900,
                      lineHeight: 1.24,
                      color: isActive ? col : '#F8FAFC',
                      transform: isActive ? 'scale(1.10)' : 'scale(1)',
                      display: 'inline-block',
                      padding: isActive ? '2px 10px' : '2px 4px',
                      borderRadius: '12px',
                      backgroundColor: isActive ? 'rgba(255, 255, 255, 0.09)' : 'transparent',
                      textShadow: isActive
                        ? `0 0 24px ${col}AA, 0 3px 10px #000000`
                        : '0 3px 10px #000000, 0 0 3px #000000',
                    }}
                  >
                    {isMultiLat ? w.word : renderBidiWord(w.word)}
                  </span>
                );
              })}
            </span>
          );
        })}
      </div>
    </div>
  );
};
