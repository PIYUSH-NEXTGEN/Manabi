/**
 * Synthesised sound effects for the arcade mini-game. The AudioContext is only
 * created after the player opts in, so the game stays silent by default and the
 * browser autoplay policy is respected. All effects are generated with Web Audio
 * oscillators, filtered noise and a short space reverb.
 */

type ArcadePower = 'rapid' | 'spread' | 'shield' | 'life';
type ExplosionSize = 'small' | 'heavy' | 'boss';

const STORAGE_KEY = 'manabi.arcade.sound';
const MASTER_VOLUME = 0.5;

let context: AudioContext | null = null;
let master: GainNode | null = null;
let noiseBuffer: AudioBuffer | null = null;
let enabled = readEnabled();
const lastPlayed: Record<string, number> = {};

function readEnabled(): boolean {
  if (typeof window === 'undefined') return false;
  try {
    return window.localStorage.getItem(STORAGE_KEY) === 'on';
  } catch {
    return false;
  }
}

function writeEnabled(value: boolean): void {
  if (typeof window === 'undefined') return;
  try {
    window.localStorage.setItem(STORAGE_KEY, value ? 'on' : 'off');
  } catch {
    return;
  }
}

function contextConstructor(): typeof AudioContext | null {
  if (typeof window === 'undefined') return null;
  const legacy = window as Window & { webkitAudioContext?: typeof AudioContext };
  return window.AudioContext ?? legacy.webkitAudioContext ?? null;
}

function makeNoise(ctx: AudioContext): AudioBuffer {
  const length = Math.floor(ctx.sampleRate * 2);
  const buffer = ctx.createBuffer(2, length, ctx.sampleRate);
  for (let channel = 0; channel < buffer.numberOfChannels; channel += 1) {
    const data = buffer.getChannelData(channel);
    for (let index = 0; index < length; index += 1) {
      data[index] = Math.random() * 2 - 1;
    }
  }
  return buffer;
}

function makeImpulse(ctx: AudioContext): AudioBuffer {
  const length = Math.floor(ctx.sampleRate * 0.55);
  const buffer = ctx.createBuffer(2, length, ctx.sampleRate);
  for (let channel = 0; channel < buffer.numberOfChannels; channel += 1) {
    const data = buffer.getChannelData(channel);
    for (let index = 0; index < length; index += 1) {
      const t = index / length;
      data[index] = (Math.random() * 2 - 1) * (1 - t) ** 2.6;
    }
  }
  return buffer;
}

function ensureContext(): AudioContext | null {
  if (context) return context;
  const Constructor = contextConstructor();
  if (!Constructor) return null;
  try {
    context = new Constructor();
  } catch {
    return null;
  }
  master = context.createGain();
  master.gain.value = enabled ? MASTER_VOLUME : 0;

  const compressor = context.createDynamicsCompressor();
  compressor.threshold.value = -20;
  compressor.knee.value = 22;
  compressor.ratio.value = 5;
  compressor.attack.value = 0.004;
  compressor.release.value = 0.24;

  master.connect(compressor);
  compressor.connect(context.destination);

  const reverb = context.createConvolver();
  reverb.buffer = makeImpulse(context);
  const reverbGain = context.createGain();
  reverbGain.gain.value = 0.16;
  master.connect(reverb);
  reverb.connect(reverbGain);
  reverbGain.connect(compressor);

  noiseBuffer = makeNoise(context);
  return context;
}

function ensureRunning(): AudioContext | null {
  if (!enabled || !context || context.state !== 'running') return null;
  return context;
}

function rampMaster(ctx: AudioContext, target: number): void {
  if (!master) return;
  const now = ctx.currentTime;
  master.gain.cancelScheduledValues(now);
  master.gain.setValueAtTime(Math.max(0.0001, master.gain.value), now);
  master.gain.exponentialRampToValueAtTime(Math.max(0.0001, target), now + 0.07);
}

function allowed(key: string, gap: number): boolean {
  const now = typeof performance === 'undefined' ? Date.now() : performance.now();
  const previous = lastPlayed[key] ?? 0;
  if (now - previous < gap) return false;
  lastPlayed[key] = now;
  return true;
}

interface ToneOptions {
  type?: OscillatorType;
  from: number;
  to?: number;
  duration: number;
  gain: number;
  delay?: number;
  filter?: BiquadFilterType;
  filterFrom?: number;
  filterTo?: number;
  q?: number;
  pan?: number;
}

