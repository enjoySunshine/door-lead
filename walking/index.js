'use strict';

const rooms = require('./rooms');
const movement = require('./movement');

module.exports = {
  ...rooms,
  ...movement,
};
