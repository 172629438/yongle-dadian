# 依赖与环境 · seo-audit

> 本文件由 `tools/gen_deps_md.py` 从 `_deps.json` 生成。改了技能内容要重跑 `python tools/deps_scan.py && python tools/gen_deps_md.py`。

**判定：需要 Python 包。** 缺了它技能会直接报 ImportError，跑不起来。

## Python 包

| 包 | 装法 |
|---|---|
| `backlinks_auth` | `pip install backlinks_auth`（或 `uv pip install backlinks_auth`） |
| `beautifulsoup4`（import 名是 `bs4`） | `pip install beautifulsoup4`（或 `uv pip install beautifulsoup4`） |
| `drift_baseline` | `pip install drift_baseline`（或 `uv pip install drift_baseline`） |
| `fetch_page` | `pip install fetch_page`（或 `uv pip install fetch_page`） |
| `google` | `pip install google`（或 `uv pip install google`） |
| `google_auth` | `pip install google_auth`（或 `uv pip install google_auth`） |
| `googleapiclient` | `pip install googleapiclient`（或 `uv pip install googleapiclient`） |
| `htmldate` | `pip install htmldate`（或 `uv pip install htmldate`） |
| `lib` | `pip install lib`（或 `uv pip install lib`） |
| `lxml` | `pip install lxml`（或 `uv pip install lxml`） |
| `matplotlib` | `pip install matplotlib`（或 `uv pip install matplotlib`） |
| `numpy` | `pip install numpy`（或 `uv pip install numpy`） |
| `openpyxl` | `pip install openpyxl`（或 `uv pip install openpyxl`） |
| `parse_html` | `pip install parse_html`（或 `uv pip install parse_html`） |
| `playwright` | `pip install playwright`（或 `uv pip install playwright`） |
| `pypdf` | `pip install pypdf`（或 `uv pip install pypdf`） |
| `render_page` | `pip install render_page`（或 `uv pip install render_page`） |
| `requests` | `pip install requests`（或 `uv pip install requests`） |
| `trafilatura` | `pip install trafilatura`（或 `uv pip install trafilatura`） |
| `url_safety` | `pip install url_safety`（或 `uv pip install url_safety`） |
| `weasyprint` | `pip install weasyprint`（或 `uv pip install weasyprint`） |

> Python 包装了还必须在同一个解释器里——`pip` 装到 A 环境、脚本用 B 解释器跑，是最常见的「明明装了却报错」。用 `python -c "import backlinks_auth"` 确认。

## 判定依据（抓到的原文片段）

- `import: backlinks_auth`
- `import: bs4`
- `import: drift_baseline`
- `import: fetch_page`
- `import: google`
- `import: google_auth`
- `import: googleapiclient`
- `import: htmldate`

> 这些是机器抓出来的，可能含误报。**如果你实际跑起来不缺这项，以实际为准**，并把误报反馈到 `tools/deps_scan.py`。
