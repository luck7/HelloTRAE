# 开发文档

> 面向希望运行、修改、测试或打包本项目的开发者。文档基于当前 `main.py` / `stage_maps.py` 实现；代码变化时请同步更新本文与 `DESIGN.md`、`ROADMAP.md`。

## 1. 前提与目标读者

- 能够使用命令行、创建/激活 Python 虚拟环境、安装依赖。
- 理解 Python 基本语法、函数/类/模块；无需图形或游戏开发经验也能运行，但修改碰撞/渲染需要对应知识。
- 目标：在桌面环境运行游戏；修改地图/道具/平衡；排查启动与输入问题；评估测试/打包工作。

## 2. 环境要求

- Python 3.9 或以上（建议 3.10+）；代码不使用 3.10 专有语法。
- `pip` 可用；支持窗口显示的桌面系统（Windows/macOS/Linux）。
- 依赖：`pgzero>=1.2.1,<2`、`pygame>=2.5,<3`（见 `requirements.txt`）。Pygame Zero 依赖 Pygame，此处仍显式约束便于版本控制。
- 无 GPU/无网络/无数据库要求；建议 60 FPS 显示，因为游戏使用帧计时。
- 可选工具：Git（版本管理）、`ruff`（代码检查，未配置）、`pytest`（测试，目前未使用）。

## 3. 安装与运行

### 3.1 Windows

使用 `run.bat`（最省事）：

```bat
cd /d E:\projects\GitHub\BattleCity
run.bat
```

行为：若 `.venv\Scripts\python.exe` 不存在，则用 `py -3`（否则 `python`）创建虚拟环境；安装 `requirements.txt`；运行 `main.py`。任何步骤失败会提示并 `pause`，返回非零退出码。脚本不会自动升级依赖；需要更新时可手动执行 pip 命令。

手动等价命令：

```bat
cd /d E:\projects\GitHub\BattleCity
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python main.py
```

### 3.2 macOS / Linux

