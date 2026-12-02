import React from 'react';
import {Composition, Still} from 'remotion';
import {Thumb} from './Thumb';
import {Reel, ReelProps, totalFrames} from './Reel';
import sample from '../props.sample.json';

export const RemotionRoot: React.FC = () => (
  <>
  <Still id="Thumb" component={Thumb as any} width={1080} height={1920} defaultProps={sample as any} />
  <Composition
    id="Reel"
    component={Reel as any}
    width={1080}
    height={1920}
    fps={30}
    durationInFrames={300}
    defaultProps={sample as unknown as ReelProps}
    calculateMetadata={({props}) => ({durationInFrames: totalFrames(props as unknown as ReelProps)})}
  />

  </>
);
