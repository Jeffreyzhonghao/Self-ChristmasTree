# CREDITS · 出处

本项目是衍生作品，上游版权与作者如下，二次分发请一并保留。

## 1. 原作（上游根源）

- 仓库：[xjsbx8/mochi-tree](https://github.com/xjsbx8/mochi-tree)
- 作者：**MochiServe Studio**
- 协议：MIT（Copyright (c) 2026 MochiServe Studio）
- 贡献内容：three.js 空间装置页整体设计；64 只角色的悬挂布局、钟摆摇摆、软体挤压、360° 转身、注视跟随、变色釉（香水色调）、底部挂饰、卡片、手势互动（MediaPipe Hands）、音效等。

## 2. 中间版本（本仓库改自这一版）

- 仓库：[csz888zsc/mochi-tree-chicken](https://github.com/csz888zsc/mochi-tree-chicken)
- 作者：**csz888zsc**
- 协议：MIT（保留原作版权声明）
- 贡献内容：把角色贴图换成卡通篮球小鸡；新增底部「平静 / 哭泣 / 眯眼笑」三态表情切换；把 three.js、canvas-confetti、MediaPipe 从 CDN 本地化；`CUSTOM_SKIN` 皮肤管线。
- 本仓库的 `index.html` 直接基于该版本修改，并原样保留了它的许可文件：`LICENSE.original-mochi-tree`。

## 3. 本项目（Self-ChristmasTree）新增

- 用户照片皮肤：MediaPipe Selfie Segmentation 离线抠图、包围盒重取景 / 头像特写、奶油色描边、三档情绪映射；
- 右上角工具条「换成我的照片」入口、控制面板、`?photo=` / `?panel=` 参数；
- 面板与 README 中的出处标注；
- 版权：Copyright (c) 2026 JeffZHAO (@Jeffreyzhonghao, GitHub id 163667223)。

## 4. 第三方库

见 [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md)：three.js（MIT）、canvas-confetti（ISC）、MediaPipe Hands / Selfie Segmentation（Apache-2.0）。
