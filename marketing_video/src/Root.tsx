import React from 'react';
import { Composition, Sequence, Audio, staticFile, useCurrentFrame } from 'remotion';
import { loadFont as loadCairo } from '@remotion/google-fonts/Cairo';
import { ScriptData, WordTiming } from './types';
import { Background } from './components/Background';
import { ProgressHeader } from './components/ProgressHeader';
import { SceneRouter } from './components/SceneRouter';
import { Captions } from './components/Captions';
import { THEME } from './styles/theme';
import defaultScript from '../content/script.json';
import defaultWords from '../content/words.json';

loadCairo('normal', { weights: ['700', '800', '900'] });

const ACCENTS = [
  THEME.danger,
  THEME.gold,
  THEME.cyan,
  THEME.danger,
  THEME.sky,
  THEME.amber,
  THEME.danger,
  THEME.emerald,
];

const PromoComposition: React.FC<{
  script?: ScriptData;
  words?: WordTiming[];
  audioFile?: string;
}> = ({
  script = defaultScript as ScriptData,
  words = defaultWords as WordTiming[],
  audioFile = 'audio/final_mix.wav',
}) => {
  const frame = useCurrentFrame();
  const activeIdx = Math.max(
    0,
    script.scenes.findIndex((s) => frame >= s.startFrame && frame < s.endFrame)
  );
  const accent = ACCENTS[activeIdx] || THEME.sky;

  return (
    <div style={{ width: '1080px', height: '1920px', position: 'relative', overflow: 'hidden', backgroundColor: THEME.bgDark }}>
      <Background accent={accent} />

      {script.scenes.map((sc, idx) => (
        <Sequence key={sc.id || idx} from={sc.startFrame} durationInFrames={sc.durationInFrames} name={sc.id}>
          <SceneRouter scene={sc} />
        </Sequence>
      ))}

      <ProgressHeader scenes={script.scenes} />
      <Captions words={words} />

      {/* Clean Subtle Bottom Branding inside safe margin */}
      <div
        style={{
          position: 'absolute',
          bottom: '92px',
          left: 0,
          right: 0,
          textAlign: 'center',
          fontFamily: 'Cairo, sans-serif',
          fontSize: '21px',
          fontWeight: 800,
          color: 'rgba(148, 163, 184, 0.55)',
          letterSpacing: '0.6px',
          zIndex: 60,
          pointerEvents: 'none',
        }}
      >
        CONGLMEN HOTEL · ODOO 19 COMMUNITY · MODULE HOTEL_FLOW
      </div>

      <Audio src={staticFile(audioFile)} />
    </div>
  );
};

export const Root: React.FC = () => {
  const script = defaultScript as ScriptData;
  const totalFrames = script.total_frames || 2235;

  return (
    <>
      <Composition
        id="HotelFlowPromo"
        component={PromoComposition}
        durationInFrames={totalFrames}
        fps={script.fps || 30}
        width={1080}
        height={1920}
        defaultProps={{
          script,
          words: defaultWords as WordTiming[],
          audioFile: 'audio/final_mix.wav',
        }}
      />
      <Composition
        id="HotelFlowPromoNoMusic"
        component={PromoComposition}
        durationInFrames={totalFrames}
        fps={script.fps || 30}
        width={1080}
        height={1920}
        defaultProps={{
          script,
          words: defaultWords as WordTiming[],
          audioFile: 'audio/voice_plus_sfx.wav',
        }}
      />
    </>
  );
};
