# 为什么配方要补 9

先把 x² 和 6x 看成一个方块与一条长条。把长条拆成面积都是 3x 的两块，一块原位保留，另一块转九十度再平移到上方。右上角缺少边长为 3 的正方形。补上 9，外框的边长变成 x+3。原面积等于外框面积减去这次新增的 9。

图示取 x>0，实际画出的长度共用一个比例。恒等式可通过展开验证，对所有实数成立。画面、公式和声音的顺序可在复审页的关键画面里核对。

在技能目录运行。示例附有剪辑后的本地合成普通话配音，公式需要 LaTeX 和 dvisvgm。

~~~shell
python scripts/produce.py examples/complete-square/scene.py:CompleteSquare --plan examples/complete-square/plan.json --engine recordings --recordings examples/complete-square/voice --quality h --output out/CompleteSquare.mp4 --captions separate --review --strict
~~~
