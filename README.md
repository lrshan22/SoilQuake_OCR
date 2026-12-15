# SoilQuake 本地 OCR 扩展

使用 PaddleOCR 离线识别 SoilQuake 导入的 Word 报告中的柱状图文字。扩展自带运行环境和模型，无需另装 Python 或配置 API。

## 下载安装

- **在线安装**　打开支持本扩展的 SoilQuake，选择「场地建模」→「本地 OCR」→「下载并安装」。
- **离线安装**　从 [Releases](https://github.com/lrshan22/SoilQuake_OCR/releases/tag/ocr-v1) 下载对应平台的 `.sqocr` 文件，在「本地 OCR」中选择「离线安装」。请保留文件原样，直接在软件中选择。
- **卸载**　在同一窗口选择「卸载」。已导入的地层数据会保留。

| 平台 | 安装包 | 版本 |
| --- | --- | --- |
| macOS · Apple 芯片 | [下载扩展](https://github.com/lrshan22/SoilQuake_OCR/releases/download/ocr-v1/SoilQuake-PaddleOCR-macos-arm64.sqocr) · 354 MB | 1.0.0 |
| Windows · x64 | [下载扩展](https://github.com/lrshan22/SoilQuake_OCR/releases/download/ocr-v1/SoilQuake-PaddleOCR-windows-x64.sqocr) · 341 MB | 1.0.0 |

Windows 仅支持 AMD64 / x86_64。安装时建议预留 1.5 GB 可用空间。客户端自动验证扩展的 Ed25519 签名和平台，随后加载模型进行自检。

## 使用说明

需使用支持本地 OCR 协议 2 的 SoilQuake 客户端。安装后重新读取 Word 报告，实测剪切波速仍须提供可编辑表格。默认逐孔优先使用配套地层表。带定位文字的 EMF、SVG 由主程序直接读取。

- PaddleOCR 从位图中识别文字、位置和置信度。SoilQuake 负责提取和校验地层，请对照原图复核孔号、层号、岩性和层界。
- 仅在本机处理时请关闭「AI 辅助」。未安装扩展时，AI 辅助关闭就不能识别位图，开启后可使用所配读图模型。安装后优先使用本地 OCR。开启辅助时，本地未能可靠识别的图片可能发送到所配接口。表格补列也可能发送候选列节选。
- 清晰的表格线、孔号、岩土名称以及带单位的层底深度和层厚有助于本地识别。已发现的数据冲突须核对原图。

## 第三方组件

扩展使用 [PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR)、[PaddlePaddle](https://github.com/PaddlePaddle/Paddle) 和 PP-OCRv6_medium 的[检测模型](https://huggingface.co/PaddlePaddle/PP-OCRv6_medium_det)与[识别模型](https://huggingface.co/PaddlePaddle/PP-OCRv6_medium_rec)。组件版本和上游链接见扩展内的 `THIRD_PARTY_NOTICES.md`，各依赖的许可证和声明随运行环境提供。
