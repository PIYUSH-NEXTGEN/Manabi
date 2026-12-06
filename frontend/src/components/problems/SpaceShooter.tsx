import {
  useEffect,
  useReducer,
  useRef,
  useState,
  type KeyboardEvent,
  type PointerEvent,
} from 'react';
import { Volume2, VolumeX } from 'lucide-react';
import { arcadeAudio } from '@/lib/arcadeAudio';
import { usePrefersReducedMotion } from '@/lib/usePrefersReducedMotion';

/**
 * A tiny arcade screen for the submission-progress card and the mascot dialog.
 * The ship auto-fires on its own (and gently picks its own targets), but the
 * pointer or arrow keys hand control to the player. Everything is plain SVG so
 * it stays crisp at any size and inherits the print-poster look of the app.
 */

const VIEW_W = 384;
const VIEW_H = 216;

const GAP_X = 36;
const GAP_Y = 25;
const FORMATION_TOP = 38;
const WAVE_ENTRY_MS = 1200;
const WAVE_BREAK_MS = 1100;
const WAVE_BANNER_MS = 1500;

const SHIP_UNIT = 2.4;
const SHIP_W = 11 * SHIP_UNIT;
const SHIP_H = 7 * SHIP_UNIT;
const SHIP_Y = VIEW_H - SHIP_H - 9;
const SHIP_MIN_X = SHIP_W / 2 + 4;
const SHIP_MAX_X = VIEW_W - SHIP_W / 2 - 4;

const BULLET_SPEED = 320;
const PLAYER_FIRE_BASE = 380;
const PLAYER_FIRE_RAPID = 150;
const POWERUP_MS = 8000;
const START_LIVES = 3;
const MAX_LIVES = 5;
const HI_SCORE_KEY = 'manabi.arcade.hiscore';

const CREAM = 'var(--arcade-ink)';
const ACCENT = 'var(--arcade-accent)';

const ENEMY_A = [
  '..X.....X..',
  '...X...X...',
  '..XXXXXXX..',
  '.XX.XXX.XX.',
  'XXXXXXXXXXX',
  'X.XXXXXXX.X',
  'X.X.....X.X',
  '...XX.XX...',
];

const ENEMY_B = [
  '..X.....X..',
  'X..X...X..X',
  'X.XXXXXXX.X',
  'XXX.XXX.XXX',
  'XXXXXXXXXXX',
  '.XXXXXXXXX.',
  '..X.....X..',
  '.X.......X.',
];

const SCOUT = [
  '.....X.....',
  '....XXX....',
  '...XXXXX...',
  '..XX.X.XX..',
  '.XX..X..XX.',
  'XX...X...XX',
  '.....X.....',
  '....X.X....',
];

const GUNNER = [
  '..X.....X..',
  '..XX...XX..',
  '.XXXXXXXXX.',
  'XXX.XXX.XXX',
  'XXXXXXXXXXX',
  '..XX...XX..',
  '.XX.....XX.',
  '..X.....X..',
];

const TANK = [
  '..X.......X..',
  '.XXX.....XXX.',
  'XXXXXXXXXXXXX',
  'XXX.XXXXX.XXX',
  'XXXXXXXXXXXXX',
  'X.XXXXXXXXX.X',
  'XX.XXXXXXX.XX',
  '.XX.......XX.',
  '..X.......X..',
];

const BOSS = [
  '..XX.........XX..',
  '.XXXX.......XXXX.',
  'XXXXXXXXXXXXXXXXX',
  'XXX.XXXXXXXXX.XXX',
  'XXXXXXXXXXXXXXXXX',
  'XX.XXXXXXXXXXX.XX',
  'XXXXXXXXXXXXXXXXX',
  '.XXXX.XXXXX.XXXX.',
  '..XX...XXX...XX..',
  '.XX.....X.....XX.',
  '..X...........X..',
];

const SHIP_ROWS = [
  '.....X.....',
  '....XXX....',
  '....XOX....',
  '..XXXXXXX..',
  'XXXXXXXXXXX',
  'XX.XXXXX.XX',
  'X...X.X...X',
];

function bitmapPath(rows: string[], unit: number, mark = 'X'): string {
  const parts: string[] = [];
  for (let y = 0; y < rows.length; y += 1) {
    const row = rows[y]!;
    let x = 0;
    while (x < row.length) {
      if (row[x] === mark) {
        let run = 1;
        while (row[x + run] === mark) run += 1;
        const w = (run * unit).toFixed(1);
        parts.push(
          `M${(x * unit).toFixed(1)} ${(y * unit).toFixed(1)}h${w}v${unit.toFixed(1)}h-${w}Z`,
        );
        x += run;
      } else {
        x += 1;
      }
    }
  }
  return parts.join('');
}

function pseudoRandom(seed: number): number {
  const value = Math.sin(seed * 12.9898) * 43758.5453;
  return value - Math.floor(value);
}

const STARS = Array.from({ length: 44 }, (_, index) => ({
  x: 6 + pseudoRandom(index + 1) * (VIEW_W - 12),
  y: pseudoRandom(index + 9.3) * VIEW_H,
  radius: pseudoRandom(index + 3.7) < 0.84 ? 0.7 : 1.3,
  speed: 3 + pseudoRandom(index + 5.1) * 8,
  opacity: 0.16 + pseudoRandom(index + 7.7) * 0.42,
  warm: index % 7 === 0,
}));

