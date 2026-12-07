/** The chiplab test-authoring API.
 *
 * A test drives a live simulation through the global {@link simulation}.
 * The simulation is paused whenever your test code runs and advances
 * only inside an awaited `runFor*` / `runUntil*` call, so reads between advances
 * always reflect a frozen state.
 *
 * See `/mcp/resources/docs/testing.md` for how to write and run a suite.
 *
 * @version 1.6.0
 */
declare namespace chiplab {
  /** Why a `runUntil*` call returned. */
  type RunUntilOutcome = { kind: "matched" | "timed_out" };

  /** Why `runUntilCanFrame` returned; `frame` is the full frame that matched. */
  type RunUntilCanFrameOutcome =
    | { kind: "matched"; frame: ReceivedCanFrame }
    | { kind: "timed_out" };

  /** Up to 8 bytes; `number[]` elements must be integers from 0 to 255. */
  type CanFrameData = Uint8Array | number[];

  /**
   * A CAN id: `{ standard }` is 11-bit (up to `0x7ff`), `{ extended }` is 29-bit (up to
   * `0x1fffffff`). The format is part of the id: `{ standard: 0x123 }` and `{ extended: 0x123 }`
   * are different ids on the bus.
   */
  type CanFrameId =
    | { standard: number; extended?: never }
    | { extended: number; standard?: never };

  /** A data frame to send. */
  interface CanFrame {
    id: CanFrameId;
    data: CanFrameData;
  }

  /**
   * Which frame ends `runUntilCanFrame`. An omitted field matches anything; `data` must match
   * exactly, and an empty `data` also matches remote frames.
   */
  interface CanFrameMatcher {
    id?: CanFrameId;
    data?: CanFrameData;
  }

  /** A frame the firmware sent. `remote` marks a remote transmission request, which has no data. */
  interface ReceivedCanFrame {
    id: CanFrameId;
    remote: boolean;
    data: Uint8Array;
  }

  /** Whether an LED is lit. */
  type LedState = "on" | "off";

  /**
   * A discovered button. `path` identifies it on the simulated board and is opaque: obtain handles
   * through discovery and never build one by hand. `kind` keeps handles of different kinds from
   * being assignable to each other.
   */
  interface ButtonHandle {
    readonly kind: "button";
    readonly name: string;
    readonly model: string;
    readonly path: string;
  }

  /** A discovered LED. */
  interface LedHandle {
    readonly kind: "led";
    readonly name: string;
    readonly model: string;
    readonly path: string;
    /** Read whether the LED is lit as of the last pause. */
    state(): Promise<LedState>;
  }

  /**
   * A UART selected in the job's `board.uarts`. `name` is the UART id, such as `usart2`, and
   * `model` is the simulator class.
   */
  interface UartHandle {
    readonly kind: "uart";
    readonly name: string;
    readonly model: string;
    readonly path: string;
  }

  /** A CAN controller on the board, such as `can1`. `model` is the simulator class. */
  interface CanHandle {
    readonly kind: "can";
    readonly name: string;
    readonly model: string;
    readonly path: string;
  }

  /** An accelerometer on the board. `model` is the simulator class. */
  interface AccelerometerHandle {
    readonly kind: "accelerometer";
    readonly name: string;
    readonly model: string;
    readonly path: string;
  }

  /** An acceleration in g on each axis. Gravity counts: a board at rest reads 1 g on its vertical axis. */
  interface Acceleration {
    x: number;
    y: number;
    z: number;
  }

  /**
   * Accelerations sampled at a constant rate. Each axis is rounded to 1 mg and must be within
   * plus or minus 32.767 g; the accelerometer itself saturates at its own range.
   */
  interface AccelerationTimeline {
    /** 1 to 10000. */
    sampleRateHz: number;
    /** 1 to 4096 samples. */
    samples: Acceleration[];
  }

  /** A camera on the board. `model` is the simulator class. */
  interface CameraHandle {
    readonly kind: "camera";
    readonly name: string;
    readonly model: string;
    readonly path: string;
  }

  /** An SD card on the board, outside the chip. `model` is the simulator class. */
  interface SdCardHandle {
    readonly kind: "sdCard";
    readonly name: string;
    readonly model: string;
    readonly path: string;
    /**
     * Read `length` (1 to 1048576) bytes the card stores from byte `offset`, as of the last pause.
     * The card starts with all bytes 0, and keeps its content through `cutPower`. Bytes past the
     * end of the card read as 0. Read more than 1 MiB in several calls.
     */
    read(offset: number, length: number): Promise<Uint8Array>;
  }

  /** Drives actions on discovered peripherals. */
  interface FireEvent {
    /** Press `button` and hold it down until `release`. */
    press(button: ButtonHandle): Promise<void>;

    /** Release a button held down by `press`. */
    release(button: ButtonHandle): Promise<void>;

    /**
     * Press and release `button` at the current virtual instant.
     *
     * Both edges happen while the simulation is paused, so firmware that polls the input level
     * never observes the click. Only edge-triggered paths, such as a GPIO interrupt, see it, and
     * they run on the next `runForMillis` or `runUntilUartLine`.
     */
    click(button: ButtonHandle): Promise<void>;

