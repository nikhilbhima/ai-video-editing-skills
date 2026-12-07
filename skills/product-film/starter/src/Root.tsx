import React from "react";
import { Composition } from "remotion";
import timeline from "./data/timeline.json";
import { Film } from "./Film";
import { FILM_SECONDS, FPS, fr } from "./lib/time";
import "./fonts";

// mix: false renders the picture without the mixed sound (useful for stills).
export const Root: React.FC = () => (
  <Composition
    id="Film"
    component={Film}
    durationInFrames={fr(FILM_SECONDS)}
    fps={FPS}
    width={timeline.width}
    height={timeline.height}
    defaultProps={{ mix: true }}
  />
);
