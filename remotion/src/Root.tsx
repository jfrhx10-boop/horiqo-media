import React from "react";
import { Composition } from "remotion";
import { R002, DURATION as D2 } from "./R002";

export const Root: React.FC = () => (
  <>
    <Composition id="R002" component={R002} durationInFrames={Math.round(D2 * 30)} fps={30} width={1080} height={1920} />
  </>
);
