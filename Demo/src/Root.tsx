import React from "react";
import { Composition } from "remotion";
import { Main } from "./Main";
import narration from "./narration.json";

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="Main"
      component={Main}
      durationInFrames={narration.totalFrames}
      fps={narration.fps}
      width={1920}
      height={1080}
    />
  );
};
