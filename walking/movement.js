'use strict';

const { ROOMS, normalizeRoom } = require('./rooms');

function nonNegativeInteger(value, fieldName) {
  if (typeof value !== 'number' || !Number.isInteger(value)) {
    throw new TypeError(`${fieldName} 必须是整数`);
  }
  if (value < 0) {
    throw new RangeError(`${fieldName} 不能为负数`);
  }
  return value;
}

/**
 * Resolve one complete rightward beat.
 *
 * The beat is restarted from the explicitly supplied room and position. When
 * an exit is crossed, the distance to the exit is consumed and the remaining
 * distance continues from the destination landing in the same beat.
 *
 * @param {string} room Starting room: '甲'/'乙' (or A/B).
 * @param {number} position Starting coordinate.
 * @param {number} stepLength Step length for this beat.
 * @returns {{
 *   room: string,
 *   position: number,
 *   requestedStep: number,
 *   crossings: Array<object>
 * }}
 */
function walk(room, position, stepLength) {
  const startRoom = normalizeRoom(room);
  const startPosition = nonNegativeInteger(position, 'position');
  const step = nonNegativeInteger(stepLength, 'stepLength');

  let currentRoom = startRoom;
  let currentPosition = startPosition;
  let remaining = step;
  const crossings = [];

  while (true) {
    const roomSpec = ROOMS[currentRoom];
    const exitPosition = roomSpec.exitPosition;

    if (currentPosition >= exitPosition) {
      throw new RangeError(
        `${currentRoom}房的起步位置 ${currentPosition} 必须位于出口 ${exitPosition} 左侧`,
      );
    }

    const distanceToExit = exitPosition - currentPosition;

    if (remaining < distanceToExit) {
      return {
        room: currentRoom,
        position: currentPosition + remaining,
        requestedStep: step,
        crossings,
      };
    }

    // Exact contact has carriedDistance === 0 and ends at the landing.
    const carriedDistance = remaining - distanceToExit;
    crossings.push({
      sourceRoom: currentRoom,
      exitPosition,
      destinationRoom: roomSpec.destinationRoom,
      landingPosition: roomSpec.landingPosition,
      distanceToExit,
      carriedDistance,
    });

    currentRoom = roomSpec.destinationRoom;
    currentPosition = roomSpec.landingPosition;
    remaining = carriedDistance;

    if (remaining === 0) {
      return {
        room: currentRoom,
        position: currentPosition,
        requestedStep: step,
        crossings,
      };
    }
  }
}

function takeBeat(room, position, stepLength) {
  return walk(room, position, stepLength);
}

module.exports = {
  walk,
  takeBeat,
};
