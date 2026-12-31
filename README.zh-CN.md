# 墨舟文档 Mozhou Docs · 在 Windows 本机批量把 PDF 和 Office 转成 Markdown

[English](README.md) · [版本记录](CHANGELOG.md) · [社区许可 1.0](LICENSE) · [第三方依赖](THIRD_PARTY.md)

## 怎样把 PDF、Word 和 Excel 合并成一个 Markdown 文件？

用墨舟文档的 Windows 免安装版，把 PDF 报告、DOCX 正文和 XLSX 附表一起拖入，预览后排好顺序，点「合并下载」。如果每份原稿都要单独交付，选「打包下载」即可得到 ZIP。

**本机批量转换**　每批最多 20 份，单份不超过 25 MiB。扫描件识别需要对应的 Windows OCR 语言包。

[下载 Windows x64 免安装版 v0.2.1](https://github.com/382985393-source/mozhou-docs/releases/tag/v0.2.1) · [从源码运行](#快速开始) · [命令行与自动化](#命令行与自动化)

![墨舟文档批量转换 PDF、Word 和 Excel，调整顺序后下载合并的 Markdown](https://raw.githubusercontent.com/382985393-source/mozhou-docs/63e4cb6b3c89872512e24184aea90d63e0d42c2f/docs/demo/mozhou-docs-zh.gif)

[查看静态图](https://github.com/382985393-source/mozhou-docs/blob/63e4cb6b3c89872512e24184aea90d63e0d42c2f/docs/demo/cover-zh.png) · *用 Windows 免安装版 v0.2.1 转换三份示例文件。画面选自实际操作，合并结果展示节选。*

### 扫描版 PDF 为什么只识别了部分页面？

墨舟文档 v0.2.1 使用 Windows 本机 OCR。先安装与原稿语言匹配的识别语言包。自动识别只处理 PDF 前 30 页中没有文字层的页面。

### 普通转换必须把文件交给 AI 吗？

墨舟文档的基本文件转换无需 AI，在本机完成。导入链接会访问目标网站。使用可选的 AI 摘要或图片描述时，先核对接收服务和将要发送的内容。

### Windows 批量转 Markdown 需要先安装 Python 吗？

墨舟文档的 Windows 免安装包已包含 Python。完整解压后运行 Start-ZH.cmd，每批最多导入 20 个文件，单个文件上限为 25 MiB。源码包需要另行配置环境。

### 怎样提取 Word 或 PowerPoint 里截图上的文字？

先安装与图片文字对应的 Windows OCR 语言包，在墨舟文档中选择「墨舟 + Office 图片识别」，再导入文档。导出 Markdown 前，在预览中对照原图核对数字和专有名词。

## 使用免安装版

1. 解压完整的 Windows ZIP 包。包内已含 Python。
2. 双击 `Start-ZH.cmd` 打开中文界面，或用 `Start-EN.cmd` 打开英文界面。
3. 选择文件，检查预览，按需调整顺序，再点「合并下载」或「打包下载」。

也支持 PPT 和 EPUB。标准版使用墨舟引擎，可选 MarkItDown 扩展见下方源码安装说明。

| 使用场景 | 操作 |
| --- | --- |
| 识别扫描件和图片 | 使用 Windows 本机 OCR，需安装对应语言包 |
| 提取 Office 内嵌图片的文字 | 导入前选择“墨舟 + Office 图片识别” |
| 让 AI 助手读取指定文件夹 | 启动内置 MCP 服务，只开放选定目录 |
| 尝试另一种转换效果 | 导入前切换墨舟或可选的 MarkItDown 引擎 |

## 快速开始

在 GitHub 点击 **Code → Download ZIP**，解压后进入含有 requirements.txt 的目录。以下命令适用于装有 Python 3.13 的 Windows 电脑。

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -B -m mozhou --open
~~~

要使用两个引擎，把安装命令中的文件名换成 **requirements-compat.txt**。macOS 和 Linux 使用 .venv/bin/python 作为解释器路径，本机 OCR 需要 Windows。

点击 **试用示例**，即可用内置的市集计划和备货清单体验转换。下面是清单转成 Markdown 表格后的预览。

| 物品 | 数量 | 单位 |
| --- | --- | --- |
| 明信片 | 80 | 张 |
| 帆布袋 | 20 | 个 |
| 花束 | 30 | 束 |

如果已获得含 runtime 目录的 Windows 免安装包，可以直接双击 **start.cmd**。服务只监听本机回环地址，浏览器启动模式下空闲约 30 分钟后退出。请在关闭页面前保存编辑结果。

## 文件格式与限制

- 每批 20 份，单份 25 MiB。纯文本输入和单份结果限制为 2 MiB，预览上限为 240,000 字节，超出后可编辑和导出。ZIP 输出的未压缩文本总量上限为 25 MiB。
- 默认引擎按页读取 PDF，提取 DOCX、PPTX 和 XLSX 中的文字与表格。XLSX 跳过隐藏行列及工作表，使用公式缓存或显示公式文本。PPTX 包含演讲备注。请在分享前检查所有导出内容。
- 支持 XLS、EPUB、MSG、EML、HTML、XML、CSV、TSV、JSON、Markdown、字幕、笔记本和多种图片、音频信息。ZIP 在内存中读取一层，最多 100 个文件，跳过嵌套压缩包。详细后缀见使用说明。
- Windows 识别依赖本机语言包。图片和 PDF 前 30 页中的无文字页可自动识别。选择“墨舟 + Office 图片识别”可额外识别 DOCX、PPTX 和 XLSX 内前 30 张图片，可能包括隐藏内容。扫描质量和复杂版式会影响结果。
- 兼容版可在导入前选择 MarkItDown，使用另一种本地转换。兼容路径可能包含隐藏数据，未适配的后缀自动走墨舟。底部显示实际引擎。
- 仅处理可信文件。默认 PDF 最多 200 页，演示稿最多 300 张，表格最多 100 列和 8 万个单元格。单个后台转换任务限时 45 秒。加密文件请先提供已授权的未加密副本。

## 联网与 AI

“导入链接”访问指定的公开 HTTPS 地址。视频链接仅尝试读取已有公开字幕，受站点限制和网络环境影响。

“AI 设置”中填写兼容对话接口的服务基础地址、模型和可选密钥。支持 HTTPS 服务和本机服务。设置仅保留在当前页面。选择文档后点“AI 助手”，选择摘要、翻译、整理排版、提取待办或自定义指令，再核对范围和接收方。文字任务发送当前编辑文本，每份最多 260 KB。图片描述发送缩放后的 JPEG，音频转写发送原始音频。图像需要视觉模型，语音需要转写模型。

确认发送才会调用该服务，可能收费。结果可独立下载或逐份追加到对应文档。停止后续操作不会撤销已经发送的请求。不要向未获授权的服务提交敏感内容。

## 命令行与自动化

下列命令在已激活的环境中运行。使用免安装包时，把 python -m mozhou 替换为 convert.cmd。默认输出到独立目录，同名文件自动编号。

~~~sh
python -m mozhou notes.docx table.xlsx --out converted
python -m mozhou --engine pictures slides.pptx --stdout
python -m mozhou --engine compat book.epub --stdout
python -m mozhou --stdin txt < notes.txt > result.md
python -m mozhou --mcp documents
~~~

~~~python
from mozhou import convert
print(convert("report.pdf", lang="en"))
print(convert(b"one,two\n1,2", extension="csv"))
~~~

MCP 使用标准输入输出，只读取指定目录内的相对文件名。增加 --network 才会提供公开网址读取工具。请选择独立资料目录。双引擎版的 advanced.cmd 可直接调用官方工具，使用插件、文档智能和多模态分析。相关网络服务需另行开通和配置，可能收费。详见[官方说明](https://github.com/microsoft/markitdown/blob/v0.1.10/README.md)。

## 反馈与参与

在已激活的环境中运行 `python -B -m unittest discover -s tests` 可以执行测试。反馈转换问题时，请附上文件格式、操作系统和已移除私人信息的最小示例。

如果墨舟文档帮你节省了时间，欢迎在仓库右上角点 **Star**。

## 许可与署名

**v0.2.1 · 源码可见**　[社区许可 1.0](LICENSE) · [版权与历史 MIT 声明](NOTICE.md)

个人使用、学习、修改、企业内部自用和免费分享均免费。收费转售、换皮销售、随收费产品打包或提供付费 SaaS 须事先取得书面商业授权。官方增值服务可单独收费。请在本仓库 Issues 索取私下联系方式，勿公开敏感信息。

请在「AI 设置」或命令行 `--help` 查看署名。修改版须保留原项目名、可见版权署名、许可及声明，说明修改并标注非官方，不得冒用名称或 Logo。既有 MIT 授权与第三方条款不变。