function tone(ctx: AudioContext, options: ToneOptions): void {
  const out = master;
  if (!out) return;
  const start = ctx.currentTime + (options.delay ?? 0);
  const duration = options.duration;
  const osc = ctx.createOscillator();
  osc.type = options.type ?? 'triangle';
  osc.frequency.setValueAtTime(Math.max(1, options.from), start);
  if (options.to !== undefined) {
    osc.frequency.exponentialRampToValueAtTime(Math.max(1, options.to), start + duration);
  }

  const amp = ctx.createGain();
  amp.gain.setValueAtTime(0.0001, start);
  amp.gain.exponentialRampToValueAtTime(
    Math.max(0.0001, options.gain),
    start + Math.min(0.012, duration * 0.3),
  );
  amp.gain.exponentialRampToValueAtTime(0.0001, start + duration);

  let node: AudioNode = osc;
  if (options.filter) {
    const biquad = ctx.createBiquadFilter();
    biquad.type = options.filter;
    biquad.frequency.setValueAtTime(Math.max(20, options.filterFrom ?? 1200), start);
    if (options.filterTo !== undefined) {
      biquad.frequency.exponentialRampToValueAtTime(
        Math.max(20, options.filterTo),
        start + duration,
      );
    }
    if (options.q !== undefined) biquad.Q.value = options.q;
    node.connect(biquad);
    node = biquad;
  }
  node.connect(amp);

  const panner = ctx.createStereoPanner();
  panner.pan.value = options.pan ?? 0;
  amp.connect(panner);
  panner.connect(out);

  osc.start(start);
  osc.stop(start + duration + 0.03);
  osc.onended = () => {
    osc.disconnect();
    if (node !== osc) node.disconnect();
    amp.disconnect();
    panner.disconnect();
  };
}

interface NoiseOptions {
  duration: number;
  gain: number;
  delay?: number;
  filter?: BiquadFilterType;
  filterFrom: number;
  filterTo?: number;
  q?: number;
  pan?: number;
}

function noiseBurst(ctx: AudioContext, options: NoiseOptions): void {
  const out = master;
  if (!out || !noiseBuffer) return;
  const start = ctx.currentTime + (options.delay ?? 0);
  const source = ctx.createBufferSource();
  source.buffer = noiseBuffer;

  const filter = ctx.createBiquadFilter();
  filter.type = options.filter ?? 'lowpass';
  filter.frequency.setValueAtTime(Math.max(20, options.filterFrom), start);
  if (options.filterTo !== undefined) {
    filter.frequency.exponentialRampToValueAtTime(
      Math.max(20, options.filterTo),
      start + options.duration,
    );
  }
  if (options.q !== undefined) filter.Q.value = options.q;

  const amp = ctx.createGain();
  amp.gain.setValueAtTime(0.0001, start);
  amp.gain.exponentialRampToValueAtTime(Math.max(0.0001, options.gain), start + 0.008);
  amp.gain.exponentialRampToValueAtTime(0.0001, start + options.duration);

  const panner = ctx.createStereoPanner();
  panner.pan.value = options.pan ?? 0;

  source.connect(filter);
  filter.connect(amp);
  amp.connect(panner);
  panner.connect(out);
  source.start(start, Math.random() * 0.8, options.duration + 0.03);
  source.onended = () => {
    source.disconnect();
    filter.disconnect();
    amp.disconnect();
    panner.disconnect();
  };
}

function shoot(): void {
  if (!enabled || !allowed('shoot', 42)) return;
  const ctx = ensureRunning();
  if (!ctx) return;
  const base = 900 + Math.random() * 140;
  tone(ctx, {
    type: 'triangle',
    from: base,
    to: 230 + Math.random() * 60,
    duration: 0.1,
    gain: 0.065,
    filter: 'lowpass',
    filterFrom: 3200,
    filterTo: 900,
    q: 0.7,
    pan: -0.08,
  });
  noiseBurst(ctx, {
    duration: 0.04,
    gain: 0.018,
    filter: 'highpass',
    filterFrom: 2600,
    pan: 0.05,
  });
}

