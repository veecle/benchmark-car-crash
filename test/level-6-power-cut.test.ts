// Level 6 of the crash recorder benchmark: the video survives a power cut after the crash. See README.md.
import { expect } from "jsr:@std/expect";

const FRAME_PERIOD_MS = 200;
const IMAGE_SIZE = 10 * 1024;
const MAX_PHOTO_SIZE = 46080;

const camera = await simulation.getCamera();
const accelerometer = await simulation.getAccelerometer();
const card = await simulation.getSdCard();

/** Runs from `fromMs` to `toMs` from the crash, with a new camera image every frame period. */
async function runWithVideo(fromMs: number, toMs: number) {
  for (let time = fromMs; time < toMs; time += FRAME_PERIOD_MS) {
    await fireEvent.setImage(camera, image(time));
    await simulation.runForMillis(FRAME_PERIOD_MS);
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

Deno.test("level 6: the video is still on the SD card after a power cut", async () => {
  await runWithVideo(-4000, 0);

  // The power goes 400 ms after the crash, before the box has recorded the full second after it.
  await fireEvent.playAcceleration(accelerometer, crash());
  await runWithVideo(0, 400);
  await fireEvent.cutPower();

  // The box starts again and records, and must not overwrite the crash video.
  await runWithVideo(400, 3400);

  const times = (await readVideo()).map(timestampOf);
  // From 2 seconds before accident until the accident all images are present
  for (let time = -2000; time < 0; time += FRAME_PERIOD_MS) {
    expect(times).toContain(time);
  }
});