type EnemyKind = 'grunt' | 'commander' | 'scout' | 'gunner' | 'tank' | 'boss';
type EnemyFire = 'none' | 'single' | 'aimed' | 'spread';
type PowerKind = 'rapid' | 'spread' | 'shield' | 'life';
type Tone = 'cream' | 'accent';

interface EnemySpec {
  rows: string[];
  unit: number;
  hp: number;
  score: number;
  fire: EnemyFire;
  fireEvery: number;
  sway: number;
  tone: Tone;
  opacity: number;
  path: string;
  width: number;
  height: number;
}

function makeSpec(
  rows: string[],
  unit: number,
  extra: Pick<EnemySpec, 'hp' | 'score' | 'fire' | 'fireEvery' | 'sway' | 'tone' | 'opacity'>,
): EnemySpec {
  return {
    rows,
    unit,
    ...extra,
    path: bitmapPath(rows, unit),
    width: rows[0]!.length * unit,
    height: rows.length * unit,
  };
}

const KIND_SPECS: Record<EnemyKind, EnemySpec> = {
  grunt: makeSpec(ENEMY_A, 1.7, {
    hp: 1,
    score: 10,
    fire: 'none',
    fireEvery: 0,
    sway: 1,
    tone: 'cream',
    opacity: 0.82,
  }),
  commander: makeSpec(ENEMY_B, 1.7, {
    hp: 2,
    score: 30,
    fire: 'single',
    fireEvery: 3000,
    sway: 1.1,
    tone: 'accent',
    opacity: 0.94,
  }),
  scout: makeSpec(SCOUT, 1.6, {
    hp: 1,
    score: 15,
    fire: 'none',
    fireEvery: 0,
    sway: 2.4,
    tone: 'cream',
    opacity: 0.9,
  }),
  gunner: makeSpec(GUNNER, 1.7, {
    hp: 2,
    score: 25,
    fire: 'aimed',
    fireEvery: 2200,
    sway: 0.8,
    tone: 'accent',
    opacity: 0.95,
  }),
  tank: makeSpec(TANK, 1.9, {
    hp: 4,
    score: 50,
    fire: 'spread',
    fireEvery: 2800,
    sway: 0.5,
    tone: 'cream',
    opacity: 0.9,
  }),
  boss: makeSpec(BOSS, 2.8, {
    hp: 40,
    score: 300,
    fire: 'spread',
    fireEvery: 1500,
    sway: 0,
    tone: 'accent',
    opacity: 0.98,
  }),
};

const SHIP_PATH = bitmapPath(SHIP_ROWS, SHIP_UNIT);
const SHIP_COCKPIT_PATH = bitmapPath(SHIP_ROWS, SHIP_UNIT, 'O');

const POWER_LABELS: Record<PowerKind, string> = {
  rapid: 'R',
  spread: '3',
  shield: 'S',
  life: '+',
};

interface Enemy {
  key: string;
  kind: EnemyKind;
  row: number;
  baseX: number;
  baseY: number;
  hp: number;
  maxHp: number;
  phase: number;
  nextFire: number;
  alive: boolean;
  hitUntil: number;
}

interface Bullet {
  id: number;
  x: number;
  y: number;
  vx: number;
  vy: number;
}

interface EnemyBullet {
  id: number;
  x: number;
  y: number;
  vx: number;
  vy: number;
}

interface Spark {
  id: number;
  x: number;
  y: number;
  vx: number;
  vy: number;
  life: number;
  max: number;
  hot: boolean;
}

interface PowerUp {
  id: number;
  x: number;
  y: number;
  vy: number;
  kind: PowerKind;
  phase: number;
}

interface Game {
  time: number;
  enemies: Enemy[];
  bullets: Bullet[];
  enemyBullets: EnemyBullet[];
  sparks: Spark[];
  powerups: PowerUp[];
  score: number;
  hiScore: number;
  wave: number;
  lives: number;
  shield: number;
  shipX: number;
  aimX: number;
  tilt: number;
  lastInput: number;
  lastShot: number;
  nextFire: number;
  nextBullet: number;
  nextEnemyBullet: number;
  nextSpark: number;
  nextPowerup: number;
  waveStart: number;
  waveRestart: number;
  waveBannerUntil: number;
  invulnUntil: number;
  flashUntil: number;
  shakeUntil: number;
  rapidUntil: number;
  spreadUntil: number;
  over: boolean;
}

function loadHiScore(): number {
  if (typeof window === 'undefined') return 0;
  try {
    const value = Number(window.localStorage.getItem(HI_SCORE_KEY));
    return Number.isFinite(value) && value > 0 ? Math.floor(value) : 0;
  } catch {
    return 0;
  }
}

function saveHiScore(score: number): void {
  if (typeof window === 'undefined') return;
  try {
    window.localStorage.setItem(HI_SCORE_KEY, String(Math.floor(score)));
  } catch {
    return;
  }
}

function nowMs(): number {
  return typeof performance === 'undefined' ? Date.now() : performance.now();
}

function pickKind(wave: number, row: number, rows: number, col: number, cols: number): EnemyKind {
  if (wave === 1) return 'grunt';
  if (wave === 2) {
    if (row === 0) return 'commander';
    if (row === 1 && (col === 0 || col === cols - 1)) return 'scout';
    return 'grunt';
  }
  if (row === 0) return 'commander';
  const tankCol = Math.floor((cols - 1) / 2);
  if (wave >= 4 && row === rows - 1 && (col === tankCol || (wave >= 6 && col === tankCol + 1))) {
    return 'tank';
  }
  if (wave >= 3 && row === 1 && (col === 0 || col === cols - 1)) return 'scout';
  if (wave >= 3 && (row + col) % 5 === 0) return 'gunner';
  return 'grunt';
}