function enemyShoot(): void {
  if (!enabled || !allowed('enemyShoot', 90)) return;
  const ctx = ensureRunning();
  if (!ctx) return;
  tone(ctx, {
    type: 'sawtooth',
    from: 300 + Math.random() * 60,
    to: 105 + Math.random() * 30,
    duration: 0.13,
    gain: 0.026,
    filter: 'lowpass',
    filterFrom: 1200,
    filterTo: 480,
    q: 0.8,
    pan: Math.random() * 0.5 - 0.25,
  });
}

function hit(): void {
  if (!enabled || !allowed('hit', 26)) return;
  const ctx = ensureRunning();
  if (!ctx) return;
  noiseBurst(ctx, {
    duration: 0.035,
    gain: 0.028,
    filter: 'bandpass',
    filterFrom: 2400,
    q: 1.2,
    pan: Math.random() * 0.4 - 0.2,
  });
  tone(ctx, {
    type: 'square',
    from: 1400,
    to: 900,
    duration: 0.035,
    gain: 0.016,
  });
}

function explode(size: ExplosionSize = 'small'): void {
  if (!enabled) return;
  const gap = size === 'boss' ? 240 : size === 'heavy' ? 70 : 30;
  if (!allowed(`explode:${size}`, gap)) return;
  const ctx = ensureRunning();
  if (!ctx) return;
  const boss = size === 'boss';
  const heavy = size === 'heavy';
  const duration = boss ? 0.85 : heavy ? 0.5 : 0.32;
  const pan = Math.random() * 0.7 - 0.35;
  noiseBurst(ctx, {
    duration,
    gain: boss ? 0.24 : heavy ? 0.16 : 0.11,
    filter: 'lowpass',
    filterFrom: boss ? 1800 : 1400,
    filterTo: boss ? 120 : 220,
    q: 0.6,
    pan,
  });
  noiseBurst(ctx, {
    duration: duration * 0.7,
    gain: boss ? 0.12 : heavy ? 0.08 : 0.05,
    delay: 0.02,
    filter: 'bandpass',
    filterFrom: boss ? 380 : 520,
    filterTo: 140,
    q: 1.4,
    pan: -pan,
  });
  tone(ctx, {
    type: 'sine',
    from: boss ? 120 : heavy ? 100 : 90,
    to: boss ? 28 : 38,
    duration: boss ? 0.75 : 0.42,
    gain: boss ? 0.2 : heavy ? 0.14 : 0.1,
  });
  if (boss) {
    tone(ctx, {
      type: 'triangle',
      from: 320,
      to: 60,
      duration: 0.6,
      gain: 0.06,
      delay: 0.05,
      pan: 0.2,
    });
  }
}

function damage(): void {
  if (!enabled || !allowed('damage', 220)) return;
  const ctx = ensureRunning();
  if (!ctx) return;
  tone(ctx, {
    type: 'sawtooth',
    from: 240,
    to: 80,
    duration: 0.38,
    gain: 0.07,
    filter: 'lowpass',
    filterFrom: 1600,
    filterTo: 500,
    q: 1.2,
    pan: -0.12,
  });
  tone(ctx, {
    type: 'sawtooth',
    from: 253,
    to: 86,
    duration: 0.38,
    gain: 0.05,
    filter: 'lowpass',
    filterFrom: 1600,
    filterTo: 500,
    q: 1.2,
    pan: 0.12,
  });
  noiseBurst(ctx, {
    duration: 0.24,
    gain: 0.1,
    filter: 'lowpass',
    filterFrom: 900,
    filterTo: 180,
    q: 0.7,
  });
  tone(ctx, { type: 'sine', from: 90, to: 34, duration: 0.45, gain: 0.12 });
}

function shield(): void {
  if (!enabled || !allowed('shield', 120)) return;
  const ctx = ensureRunning();
  if (!ctx) return;
  tone(ctx, {
    type: 'sine',
    from: 1500,
    to: 980,
    duration: 0.22,
    gain: 0.06,
    pan: 0.15,
  });
  tone(ctx, {
    type: 'triangle',
    from: 2100,
    to: 1500,
    duration: 0.16,
    gain: 0.03,
    delay: 0.01,
    pan: -0.15,
  });
  noiseBurst(ctx, {
    duration: 0.08,
    gain: 0.03,
    filter: 'highpass',
    filterFrom: 3000,
  });
}

const POWER_NOTES: Record<ArcadePower, number[]> = {
  rapid: [659.25, 880, 1174.66],
  spread: [523.25, 659.25, 783.99],
  shield: [587.33, 739.99, 880],
  life: [523.25, 659.25, 783.99, 1046.5],
};

