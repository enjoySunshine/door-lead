'use strict';

const JIA = '甲';
const YI = '乙';

const ROOM_ALIASES = Object.freeze({
  [JIA]: JIA,
  jia: JIA,
  Jia: JIA,
  JIA: JIA,
  a: JIA,
  A: JIA,
  [YI]: YI,
  yi: YI,
  Yi: YI,
  YI: YI,
  b: YI,
  B: YI,
});

const ROOMS = Object.freeze({
  [JIA]: Object.freeze({
    roomId: JIA,
    exitPosition: 10,
    destinationRoom: YI,
    landingPosition: 2,
  }),
  [YI]: Object.freeze({
    roomId: YI,
    exitPosition: 8,
    destinationRoom: JIA,
    landingPosition: 1,
  }),
});

function normalizeRoom(room) {
  if (typeof room !== 'string') {
    throw new TypeError("房间必须是 '甲' 或 '乙' 字符串");
  }
  const key = room.trim();
  const normalized = ROOM_ALIASES[key];
  if (!normalized) {
    throw new Error(`未知房间 ${JSON.stringify(room)}；只支持 '甲'/'乙'（别名 A/B）`);
  }
  return normalized;
}

module.exports = {
  JIA,
  YI,
  ROOM_ALIASES,
  ROOMS,
  normalizeRoom,
};