function buildWave(wave: number, start: number): Enemy[] {
  if (wave % 5 === 0) {
    const spec = KIND_SPECS.boss;
    const hp = 24 + wave * 2;
    return [
      {
        key: `w${wave}-boss`,
        kind: 'boss',
        row: 0,
        baseX: (VIEW_W - spec.width) / 2,
        baseY: 40,
        hp,
        maxHp: hp,
        phase: 0,
        nextFire: start + 1400,
        alive: true,
        hitUntil: 0,
      },
    ];
  }

  const rows = Math.min(5, 3 + Math.floor((wave - 1) / 3));
  const cols = Math.min(7, 5 + Math.floor((wave - 1) / 3));
  const maxWidth = KIND_SPECS.tank.width;
  const left = (VIEW_W - ((cols - 1) * GAP_X + maxWidth)) / 2;
  const enemies: Enemy[] = [];
  for (let row = 0; row < rows; row += 1) {
    for (let col = 0; col < cols; col += 1) {
      const kind = pickKind(wave, row, rows, col, cols);
      const spec = KIND_SPECS[kind];
      const bonus =
        kind === 'tank'
          ? Math.floor(wave / 2)
          : kind === 'commander' || kind === 'gunner'
            ? Math.floor(wave / 4)
            : 0;
      const hp = spec.hp + bonus;
      enemies.push({
        key: `w${wave}-${row}-${col}`,
        kind,
        row,
        baseX: left + col * GAP_X + (maxWidth - spec.width) / 2,
        baseY: FORMATION_TOP + row * GAP_Y,
        hp,
        maxHp: hp,
        phase: (row * 1.7 + col * 2.3) % (Math.PI * 2),
        nextFire: start + 900 + Math.random() * 2400,
        alive: true,
        hitUntil: 0,
      });
    }
  }
  return enemies;
}

function makeGame(): Game {
  const start = nowMs();
  return {
    time: 0,
    enemies: buildWave(1, start),
    bullets: [],
    enemyBullets: [],
    sparks: [],
    powerups: [],
    score: 0,
    hiScore: loadHiScore(),
    wave: 1,
    lives: START_LIVES,
    shield: 0,
    shipX: VIEW_W / 2,
    aimX: VIEW_W / 2,
    tilt: 0,
    lastInput: Number.NEGATIVE_INFINITY,
    lastShot: -1000,
    nextFire: 0,
    nextBullet: 1,
    nextEnemyBullet: 1,
    nextSpark: 1,
    nextPowerup: 1,
    waveStart: start,
    waveRestart: 0,
    waveBannerUntil: start + WAVE_BANNER_MS,
    invulnUntil: 0,
    flashUntil: 0,
    shakeUntil: 0,
    rapidUntil: 0,
    spreadUntil: 0,
    over: false,
  };
}

function swayAmplitude(wave: number): number {
  return Math.min(34, 11 + wave * 2.2);
}

function enemyPosition(
  enemy: Enemy,
  game: Game,
  now: number,
  skipEntry = false,
): { x: number; y: number } {
  const spec = KIND_SPECS[enemy.kind];
  if (enemy.kind === 'boss') {
    const range = VIEW_W / 2 - spec.width / 2 - 12;
    return {
      x: VIEW_W / 2 - spec.width / 2 + Math.sin(game.time * 0.7) * range,
      y: enemy.baseY + Math.sin(game.time * 1.5) * 5,
    };
  }
  const entry = skipEntry
    ? 1
    : Math.min(1, Math.max(0, (now - game.waveStart) / WAVE_ENTRY_MS));
  const eased = 1 - (1 - entry) ** 3;
  const sway = swayAmplitude(game.wave) * spec.sway;
  const x = enemy.baseX + Math.sin(game.time * (0.7 + game.wave * 0.05) + enemy.phase) * sway;
  const bob =
    enemy.kind === 'scout'
      ? Math.sin(game.time * 2.6 + enemy.phase) * 6
      : Math.sin(game.time * 1.7 + enemy.row * 0.8) * 1.8;
  const targetY = enemy.baseY + bob;
  const y = targetY - (1 - eased) * (targetY + spec.height + 34);
  return { x, y };
}

function nearestTargetX(game: Game, now: number): number {
  let target = VIEW_W / 2;
  let closest = Number.POSITIVE_INFINITY;
  for (const enemy of game.enemies) {
    if (!enemy.alive) continue;
    const spec = KIND_SPECS[enemy.kind];
    const pos = enemyPosition(enemy, game, now);
    const center = pos.x + spec.width / 2;
    const distance = Math.abs(center - game.shipX);
    if (distance < closest) {
      closest = distance;
      target = center;
    }
  }
  return target;
}

function addScore(game: Game, amount: number): void {
  game.score += amount;
  if (game.score > game.hiScore) {
    game.hiScore = game.score;
    saveHiScore(game.hiScore);
  }
}

function spawnSparks(
  game: Game,
  x: number,
  y: number,
  hot: boolean,
  count = hot ? 12 : 7,
): void {
  for (let index = 0; index < count; index += 1) {
    const angle = (Math.PI * 2 * index) / count + Math.random() * 0.5;
    const speed = 28 + Math.random() * 58;
    game.sparks.push({
      id: game.nextSpark++,
      x,
      y,
      vx: Math.cos(angle) * speed,
      vy: Math.sin(angle) * speed,
      life: 0.45,
      max: 0.45,
      hot: hot || index % 3 === 0,
    });
  }
}