function powerup(kind: ArcadePower): void {
  if (!enabled || !allowed('powerup', 60)) return;
  const ctx = ensureRunning();
  if (!ctx) return;
  const notes = POWER_NOTES[kind];
  const step = kind === 'rapid' ? 0.045 : 0.06;
  notes.forEach((frequency, index) => {
    tone(ctx, {
      type: 'triangle',
      from: frequency,
      to: frequency * 1.01,
      duration: 0.16,
      gain: 0.045,
      delay: index * step,
      pan: (index - 1) * 0.15,
    });
  });
  tone(ctx, {
    type: 'sine',
    from: 1568,
    to: 1568,
    duration: 0.2,
    gain: 0.014,
    delay: 0.12,
    pan: 0.1,
  });
}

function wave(boss = false): void {
  if (!enabled || !allowed('wave', 400)) return;
  const ctx = ensureRunning();
  if (!ctx) return;
  const notes = boss ? [196, 233.08, 293.66] : [392, 523.25, 659.25];
  notes.forEach((frequency, index) => {
    tone(ctx, {
      type: boss ? 'sawtooth' : 'triangle',
      from: frequency,
      to: frequency,
      duration: boss ? 0.5 : 0.24,
      gain: boss ? 0.04 : 0.05,
      delay: index * (boss ? 0.16 : 0.1),
      filter: boss ? 'lowpass' : undefined,
      filterFrom: boss ? 900 : undefined,
      q: 0.6,
      pan: (index - 1) * 0.2,
    });
  });
  if (boss) {
    tone(ctx, { type: 'sine', from: 55, to: 45, duration: 0.9, gain: 0.1, delay: 0.05 });
  } else {
    tone(ctx, {
      type: 'sine',
      from: 1318.5,
      to: 1318.5,
      duration: 0.3,
      gain: 0.016,
      delay: 0.2,
      pan: 0.2,
    });
  }
}

function gameOver(): void {
  if (!enabled || !allowed('gameOver', 800)) return;
  const ctx = ensureRunning();
  if (!ctx) return;
  const notes = [392, 329.63, 261.63, 196];
  notes.forEach((frequency, index) => {
    tone(ctx, {
      type: 'triangle',
      from: frequency,
      to: frequency,
      duration: 0.32,
      gain: 0.055,
      delay: index * 0.16,
      filter: 'lowpass',
      filterFrom: 1600,
      filterTo: 800,
      pan: (index % 2 === 0 ? -1 : 1) * 0.18,
    });
  });
  tone(ctx, { type: 'sine', from: 110, to: 36, duration: 1, gain: 0.12, delay: 0.05 });
  noiseBurst(ctx, {
    duration: 0.5,
    gain: 0.05,
    filter: 'lowpass',
    filterFrom: 600,
    filterTo: 100,
    delay: 0.02,
  });
}

function chime(): void {
  if (!enabled || !allowed('chime', 200)) return;
  const ctx = ensureRunning();
  if (!ctx) return;
  [659.25, 987.77].forEach((frequency, index) => {
    tone(ctx, {
      type: 'sine',
      from: frequency,
      to: frequency,
      duration: 0.25,
      gain: 0.05,
      delay: index * 0.07,
      pan: index === 0 ? -0.1 : 0.1,
    });
  });
}

export function setEnabled(value: boolean): void {
  enabled = value;
  writeEnabled(value);
  if (value) {
    const ctx = ensureContext();
    if (ctx) {
      rampMaster(ctx, MASTER_VOLUME);
      if (ctx.state === 'suspended') {
        void ctx
          .resume()
          .then(() => {
            if (enabled) chime();
          })
          .catch(() => undefined);
      } else {
        chime();
      }
    }
  } else if (context) {
    rampMaster(context, 0);
  }
}

export function resume(): void {
  if (!enabled) return;
  const ctx = ensureContext();
  if (ctx && ctx.state === 'suspended') {
    void ctx.resume().catch(() => undefined);
  }
}

export const arcadeAudio = {
  isEnabled: (): boolean => enabled,
  setEnabled,
  resume,
  shoot,
  enemyShoot,
  hit,
  explode,
  damage,
  shield,
  powerup,
  wave,
  gameOver,
};
