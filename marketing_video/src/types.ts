export interface SceneData {
  id: string;
  stepLabel: string;
  template: string;
  voiceover: string;
  tts_text: string;
  start_sec: number;
  duration_sec: number;
  startFrame: number;
  durationInFrames: number;
  endFrame: number;
}

export interface WordTiming {
  word: string;
  start: number;
  end: number;
  startFrame: number;
  endFrame: number;
  sceneIndex: number;
}

export interface ScriptData {
  topic: string;
  slug: string;
  title: string;
  fps: number;
  total_duration_sec: number;
  total_frames: number;
  scenes: SceneData[];
}
