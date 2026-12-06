#!/usr/bin/env node
'use strict';

const walking = require('./walking');
const camera = require('./camera');
const { normalizeRoom, walk } = walking;
const { frameRoom } = camera;

const CANONICAL_BEATS = Object.freeze([
  Object.freeze({
    room: '甲',
    position: 0,
    step: 3,
    expectedRoom: '甲',
    expectedPosition: 3,
    expectedLeft: 0,
    expectedRight: 8,
  }),
  Object.freeze({
    room: '甲',
    position: 8,
    step: 3,
    expectedRoom: '乙',
    expectedPosition: 3,
    expectedLeft: 0,
    expectedRight: 8,
  }),
  Object.freeze({
    room: '甲',
    position: 7,
    step: 3,
    expectedRoom: '乙',
    expectedPosition: 2,
    expectedLeft: 0,
    expectedRight: 8,
  }),
  Object.freeze({
    room: '甲',
    position: 9,
    step: 12,
    expectedRoom: '甲',
    expectedPosition: 6,
    expectedLeft: 2,
    expectedRight: 10,
  }),
  Object.freeze({
    room: '乙',
    position: 6,
    step: 3,
    expectedRoom: '甲',
    expectedPosition: 2,
    expectedLeft: 0,
    expectedRight: 8,
  }),
]);

function playBeat(room, position, step) {
  const startRoom = normalizeRoom(room);
  // The entire beat, including chained door relays, finishes before camera.
  const movement = walk(startRoom, position, step);
  const camera = frameRoom(movement.room, movement.position);
  return {
    startRoom,
    startPosition: position,
    step,
    movement,
    camera,
    finalRoom: movement.room,
    finalPosition: movement.position,
  };
}

function outcomeToJson(outcome) {
  return {
    start: {
      room: outcome.startRoom,
      position: outcome.startPosition,
      step: outcome.step,
    },
    person: {
      room: outcome.finalRoom,
      position: outcome.finalPosition,
    },
    camera: {
      room: outcome.camera.room,
      left: outcome.camera.left,
      right: outcome.camera.right,
      exitPosition: outcome.camera.exitPosition,
    },
    crossings: outcome.movement.crossings,
  };
}

function printCrossingTrace(outcome, indent = '  ') {
  outcome.movement.crossings.forEach((crossing, index) => {
    console.log(
      `${indent}过门 ${index + 1}：在${crossing.sourceRoom}房走 ` +
        `${crossing.distanceToExit} 步到出口 ${crossing.exitPosition}；` +
        `进入${crossing.destinationRoom}房落点 ${crossing.landingPosition}，` +
        `还需从落点继续走 ${crossing.carriedDistance}`,
    );
  });
}

function printOutcome(outcome, { verbose = false } = {}) {
  console.log(
    `起点：${outcome.startRoom}房 ${outcome.startPosition}，本拍步长 ${outcome.step}`,
  );
  if (verbose) {
    printCrossingTrace(outcome);
  }
  console.log(`人落定：${outcome.finalRoom}房 ${outcome.finalPosition}`);
  console.log(
    `镜头：${outcome.camera.room}房，左缘 ${outcome.camera.left}，右缘 ${outcome.camera.right}`,
  );
}

function checkCanonical({ verbose = false, asJson = false } = {}) {
  const outcomes = [];
  const failures = [];

  CANONICAL_BEATS.forEach((beat, index) => {
    const outcome = playBeat(beat.room, beat.position, beat.step);
    outcomes.push(outcome);
    const actual = [
      outcome.finalRoom,
      outcome.finalPosition,
      outcome.camera.left,
      outcome.camera.right,
    ];
    const expected = [
      beat.expectedRoom,
      beat.expectedPosition,
      beat.expectedLeft,
      beat.expectedRight,
    ];

    if (asJson) {
      return;
    }

    console.log(
      `拍 ${index + 1}：从${beat.room}房 ${beat.position} 走 ${beat.step}`,
    );
    if (verbose || index === 3) {
      printCrossingTrace(outcome);
    }
    console.log(
      `  人停在 ${outcome.finalRoom}房 ${outcome.finalPosition}；` +
        `镜头左缘 ${outcome.camera.left}、右缘 ${outcome.camera.right}`,
    );

    if (actual.some((value, i) => value !== expected[i])) {
      failures.push(
        `拍 ${index + 1} 失败：实际 [${actual.join(', ')}]，期望 [${expected.join(', ')}]`,
      );
      console.log(`  ❌ 期望 [${expected.join(', ')}]`);
    } else {
      console.log('  ✓ 符合指定结果');
    }
  });

  if (asJson) {
    console.log(JSON.stringify(outcomes.map(outcomeToJson), null, 2));
    return 0;
  }

  if (failures.length > 0) {
    failures.forEach((failure) => console.error(failure));
    return 1;
  }

  console.log('\n5 个指定拍点全部通过。');
  return 0;
}

function parseArgs(argv) {
  const flags = new Set();
  const positional = [];
  for (const arg of argv) {
    if (arg === '--check' || arg === '--json' || arg === '--verbose' || arg === '-v') {
      flags.add(arg);
    } else {
      positional.push(arg);
    }
  }
  return { flags, positional };
}

function main(argv = process.argv.slice(2)) {
  const { flags, positional } = parseArgs(argv);
  const asJson = flags.has('--json');
  const verbose = flags.has('--verbose') || flags.has('-v');

  if (flags.has('--check') || positional.length === 0) {
    return checkCanonical({ verbose, asJson });
  }

  if (positional.length < 3) {
    console.error(
      '自定义拍需要同时提供 room、position 和 step，例如：node index.js 甲 9 12',
    );
    return 2;
  }

  const [room, positionText, stepText] = positional;
  const position = Number(positionText);
  const step = Number(stepText);
  if (!Number.isInteger(position) || !Number.isInteger(step)) {
    console.error('position 和 step 必须是整数');
    return 2;
  }

  const outcome = playBeat(room, position, step);
  if (asJson) {
    console.log(JSON.stringify(outcomeToJson(outcome), null, 2));
  } else {
    printOutcome(outcome, { verbose });
  }
  return 0;
}

if (require.main === module) {
  try {
    process.exitCode = main(process.argv.slice(2));
  } catch (error) {
    console.error(error.message);
    process.exitCode = 1;
  }
}

module.exports = {
  ...walking,
  ...camera,
  CANONICAL_BEATS,
  checkCanonical,
  main,
  outcomeToJson,
  playBeat,
  solveBeat: playBeat,
};
