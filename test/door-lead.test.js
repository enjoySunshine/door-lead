'use strict';

const assert = require('node:assert/strict');
const test = require('node:test');
const { execFileSync } = require('node:child_process');
const path = require('node:path');

const { walk } = require('../walking');
const { Camera, frameRoom } = require('../camera');
const { CANONICAL_BEATS, main, playBeat } = require('../index');

test('all five written beats produce the specified person and camera edges', () => {
  for (const beat of CANONICAL_BEATS) {
    const outcome = playBeat(beat.room, beat.position, beat.step);
    assert.equal(outcome.finalRoom, beat.expectedRoom, `final room for ${beat.name ?? beat.room}`);
    assert.equal(outcome.finalPosition, beat.expectedPosition);
    assert.equal(outcome.camera.left, beat.expectedLeft);
    assert.equal(outcome.camera.right, beat.expectedRight);
  }
});

test('the Jia 9 + 12 trial relays through both doors in one beat', () => {
  const result = walk('甲', 9, 12);

  assert.equal(result.room, '甲');
  assert.equal(result.position, 6);
  assert.deepEqual(result.crossings, [
    {
      sourceRoom: '甲',
      exitPosition: 10,
      destinationRoom: '乙',
      landingPosition: 2,
      distanceToExit: 1,
      carriedDistance: 11,
    },
    {
      sourceRoom: '乙',
      exitPosition: 8,
      destinationRoom: '甲',
      landingPosition: 1,
      distanceToExit: 6,
      carriedDistance: 5,
    },
  ]);

  const frame = frameRoom(result.room, result.position);
  assert.deepEqual(
    { left: frame.left, right: frame.right },
    { left: 2, right: 10 },
  );
});

test('exact exit contact lands at the destination with zero carried distance', () => {
  const result = walk('甲', 7, 3);
  assert.equal(result.room, '乙');
  assert.equal(result.position, 2);
  assert.equal(result.crossings.length, 1);
  assert.equal(result.crossings[0].carriedDistance, 0);

  const frame = frameRoom(result.room, result.position);
  assert.deepEqual(
    { left: frame.left, right: frame.right },
    { left: 0, right: 8 },
  );
});

test('a short beat stays in the starting room and clamps the left edge at zero', () => {
  const result = walk('甲', 0, 3);
  assert.equal(result.room, '甲');
  assert.equal(result.position, 3);
  assert.deepEqual(result.crossings, []);

  const frame = frameRoom(result.room, result.position);
  assert.deepEqual(
    { left: frame.left, right: frame.right },
    { left: 0, right: 8 },
  );
});

test('extra distance after one crossing continues from the landing', () => {
  const jia = walk('甲', 8, 3);
  assert.equal(jia.room, '乙');
  assert.equal(jia.position, 3);
  assert.equal(jia.crossings[0].carriedDistance, 1);

  const yi = walk('乙', 6, 3);
  assert.equal(yi.room, '甲');
  assert.equal(yi.position, 2);
  assert.equal(yi.crossings[0].carriedDistance, 1);
});

test('camera formula clamps both edges according to the settled room exit', () => {
  assert.deepEqual(frameRoom('甲', 0), {
    room: '甲',
    position: 0,
    left: 0,
    right: 8,
    exitPosition: 10,
  });
  assert.equal(frameRoom('甲', 6).left, 2);
  assert.equal(frameRoom('甲', 6).right, 10);
  assert.equal(frameRoom('甲', 9).left, 5);
  assert.equal(frameRoom('甲', 9).right, 10);
  assert.equal(frameRoom('乙', 1).left, 0);
  assert.equal(frameRoom('乙', 1).right, 8);
  assert.equal(frameRoom('乙', 7).left, 3);
  assert.equal(frameRoom('乙', 7).right, 8);
});

test('Camera keeps only the latest settled frame', () => {
  const camera = new Camera();
  const first = camera.capture('甲', 0);
  const second = camera.capture('甲', 6);

  assert.equal(first.left, 0);
  assert.equal(first.right, 8);
  assert.equal(second.left, 2);
  assert.equal(second.right, 10);
  assert.equal(camera.currentFrame, second);
});

test('one beat can chain three door crossings', () => {
  const result = walk('甲', 0, 26);
  assert.equal(result.room, '乙');
  assert.equal(result.position, 3);
  assert.equal(result.crossings.length, 3);
  assert.deepEqual(
    result.crossings.map((crossing) => crossing.carriedDistance),
    [16, 10, 1],
  );
});

test('room aliases and invalid input are handled', () => {
  assert.equal(walk('A', 9, 12).room, '甲');
  assert.equal(walk('B', 6, 3).room, '甲');
  assert.equal(walk('甲', 0, 0).position, 0);

  assert.throws(() => walk('丙', 0, 1), /未知房间/);
  assert.throws(() => walk('甲', -1, 1), /负数/);
  assert.throws(() => walk('甲', 0, -1), /负数/);
  assert.throws(() => walk('甲', 1.5, 1), /整数/);
  assert.throws(() => walk('甲', 0, true), /整数/);
  assert.throws(() => frameRoom('甲', 11), /越过房间出口/);
});

test('canonical CLI check and JSON command work end to end', () => {
  const rootIndex = path.resolve(__dirname, '..', 'index.js');

  const checkOutput = execFileSync(process.execPath, [rootIndex, '--check'], {
    encoding: 'utf8',
  });
  assert.match(checkOutput, /5 个指定拍点全部通过/);

  const jsonOutput = execFileSync(
    process.execPath,
    [rootIndex, '甲', '9', '12', '--json'],
    { encoding: 'utf8' },
  );
  const payload = JSON.parse(jsonOutput);
  assert.deepEqual(payload.person, { room: '甲', position: 6 });
  assert.deepEqual(payload.camera, {
    room: '甲',
    left: 2,
    right: 10,
    exitPosition: 10,
  });
  assert.equal(payload.crossings.length, 2);

  assert.equal(main(['--check']), 0);
});
