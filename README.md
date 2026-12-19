# Battle City - FC坦克大战复刻版

经典FC坦克大战游戏的Pygame Zero复刻版。

## 游戏特性

- ✅ 玩家坦克操控（WASD / 方向键移动，空格射击）
- ✅ 敌方坦克AI（随机换向、遇阻规避、自动射击）
- ✅ 砖墙、钢墙、草地、水地形
- ✅ 基地保护机制
- ✅ 子弹与坦克碰撞检测
- ✅ 子弹碰撞抵消（玩家子弹与敌方子弹互相抵消）
- ✅ 爆炸效果
- ✅ 转向时对齐 32px 网格，保证走直走道
- ✅ 玩家同屏 1 发子弹，敌方每辆坦克 1 发
- ✅ 计分系统与生命系统
- ✅ 程序化绘制的 FC 风格结束页（砖纹取自 `sprite_sheet.png`，字形仿 `screen_gameover.png`）

## 操作说明

| 按键 | 功能 |
|------|------|
| W / ↑ | 向上移动 |
| S / ↓ | 向下移动 |
| A / ← | 向左移动 |
| D / → | 向右移动 |
| 空格 | 射击 |
| Enter | 开始游戏 / 重新开始 |
| P | 暂停/继续 |
| Esc | 返回主菜单 |

## 游戏规则

1. 保护基地不被敌人摧毁
2. 消灭全部 20 辆敌方坦克即胜利
3. 玩家有 3 条生命，耗尽即游戏结束

## 运行方式

### 开发与运行

```bash
# 创建虚拟环境
python -m virtualenv .venv --no-download --no-seed

# 激活虚拟环境（Windows）
.venv\Scripts\activate

# 安装依赖
pip install pgzero

# 运行游戏
pgzrun main.py
```

### 使用pytest运行测试

```bash
# 安装测试依赖
pip install pytest

# 运行测试
pytest
```

## 技术栈

- Python 3.10+
- Pygame Zero 1.2+（pygame 为其运行时依赖）
- pytest（仅测试用）

## 文件结构

```
BattleCity/
├── main.py              # 游戏主文件（包含全部逻辑）
├── tests/               # 测试
│   ├── test_level.py    # 关卡数据与画布几何校验
│   └── test_gameover.py # 结束页点阵结构校验
├── scripts/             # 一次性资源处理脚本（切图、重命名）
├── images/              # 游戏资源图片
│   ├── tank_player_*.png    # 玩家坦克（四个方向）
│   ├── tank_basic_*.png     # 敌方坦克（四个方向）
│   ├── bullet_*.png         # 子弹（四个方向）
│   ├── tile_brick.png       # 砖墙
│   ├── tile_steel.png       # 钢墙
│   ├── tile_grass.png       # 草地
│   ├── tile_water.png       # 水
│   ├── base.png             # 基地
│   ├── base_destroyed.png   # 被摧毁的基地
│   └── explosion.png        # 爆炸
├── sounds/              # 音效（射击、爆炸、道具等）
├── music/               # 背景音乐
├── fonts/               # 字体资源
├── requirements.txt
├── pyproject.toml
└── run.bat              # Windows 启动脚本
```

## 游戏界面

游戏界面包含：
- 416x416像素的战场画布
- 96px 侧边栏，显示当前分数、最高分、剩余敌军和生命数
- 结束页按 `screen_gameover.png` 的点阵布局，用 `sprite_sheet.png` 的砖块纹理程序化拼出 `GAME / OVER`，不使用整张截图贴片

## 开发说明

游戏所有逻辑都在 `main.py` 文件中，使用Pygame Zero框架开发。

### 关键常量

- `TILE_SIZE = 32` - 地图格子大小（像素）
- `GRID_W = 13` / `GRID_H = 13` - 地图宽高（格子数）
- `BULLET_SIZE = 16` - 子弹大小
- `TANK_SPEED = 2` - 坦克每帧移动像素
- `BULLET_SPEED = 4` - 子弹每帧移动像素
- `PLAYER_LIVES = 3` - 玩家生命数
- `TOTAL_ENEMIES = 20` - 每局敌方坦克总数
- `MAX_ENEMIES_ON_SCREEN = 4` - 同屏敌方坦克上限

### 游戏状态

- `menu` - 菜单界面
- `playing` - 游戏进行中
- `paused` - 暂停
- `game_over` - 游戏结束
- `win` - 消灭全部敌军后胜利

## 历史版本

- 初始版本：HTML5 Canvas实现
- v2.0：迁移到Pygame Zero框架

## 许可证

MIT License

## 相关文档

- [DESIGN.md](docs/DESIGN.md)
- [DEVELOPMENT.md](docs/DEVELOPMENT.md)
- [ROADMAP.md](docs/ROADMAP.md)