function firePlayer(game: Game, now: number): void {
  const spread = now < game.spreadUntil;
  const shots = spread ? [-1, 0, 1] : [0];
  for (const dir of shots) {
    game.bullets.push({
      id: game.nextBullet++,
      x: game.shipX + dir * 3,
      y: SHIP_Y - 2,
      vx: dir * 80,
      vy: -BULLET_SPEED,
    });
  }
  game.lastShot = now;
}

function pushEnemyBullet(
  game: Game,
  x: number,
  y: number,
  vx: number,
  vy: number,
): void {
  game.enemyBullets.push({ id: game.nextEnemyBullet++, x, y, vx, vy });
}

function fireEnemy(game: Game, enemy: Enemy, now: number): void {
  const spec = KIND_SPECS[enemy.kind];
  const pos = enemyPosition(enemy, game, now);
  const cx = pos.x + spec.width / 2;
  const cy = pos.y + spec.height;
  const speed = Math.min(150, 70 + game.wave * 6);

  if (spec.fire === 'single') {
    pushEnemyBullet(game, cx, cy, 0, speed);
    return;
  }

  if (spec.fire === 'aimed') {
    const dx = game.shipX - cx;
    const dy = SHIP_Y - cy;
    const len = Math.hypot(dx, dy) || 1;
    pushEnemyBullet(game, cx, cy, (dx / len) * speed * 0.8, (dy / len) * speed);
    return;
  }

  if (spec.fire === 'spread') {
    const angles = enemy.kind === 'boss' ? [-0.35, 0, 0.35] : [-0.28, 0, 0.28];
    for (const angle of angles) {
      pushEnemyBullet(game, cx, cy, Math.sin(angle) * speed, Math.cos(angle) * speed);
    }
    if (enemy.kind === 'boss') {
      const dx = game.shipX - cx;
      const dy = SHIP_Y - cy;
      const len = Math.hypot(dx, dy) || 1;
      pushEnemyBullet(game, cx, cy, (dx / len) * speed * 0.9, (dy / len) * speed);
    }
  }
}

function pickPowerKind(): PowerKind {
  const roll = Math.random();
  if (roll < 0.36) return 'rapid';
  if (roll < 0.68) return 'spread';
  if (roll < 0.9) return 'shield';
  return 'life';
}

function makePowerUp(game: Game, x: number, y: number, kind: PowerKind): PowerUp {
  return {
    id: game.nextPowerup++,
    x,
    y,
    vy: 42 + Math.random() * 14,
    kind,
    phase: Math.random() * Math.PI * 2,
  };
}

function maybeDrop(game: Game, enemy: Enemy, x: number, y: number): void {
  if (enemy.kind === 'boss') {
    game.powerups.push(makePowerUp(game, x - 8, y, 'life'));
    game.powerups.push(makePowerUp(game, x + 8, y, 'rapid'));
    return;
  }
  const chance =
    enemy.kind === 'tank'
      ? 0.5
      : enemy.kind === 'commander' || enemy.kind === 'gunner'
        ? 0.22
        : 0.06;
  if (Math.random() > chance) return;
  game.powerups.push(makePowerUp(game, x, y, pickPowerKind()));
}

function bulletHitsShip(game: Game, bullet: EnemyBullet): boolean {
  const left = game.shipX - SHIP_W / 2 + 3;
  const right = game.shipX + SHIP_W / 2 - 3;
  const top = SHIP_Y + 2;
  const bottom = SHIP_Y + SHIP_H - 2;
  return (
    bullet.x >= left - 1.5 &&
    bullet.x <= right + 1.5 &&
    bullet.y >= top - 1.5 &&
    bullet.y <= bottom + 1.5
  );
}

function powerUpHitsShip(game: Game, power: PowerUp): boolean {
  return (
    power.x >= game.shipX - SHIP_W / 2 - 4 &&
    power.x <= game.shipX + SHIP_W / 2 + 4 &&
    power.y >= SHIP_Y - 4 &&
    power.y <= SHIP_Y + SHIP_H + 4
  );
}

function applyPowerUp(game: Game, kind: PowerKind, now: number): void {
  if (kind === 'rapid') {
    game.rapidUntil = Math.max(game.rapidUntil, now) + POWERUP_MS;
  } else if (kind === 'spread') {
    game.spreadUntil = Math.max(game.spreadUntil, now) + POWERUP_MS;
  } else if (kind === 'shield') {
    game.shield = Math.min(3, game.shield + 1);
  } else {
    game.lives = Math.min(MAX_LIVES, game.lives + 1);
  }
  arcadeAudio.powerup(kind);
  spawnSparks(game, game.shipX, SHIP_Y, true, 8);
}

function damageShip(game: Game, now: number): void {
  if (game.shield > 0) {
    game.shield -= 1;
    game.invulnUntil = now + 800;
    game.flashUntil = now + 200;
    game.shakeUntil = now + 160;
    arcadeAudio.shield();
    spawnSparks(game, game.shipX, SHIP_Y + SHIP_H / 2, true, 10);
    return;
  }
  game.lives -= 1;
  game.invulnUntil = now + 1600;
  game.flashUntil = now + 320;
  game.shakeUntil = now + 280;
  game.enemyBullets = [];
  spawnSparks(game, game.shipX, SHIP_Y + SHIP_H / 2, true, 18);
  if (game.lives <= 0) {
    game.lives = 0;
    game.over = true;
    saveHiScore(game.hiScore);
    arcadeAudio.gameOver();
  } else {
    arcadeAudio.damage();
  }
}