```bash
cd /path/to/BattleCity
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

也可以直接用已安装的 PGZero 运行 `pgzrun main.py`；`main.py` 末尾调用 `pgzrun.go()`，因此 `python main.py` 同样可启动。

### 3.3 路径与素材

- 资产通过 `main.py` 所在目录（`GAME_DIR`）定位，不依赖当前工作目录；但请保持 `images/`、`fonts/` 结构，不要单独移动/重命名文件。
- 启动时加载 `images/sprite.png` 与 `images/screen_title.png`、`screen_demo.png`、`screen_gameover.png`；字体在首次渲染文本时加载。缺文件会导致导入/启动或首帧报错。
- `.venv`、`__pycache__`、构建/分发缓存等已被 `.gitignore` 忽略；注意 `.gitignore` 也忽略 `node_modules/`，但本项目无 Node 依赖（可能是遗留，清理不影响游戏）。

## 4. 项目结构

```text
BattleCity/
├── main.py                 # 入口、常量、资产、Tank/Bullet、游戏逻辑、渲染
├── stage_maps.py           # STAGE_MAPS：第 1 至 30 关 26×26 字符地图
├── requirements.txt        # pgzero / pygame 版本约束
├── run.bat                 # Windows 一键环境/依赖/启动
├── README.md               # 用户说明
├── docs/
│   ├── DESIGN.md           # 设计/玩法/渲染/数据/约束
│   ├── DEVELOPMENT.md      # 本文档
│   └── ROADMAP.md          # 路线图与发布检查
├── images/
│   ├── sprite.png          # 精灵图集
│   ├── screen_title.png    # 标题参考（加载）
│   ├── screen_demo.png     # 演示参考（加载）
│   ├── screen_gameover.png # 结束参考（加载）
│   └── screen_score.png    # 结算参考（未加载，代码绘制）
├── fonts/
│   ├── PressStart2P.ttf    # 像素字体
│   └── OFL.txt
├── music/game_start.mp3    # 未加载
├── sounds/*.wav            # 未加载
├── .gitignore
└── .venv/                  # 本地环境（忽略）
```

没有 `pyproject.toml`、`setup.py`、测试目录、打包配置或代码检查配置；`main.py` 是单模块应用，`stage_maps.py` 只提供数据。

## 5. 代码组织与执行流程

### 5.1 模块结构

`main.py` 概览：

1. 环境/路径：设置 `PYGAME_HIDE_SUPPORT_PROMPT`，计算 `GAME_DIR`，导入 `pygame`、`pgzrun`、`STAGE_MAPS`。
2. 常量：逻辑尺寸 512×480、窗口 1024×960、`S=2`、偏移 `OX/OY=32`、地图 26×26/格 8、`BOARD=208`、`FPS=60`、方向数组、颜色。
3. 资产：加载精灵图集和 3 张参考画面（缩放到 512×480）；定义 `sprite()`、`rect()`、字体缓存、`text()`、`blit()`；构建 `tanks` 字典与瓦片/道具图标。
4. 地图：`make_map(stage)` 优先使用 `STAGE_MAPS`，否则程序化生成。
5. 实体：`Tank`（位置/方向/血/冷却/无敌/等级/动画/闪烁）与 `Bullet`（位置/方向/所属/速度/power）。
6. 全局状态：`state`、`menu`、`stage`、实体列表、`levelmap`、分数/生命/击杀、计时器、道具/冻结/铲车、基地状态、按键上一次状态、最高分等。
7. 输入：`KEYS` 两组按键映射，`down()` 持续按键，`pressed()` 边缘检测。
8. 游戏流程：`new_game()`、`start_stage()`、`make_map()`、碰撞/移动/射击/生成/死亡/击毁/道具激活/子弹更新/主更新。
9. 渲染：`draw_title()`、`draw_score()`、`draw_sidebar()`、`draw_scene()`、`draw()`；最后 `pgzrun.go()`。

### 5.2 关键函数

| 函数/对象 | 职责 |
|---|---|
| `make_map(stage)` | 返回 26×26 的字符地图（列表的列表）；命中 `STAGE_MAPS` 则复制，否则程序化生成 |
| `Tank` | 坦克数据：坐标/方向/血/冷却/换向/无敌/等级/动画/闪烁；`speed` 属性；`box()` 16×16 碰撞盒 |
| `Bullet` | 子弹数据：坐标/方向/所属/速度/power；`box()` 4×4 |
| `new_game(count)` | 设置人数、关卡 1、生命/分数、状态 `play`，调用 `start_stage()` |
| `start_stage()` | 生成地图/清空实体/重置生成与道具/基地/提示；按剩余生命创建玩家（左/右出生点） |
| `cells(r)` | 按 8 单位格遍历碰撞矩形覆盖的格子 |
| `blocked(t,x,y)` | 边界、地形 `B/S/W/E`、其他坦克碰撞判定 |
| `move(t)` | 按方向/速度尝试移动；更新动画帧；阻挡则不移动 |
| `fire(t)` | 检查冷却/同坦子弹上限（1 或 2），生成 `Bullet` 并设置冷却 |
| `spawn_enemy()` | 顶部空位选择/类型序列/装甲/闪烁/添加/设置生成间隔 |
| `explode(x,y)` | 添加 18 帧爆炸特效 |
| `kill_player(t)` | 移除玩家、爆炸、生命 -1；若还有生命则在出生点复活（重置等级） |
| `destroy_enemy(t,owner)` | 移除敌人、剩余 -1、爆炸、按类型得分/击杀/最高分；闪烁敌人掉落道具 |
| `activate(t,kind)` | 应用道具效果（无敌/冻结/铲车/升级/全清/加血） |
| `update_bullets()` | 子弹子步移动、边界/子弹/地形/目标碰撞、销毁/破坏/基地受损 |
| `update()` | 帧计数、状态机、输入、计时、生成、AI、子弹、特效、结束/升关条件 |
| `draw_title()` / `draw_score()` / `draw_sidebar()` / `draw_scene()` | 对应画面/ HUD 绘制 |
| `draw()` | 临时使用 canvas 绘制，缩放到 1024×960 的显示表面 |

### 5.3 更新顺序（`update()`）

1. `tick += 1`；按 `state` 处理 `title`/`demo`/`score`/`over`（这些状态提前返回）。
2. Esc -> 标题；P -> `play`/`pause` 切换；若处于 `pause` 则返回。
3. 阶段提示 120 帧：递减并返回（此期间输入/计时暂停）。
4. 更新冻结/铲车/道具寿命（铲车到期把基地周边 `S` 转回 `B`）。
5. 玩家：无敌/冷却递减；读取方向并转向/移动；射击；拾取道具。
6. 生成：未生成 20 且场上 <4 时递减/触发 `spawn_enemy()`。
7. 敌人：无敌/冷却；冻结则跳过；换向/移动/随机开火。
8. 子弹更新。
9. 特效寿命。
10. 结束/升关：无玩家或基地毁 -> `over`；剩余 0 -> `transition`，150 帧后 -> `score`。

注意：`stage_message` 提前返回会跳过后续计时/更新；这是当前实现的行为，修改时注意不要破坏阶段提示。

### 5.4 渲染顺序（`draw_scene`）

1. 填充灰色背景；标题/演示/结束/结算进入专用绘制并返回（进行中继续）。
2. 战场底色黑；按行/列绘制 `B/S/W/I`（水 2 帧）。
3. 老鹰/基地；基地已毁绘制红色爆炸/断线。
4. 玩家/敌人：按颜色/类型/方向/帧选择精灵；闪烁与无敌圆环；等级决定类型上限。
5. 道具（闪烁条件）。
6. 子弹（白色 4×4 矩形）。
7. 爆炸特效（圆环）。
8. 树（最后绘制，覆盖在坦克/子弹/特效上）。
9. 侧栏（剩余敌人/生命/基地/关卡）。
10. 顶部分数与状态文字（STAGE/PAUSE/GAME OVER/STAGE CLEAR）。

`draw()` 把 `screen.surface` 临时切换为 512×480 的 `canvas`，调用 `draw_scene()` 后还原，并用 `pygame.transform.scale` 缩放到 1024×960（整数/最近邻风格，保留像素边缘）。

### 5.5 坐标与缩放

- 逻辑画布 512×480；窗口 1024×960；`S=2`；`OX/OY=32`；地图 26×26、格 8 单位、`BOARD=208` 单位。
- `blit`/`rect` 使用 `OX + x*S`、`w*S`，即逻辑单位 -> 画布像素；地图格 8 单位 -> 16 画布像素 -> 32 屏幕像素，坦克 16 单位 -> 32 画布像素 -> 64 屏幕像素。
- `text()`、侧栏/顶部 HUD 直接使用画布像素坐标（未乘 `S`），与实体/地形的逻辑坐标空间混用。修改布局时先确认坐标类型，避免位置偏移。
- 字体渲染尺寸为 `size*0.62`，随画布 2 倍缩放；`PressStart2P` 字宽较宽，注释中说明了原因。

## 6. 关卡数据与新增地图

- `stage_maps.py` 定义 `STAGE_MAPS = {1: (26 行字符串, ...), ..., 30: (...)}`。每关 26 行、每行 26 字符；行/列顺序一致。
- 字符：`B` 砖、`S` 钢、`W` 水、`T` 树、`I` 冰、`E` 基地/老鹰、` ` 空地。
- 示例（第 1 关片段）：

  ```text
  '                          ',
  '                          ',
  '  BB  BB  BB  BB  BB  BB  ',
  ...
  '           BEEB           ',
  '           BEEB           ',
  ```

- `make_map(stage)`：若 `stage in STAGE_MAPS`，返回深拷贝（`[list(row) for row in ...]`）；否则调用程序化生成。程序化生成包含基础砖墙、按 `stage % 4` 加入的钢/水/树/冰变体、老鹰与三面墙，以及出生/周围清理。31 关起进入循环变体，并非原版全部 35 关。
- 新增/修改地图步骤：
  1. 复制现有关卡元组或新建 26×26 字符矩阵；保持 26 行/26 列。
  2. 放置 `E` 基地与周边 `B`（可选 `S`），确保出生/通行路径合理；避免把出生点完全封死。
  3. 写入 `STAGE_MAPS`（键 1..30 会覆盖程序化；>30 也会覆盖对应阶段）。
  4. 运行游戏，检查可读性、平衡、基地可破坏/可加固、道具/敌人生成区域。
  5. 建议增加数据校验（行数/列数/允许字符/基地存在/出生可通行），当前无自动校验。
- 地图只影响 `levelmap`；不改代码即可换关卡，但平衡/道具掉落位置等仍需手工调整。

## 7. 资源与资产

- `images/sprite.png`：精灵图集。`sprite()` 按传入坐标/大小切片并用 `S=2` 放大，黑色色键透明。坦克字典按 `p1/p2/enemy/red` 颜色、4 类型、4 方向、2 帧取图；瓦片/老鹰/旗帜/道具图标使用图集内 8×8/16×16 区域。替换图集时需同步坐标/大小，否则会错位。
- `images/screen_title.png`、`screen_demo.png`、`screen_gameover.png`：启动时缩放到 512×480 并显示；标题会覆盖分数行/光标，结束/演示直接显示。
- `images/screen_score.png`：存在但未加载；结算页由 `draw_score()` 程序化绘制。若要使用该图，需修改 `draw_score`/`draw_scene` 并同步文档。
- `fonts/PressStart2P.ttf`：字体，`get_font()` 缓存；`OFL.txt` 保留许可证。
- `music/game_start.mp3`、`sounds/*.wav`：当前未加载/播放。接入音频建议用 `pygame.mixer` 预加载并在事件中播放，设置音量/静音；注意平台音频设备与文件格式，修改后更新 README/DEVELOPMENT。
- 没有资源构建/转换步骤；直接替换文件即可（格式/尺寸兼容性需自行检查）。素材缺失会在启动/首帧报错，建议启动前校验。
- 素材/字体许可：`PressStart2P` 为 SIL OFL 1.1；其他素材与代码许可证需确认后再分发。

## 8. 开发工作流

1. 准备环境：`python -m venv .venv` 并激活，安装 `requirements.txt`（或运行 `run.bat`）。
2. 修改 `main.py`（逻辑/渲染）或 `stage_maps.py`（地图），保持可运行。
3. 语法检查：`python -m py_compile main.py stage_maps.py`。
4. 运行：`python main.py` 或 `run.bat`；进行手动验证（见 9）。
5. 提交：仅加入预期文件；检查 `.venv`/缓存/临时文件未被提交；`.gitignore` 已覆盖常见产物。
- 当前没有 formatter/linter/test runner 配置。代码较紧凑，引号/行长不完全统一；建议保持相邻文件风格，必要时引入 `ruff`（`E/F/W`）与 `pytest`，但不改变现有依赖/行为。
- 没有版本常量/CHANGELOG；用提交/标签和 README/ROADMAP 记录状态。若引入打包，建议增加 `pyproject.toml` 与版本号。
- 调试输出：可临时 `print(state, tick, ...)`，但避免提交调试日志；建议用日志/环境变量或移除前统一清理。

## 9. 测试与手动验证

### 9.1 自动化现状

当前没有测试文件/测试配置。难点：`main.py` 末尾直接调用 `pgzrun.go()`，导入模块会进入/阻塞游戏循环；渲染依赖 Pygame 显示/字体/资产。建议的路径（未实现）：

- 把纯逻辑（地图生成/校验、碰撞、伤害、道具、计分、状态转换）移到可导入模块，或用 `if __name__ == '__main__'`/入口分离保护 `pgzrun.go()`；再用 `pytest` 覆盖。
- 或在测试中 mock `pgzrun.go()`/Pygame 显示/字体/资产，导入模块后调用纯函数；但渲染/事件循环仍需手动或集成测试。
- 适合自动化的示例：地图 26×26/字符合法/基地存在/出生可通行；生成序列与剩余计数；子弹 power/钢墙；道具效果与寿命；升级/子弹上限；结算/升级/游戏结束条件；评分公式。
- 渲染/输入/音频建议保留手动/集成测试；如需无显示环境的导入检查，应先隔离 `pgzrun.go()`，不要期待 dummy 驱动能完成正常游戏循环。

### 9.2 手动测试用例

| 场景 | 操作 | 期望 |
|---|---|---|
| 启动/选择 | 启动；按 1 / 2 / ↑↓+Enter | 进入 1P/2P；标题/演示可返回 |
| 移动/射击 | 1P WASD 移动，J 射击；2P 方向键/右 Ctrl | 按方向移动、转向对齐；射击发射/冷却/上限 |
| 砖墙 | 玩家子弹击中 B | 该格消失/爆炸，可继续前进 |
| 钢墙 | 无星子弹击中 S | 墙不破，子弹消失/爆炸 |
| 钢墙（3 星） | 升到 3 星后击中 S | 墙被破坏 |
| 道具 | 击毁 3/10/17 号闪烁敌人 | 随机道具生成/闪烁/600 帧后消失 |
| 无敌 | 拿头盔后受击 | 无敌/闪烁，期间不死亡 |
| 冻结 | 拿时钟 | 敌人停止行动/射击，玩家可操作 |
| 铲车 | 拿铲车 | 基地周边 B 变 S；到期回 B |
| 升级 | 拿星 | 星 +1；2 星双发；3 星穿钢 |
| 手榴弹 | 拿手榴弹 | 场上所有敌人消灭/计分/可能掉道具 |
| 加血 | 拿坦克 | 生命 +1 |
| 死亡/复活 | 玩家被击中 | 生命 -1、重置等级、在出生点复活；0 生命/双人全死 -> 结束 |
| 基地 | 子弹击中 E/基地 | 基地受损 -> 游戏结束（双人同样） |
| 升关 | 消灭 20 敌 | 清场提示 -> 结算 -> Enter/计时 -> 下一关 |
| 结算/结束 | 等待/Enter | 结算可提前进下一关；结束可提前回标题 |
| 暂停/返回 | P、Esc | 暂停/恢复；Esc 回标题 |
| 演示 | 标题闲置 ~15 秒 | 静态演示；Enter/Esc 回标题 |
| 双人 | 2P 玩一局 | 独立分数/生命；一方死亡不立即结束（另一方存活）；基地毁/全死 -> 结束 |
| 最高分 | 得分突破 20000 | 顶部/结算/标题显示更新；退出后重置 |

- 烟幕检查：启动无控制台错误、窗口正常、60 FPS 左右、所有素材显示、输入响应、无异常卡死。
- 性能：帧计时导致低 FPS 会拉长/缩短游戏节奏；在目标硬件/分辨率下检查帧率与道具/倒计时表现。

## 10. 调试与常见问题

- **启动报错**：优先读控制台 traceback。`ModuleNotFoundError: pgzero/pygame` -> 激活正确 venv 并安装 requirements。`FileNotFoundError: images/sprite.png`/字体 -> 素材缺失/路径/结构错误。
- **黑屏/立即退出**：检查显示设备、依赖版本、资产；尝试 `run.bat` 并阅读错误；不要只看窗口。
- **输入无反应**：点击/聚焦窗口；确认按键映射（1P J/2P 右 Ctrl）；P 暂停状态需再次 P；Esc 仅在进行中/暂停返回标题，结算/结束用 Enter。
- **声音静音**：当前设计无音效；`sounds/`/`music/` 未接入，不是故障。
- **最高分重置**：设计如此（内存/本次运行）。
- **帧率/节奏**：帧计时；低 FPS 会拖慢动画/计时；可考虑固定时间步（Roadmap）。
- **运行脚本**：`run.bat` 失败会停在错误页并返回非零；手动运行可看到更详细 traceback。
- **临时排错**：打印状态/计时/实体位置/碰撞；用临时日志定位，完成后移除或改为受控日志；无需在游戏中保留调试分支。

## 11. 打包与分发（可选，未配置）

- 当前没有打包配置；`run.bat` 是 Windows 启动方式，用户需安装 Python/依赖。
- 若需要 exe/安装器：可评估 PyInstaller（hidden imports 包括 `pgzrun`/`pygame`，打包 `images/`、`fonts/`、音频）。`main.py` 通过 `__file__` 定位资源，frozen 后需处理 `sys._MEIPASS`/资源路径；onedir/onefile 均需在干净环境测试。
- 分发前：确认素材/字体/代码许可；提供运行要求；考虑代码签名/安装程序/更新机制；记录是否包含音频（当前未播放）。
- 不要把 `.venv`/缓存/构建产物提交；分发包应包含运行所需素材与许可证文件。

## 12. 代码质量与文档维护

- 无 lint/typecheck 配置；`py_compile` 仅检查语法。可选 `ruff`、`pytest`、类型提示/格式化，改动前后运行相应命令。
- 代码风格：缩进 4 空格；现有代码较紧凑，注释以解释坐标/图集/状态为主；新增注释应说明“为什么”，而非复述代码。
- 文档同步：
  - 玩法/状态/渲染/数据/偏差变化 -> `DESIGN.md`。
  - 环境/运行/结构/调试/测试/打包变化 -> `DEVELOPMENT.md`。
  - 功能状态/路线/发布检查变化 -> `ROADMAP.md`。
  - 用户可见的运行/操作/限制变化 -> `README.md`。
- 不要在文档中声称已实现未实现的功能（音效、测试、编辑器、持久化、设置等）；以代码/实际运行为准。
- 修改资产/路径/依赖/启动脚本后，更新 `requirements.txt`、README 与本开发文档的相应部分。