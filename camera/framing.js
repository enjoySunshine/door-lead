'use strict';

const CAMERA_ROOM_EXITS = Object.freeze({
  甲: 10,
  A: 10,
  a: 10,
  乙: 8,
  B: 8,
  b: 8,
});

const DEFAULT_LEFT_MARGIN = 4;
const DEFAULT_VIEW_WIDTH = 8;

function positiveInteger(value, fieldName) {
  if (typeof value !== 'number' || !Number.isInteger(value)) {
    throw new TypeError(`${fieldName} 必须是整数`);
  }
  if (value <= 0) {
    throw new RangeError(`${fieldName} 必须为正数`);
  }
  return value;
}

function framePosition(position, options = {}) {
  if (typeof position !== 'number' || !Number.isInteger(position)) {
    throw new TypeError('position 必须是整数');
  }
  if (position < 0) {
    throw new RangeError('position 不能为负数');
  }

  const exitPosition = positiveInteger(
    options.exitPosition,
    'exitPosition',
  );
  const leftMargin = positiveInteger(
    options.leftMargin ?? DEFAULT_LEFT_MARGIN,
    'leftMargin',
  );
  const viewWidth = positiveInteger(
    options.viewWidth ?? DEFAULT_VIEW_WIDTH,
    'viewWidth',
  );

  if (position > exitPosition) {
    throw new RangeError(
      `落点 ${position} 已越过房间出口 ${exitPosition}；镜头只应在走路模块落定后取景`,
    );
  }

  const left = Math.max(0, position - leftMargin);
  const right = Math.min(left + viewWidth, exitPosition);

  return {
    room: '',
    position,
    left,
    right,
    exitPosition,
  };
}

function normalizeCameraRoom(room) {
  if (typeof room !== 'string') {
    throw new TypeError("房间必须是 '甲' 或 '乙' 字符串");
  }
  const key = room.trim();
  if (key === '甲' || key === 'A' || key === 'a') {
    return '甲';
  }
  if (key === '乙' || key === 'B' || key === 'b') {
    return '乙';
  }
  throw new Error(`未知房间 ${JSON.stringify(room)}；只支持 '甲'/'乙'（别名 A/B）`);
}

function frameRoom(room, position) {
  const roomId = normalizeCameraRoom(room);
  const frame = framePosition(position, {
    exitPosition: CAMERA_ROOM_EXITS[roomId],
  });
  return { ...frame, room: roomId };
}

class Camera {
  constructor(options = {}) {
    this.leftMargin = options.leftMargin ?? DEFAULT_LEFT_MARGIN;
    this.viewWidth = options.viewWidth ?? DEFAULT_VIEW_WIDTH;
    this.currentFrame = null;
  }

  capture(room, position) {
    const roomId = normalizeCameraRoom(room);
    this.currentFrame = framePosition(position, {
      exitPosition: CAMERA_ROOM_EXITS[roomId],
      leftMargin: this.leftMargin,
      viewWidth: this.viewWidth,
    });
    this.currentFrame.room = roomId;
    return this.currentFrame;
  }

  lookAt(room, position) {
    return this.capture(room, position);
  }
}

module.exports = {
  CAMERA_ROOM_EXITS,
  DEFAULT_LEFT_MARGIN,
  DEFAULT_VIEW_WIDTH,
  Camera,
  framePosition,
  frameRoom,
  normalizeCameraRoom,
};
