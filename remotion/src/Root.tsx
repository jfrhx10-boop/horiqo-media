import React from "react";
import { Composition } from "remotion";
import { R002, DURATION as D2 } from "./R002";
import { R004, DURATION as D4 } from "./R004";
import { R005, DURATION as D5 } from "./R005";

export const Root: React.FC = () => (
  <>
    <Composition id="R002" component={R002} durationInFrames={Math.round(D2 * 30)} fps={30} width={1080} height={1920} />
    <Composition id="R004" component={R004} durationInFrames={Math.round(D4 * 30)} fps={30} width={1080} height={1920} />
    <Composition id="R005" component={R005} durationInFrames={Math.round(D5 * 30)} fps={30} width={1080} height={1920} />
  </>
);
