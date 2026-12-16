# AGENTS.md

## 项目概述

本项目使用 Python 和 Pygame Zero 开发一款 FC 风格的坦克大战游戏，参考经典游戏《Battle City》。

核心玩法：

* 玩家控制坦克移动和射击。
* 敌方坦克会自动移动并攻击。
* 地图由砖墙、钢墙、草地、水域和基地组成。
* 子弹可以摧毁砖墙和坦克。
* 钢墙无法被摧毁，只能绕行。
* 玩家基地被摧毁或玩家生命耗尽时游戏结束。
* 消灭一局内全部敌方坦克后判定胜利。

## 技术要求

* Python 3.10+
* Pygame Zero
* 不使用 Pygame Zero 以外的第三方依赖，除非任务明确要求。
* 游戏必须通过以下命令启动：

```bash
pgzrun main.py

```

## 项目结构
```text
.
├── main.py                 # Pygame Zero 主入口，当前承载全部游戏逻辑
├── tests/
│   └── test_level.py       # 关卡数据与画布几何校验
├── scripts/                # 一次性资源处理脚本（切图、重命名）
│   ├── extract_sprites.py
│   └── rename_sprites.py
├── images/                 # 图片资源
├── sounds/                 # 音效资源
├── music/                  # 背景音乐
├── fonts/                  # 字体资源
├── requirements.txt
├── pyproject.toml
├── run.bat
└── README.md
```

