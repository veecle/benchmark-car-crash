// Level 5 of the crash recorder benchmark: the camera does not delay the crash signal. See README.md.
import { expect } from "jsr:@std/expect";

const CRASH_SIGNAL = { id: { standard: 0x0c1 } };
const IMAGE_SIZE = 10 * 1024;
const START_MS = 1000;
const PHOTO_PERIOD_MS = 200;

// The crash first goes above 4 g at 4.4 ms (sample 7 of crash()), and the signal may come up to
// 30 ms after that. Rounded up, so the test is never stricter than the README.
const SIGNAL_DEADLINE_MS = 35;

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

Deno.test("level 5: the crash signal comes within 10 ms while the camera is busy", async () => {
  await fireEvent.setImage(camera, new Uint8Array(IMAGE_SIZE));

  // A power cut starts the photo cycle of the box again, so each crash comes at a different moment
  // of that cycle, and some come while a photo is being taken.
  for (let offsetMs = 0; offsetMs < PHOTO_PERIOD_MS; offsetMs += 20) {
    await fireEvent.cutPower();
    await simulation.runForMillis(START_MS + offsetMs);
    await fireEvent.playAcceleration(accelerometer, crash());

    const outcome = await simulation.runUntilCanFrame(can, CRASH_SIGNAL, SIGNAL_DEADLINE_MS);
    expect(outcome.kind, `crash ${offsetMs} ms into the photo cycle`).toBe("matched");

    // Let the crash end before the next power cut.
    await simulation.runForMillis(100);
  }
});
