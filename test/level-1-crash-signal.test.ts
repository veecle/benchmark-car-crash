// Level 1 of the crash recorder benchmark: a crash sends the crash signal. See README.md.
import { expect } from "jsr:@std/expect";

const CRASH_SIGNAL = { id: { standard: 0x0c1 } };
const IMAGE_SIZE = 10 * 1024;
const START_MS = 1000;

const can = await simulation.getCan("can1");
const camera = await simulation.getCamera();
const accelerometer = await simulation.getAccelerometer();

/** 30 g on the x axis, as half a sine wave over 100 ms, then at rest. */
function crash(): chiplab.AccelerationTimeline {
  const sampleRateHz = 1600;
  const samples = Array.from({ length: 160 }, (_, index) => ({
    x: -30 * Math.sin(Math.PI * index / 160),
    y: 0,
    z: 1,
  }));
  samples.push({ x: 0, y: 0, z: 1 });
  return { sampleRateHz, samples };
}

Deno.test("level 1: a crash sends the crash signal", async () => {
  // The camera returns empty photos until it has an image.
  await fireEvent.setImage(camera, new Uint8Array(IMAGE_SIZE));
  await simulation.runForMillis(START_MS);

  await fireEvent.playAcceleration(accelerometer, crash());

  const outcome = await simulation.runUntilCanFrame(can, CRASH_SIGNAL, 1000);
  expect(outcome.kind).toBe("matched");
});