function step(game: Game, dt: number, now: number): void {
  game.time = now / 1000;

  for (const spark of game.sparks) {
    spark.x += spark.vx * dt;
    spark.y += spark.vy * dt;
    spark.vy += 55 * dt;
    spark.life -= dt;
  }
  game.sparks = game.sparks.filter((spark) => spark.life > 0);

  if (game.over) return;

  const autopilot = now - game.lastInput > 2000;
  const target = autopilot ? nearestTargetX(game, now) : game.aimX;
  const steer = target - game.shipX;
  game.shipX += steer * Math.min(1, dt * 12);
  game.shipX = Math.min(SHIP_MAX_X, Math.max(SHIP_MIN_X, game.shipX));
  game.tilt += (Math.max(-9, Math.min(9, steer * 0.55)) - game.tilt) * Math.min(1, dt * 14);

  const rapid = now < game.rapidUntil;
  const fireEvery = rapid ? PLAYER_FIRE_RAPID : Math.max(180, PLAYER_FIRE_BASE - game.wave * 8);
  if (now >= game.nextFire) {
    firePlayer(game, now);
    arcadeAudio.shoot();
    game.nextFire = now + fireEvery;
  }

  for (const bullet of game.bullets) {
    bullet.x += bullet.vx * dt;
    bullet.y += bullet.vy * dt;
  }
  game.bullets = game.bullets.filter(
    (bullet) => bullet.y > -8 && bullet.x > -12 && bullet.x < VIEW_W + 12,
  );

  for (const bullet of game.enemyBullets) {
    bullet.x += bullet.vx * dt;
    bullet.y += bullet.vy * dt;
  }
  game.enemyBullets = game.enemyBullets.filter(
    (bullet) => bullet.y < VIEW_H + 12 && bullet.x > -12 && bullet.x < VIEW_W + 12,
  );

  const entryDone = now - game.waveStart > WAVE_ENTRY_MS;
  if (entryDone) {
    for (const enemy of game.enemies) {
      if (!enemy.alive) continue;
      const spec = KIND_SPECS[enemy.kind];
      if (spec.fire === 'none' || now < enemy.nextFire) continue;
      fireEnemy(game, enemy, now);
      arcadeAudio.enemyShoot();
      const pace = Math.max(0.45, 1 - game.wave * 0.035);
      enemy.nextFire = now + spec.fireEvery * pace * (0.8 + Math.random() * 0.5);
    }
  }

  const spent = new Set<number>();
  for (const bullet of game.bullets) {
    for (const enemy of game.enemies) {
      if (!enemy.alive) continue;
      const spec = KIND_SPECS[enemy.kind];
      const pos = enemyPosition(enemy, game, now);
      if (
        bullet.x >= pos.x - 1 &&
        bullet.x <= pos.x + spec.width + 1 &&
        bullet.y <= pos.y + spec.height &&
        bullet.y + 8 >= pos.y
      ) {
        spent.add(bullet.id);
        enemy.hp -= 1;
        enemy.hitUntil = now + 90;
        if (enemy.hp <= 0) {
          enemy.alive = false;
          addScore(game, spec.score + (enemy.kind === 'boss' ? game.wave * 20 : 0));
          arcadeAudio.explode(
            enemy.kind === 'boss' ? 'boss' : enemy.kind === 'tank' ? 'heavy' : 'small',
          );
          spawnSparks(
            game,
            pos.x + spec.width / 2,
            pos.y + spec.height / 2,
            enemy.kind === 'boss' || enemy.kind === 'tank',
            enemy.kind === 'boss' ? 22 : 8,
          );
          maybeDrop(game, enemy, pos.x + spec.width / 2, pos.y + spec.height / 2);
          if (enemy.kind === 'boss') {
            game.enemyBullets = [];
            game.flashUntil = now + 420;
            game.shakeUntil = now + 420;
          }
        } else {
          arcadeAudio.hit();
          spawnSparks(game, bullet.x, bullet.y, false, 3);
        }
        break;
      }
    }
  }
  if (spent.size > 0) {
    game.bullets = game.bullets.filter((bullet) => !spent.has(bullet.id));
  }

  if (now >= game.invulnUntil) {
    const hit = game.enemyBullets.find((bullet) => bulletHitsShip(game, bullet));
    if (hit) {
      game.enemyBullets = game.enemyBullets.filter((bullet) => bullet.id !== hit.id);
      damageShip(game, now);
    }
  }

  for (const power of game.powerups) power.y += power.vy * dt;
  const collected = game.powerups.filter((power) => powerUpHitsShip(game, power));
  if (collected.length > 0) {
    for (const power of collected) applyPowerUp(game, power.kind, now);
    game.powerups = game.powerups.filter((power) => !collected.includes(power));
  }
  game.powerups = game.powerups.filter((power) => power.y < VIEW_H + 10);

  if (game.waveRestart === 0 && entryDone && game.enemies.every((enemy) => !enemy.alive)) {
    game.waveRestart = now + WAVE_BREAK_MS;
  } else if (game.waveRestart > 0 && now >= game.waveRestart) {
    game.wave += 1;
    game.waveStart = now;
    game.enemies = buildWave(game.wave, now);
    game.enemyBullets = [];
    game.powerups = [];
    game.waveRestart = 0;
    game.waveBannerUntil = now + WAVE_BANNER_MS;
    addScore(game, 50 + game.wave * 10);
    arcadeAudio.wave(game.wave % 5 === 0);
  }
}

