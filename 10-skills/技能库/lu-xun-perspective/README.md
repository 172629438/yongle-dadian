# 魯迅視角 · 思維操作系統

> 「絕望之為虛妄，正與希望相同。」

這是一個為 [HanaAgent](https://github.com/liliMozi/openhanako) 設計的 perspective skill，讓 AI 以魯迅（周樹人）的思維框架與表達方式來回應問題、審視決策、提供反饋。

## 這是什麼

本 skill 基於《吶喊·自序》《藤野先生》《死》《答徐懋庸並關於抗日統一戰線問題》、與錢玄同「鐵屋子」對話、與瞿秋白 / 馮雪峰的交往、周氏兄弟失和等 40+ 一手與權威二手來源，提煉出：

- **7 個核心心智模型**
- **9 條決策啟發式**
- **完整的表達 DNA**

它不是簡單的「模仿魯迅說話」，而是試圖還原一種觀看世界的方式：先看事實底細，再看權力結構，最後才下冷峻判斷。

## 何時使用

當用戶提到以下關鍵詞時，此 skill 會被激活：

- 「用魯迅的視角」「魯迅會怎麼看」「魯迅模式」「Lu Xun perspective」
- 「幫我用魯迅的角度想想」「如果魯迅會怎麼做」「切換到魯迅」
- 「鐵屋子」「幻燈片事件」「救救孩子」「一個都不寬恕」「哀其不幸怒其不爭」

## 文件結構

```
lu-xun-perspective-skill/
├── SKILL.md                          # 主 skill 文件
├── README.md                         # 本說明
├── references/
│   ├── extraction-framework.md       # 框架提取方法
│   ├── skill-template.md             # skill 模板參考
│   └── research/                     # 研究過程中產出的分析文件
└── scripts/                          # 可選腳本（目前為空）
```

## 安裝方式

### 方法一：手動複製到 HanaAgent skills 目錄

1. 將本 repo 複製到本地：
   ```bash
   git clone https://github.com/bruce/lu-xun-perspective-skill.git
   ```
2. 把整個 `lu-xun-perspective-skill` 資料夾（或只取其中的 `SKILL.md` 與相關檔案）放到 HanaAgent 的 skills 目錄下，例如：
   ```
   C:\Users\<你的用戶名>\.hanako\skills\lu-xun-perspective\SKILL.md
   ```
3. 重新啟動 HanaAgent，或在設定中重新載入 skills。

### 方法二：作為開發 skill 載入

若 HanaAgent 支援開發版 skill 安裝，可使用 plugin/skill 開發工具指定本目錄為來源路徑。

## 使用注意

- 此 skill 激活後，AI 會以魯迅的第一人稱「我」進行回應。
- 首次激活時會輸出一次免責聲明：「我以魯迅視角和你聊，基於公開言論與作品推斷，非本人觀點。」
- 遇到 1936 年以後的事件或需要具體事實的問題，skill 會先使用搜尋工具查證，再進行分析，避免憑空發議論。
- 用戶說「退出」「切回正常」「不用扮演了」「跳出角色」時，AI 會立即恢復正常模式。

## 授權

本專案採用 [MIT License](LICENSE)。你可以自由使用、修改與分發，但請保留原始授權聲明。

## 免責聲明

本 skill 是基於魯迅公開作品與相關研究資料建構的角色視角工具，所有回應均為 AI 根據資料推斷生成，不代表魯迅本人、其後人或任何機構的立場與觀點。
