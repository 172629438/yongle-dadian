# hana-research

`hana-research` is a lightweight, interactive literature-research Skill designed for [HanaAgent](https://github.com/liliMozi/openhanako). It helps a user move from a vague research interest to a clearer question, progressively retrieve academic evidence, inspect key full text, reason across studies, and preserve an auditable evidence boundary.

It keeps the evidence discipline of `codex-research` while adapting tool discovery, SessionFile handling, Office/PDF reading, state persistence, and installation to HanaAgent.

## What makes it HanaAgent-native

- Uses `web_search` and `web_fetch` for lightweight orientation when the field is unclear.
- Discovers optional MCP tools dynamically instead of hard-coding a connector inventory.
- Resolves visible files through UI context and uploaded files through SessionFile identity.
- Separates SessionFile identity from publication identity and located evidence.
- Uses available Office/PDF readers while preserving scanned-document and truncation limits.
- Treats HanaAgent memory as continuity context, never as scientific evidence.
- Can maintain and stage one `research_state.md` for long or resumable work.
- Supports subagent delegation without surrendering the main evidence ledger.

## Installation

Install the complete `hana-research` folder or its zip through HanaAgent's current Skill installation flow. A published Release may also provide a packaged `hana-research.skill` asset.

After installation, make the Skill available to the intended Agent using the controls exposed by the installed HanaAgent version. HanaAgent may load it automatically when a request matches the frontmatter description; current versions may also expose an explicit Skill picker.

Keeping the folder name `hana-research` is recommended for clarity.

## Optional academic search connector

The Skill does not bundle or operate an academic connector. For multi-source paper discovery and lawful full-text retrieval, configure:

- [openags/paper-search-mcp](https://github.com/openags/paper-search-mcp)

Add it through HanaAgent's current connector settings, then enable the connector and relevant tools for the target Agent. Capabilities differ by source and configuration; the Skill discovers current tools and checks what was actually retrieved.

The Skill never calls Sci-Hub. When a fallback tool exposes `use_scihub`, the Skill requires `false` explicitly.

Web orientation and user-provided paper analysis can still proceed without an academic MCP connector, with coverage limits stated.

## Example prompts

```text
我对结构电池感兴趣，但还不知道哪个问题值得做。先用轻量 Web 勘察和我梳理方向，在大规模检索论文前停下来确认。
```

```text
比较物理信息模型和纯数据驱动方法用于剩余寿命预测的证据。不要只排最高分，要处理数据集、边界条件和部署差异。
```

```text
当前打开的几篇论文对主导退化机制结论相反。先确认文件和论文身份，再判断冲突来自实验条件、测量方法还是竞争机制。
```

```text
读取 research_state.md，继续处理尚未核验的全文和机制问题，不要从头检索。
```

## Skill structure

```text
hana-research/
├─ SKILL.md
└─ references/
   ├─ hanaagent-tool-routing.md
   ├─ interactive-workflow.md
   ├─ search-strategy.md
   ├─ evidence-reasoning.md
   └─ research-state-and-delivery.md
```

## Boundaries

The Skill does not:

- install or operate an MCP service;
- create a Plugin, source adapter, database, or download infrastructure;
- bypass paywalls or use Sci-Hub;
- guarantee exhaustive literature coverage;
- treat journal prestige or citation count as evidence quality;
- turn metadata, snippets, abstracts, or candidate PDFs into stronger evidence states automatically;
- treat repeated publications as independent studies;
- upgrade association or plausibility into causation;
- treat HanaAgent memory or summaries as scientific sources;
- claim completion of a formal systematic review without its full protocol;
- replace experiments, domain experts, or human verification of consequential details.

## Relationship to codex-research

This is an independent HanaAgent adaptation of [LIU-31415/codex-research](https://github.com/LIU-31415/codex-research). The two Skills share an evidence protocol but keep platform-specific tool and installation instructions separate.

## License

MIT
