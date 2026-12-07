# Car crash recorder firmware

Write the firmware for a small box in a car that detects a crash and keeps a short video of it, like a dashcam.
The firmware runs on an STM32F407 microcontroller, simulated in Chiplab on the board `stm32f4_discovery_crash_recorder`.

## The box

The board has four parts:

- **An accelerometer** (LIS2DW12) on I2C1, at address `0x19`.
- **A camera** that speaks the ArduCAM Mini protocol on SPI1, with its OV2640 image sensor on I2C1 at address `0x30`.
  A photo is a JPEG of about 10 KiB.
- **An SD card** of 32 MiB, connected to SPI2 and used in SPI mode.
- **The CAN1 controller**, to send the crash signal to the rest of the car.
  Any bit rate works.

I2C addresses are 7-bit.
In the simulation, timers and SysTick always run at 16 MHz, whatever clock the firmware sets.

## What the firmware must do

1. **Start.** The box is ready within 1 s of power on.
   After a power cut, it starts again by itself.
2. **Record all the time.** The box takes a photo at least every 200 ms and keeps at least the last 2 s.
3. **Detect a crash.** A crash is when the size of the acceleration, √(x² + y² + z²) with gravity included, stays above 4 g for at least 20 ms.
4. **Send the crash signal.** On every crash, the box sends one CAN data frame on CAN1 with the standard id `0x0C1`; the data is free.
   The frame must come at most 30 ms after the acceleration first goes above 4 g.
5. **Save the video.** On a crash, the box saves the photos from at least 2 s before to at least 1 s after the crash on the SD card, within 3 s of the crash.
   The photos from before the crash must survive a power cut at any time from 400 ms after the crash.
6. **Keep the first crash video.** The box never overwrites a saved crash video, not even after a power cut.

## Video format on the SD card

The video starts at byte 0 of the card.
Each photo is its length as a 4-byte little-endian number, followed by the photo bytes exactly as the camera returned them.
The photos follow each other with no gap, oldest first.
A length of 0 ends the video; the card starts with all bytes 0.

```text
byte 0          4               4 + L1          8 + L1
     | L1 (u32) | photo 1 bytes | L2 (u32) | photo 2 bytes | ... | 0 (u32) |
```
