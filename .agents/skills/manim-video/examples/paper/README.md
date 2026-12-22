# 斜边去哪儿了？

在技能目录运行。voice 中是本例用 VoxCPM2 合成并剪过句首停顿的普通话录音。不要再次套用 trim。需要重新合成时从原始台词开始，试听后重新标记 answer_at。

~~~shell
python scripts/produce.py examples/paper/scene.py:Paper --plan examples/paper/plan.json --engine recordings --recordings examples/paper/voice --quality h --output out/Paper.mp4 --review --strict
~~~

加 --captions separate 可输出干净画面和 SRT。开场只标边长，移走顶部重复问句。剪与拼各有固定时长，拼好后镜头再移动。

PaperRig 的 origin 是左下角。横向偏移为 4，竖直高度为 3，因此斜边长 5。剪开后左三角形向右平移一个底长，斜边与另一条斜边重合，接缝两侧的纸片没有重叠。底 6、高 3 的长方形面积为 18 平方厘米。第二次把水平偏移改成 1，保持底、高不变。

此单刀拼接只适用于水平向右偏移严格介于 0 和底长之间的情形。更大偏移需另行分割。动画中三角形移动时会暂时覆盖另一块，面积比较只针对移动前和拼好后的状态。