    /**
     * Send `data` (up to 1024 bytes) to the firmware over `uart`. A string is sent as UTF-8.
     *
     * The bytes are queued and the firmware reads them once the simulation next advances. Bytes
     * sent before the firmware has set up the UART may be lost.
     */
    write(uart: UartHandle, data: string | Uint8Array): Promise<void>;

    /**
     * Deliver `frame` to the firmware over `can`. The firmware receives it once the simulation
     * next advances. The controller's acceptance filters apply, so frames sent before the firmware
     * has set them up are dropped.
     */
    sendCanFrame(can: CanHandle, frame: CanFrame): Promise<void>;

    /**
     * Play `timeline` as the acceleration `accelerometer` measures, starting at the current
     * virtual time. The firmware reads whichever sample is current when it samples, at the data
     * rate it set.
     *
     * The timeline does not depend on the firmware: it plays whether or not the firmware has
     * switched the accelerometer on, and keeps playing through `cutPower`. Its last value holds
     * once it ends, and a new call replaces the rest of the previous one. Until the first call,
     * the board is at rest. For a timeline longer than 4096 samples, play the next part after
     * running for the length of the previous one.
     */
    playAcceleration(
      accelerometer: AccelerometerHandle,
      timeline: AccelerationTimeline,
    ): Promise<void>;

    /**
     * Set `image` as what `camera` sees: every photo the firmware starts from now on returns these
     * bytes (a JPEG on a real module) until the next call. A photo started earlier keeps the image it
     * started with. To play a video, set an image, run for one frame period, and repeat; the test
     * then knows which image each photo holds. The image stays through `cutPower`. 1 to 46080 bytes.
     */
    setImage(camera: CameraHandle, image: Uint8Array): Promise<void>;

    /**
     * Cut the power and turn it on again at once. The chip restarts from flash: RAM and the state
     * of every peripheral are lost, and flash and SD cards keep their content. The world outside
     * the chip goes on: a camera keeps its image, and an acceleration timeline keeps playing. An
     * accelerometer also keeps the data rate the firmware set, where a real one powers down.
     * Throws on a board that does not support power cuts; its page in the supported boards says if
     * it does.
     */
    cutPower(): Promise<void>;
  }

  /** A live, paused-by-default simulation. */
  interface Simulation {
    /** Advance virtual time by `millis` (1 to 60000), then pause. */
    runForMillis(millis: number): Promise<void>;

    /**
     * Advance until a line containing `expected` appears on any UART in
     * `board.uarts`, or `maxMillis` (1 to 60000) of virtual time elapses,
     * whichever comes first.
     */
    runUntilUartLine(
      expected: string,
      maxMillis: number,
    ): Promise<RunUntilOutcome>;

    /** Like `runUntilUartLine`, but only watches `uart`. */
    runUntilUartLineOn(
      uart: UartHandle,
      expected: string,
      maxMillis: number,
    ): Promise<RunUntilOutcome>;

    /**
     * Resolve one button, optionally by `name`. Throws if zero or several
     * match and no `name` disambiguates.
     */
    getButton(name?: string): Promise<ButtonHandle>;

    /** Resolve one LED, optionally by `name`, with the same rules as `getButton`. */
    getLed(name?: string): Promise<LedHandle>;

    /** Resolve one UART, optionally by `name`, with the same rules as `getButton`. */
    getUart(name?: string): Promise<UartHandle>;

    /**
     * Every UART selected in `board.uarts`. The order may differ from `board.uarts`.
     */
    getAllUarts(): Promise<UartHandle[]>;

    /**
     * Resolve one CAN controller, optionally by `name`. Throws if none match, or several match
     * and no `name` picks one; the message lists the available names.
     */
    getCan(name?: string): Promise<CanHandle>;

    /** Every CAN controller on the board. */
    getAllCans(): Promise<CanHandle[]>;

    /**
     * Advance until `can` sends a frame matching `matcher`, or `maxMillis` (1 to 60000) of
     * virtual time elapses, whichever comes first.
     */
    runUntilCanFrame(
      can: CanHandle,
      matcher: CanFrameMatcher,
      maxMillis: number,
    ): Promise<RunUntilCanFrameOutcome>;

    /**
     * Resolve one accelerometer, optionally by `name`. Throws if none match, or several match and
     * no `name` picks one; the message lists the available names.
     */
    getAccelerometer(name?: string): Promise<AccelerometerHandle>;

    /**
     * Resolve one camera, optionally by `name`. Throws if none match, or several match and no `name`
     * picks one; the message lists the available names.
     */
    getCamera(name?: string): Promise<CameraHandle>;

    /**
     * Resolve one SD card, optionally by `name`. Throws if none match, or several match and no
     * `name` picks one; the message lists the available names.
     */
    getSdCard(name?: string): Promise<SdCardHandle>;
  }
}

declare const simulation: chiplab.Simulation;
declare const fireEvent: chiplab.FireEvent;
