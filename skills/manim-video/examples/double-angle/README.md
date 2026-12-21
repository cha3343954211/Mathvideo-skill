# 二倍角例 5

已知 sin(2α)=5/13 且 π/4<α<π/2，求 sin(4α)、cos(4α)、tan(4α)。

先用只含正弦的倍角式得到 cos(4α)=119/169。求正弦前，才把角度范围乘二。由于 π/2<2α<π，开方要带负号，cos(2α)=−12/13。最后得到 sin(4α)=−120/169、tan(4α)=−120/119。

同一段演算沿等号往下写。条件先留在上方。定负号时把角度范围移到演算区，标出乘二，读出第二象限后在下一行写下符号。换到定符号时收起余弦算式，算商时把两个结果放回同一页。示例使用已剪辑的本地合成普通话配音，SRT 单独输出。

在技能目录运行，需要 LaTeX 与 dvisvgm。

~~~shell
python scripts/produce.py examples/double-angle/scene.py:DoubleAngle --plan examples/double-angle/plan.json --engine recordings --recordings examples/double-angle/voice --quality h --output out/DoubleAngle.mp4 --captions separate --strict --review
~~~
