import React from 'react';
import { SceneData } from '../types';
import { S1HookLiveScene } from '../templates/S1HookLiveScene';
import { S2DashLiveScene } from '../templates/S2DashLiveScene';
import { S3BookingFlowScene } from '../templates/S3BookingFlowScene';
import { S4LockAndStayScene } from '../templates/S4LockAndStayScene';
import { S5TapeLiveScene } from '../templates/S5TapeLiveScene';
import { S6HousekeepingLiveScene } from '../templates/S6HousekeepingLiveScene';
import { S7MaintenanceLiveScene } from '../templates/S7MaintenanceLiveScene';
import { S8ResultViralScene } from '../templates/S8ResultViralScene';

export const SceneRouter: React.FC<{ scene: SceneData }> = ({ scene }) => {
  switch (scene.template) {
    case 'S1HookLiveScene':
      return <S1HookLiveScene durationInFrames={scene.durationInFrames} />;
    case 'S2DashLiveScene':
      return <S2DashLiveScene durationInFrames={scene.durationInFrames} />;
    case 'S3BookingFlowScene':
      return <S3BookingFlowScene durationInFrames={scene.durationInFrames} />;
    case 'S4LockAndStayScene':
      return <S4LockAndStayScene durationInFrames={scene.durationInFrames} />;
    case 'S5TapeLiveScene':
      return <S5TapeLiveScene durationInFrames={scene.durationInFrames} />;
    case 'S6HousekeepingLiveScene':
      return <S6HousekeepingLiveScene durationInFrames={scene.durationInFrames} />;
    case 'S7MaintenanceLiveScene':
      return <S7MaintenanceLiveScene durationInFrames={scene.durationInFrames} />;
    case 'S8ResultViralScene':
      return <S8ResultViralScene durationInFrames={scene.durationInFrames} />;
    default:
      return <S1HookLiveScene durationInFrames={scene.durationInFrames} />;
  }
};
