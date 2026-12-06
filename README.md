# door-lead

按“一拍”结算的房门接力与镜头取景模拟器。走路和镜头分别放在两个顶层目录中，且两个目录同时提供零依赖的 Node/CommonJS 实现与 Python 实现。

## 目录与职责

- [`walking/`](walking/)：只负责把本拍步长走完。处理踩出口、越过出口、同一拍内跨房接力。
  - Node：[`walking/index.js`](walking/index.js) 导出 `walk(room, position, step)`、`takeBeat(...)`、`ROOMS`、`normalizeRoom`。
  - Python：[`walking/__init__.py`](walking/__init__.py) 导出同名概念的 `walk(...)`、`take_beat(...)`。
- [`camera/`](camera/)：只接收走路模块落定后的房间和坐标，按该房间出口计算镜头左右缘。
  - Node：[`camera/index.js`](camera/index.js) 导出 `frameRoom(room, position)`、`framePosition(...)`、`Camera`。
  - Python：[`camera/__init__.py`](camera/__init__.py) 导出 `frame_room(...)`、`frame_position(...)`、`Camera`。
- [`index.js`](index.js)：Node 编排入口与 CLI，保证“先走完整拍，再取景”。
- [`play.py`](play.py)：Python 编排入口与 CLI。
- [`test/door-lead.test.js`](test/door-lead.test.js)：Node `node:test` 回归测试。
- [`tests/test_door_lead.py`](tests/test_door_lead.py)：Python `unittest` 回归测试。

## 房间规则

| 房间 | 右缘出口 | 踩上/越过出口后的落点 |
| --- | --- | --- |
| 甲房 | `10` | 乙房 `2` |
| 乙房 | `8` | 甲房 `1` |

结算顺序：

1. 从写出的房间和位置重新站好，向右走本拍给出的步长。
2. 步长小于到出口的距离：停在本房。
3. 步长恰好等于到出口的距离：踩在出口上，多出距离为 `0`，人出现在落点。
4. 步长大于到出口的距离：先消耗到出口的距离；多出的距离从下一间落点继续向右走。
5. 同一拍内可连续过门，直到剩余距离在某间房内走完或恰好踩上出口。
6. 整拍落定后，镜头才按最终房间重算：

```text
左缘 = max(0, 落点 - 4)
右缘 = min(左缘 + 8, 本房出口)
```

## Node 运行与测试

```bash
npm test
npm run check
node index.js 甲 9 12 --verbose
node index.js 甲 9 12 --json
```

也可以直接调用两个目录的模块：

```bash
node -e "const {walk}=require('./walking'); console.log(walk('甲',9,12))"
node -e "const {frameRoom}=require('./camera'); console.log(frameRoom('甲',6))"
```

## Python 运行与测试

```bash
python3 play.py --check
python3 play.py 甲 9 12 --verbose
python3 -m unittest discover -s tests -v
```

## 指定结果

| 起步 | 最终人物 | 镜头左缘 | 镜头右缘 |
| --- | --- | ---: | ---: |
| 甲房 `0` 走 `3` | 甲房 `3` | `0` | `8` |
| 甲房 `8` 走 `3` | 乙房 `3` | `0` | `8` |
| 甲房 `7` 走 `3` | 乙房 `2` | `0` | `8` |
| 甲房 `9` 走 `12` | 甲房 `6` | `2` | `10` |
| 乙房 `6` 走 `3` | 甲房 `2` | `0` | `8` |

主试玩链路 `甲房 9 走 12`：

1. 从 `9` 走 `1` 步越过甲房出口 `10`，多出的 `11` 从乙房落点 `2` 继续。
2. 从乙房 `2` 走 `6` 步越过乙房出口 `8`，多出的 `5` 从甲房落点 `1` 继续。
3. 再走 `5` 步停在甲房 `6`。
4. 镜头左缘为 `6 - 4 = 2`；原始右缘为 `2 + 8 = 10`，正好被甲房出口 `10` 挡住，所以右缘为 `10`。
