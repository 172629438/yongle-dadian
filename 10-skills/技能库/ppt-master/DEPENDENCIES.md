# 依赖与环境 · ppt-master

> 本文件由 `tools/gen_deps_md.py` 从 `_deps.json` 生成。改了技能内容要重跑 `python tools/deps_scan.py && python tools/gen_deps_md.py`。

**判定：需要 Python 包。** 缺了它技能会直接报 ImportError，跑不起来。

## Python 包

| 包 | 装法 |
|---|---|
| `pillow`（import 名是 `PIL`） | `pip install pillow`（或 `uv pip install pillow`） |
| `Pillow` | `pip install Pillow`（或 `uv pip install Pillow`） |
| `PyMuPDF` | `pip install PyMuPDF`（或 `uv pip install PyMuPDF`） |
| `PyYAML` | `pip install PyYAML`（或 `uv pip install PyYAML`） |
| `XlsxWriter` | `pip install XlsxWriter`（或 `uv pip install XlsxWriter`） |
| `aiohttp` | `pip install aiohttp`（或 `uv pip install aiohttp`） |
| `beautifulsoup4` | `pip install beautifulsoup4`（或 `uv pip install beautifulsoup4`） |
| `beautifulsoup4`（import 名是 `bs4`） | `pip install beautifulsoup4`（或 `uv pip install beautifulsoup4`） |
| `cairosvg` | `pip install cairosvg`（或 `uv pip install cairosvg`） |
| `confirm_ui` | `pip install confirm_ui`（或 `uv pip install confirm_ui`） |
| `curl_cffi` | `pip install curl_cffi`（或 `uv pip install curl_cffi`） |
| `python-docx`（import 名是 `docx`） | `pip install python-docx`（或 `uv pip install python-docx`） |
| `ebooklib` | `pip install ebooklib`（或 `uv pip install ebooklib`） |
| `edge-tts` | `pip install edge-tts`（或 `uv pip install edge-tts`） |
| `edge_tts` | `pip install edge_tts`（或 `uv pip install edge_tts`） |
| `pymupdf`（import 名是 `fitz`） | `pip install pymupdf`（或 `uv pip install pymupdf`） |
| `flask` | `pip install flask`（或 `uv pip install flask`） |
| `google` | `pip install google`（或 `uv pip install google`） |
| `google-genai` | `pip install google-genai`（或 `uv pip install google-genai`） |
| `image_backends` | `pip install image_backends`（或 `uv pip install image_backends`） |
| `image_sources` | `pip install image_sources`（或 `uv pip install image_sources`） |
| `lxml` | `pip install lxml`（或 `uv pip install lxml`） |
| `mammoth` | `pip install mammoth`（或 `uv pip install mammoth`） |
| `markdownify` | `pip install markdownify`（或 `uv pip install markdownify`） |
| `nbconvert` | `pip install nbconvert`（或 `uv pip install nbconvert`） |
| `nbformat` | `pip install nbformat`（或 `uv pip install nbformat`） |
| `numpy` | `pip install numpy`（或 `uv pip install numpy`） |
| `openpyxl` | `pip install openpyxl`（或 `uv pip install openpyxl`） |
| `pathops` | `pip install pathops`（或 `uv pip install pathops`） |
| `playwright` | `pip install playwright`（或 `uv pip install playwright`） |
| `python-pptx`（import 名是 `pptx`） | `pip install python-pptx`（或 `uv pip install python-pptx`） |
| `pptx_ooxml` | `pip install pptx_ooxml`（或 `uv pip install pptx_ooxml`） |
| `pptx_shapes` | `pip install pptx_shapes`（或 `uv pip install pptx_shapes`） |
| `project_management` | `pip install project_management`（或 `uv pip install project_management`） |
| `python-pptx` | `pip install python-pptx`（或 `uv pip install python-pptx`） |
| `rapidocr` | `pip install rapidocr`（或 `uv pip install rapidocr`） |
| `reportlab` | `pip install reportlab`（或 `uv pip install reportlab`） |
| `requests` | `pip install requests`（或 `uv pip install requests`） |
| `skia-pathops` | `pip install skia-pathops`（或 `uv pip install skia-pathops`） |
| `spec_review` | `pip install spec_review`（或 `uv pip install spec_review`） |
| `stable_whisper` | `pip install stable_whisper`（或 `uv pip install stable_whisper`） |
| `svg_editor` | `pip install svg_editor`（或 `uv pip install svg_editor`） |
| `svg_finalize` | `pip install svg_finalize`（或 `uv pip install svg_finalize`） |
| `svg_quality` | `pip install svg_quality`（或 `uv pip install svg_quality`） |
| `svglib` | `pip install svglib`（或 `uv pip install svglib`） |
| `template_import` | `pip install template_import`（或 `uv pip install template_import`） |
| `tiktoken` | `pip install tiktoken`（或 `uv pip install tiktoken`） |
| `tts_backends` | `pip install tts_backends`（或 `uv pip install tts_backends`） |
| `uharfbuzz` | `pip install uharfbuzz`（或 `uv pip install uharfbuzz`） |
| `urllib3` | `pip install urllib3`（或 `uv pip install urllib3`） |
| `werkzeug` | `pip install werkzeug`（或 `uv pip install werkzeug`） |
| `xlsxwriter` | `pip install xlsxwriter`（或 `uv pip install xlsxwriter`） |
| `pyyaml`（import 名是 `yaml`） | `pip install pyyaml`（或 `uv pip install pyyaml`） |

> Python 包装了还必须在同一个解释器里——`pip` 装到 A 环境、脚本用 B 解释器跑，是最常见的「明明装了却报错」。用 `python -c "import PIL"` 确认。

## 判定依据（抓到的原文片段）

- `requirements/pyproject: PyYAML`
- `requirements/pyproject: python-pptx`
- `requirements/pyproject: XlsxWriter`
- `requirements/pyproject: skia-pathops`
- `requirements/pyproject: uharfbuzz`
- `requirements/pyproject: edge-tts`
- `requirements/pyproject: PyMuPDF`
- `requirements/pyproject: mammoth`

> 这些是机器抓出来的，可能含误报。**如果你实际跑起来不缺这项，以实际为准**，并把误报反馈到 `tools/deps_scan.py`。
