# -*- coding: utf-8 -*-
"""把 mochi-tree 的 64 只小鸡改成「用户上传照片」皮肤：生成 photo-tree/index.html

用法：python make_photo_tree.py
依赖：F:\\ai\\dsh\\2026\\1209\\tree\\index.html（原版）+ 同级 vendor 目录
"""
import io, os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def opt(flag, default):
    return sys.argv[sys.argv.index(flag) + 1] if flag in sys.argv else default


SRC = os.path.abspath(opt("--src", os.path.join(HERE, "..", "upstream", "index.html")))
DST_DIR = os.path.abspath(opt("--out", os.path.join(HERE, "..")))
VENDOR = os.path.abspath(opt("--vendor", os.path.join(os.path.dirname(SRC), "vendor")))
DST = os.path.join(DST_DIR, "index.html")

html = io.open(SRC, encoding="utf-8").read()

# ---------------------------------------------------------------- 1. allReady 支持 canvas
old_ready = """        const allReady = CUSTOM_SKIN
          ? Object.values(SKIN_IMGS).every((im) => im && im.complete && im.naturalWidth > 0)
          : turnImgEls.every((im) => im && im.complete && im.naturalWidth > 0);"""
new_ready = """        const isReadySrc = (im) => !!im && (im instanceof HTMLCanvasElement
          ? im.width > 0
          : !!(im.complete && im.naturalWidth > 0));
        const allReady = CUSTOM_SKIN
          ? Object.values(SKIN_IMGS).every(isReadySrc)
          : turnImgEls.every(isReadySrc);"""
assert old_ready in html, "allReady 锚点未找到"
html = html.replace(old_ready, new_ready, 1)

# ---------------------------------------------------------------- 2. 引入人物分割模型脚本
script_anchor = '<script defer src="./vendor/mediapipe/hands.js"></script>'
assert script_anchor in html, "hands.js 脚本标签未找到"
html = html.replace(
    script_anchor,
    script_anchor + '\n<script defer src="./vendor/mediapipe/selfie_segmentation.js"></script>',
    1,
)

