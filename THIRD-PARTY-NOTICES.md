# 第三方组件声明 / Third-party notices

本仓库在运行时打包了下列第三方组件（均为上游 `csz888zsc/mochi-tree-chicken` 已本地化的版本），
版权归各自作者所有，按各自协议分发：

## three.js (r128)

- 文件：`vendor/three.min.js`
- 作者：three.js authors（mrdoob 及贡献者）
- 协议：MIT — <https://github.com/mrdoob/three.js/blob/dev/LICENSE>

## canvas-confetti

- 文件：`vendor/confetti.browser.min.js`
- 作者：Kiril Vatev
- 协议：ISC — <https://github.com/catdad/canvas-confetti/blob/master/LICENSE>

## MediaPipe Hands

- 文件：`vendor/mediapipe/hands.js`、`hands_solution_packed_assets*.data`、`hands_solution_simd_wasm_bin.*`
- 作者：Google LLC（MediaPipe）
- 协议：Apache License 2.0 — <https://github.com/google-ai-edge/mediapipe/blob/master/LICENSE>

## MediaPipe Selfie Segmentation

- 文件：`vendor/mediapipe/selfie_segmentation.js`、`selfie_segmentation.binarypb`、
  `selfie_segmentation*.tflite`、`selfie_segmentation_solution_simd_wasm_bin.{js,wasm}`
- 作者：Google LLC（MediaPipe）
- 协议：Apache License 2.0 — <https://github.com/google-ai-edge/mediapipe/blob/master/LICENSE>
- 说明：本项目用它做浏览器的本地人物抠图，推理全程在本机完成，不上传照片。

## 原版页面与素材

`index.html` 内的场景、贴图生成与交互逻辑来自 MIT 协议的
[xjsbx8/mochi-tree](https://github.com/xjsbx8/mochi-tree)（MochiServe Studio）与
[csz888zsc/mochi-tree-chicken](https://github.com/csz888zsc/mochi-tree-chicken)，
详见 [CREDITS.md](CREDITS.md)。
