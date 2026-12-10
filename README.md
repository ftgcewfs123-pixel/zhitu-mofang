# 智图魔方

本地 AI 图像修复、消除与重绘。基于 [IOPaint](https://github.com/Sanster/IOPaint)（Apache-2.0）做品牌和界面改造，算法与模型能力保持原样。

产品名只配置在 [`iopaint/brand.json`](iopaint/brand.json)。

- [中文使用说明](docs/中文使用说明.md)
- [打包及构建说明](docs/打包及构建说明.md)
- [修改记录](docs/修改记录.md)
- [许可证审查](docs/许可证审查.md)
- [测试结果](docs/测试结果.md)
- [上游同步](UPSTREAM.md)

```bash
cd web_app && npm ci && npm run build && cp -r dist ../iopaint/web_app
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt
python -m iopaint.desktop
```

Windows 64 位便携包（解压后双击 `智图魔方.exe`）由 GitHub Actions 工作流 `Windows portable` 构建。默认是 CPU 版；CUDA 版在 Actions 里手动选择 `cuda`。

上游版权和 Apache-2.0 全文见 `LICENSE` 与 `NOTICE`。MAT、FcF 中的 StyleGAN 组件、BRIA RMBG 权重不是商业友好许可，见许可证审查。
