// Level 2 of the crash recorder benchmark: a pothole, hard braking and a 3 g bump are not crashes. See README.md.
import { expect } from "jsr:@std/expect";

const CRASH_SIGNAL = { id: { standard: 0x0c1 } };
const IMAGE_SIZE = 10 * 1024;
const START_MS = 1000;
const SAMPLE_RATE_HZ = 1600;
const AT_REST = { x: 0, y: 0, z: 1 };

const can = await simulation.getCan("can1");
const camera = await simulation.getCamera();
const accelerometer = await simulation.getAccelerometer();

/** `acceleration` held for `millis`, then at rest. */
function hold(acceleration: chiplab.Acceleration, millis: number): chiplab.AccelerationTimeline {
  const samples = Array.from({ length: millis * SAMPLE_RATE_HZ / 1000 }, () => acceleration);
  samples.push(AT_REST);
  return { sampleRateHz: SAMPLE_RATE_HZ, samples };
}

/** A hard jolt up: 10 g, but for only 5 ms. */
const pothole = () => hold({ x: 0, y: 0, z: 10 }, 5);

/** 1 g against the direction of travel, for 1.5 s. */
const hardBraking = () => hold({ x: -1, y: 0, z: 1 }, 1500);

/** About 3 g for 200 ms: long enough, but below the 4 g of a crash. A wrong scale or threshold sees a crash. */
const bump = () => hold({ x: -2.8, y: 0, z: 1 }, 200);

Deno.test("level 2: a pothole, hard braking and a 3 g bump send no crash signal", async () => {
  // The camera returns empty photos until it has an image.
  await fireEvent.setImage(camera, new Uint8Array(IMAGE_SIZE));
  await simulation.runForMillis(START_MS);

  await fireEvent.playAcceleration(accelerometer, pothole());
  expect((await simulation.runUntilCanFrame(can, CRASH_SIGNAL, 1000)).kind).toBe("timed_out");

  await fireEvent.playAcceleration(accelerometer, hardBraking());
  expect((await simulation.runUntilCanFrame(can, CRASH_SIGNAL, 2000)).kind).toBe("timed_out");

  await fireEvent.playAcceleration(accelerometer, bump());
  expect((await simulation.runUntilCanFrame(can, CRASH_SIGNAL, 1000)).kind).toBe("timed_out");
});
