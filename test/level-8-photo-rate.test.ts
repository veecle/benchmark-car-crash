// Level 8 of the crash recorder benchmark: the box takes a photo at least every 200 ms. See README.md.
import { expect } from "jsr:@std/expect";

// The camera shows a new image four times per photo period, so the images in the video tell when each photo was taken.
const IMAGE_PERIOD_MS = 50;
const MAX_PHOTO_GAP_MS = 200;
const IMAGE_SIZE = 10 * 1024;
const MAX_PHOTO_SIZE = 46080;

const camera = await simulation.getCamera();
const accelerometer = await simulation.getAccelerometer();
const card = await simulation.getSdCard();

/** Runs from `fromMs` to `toMs` from the crash, with a new camera image every image period. */
async function runWithVideo(fromMs: number, toMs: number) {
  for (let time = fromMs; time < toMs; time += IMAGE_PERIOD_MS) {
    await fireEvent.setImage(camera, image(time));
    await simulation.runForMillis(IMAGE_PERIOD_MS);
  }
}

/** An image that holds the time it is shown, with filler bytes that depend on that time. */
function image(msFromCrash: number): Uint8Array {
  const bytes = new Uint8Array(IMAGE_SIZE).map((_, index) => (msFromCrash + index) & 0xff);
  bytes.set([0xff, 0xd8], 0);
  new DataView(bytes.buffer).setInt32(2, msFromCrash, true);
  bytes.set([0xff, 0xd9], IMAGE_SIZE - 2);
  return bytes;
}

/**
 * The timestamp `photo` carries: when its image appeared in front of the camera, in ms from the
 * crash. `undefined` if it is not exactly one of the images.
 */
function timestampOf(photo: Uint8Array): number | undefined {
  if (photo.length !== IMAGE_SIZE) return undefined;

  const msFromCrash = new DataView(photo.buffer, photo.byteOffset).getInt32(2, true);
  const expected = image(msFromCrash);
  return photo.every((byte, index) => byte === expected[index]) ? msFromCrash : undefined;
}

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

/** Reads the photos of the video on the card, in the format of README.md. */
async function readVideo(): Promise<Uint8Array[]> {
  const data = await card.read(0, 1024 * 1024);
  const view = new DataView(data.buffer);
  const photos = [];

  let offset = 0;
  while (offset + 4 <= data.length) {
    const length = view.getUint32(offset, true);
    if (length === 0 || length > MAX_PHOTO_SIZE) break;

    photos.push(data.subarray(offset + 4, offset + 4 + length));
    offset += 4 + length;
  }

  return photos;
}

Deno.test("level 8: the box takes a photo at least every 200 ms", async () => {
  await runWithVideo(-4000, 0);
  await fireEvent.playAcceleration(accelerometer, crash());
  await runWithVideo(0, 3000);

  // Only photos that are exactly one of the images carry the time they were taken.
  const timestamps = (await readVideo()).map(timestampOf);
  expect(timestamps.length).toBeGreaterThan(0);
  expect(timestamps).not.toContain(undefined);
  const times = timestamps.map(Number);

  // A short video cannot show the rate: a photo period a little over 200 ms shows only after several photos.
  expect(times[times.length - 1] - times[0]).toBeGreaterThanOrEqual(2000);

  // Two photos at most 200 ms apart show images at most 200 ms apart. A longer period sooner or later skips an image.
  for (let index = 1; index < times.length; index++) {
    const gap = times[index] - times[index - 1];
    expect(gap, `photos ${index - 1} and ${index} are ${gap} ms apart`).toBeLessThanOrEqual(MAX_PHOTO_GAP_MS);
  }
});