# ---------------------------------------------------------------- 3. 注入照片皮肤模块
MODULE = r"""
      // =====================================================================
      // 用户照片皮肤：选择/拖拽一张照片 -> AI 抠图 -> 替换全部 64 只角色的贴图
      // =====================================================================
      (function initPhotoSkin() {
        const PW = CELL_W, PH = CELL_H;
        const ps = { source: null, tolerance: 46, cutout: true, outline: true, bust: true, ml: true };

        const panel = document.createElement('div');
        panel.id = 'photoSkinPanel';
        panel.style.cssText = [
          'position:fixed', 'left:50%', 'bottom:108px', 'transform:translateX(-50%)',
          'z-index:9000', 'display:flex', 'flex-direction:column', 'gap:8px',
          'padding:13px 14px 14px', 'border-radius:16px', 'width:300px',
          'background:linear-gradient(155deg,rgba(22,24,26,.78),rgba(10,12,14,.88))',
          'border:1px solid rgba(245,236,220,.16)',
          '-webkit-backdrop-filter:blur(14px)', 'backdrop-filter:blur(14px)',
          'box-shadow:0 18px 44px rgba(0,0,0,.58),inset 0 1px 0 rgba(255,251,244,.15)',
          'color:#f5efe4', 'font:12px/1.55 "Inter","PingFang SC",system-ui,sans-serif',
          'user-select:none'
        ].join(';');
        panel.innerHTML =
          '<div style="display:flex;align-items:center;justify-content:space-between">' +
            '<strong style="font-size:13px;letter-spacing:.03em">换成我的照片</strong>' +
            '<button id="psClose" style="background:none;border:0;color:#a79f92;cursor:pointer;font-size:15px;line-height:1">×</button>' +
          '</div>' +
          '<button id="psPick" style="cursor:pointer;padding:9px 10px;border-radius:10px;border:1px solid rgba(245,236,220,.22);' +
            'background:linear-gradient(135deg,rgba(245,231,203,.18),rgba(223,193,141,.10));color:#f5efe4;font:inherit">' +
            '选择照片（也可直接拖拽 / 粘贴进来）</button>' +
          '<label style="display:flex;align-items:center;gap:7px;color:#d5cdbe;cursor:pointer">' +
            '<input id="psML" type="checkbox" checked> AI 抠图去掉背景（推荐）</label>' +
          '<label style="display:flex;align-items:center;gap:7px;color:#d5cdbe;cursor:pointer">' +
            '<input id="psCut" type="checkbox" checked> 边缘色抠图（纯色背景备用）</label>' +
          '<label style="display:flex;align-items:center;gap:7px;color:#d5cdbe;cursor:pointer">' +
            '<input id="psLine" type="checkbox" checked> 加奶油色描边（更像贴纸）</label>' +
          '<label style="display:flex;align-items:center;gap:7px;color:#d5cdbe;cursor:pointer">' +
            '<input id="psBust" type="checkbox" checked> 头像特写（自动裁到大头）</label>' +
          '<label style="display:flex;align-items:center;gap:8px;color:#d5cdbe">灵敏度' +
            '<input id="psTol" type="range" min="0" max="120" value="46" style="flex:1;accent-color:#e6cfa3"></label>' +
          '<div id="psHint" style="color:#8f887c;font-size:11px">照片会居中裁切到 450×460，头顶对齐金扣。</div>' +
          '<div style="color:#6d675e;font-size:10px;line-height:1.4">形象换肤 · 基于 ' +
            '<a href="https://github.com/csz888zsc/mochi-tree-chicken" target="_blank" rel="noopener" ' +
            'style="color:#a1917a;text-decoration:none">csz888zsc/mochi-tree-chicken</a> · ' +
            '<a href="https://github.com/xjsbx8/mochi-tree" target="_blank" rel="noopener" ' +
            'style="color:#a1917a;text-decoration:none">xjsbx8/mochi-tree</a>（MIT）</div>' +
          '<input id="psFile" type="file" accept="image/*" style="display:none">';
        document.body.appendChild(panel);

        // 右上角玻璃图标条：插一个「换成我的照片」按钮，点击直接开选图
        const bar = document.getElementById('topRightIcons');
        if (bar) {
          const topBtn = document.createElement('button');
          topBtn.id = 'topReplacePhotoBtn';
          topBtn.className = 'glass-glyph-btn';
          topBtn.type = 'button';
          topBtn.setAttribute('aria-label', 'Replace with my photo');
          topBtn.innerHTML =
            '<svg viewBox="0 0 24 24">' +
              '<circle cx="12" cy="8.5" r="4"/>' +
              '<path d="M4.5 21a7.5 7.5 0 0 1 15 0"/>' +
            '</svg>';
          const starLink = bar.querySelector('.star-btn');
          if (starLink) bar.insertBefore(topBtn, starLink); else bar.appendChild(topBtn);
          topBtn.addEventListener('click', (e) => {
            e.preventDefault();
            e.stopPropagation();
            panel.style.display = 'flex';
            $('psFile').click();
          });
        }

        const $ = (id) => document.getElementById(id);
        const hint = $('psHint');
        const say = (t) => { hint.textContent = t; };

        // ---- 统一取景：cover 铺满 450×460（模型输入与贴图共用同一构图）
        function frameInto(src, filter) {
          const cvs = document.createElement('canvas');
          cvs.width = PW; cvs.height = PH;
          const ctx = cvs.getContext('2d', { willReadFrequently: true });
          if (filter) { ctx.filter = filter; }
          const k = Math.max(PW / src.width, PH / src.height);
          const dw = src.width * k, dh = src.height * k;
          ctx.drawImage(src, (PW - dw) / 2, (PH - dh) / 2, dw, dh);
          return cvs;
        }

        // ---- AI 抠图：MediaPipe Selfie Segmentation（本地模型，离线可用）
        let seg = null, segPending = null, segReady = null;
        function waitSeg(timeout) {
          if (typeof SelfieSegmentation === 'function') return Promise.resolve(true);
          if (!segReady) {
            segReady = new Promise((res) => {
              const t0 = Date.now();
              const tick = () => {
                if (typeof SelfieSegmentation === 'function') return res(true);
                if (Date.now() - t0 > (timeout || 15000)) return res(false);
                setTimeout(tick, 120);
              };
              tick();
            });
          }
          return segReady;
        }
        function ensureSeg() {
          if (seg) return seg;
          if (typeof SelfieSegmentation !== 'function') return null;
          seg = new SelfieSegmentation({ locateFile: (f) => './vendor/mediapipe/' + f });
          seg.setOptions({ modelSelection: 1 });
          seg.onResults((r) => {
            const cb = segPending; segPending = null;
            if (cb) cb(r.segmentationMask);
          });
          return seg;
        }
        function segment(src) {
          const s = ensureSeg();
          if (!s) return Promise.resolve(null);
          const input = frameInto(src);
          const maskCvs = document.createElement('canvas');
          maskCvs.width = PW; maskCvs.height = PH;
          return new Promise((resolve) => {
            segPending = (maskImg) => {
              const mctx = maskCvs.getContext('2d');
              mctx.drawImage(maskImg, 0, 0, PW, PH);
              resolve(maskCvs);
            };
            Promise.resolve(s.send({ image: input })).catch(() => {
              segPending = null;
              resolve(null);
            });
          });
        }

        // ---- 贴图生成：蒙版/边缘色抠图 -> 按主体包围盒重新取景（可选头像特写）
        function makeSprite(src, tol, doCut, mask) {
          const cvs = frameInto(src, 'contrast(1.15) saturate(1.35)');
          const ctx = cvs.getContext('2d', { willReadFrequently: true });
          if (!doCut && !mask) return cvs;

          const img = ctx.getImageData(0, 0, PW, PH), d = img.data, N = PW * PH;

          if (mask) {
            // AI 蒙版是软 alpha：0.18~0.60 之间线性过渡，边缘自然
            const md = mask.getContext('2d').getImageData(0, 0, PW, PH).data;
            for (let p = 0; p < N; p++) {
              const v = (md[p * 4] + md[p * 4 + 1] + md[p * 4 + 2]) / 765;
              const a = Math.max(0, Math.min(1, (v - 0.12) / 0.18));   // 陡一点，人物内部尽快到全不透明
              d[p * 4 + 3] = Math.round(d[p * 4 + 3] * a);
            }
          } else {
            // 边框取平均色 -> 与边框色相近的连通区域变透明 -> 边缘羽化
            let r = 0, g = 0, b = 0, n = 0;
            const sample = (x, y) => { const i = (y * PW + x) * 4; r += d[i]; g += d[i + 1]; b += d[i + 2]; n++; };
            for (let x = 0; x < PW; x += 2) { sample(x, 0); sample(x, PH - 1); }
            for (let y = 0; y < PH; y += 2) { sample(0, y); sample(PW - 1, y); }
            r /= n; g /= n; b /= n;

            const lim = tol * tol * 3, bg = new Uint8Array(N), stack = [];
            const push = (x, y) => {
              if (x < 0 || y < 0 || x >= PW || y >= PH) return;
              const p = y * PW + x;
              if (bg[p]) return;
              const i = p * 4, dr = d[i] - r, dg = d[i + 1] - g, db = d[i + 2] - b;
              if (dr * dr + dg * dg + db * db > lim) return;
              bg[p] = 1; stack.push(p);
            };
            for (let x = 0; x < PW; x++) { push(x, 0); push(x, PH - 1); }
            for (let y = 0; y < PH; y++) { push(0, y); push(PW - 1, y); }
            while (stack.length) {
              const p = stack.pop(), x = p % PW, y = (p - x) / PW;
              push(x - 1, y); push(x + 1, y); push(x, y - 1); push(x, y + 1);
            }
            let removed = 0;
            for (let p = 0; p < N; p++) {
              if (!bg[p]) continue;
              removed++;
              const x = p % PW, y = (p - x) / PW;
              const edge = (x > 0 && !bg[p - 1]) || (x < PW - 1 && !bg[p + 1]) ||
                           (y > 0 && !bg[p - PW]) || (y < PH - 1 && !bg[p + PW]);
              d[p * 4 + 3] = edge ? 110 : 0;   // 边缘半透明，避免锯齿
            }
            if (removed > N * 0.92) {
              say('背景和主体太接近，边缘色抠图跳过（建议改用 AI 抠图）。');
              return cvs;
            }
          }
          ctx.putImageData(img, 0, 0);

          // 按不透明像素的包围盒重新取景：人像放大，脸看得清
          let x0 = PW, y0 = PH, x1 = -1, y1 = -1;
          for (let y = 0; y < PH; y++) {
            for (let x = 0; x < PW; x++) {
              if (d[(y * PW + x) * 4 + 3] > 40) {
                if (x < x0) x0 = x; if (x > x1) x1 = x;
                if (y < y0) y0 = y; if (y > y1) y1 = y;
              }
            }
          }
          if (x1 > x0 && y1 > y0) {
            let bx = x0, by = y0, bw = x1 - x0 + 1, bh = y1 - y0 + 1;
            // 头像特写：原版小鸡就是“大头”，所以只取包围盒上半部分
            if (ps.bust) {
              const nh = Math.max(48, Math.round(bh * 0.60));
              by = Math.max(0, y0 - 2);
              bh = Math.min(nh, PH - by);
            }
            const fit = Math.min((PW * 0.97) / bw, (PH * 0.97) / bh);
            const dw = bw * fit, dh = bh * fit;
            const out = document.createElement('canvas');
            out.width = PW; out.height = PH;
            const octx = out.getContext('2d');
            octx.imageSmoothingQuality = 'high';
            octx.drawImage(cvs, bx, by, bw, bh, (PW - dw) / 2, PH * 0.02, dw, dh);
            return solidify(out);
          }
          return solidify(cvs);
        }

        // ---- 蒙版偏软时叠画一次，避免角色“透明玻璃”感
        function solidify(src) {
          const cvs = document.createElement('canvas');
          cvs.width = src.width; cvs.height = src.height;
          const ctx = cvs.getContext('2d');
          ctx.drawImage(src, 0, 0);
          ctx.drawImage(src, 0, 0);
          return cvs;
        }

        // ---- 三档“表情”：用饱和度/亮度/色偏做区分（换照片后仍能看出情绪变化）
        function graded(src, k) {
          const cvs = document.createElement('canvas');
          cvs.width = src.width; cvs.height = src.height;
          const ctx = cvs.getContext('2d', { willReadFrequently: true });
          ctx.drawImage(src, 0, 0);
          const img = ctx.getImageData(0, 0, cvs.width, cvs.height), d = img.data;
          for (let i = 0; i < d.length; i += 4) {
            if (!d[i + 3]) continue;
            const lum = 0.299 * d[i] + 0.587 * d[i + 1] + 0.114 * d[i + 2];
            for (let ch = 0; ch < 3; ch++) {
              let v = lum + (d[i + ch] - lum) * k.sat;
              v = v * k.bright + k.shift[ch];
              d[i + ch] = v < 0 ? 0 : (v > 255 ? 255 : v);
            }
          }
          ctx.putImageData(img, 0, 0);
          return cvs;
        }

        // ---- 奶油色描边：把 alpha 膨胀几像素当贴纸边，深色场景里更清楚
        function withOutline(src, rgb, radius) {
          const W = src.width, H = src.height;
          const cvs = document.createElement('canvas');
          cvs.width = W; cvs.height = H;
          const ctx = cvs.getContext('2d', { willReadFrequently: true });
          const a = src.getContext('2d').getImageData(0, 0, W, H).data;
          const out = ctx.createImageData(W, H), o = out.data;
          const on = (i) => a[i * 4 + 3] > 40;
          for (let y = 0; y < H; y++) {
            for (let x = 0; x < W; x++) {
              const i = y * W + x, j = i * 4;
              if (on(i)) continue;   // 原图像素保持透明，只画外圈，避免浅色底透上来把照片冲淡
              let hit = false;
              for (let dy = -radius; dy <= radius && !hit; dy++) {
                for (let dx = -radius; dx <= radius; dx++) {
                  const nx = x + dx, ny = y + dy;
                  if (nx < 0 || ny < 0 || nx >= W || ny >= H) continue;
                  if (on(ny * W + nx)) { hit = true; break; }
                }
              }
              if (hit) { o[j] = rgb[0]; o[j + 1] = rgb[1]; o[j + 2] = rgb[2]; o[j + 3] = 232; }
            }
          }
          ctx.putImageData(out, 0, 0);
          ctx.drawImage(src, 0, 0);
          return cvs;
        }

        let refreshToken = 0;
        async function refresh() {
          const src = ps.source;
          if (!src) return;
          const token = ++refreshToken;
          let mask = null;
          if (ps.ml && ps.cutout) {
            say('正在抠出人物（首次要加载本地模型，稍等）…');
            if (await waitSeg()) mask = await segment(src);
            else say('AI 模型未加载成功，先按原图显示。');
            if (token !== refreshToken) return;
          }
          let base = makeSprite(src, ps.tolerance, ps.cutout, mask);
          if (ps.outline) base = withOutline(base, [238, 229, 213], 2);
          SKIN_IMGS.smirk = base;
          SKIN_IMGS.happy = graded(base, { sat: 1.12, bright: 1.06, shift: [9, 6, 0] });
          SKIN_IMGS.zen = graded(base, { sat: 0.55, bright: 0.97, shift: [-5, 0, 9] });
          updateMochiTurntableAtlas(state.smoothLookX, state.smoothLookY, state.blinkAmount,
            state.mood, state.glazeEdition, true);
          mochiItems.forEach((m) => { m.squishVel -= 1.6; });
          if (window.SoundEngine && SoundEngine.playFoley) SoundEngine.playFoley('bounce', 0.5);
          say('已应用：' + src.width + '×' + src.height + (mask ? '（AI 抠图）' : '（原图）'));
        }

        function loadURL(url) {
          const im = new Image();
          im.crossOrigin = 'anonymous';
          im.onload = () => { ps.source = im; refresh(); say('已应用：' + im.width + '×' + im.height + ' 的照片'); };
          im.onerror = () => say('图片加载失败，换个格式试试（jpg/png/webp）。');
          im.src = url;
        }

        function loadFile(file) {
          if (!file) return;
          if (!/^image\//.test(file.type || '')) { say('这不是图片文件。'); return; }
          const fr = new FileReader();
          fr.onload = () => loadURL(fr.result);
          fr.readAsDataURL(file);
        }

        $('psPick').addEventListener('click', (e) => { e.stopPropagation(); $('psFile').click(); });
        $('psFile').addEventListener('change', (e) => loadFile(e.target.files && e.target.files[0]));
        $('psML').addEventListener('change', (e) => { ps.ml = e.target.checked; refresh(); });
        $('psCut').addEventListener('change', (e) => { ps.cutout = e.target.checked; refresh(); });
        $('psLine').addEventListener('change', (e) => { ps.outline = e.target.checked; refresh(); });
        $('psBust').addEventListener('change', (e) => { ps.bust = e.target.checked; refresh(); });
        $('psClose').addEventListener('click', () => { panel.style.display = 'none'; });

        let tolTimer = null;
        $('psTol').addEventListener('input', (e) => {
          ps.tolerance = Number(e.target.value);
          clearTimeout(tolTimer);
          tolTimer = setTimeout(refresh, 220);
        });

        window.addEventListener('dragover', (e) => { e.preventDefault(); });
        window.addEventListener('drop', (e) => {
          e.preventDefault();
          if (e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files.length) loadFile(e.dataTransfer.files[0]);
        });
        window.addEventListener('paste', (e) => {
          const items = e.clipboardData && e.clipboardData.items;
          if (!items) return;
          for (const it of items) if (it.type && it.type.startsWith('image/')) { loadFile(it.getAsFile()); break; }
        });

        // ?photo=URL 直接指定一张图（也用于自动化截图验证）；?panel=0 隐藏控制面板
        const params = new URLSearchParams(location.search);
        if (params.get('panel') === '0') panel.style.display = 'none';
        if (params.get('outl') === '0') { ps.outline = false; document.getElementById('psLine').checked = false; }
        const q = params.get('photo');
        if (q) loadURL(q);

        // 暴露给自动化测试/控制台
        window.__photoSkin = { refresh, loadURL, loadFile, ps, segment };
      })();
"""
anchor = "      animate();\n      setTimeout(pulseAura, 350);\n    })();"
assert anchor in html, "注入锚点未找到"
html = html.replace(anchor, MODULE + "\n" + anchor, 1)

os.makedirs(DST_DIR, exist_ok=True)
io.open(DST, "w", encoding="utf-8").write(html)
print("written", DST, len(html))

# ---------------------------------------------------------------- 4. 依赖目录
vsrc = VENDOR
vdst = os.path.join(DST_DIR, "vendor")
if os.path.isdir(vdst):
    shutil.rmtree(vdst)
shutil.copytree(vsrc, vdst)
print("vendor copied", sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(vdst) for f in fs) // 1024, "KB")
