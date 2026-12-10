# Self-ChristmasTree 🎄📷

**Self-ChristmasTree** —— 把自己的照片挂成一棵树。

把 [MochiTree](https://github.com/csz888zsc/mochi-tree-chicken) 圣诞树上的 64 只角色，换成**你自己上传的照片**——选一张人像，浏览器本地 AI 抠出人物、裁成贴纸、同步到整棵树的每一只角色，注视跟随、眨眼、摇摆、情绪切换、香水色调全部保留。

纯前端、单文件 three.js 页面；抠图模型随仓库自带，**全程离线，照片不上传任何服务器**。

> **非官方改版声明**：本项目为个人二次创作，与 MochiServe Studio（[xjsbx8/mochi-tree](https://github.com/xjsbx8/mochi-tree)）、[csz888zsc/mochi-tree-chicken](https://github.com/csz888zsc/mochi-tree-chicken) 及其作者**均无隶属、合作或背书关系**。上游版权与出处见 [CREDITS.md](CREDITS.md)，许可文本见 [LICENSE](LICENSE)。

**在线体验**：<https://jeffreyzhonghao.github.io/Self-ChristmasTree/>（GitHub Pages，点右上角人像图标上传自己的照片；照片只在本地处理，不会上传）

![预览](docs/preview-photo.png)

---

## 功能

- **照片换肤**：点右上角人像图标，或把图片拖进页面 / `Ctrl+V` 粘贴，64 只角色立刻换成你的照片。
- **离线 AI 抠图**：内置 MediaPipe Selfie Segmentation（本地 wasm + tflite），不动网络上任何服务。
- **贴纸化处理**：自动取主体包围盒、放大取景、可选「头像特写」，再叠一圈奶油色描边，深色场景里也清楚。
- **表情三态**：底部「平静 / 哭泣 / 眯眼笑」按钮仍可切换，照片会跟着提饱和 / 提亮 / 降饱和偏蓝。
- **纯色背景备用方案**：对白底证件照这类图，可以关掉 AI 抠图、改用边缘色洪泛抠图并调灵敏度。
- **原版互动全部保留**：拖拽环绕视角、钟摆摇摆、软体挤压、360° 转身、变色釉、挂饰、手势互动、音效。
- 支持 URL 参数直接指定皮肤：`?photo=./assets/demo.jpg`、`?panel=0` 隐藏控制面板。

| 控制面板 | 照片效果 |
| --- | --- |
| ![面板](docs/preview-photo-ui.png) | ![效果](docs/preview-photo.png) |

## 快速开始

```bash
git clone https://github.com/Jeffreyzhonghao/Self-ChristmasTree.git
cd Self-ChristmasTree
```

然后起一个本地静态服务（**必须走 HTTP，别直接双击 index.html**：抠图模型的 wasm 用 `fetch` 加载，`file://` 会被浏览器拦掉）：

- Windows：双击 `start-server.bat`（或 `powershell -ExecutionPolicy Bypass -File serve.ps1`）
- macOS / Linux：`sh serve.sh`（或 `python3 -m http.server 8818`）
- 任意静态服务器都行，例如 `npx serve .`

浏览器打开 <http://127.0.0.1:8818/> 即可。

## 使用

1. 点**右上角工具条里的人像图标**（相机图标与 Star 之间，`#topReplacePhotoBtn`）；或直接拖图 / 粘贴。
   > 注意别和原来的「上传装饰画」相框图标混了，那个换的是树上的挂画。
2. 面板里的开关：
   - **AI 抠图去掉背景**：真人照首选，首次加载模型约 2–5 秒。
   - **边缘色抠图**：只对纯色 / 浅色背景有效（白底证件照、纯色棚拍）。
   - **加奶油色描边**：外圈加米色描边，更像贴纸。
   - **头像特写**：按主体上半部取景放大（原版角色本来就是「大头」比例）；关掉即半身像。
   - **灵敏度**：仅作用于「边缘色抠图」的容差。
3. 面板底部会显示当前分辨率与所用方式（AI 抠图 / 原图）。

## 实现原理

原版角色不是 3D 模型，而是**一张 450×460 的透明 PNG 贴在 3D 平面片上**（`PlaneGeometry(0.76, 0.78, 10, 18)` + 自定义 `ShaderMaterial`），9 宫格图集拼成 1350×1380 的 `CanvasTexture`，64 个实例共用。所以「换形象」= 换贴图：

1. 原版 `CUSTOM_SKIN = true`，9 格全填同一张心情图，只需替换 `SKIN_IMGS.smirk / happy / zen` 三个 canvas。
2. 照片 → cover 铺满 450×460（顺带 `contrast(1.15) saturate(1.35)`）→ MediaPipe 软蒙版映射成 alpha（`(v-0.12)/0.18` 拉陡）→ 取 `alpha>40` 包围盒 → 可选裁上 60% 做头像特写 → 等比放大到 97% 格宽/格高。
3. 叠画一次让边缘实心（防「玻璃人」），再用 alpha 膨胀 2px 画米色描边。
4. 复制三档情绪：`happy` 提饱和 + 提亮 + 偏暖，`zen` 降饱和 + 偏蓝。
5. `updateMochiTurntableAtlas(..., true)` 重建图集 → 全部角色同时换脸。

换肤逻辑作为独立模块注入在原脚本 IIFE 末尾（`tools/make_photo_tree.py` 生成），因此能直接访问闭包内的 `SKIN_IMGS`、`updateMochiTurntableAtlas`、`state`、`mochiItems`。

## 目录结构

```
index.html                  生成产物：原版页面 + 照片皮肤模块（单文件）
vendor/
  three.min.js              three.js r128（本地化）
  confetti.browser.min.js   canvas-confetti
  mediapipe/                手势 hands + 人物分割 selfie_segmentation 模型
assets/demo.jpg             示例头像
docs/                       截图
serve.ps1 / start-server.bat / serve.sh   本地静态服务
tools/make_photo_tree.py    生成器（以原版 index.html + 同级 vendor 为输入）
```

重新生成（需要先拿到上游原版页面）：

```bash
python tools/make_photo_tree.py --src path/to/upstream/index.html --out . --vendor path/to/upstream/vendor
```

## 出处与致谢

本项目是**二次创作**，出处链如下，请一并保留：

1. **原作**：[xjsbx8/mochi-tree](https://github.com/xjsbx8/mochi-tree) —— MochiServe Studio，MIT License。64 只麻薯青蛙、three.js 装置、旋转/摇摆/釉色/手势等全部互动都来自这里。
2. **中间版本**：[csz888zsc/mochi-tree-chicken](https://github.com/csz888zsc/mochi-tree-chicken) —— 把角色换成卡通篮球小鸡、加三态表情按钮、把 three.js / confetti / MediaPipe 本地化。**本仓库的 `index.html` 就是在这一版上改的**（并保留了它的 `LICENSE` 原文：`LICENSE.original-mochi-tree`）。
3. **本项目**：在原版上新增「用户照片皮肤」模块（抠图、贴纸化、按钮入口、出处标注），其余未改动。

页面右下控制面板、本 README 均标注了上游出处。二次分发请遵守 MIT，保留上述版权声明。

## 许可

MIT，见 [LICENSE](LICENSE)：保留 MochiServe Studio（原作）与 csz888zsc（中间版本）的版权声明，并追加本项目的版权声明。

## 已知限制

- 分割模型针对**人**。宠物、玩偶、全身远景效果一般——这类图建议关掉 AI 抠图，或改用纯色背景 + 边缘色抠图。
- 侧脸、超广角、人物占画面极小的情况蒙版边缘会毛，用「灵敏度」和「头像特写」组合调。
- 贴图只有 450×460，超大照片也是这个分辨率放大显示；脸部建议占画面 1/3 以上。
- 必须走 HTTP 服务；`file://` 下模型加载不了。

---

### English

Self-ChristmasTree - a photo-skin mod for [MochiTree](https://github.com/csz888zsc/mochi-tree-chicken) (originally [xjsbx8/mochi-tree](https://github.com/xjsbx8/mochi-tree) by MochiServe Studio, MIT). Upload one portrait and all 64 hanging characters become you: in-browser, fully offline segmentation via MediaPipe Selfie Segmentation, sticker-style cutout with a cream outline, plus the original look-around, blinking, sway, moods and glaze colors.

Unofficial fan modification; not affiliated with, endorsed by, or connected to MochiServe Studio or the upstream authors.

Serve the folder over HTTP (`python3 -m http.server 8818`), open <http://127.0.0.1:8818/>, click the person icon in the top-right toolbar (or drag & drop a photo). MIT licensed; upstream copyright notices retained.
