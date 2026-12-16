"""结束页点阵数据校验。

与 test_level.py 一样，只解析 main.py 的 AST，避免导入时会启动 pgzero 的
主模块。这里确认 GAME / OVER 的字形结构与 screen_gameover.png 的 7x7 点阵一致。
"""

import ast
from pathlib import Path

MAIN_PY = Path(__file__).resolve().parent.parent / "main.py"


def _literal_assignment(name):
    tree = ast.parse(MAIN_PY.read_text(encoding="utf-8"))
    for node in tree.body:
        if not isinstance(node, ast.Assign):
            continue
        for target in node.targets:
            if isinstance(target, ast.Name) and target.id == name:
                return ast.literal_eval(node.value)
    raise AssertionError(f"main.py 中未找到 {name} 定义")


def test_gameover_glyphs_are_7x7():
    glyphs = _literal_assignment("GAMEOVER_GLYPHS")
    assert set(glyphs) == set("GAMEOVER")
    for char, rows in glyphs.items():
        assert len(rows) == 7, f"字形 {char} 应有 7 行"
        for row in rows:
            assert len(row) == 7, f"字形 {char} 的每行应有 7 列"
            assert set(row) <= {"#", "."}, f"字形 {char} 含非法字符"


def test_gameover_lines_match_reference_layout():
    assert _literal_assignment("GAMEOVER_LINES") == (("GAME", 72), ("OVER", 124))