export function SpaceShooter() {
  const reduced = usePrefersReducedMotion();
  const [soundOn, setSoundOn] = useState(() => arcadeAudio.isEnabled());
  const gameRef = useRef<Game | null>(null);
  if (gameRef.current === null) {
    gameRef.current = makeGame();
  }
  const game = gameRef.current;
  const svgRef = useRef<SVGSVGElement>(null);
  const [, bump] = useReducer((revision: number) => revision + 1, 0);

  useEffect(() => {
    if (reduced) return;
    let frame = 0;
    let last = performance.now();
    const loop = (now: number) => {
      const current = gameRef.current;
      const dt = Math.min(0.05, Math.max(0, (now - last) / 1000));
      last = now;
      if (current) step(current, dt, now);
      bump();
      frame = requestAnimationFrame(loop);
    };
    frame = requestAnimationFrame(loop);
    return () => cancelAnimationFrame(frame);
  }, [bump, reduced]);

  function restart(): void {
    gameRef.current = makeGame();
    bump();
  }

  function toggleSound(): void {
    const next = !soundOn;
    setSoundOn(next);
    arcadeAudio.setEnabled(next);
  }

  function viewX(clientX: number): number | null {
    const svg = svgRef.current;
    if (!svg) return null;
    const rect = svg.getBoundingClientRect();
    if (rect.width <= 0) return null;
    const x = ((clientX - rect.left) / rect.width) * VIEW_W;
    return Math.min(SHIP_MAX_X, Math.max(SHIP_MIN_X, x));
  }

  function aim(event: PointerEvent<SVGSVGElement>): void {
    if (reduced || game.over) return;
    const x = viewX(event.clientX);
    if (x === null) return;
    game.aimX = x;
    game.lastInput = performance.now();
  }

  function handlePointerDown(event: PointerEvent<SVGSVGElement>): void {
    if (reduced || game.over) return;
    arcadeAudio.resume();
    aim(event);
    game.nextFire = 0;
  }

  function handleKeyDown(event: KeyboardEvent<SVGSVGElement>): void {
    if (reduced) return;
    arcadeAudio.resume();
    if (game.over) {
      if (event.key === ' ' || event.key === 'Enter' || event.key.toLowerCase() === 'r') {
        restart();
        event.preventDefault();
      }
      return;
    }
    if (event.key === 'ArrowLeft' || event.key === 'ArrowRight') {
      const delta = event.key === 'ArrowLeft' ? -24 : 24;
      game.aimX = Math.min(SHIP_MAX_X, Math.max(SHIP_MIN_X, game.aimX + delta));
      game.lastInput = performance.now();
      event.preventDefault();
    } else if (event.key === ' ' || event.key === 'Enter') {
      game.nextFire = 0;
      game.lastInput = performance.now();
      event.preventDefault();
    }
  }

  const time = reduced ? 0 : game.time;
  const clock = reduced ? 0 : game.time * 1000;
  const tilt = reduced ? 0 : game.tilt;
  const firing = !reduced && clock - game.lastShot < 90;
  const thruster = 0.35 + Math.abs(Math.sin(time * 26)) * 0.65;
  const invulnerable = clock < game.invulnUntil;
  const shipVisible = !invulnerable || Math.floor(time * 14) % 2 === 0;
  const shaking = clock < game.shakeUntil;
  const shakeX = shaking ? Math.sin(time * 90) * 2 : 0;
  const shakeY = shaking ? Math.cos(time * 77) * 1.5 : 0;
  const bannerRemaining = game.waveBannerUntil - clock;
  const showBanner = !reduced && !game.over && bannerRemaining > 0;
  const bannerOpacity = Math.min(1, bannerRemaining / 420);
  const flashing = clock < game.flashUntil;
  const rapid = clock < game.rapidUntil;
  const spread = clock < game.spreadUntil;

  return (
    <div className="flex flex-col gap-1.5">
      <div className="arcade-screen relative overflow-hidden">
        <svg
          ref={svgRef}
          viewBox={`0 0 ${VIEW_W} ${VIEW_H}`}
          className="block w-full touch-pan-y select-none"
          role="application"
          tabIndex={reduced ? -1 : 0}
          aria-label="Space shooter mini-game. Move the ship with the arrow keys or pointer, press space to fire, and dodge enemy shots. Press enter to restart after game over."
          onPointerMove={aim}
          onPointerDown={handlePointerDown}
          onKeyDown={handleKeyDown}
        >
          <defs>
            <radialGradient id="arcade-bg" cx="50%" cy="42%" r="72%">
              <stop offset="0%" stopColor="#191410" />
              <stop offset="58%" stopColor="#0e0b07" />
              <stop offset="100%" stopColor="#070504" />
            </radialGradient>
            <radialGradient id="arcade-thruster" cx="50%" cy="50%" r="50%">
              <stop offset="0%" stopColor={ACCENT} stopOpacity="0.35" />
              <stop offset="100%" stopColor={ACCENT} stopOpacity="0" />
            </radialGradient>
          </defs>

          <rect width={VIEW_W} height={VIEW_H} fill="url(#arcade-bg)" />

          <g transform={`translate(${shakeX.toFixed(2)} ${shakeY.toFixed(2)})`}>
            {STARS.map((star, index) => {
              const y = (((star.y + time * star.speed) % VIEW_H) + VIEW_H) % VIEW_H;
              return (
                <circle
                  key={index}
                  cx={star.x}
                  cy={y}
                  r={star.radius}
                  fill={star.warm ? ACCENT : CREAM}
                  opacity={star.opacity}
                />
              );
            })}

            {game.powerups.map((power) => {
              const x = power.x + Math.sin(time * 3 + power.phase) * 3;
              return (
                <g key={power.id} transform={`translate(${x.toFixed(1)} ${power.y.toFixed(1)})`}>
                  <rect
                    x={-5.5}
                    y={-5.5}
                    width={11}
                    height={11}
                    rx={1.6}
                    transform="rotate(45)"
                    fill={ACCENT}
                    opacity={0.22}
                  />
                  <rect
                    x={-4}
                    y={-4}
                    width={8}
                    height={8}
                    rx={1}
                    transform="rotate(45)"
                    fill={CREAM}
                    opacity={0.9}
                  />
                  <text
                    x={0}
                    y={2.2}
                    textAnchor="middle"
                    fontFamily="monospace"
                    fontSize={5}
                    fontWeight="bold"
                    fill={ACCENT}
                  >
                    {POWER_LABELS[power.kind]}
                  </text>
                </g>
              );
            })}

            {game.enemies.map((enemy) => {
              if (!enemy.alive) return null;
              const spec = KIND_SPECS[enemy.kind];
              const pos = enemyPosition(enemy, game, clock, reduced);
              const hit = clock < enemy.hitUntil;
              const coreScale = 1 + Math.sin(time * 6) * 0.18;
              return (
                <g key={enemy.key} transform={`translate(${pos.x.toFixed(1)} ${pos.y.toFixed(1)})`}>
                  <path
                    d={spec.path}
                    fill={hit ? CREAM : spec.tone === 'accent' ? ACCENT : CREAM}
                    opacity={spec.opacity}
                  />
                  {enemy.kind === 'boss' ? (
                    <circle
                      cx={spec.width / 2}
                      cy={spec.height / 2}
                      r={spec.width * 0.11 * coreScale}
                      fill={CREAM}
                      opacity={0.85}
                    />
                  ) : null}
                  {enemy.maxHp > 1 && enemy.hp < enemy.maxHp ? (
                    <g transform="translate(0 -3.2)">
                      <rect width={spec.width} height={1.4} fill={CREAM} opacity={0.18} />
                      <rect
                        width={spec.width * Math.max(0, enemy.hp / enemy.maxHp)}
                        height={1.4}
                        fill={ACCENT}
                      />
                    </g>
                  ) : null}
                </g>
              );
            })}

            {game.sparks.map((spark) => (
              <rect
                key={spark.id}
                x={spark.x}
                y={spark.y}
                width={2}
                height={2}
                fill={spark.hot ? ACCENT : CREAM}
                opacity={Math.max(0, spark.life / spark.max)}
              />
            ))}

            {game.bullets.map((bullet) => {
              const len = Math.hypot(bullet.vx, bullet.vy) || 1;
              const nx = (bullet.vx / len) * 8;
              const ny = (bullet.vy / len) * 8;
              return (
                <g key={bullet.id}>
                  <line
                    x1={bullet.x - nx}
                    y1={bullet.y - ny}
                    x2={bullet.x}
                    y2={bullet.y}
                    stroke={ACCENT}
                    strokeWidth={2.8}
                    strokeLinecap="round"
                    opacity={0.28}
                  />
                  <line
                    x1={bullet.x - nx}
                    y1={bullet.y - ny}
                    x2={bullet.x}
                    y2={bullet.y}
                    stroke={CREAM}
                    strokeWidth={1.2}
                    strokeLinecap="round"
                  />
                </g>
              );
            })}

            {game.enemyBullets.map((bullet) => (
              <g key={bullet.id}>
                <circle cx={bullet.x} cy={bullet.y} r={3.6} fill={ACCENT} opacity={0.16} />
                <circle cx={bullet.x} cy={bullet.y} r={1.7} fill={ACCENT} />
                <circle cx={bullet.x} cy={bullet.y} r={0.7} fill={CREAM} />
              </g>
            ))}

            {game.shield > 0 ? (
              <circle
                cx={game.shipX}
                cy={SHIP_Y + SHIP_H / 2}
                r={SHIP_W * 0.74}
                fill="none"
                stroke={ACCENT}
                strokeWidth={1.2}
                strokeDasharray="4 3"
                opacity={0.45 + Math.sin(time * 4) * 0.12}
              />
            ) : null}

            <ellipse
              cx={game.shipX}
              cy={SHIP_Y + SHIP_H + 3}
              rx={18}
              ry={4}
              fill="url(#arcade-thruster)"
              opacity={shipVisible ? 1 : 0.4}
            />

            <g
              opacity={shipVisible ? 1 : 0.25}
              transform={`translate(${game.shipX} ${SHIP_Y + SHIP_H / 2}) rotate(${tilt.toFixed(1)}) translate(${-SHIP_W / 2} ${-SHIP_H / 2})`}
            >
              <path d={SHIP_PATH} fill={CREAM} />
              <path d={SHIP_COCKPIT_PATH} fill={ACCENT} />
            </g>

            <g opacity={shipVisible ? 1 : 0.25}>
              <rect
                x={game.shipX - 3}
                y={SHIP_Y + SHIP_H}
                width={6}
                height={1.6 + thruster * 2}
                fill={ACCENT}
                opacity={0.5}
              />
              <rect
                x={game.shipX - 1}
                y={SHIP_Y + SHIP_H}
                width={2}
                height={2 + thruster * 2.4}
                fill={CREAM}
                opacity={0.8}
              />
            </g>

            {firing ? (
              <rect
                x={game.shipX - 1.4}
                y={SHIP_Y - 9}
                width={2.8}
                height={7}
                fill={CREAM}
                opacity={0.9}
              />
            ) : null}
          </g>

          <rect
            x={0.5}
            y={0.5}
            width={VIEW_W - 1}
            height={VIEW_H - 1}
            fill="none"
            stroke={CREAM}
            strokeOpacity={0.08}
          />
        </svg>

        <div aria-hidden="true" className="arcade-scanlines pointer-events-none absolute inset-0" />
        <div aria-hidden="true" className="arcade-vignette pointer-events-none absolute inset-0" />

        <div className="pointer-events-none absolute inset-x-0 top-0 z-10 flex flex-wrap items-start justify-between gap-x-4 gap-y-1 p-2.5 font-mono text-[10px] uppercase leading-none tracking-[0.12em] text-[var(--arcade-ink)] sm:p-3 sm:text-[11px]">
          <div className="flex items-baseline gap-2">
            <span className="opacity-45">Score</span>
            <span className="tabular-nums">{String(game.score).padStart(4, '0')}</span>
            <span className="hidden opacity-45 sm:inline">Hi</span>
            <span className="hidden tabular-nums opacity-70 sm:inline">
              {String(game.hiScore).padStart(4, '0')}
            </span>
          </div>

          <div className="hidden items-center gap-1.5 sm:flex">
            {rapid ? (
              <span
                className="rounded-sm border px-1 py-0.5 text-[9px] text-[var(--arcade-accent)]"
                style={{ borderColor: 'color-mix(in srgb, var(--arcade-accent) 60%, transparent)' }}
              >
                Rapid
              </span>
            ) : null}
            {spread ? (
              <span
                className="rounded-sm border px-1 py-0.5 text-[9px] text-[var(--arcade-accent)]"
                style={{ borderColor: 'color-mix(in srgb, var(--arcade-accent) 60%, transparent)' }}
              >
                Triple
              </span>
            ) : null}
          </div>

          <div className="flex items-center gap-3">
            <span className="flex items-center gap-1" aria-label={`${game.lives} lives`}>
              {Array.from({ length: game.lives }).map((_, index) => (
                <svg
                  key={index}
                  viewBox={`0 0 ${SHIP_W} ${SHIP_H}`}
                  className="h-2.5 w-4"
                  aria-hidden="true"
                >
                  <path d={SHIP_PATH} fill="currentColor" />
                </svg>
              ))}
            </span>
            {game.shield > 0 ? <span className="opacity-70">Shield {game.shield}</span> : null}
            <div className="flex items-baseline gap-2">
              <span className="opacity-45">Wave</span>
              <span className="tabular-nums">{String(game.wave).padStart(2, '0')}</span>
            </div>
          </div>
        </div>

        {showBanner ? (
          <div className="pointer-events-none absolute inset-0 z-10 flex items-center justify-center">
            <span
              className="font-mono text-[clamp(18px,4vw,40px)] font-bold uppercase tracking-[0.3em] text-[var(--arcade-ink)]"
              style={{ opacity: bannerOpacity, textShadow: '0 0 18px var(--arcade-accent)' }}
            >
              Wave {String(game.wave).padStart(2, '0')}
            </span>
          </div>
        ) : null}

        {flashing ? (
          <div
            aria-hidden="true"
            className="pointer-events-none absolute inset-0 z-10 bg-[var(--arcade-accent)]"
            style={{ opacity: 0.16 }}
          />
        ) : null}

        {game.over ? (
          <div className="absolute inset-0 z-20 flex flex-col items-center justify-center gap-2 bg-black/80 px-4 text-center">
            <p className="font-mono text-[10px] uppercase tracking-[0.35em] text-[var(--arcade-accent)]">
              Game over
            </p>
            <p className="font-mono text-3xl font-bold tabular-nums text-[var(--arcade-ink)]">
              {String(game.score).padStart(4, '0')}
            </p>
            <p className="font-mono text-[10px] uppercase tracking-[0.18em] text-[var(--arcade-ink)] opacity-60">
              Best {String(game.hiScore).padStart(4, '0')} · Wave {String(game.wave).padStart(2, '0')}
            </p>
            <button
              type="button"
              onClick={restart}
              className="pointer-events-auto mt-1 rounded-full border border-[var(--arcade-ink)] px-4 py-1.5 font-mono text-[10px] font-bold uppercase tracking-[0.2em] text-[var(--arcade-ink)] hover:bg-white/10 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[var(--arcade-accent)]"
            >
              Play again
            </button>
          </div>
        ) : null}
      </div>
      <div className="flex items-center justify-between gap-3">
        <p className="font-mono text-label uppercase tracking-[0.14em] text-muted">
          {reduced
            ? 'Reduced motion · mini-game paused'
            : 'Move to aim · click or space to fire · dodge the shots'}
        </p>
        <button
          type="button"
          onClick={toggleSound}
          aria-pressed={soundOn}
          aria-label={soundOn ? 'Mute sound effects' : 'Enable sound effects'}
          title={soundOn ? 'Mute sound effects' : 'Enable sound effects'}
          className="press inline-flex size-8 shrink-0 items-center justify-center rounded-full border border-line bg-sheet text-muted transition-colors hover:border-ink/30 hover:text-ink focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
        >
          {soundOn ? (
            <Volume2 aria-hidden size={15} strokeWidth={2.2} />
          ) : (
            <VolumeX aria-hidden size={15} strokeWidth={2.2} />
          )}
        </button>
      </div>
    </div>
  );
}
