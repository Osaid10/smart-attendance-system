import React from "react";
import { AbsoluteFill, Sequence } from "remotion";
import narration from "./narration.json";
import { Scene1Cover } from "./scenes/Scene1Cover";
import { Scene2Problem } from "./scenes/Scene2Problem";
import { Scene3Architecture } from "./scenes/Scene3Architecture";
import { Scene4Pipeline } from "./scenes/Scene4Pipeline";
import { Scene5LiveCamera } from "./scenes/Scene5LiveCamera";
import { Scene6Results } from "./scenes/Scene6Results";
import { Scene7TechStack } from "./scenes/Scene7TechStack";
import { Scene8Closing } from "./scenes/Scene8Closing";
import { NarrationAudio } from "./components/NarrationAudio";

const scenes = [
  Scene1Cover,
  Scene2Problem,
  Scene3Architecture,
  Scene4Pipeline,
  Scene5LiveCamera,
  Scene6Results,
  Scene7TechStack,
  Scene8Closing,
];

export const Main: React.FC = () => {
  return (
    <AbsoluteFill style={{ backgroundColor: "#0F1B3D" }}>
      {narration.scenes.map((s, i) => {
        const SceneComponent = scenes[i];
        return (
          <Sequence
            key={s.id}
            from={s.from}
            durationInFrames={s.durationInFrames}
            name={`${s.id}: ${s.title}`}
          >
            <SceneComponent />
            <NarrationAudio src={s.audio} />
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};
