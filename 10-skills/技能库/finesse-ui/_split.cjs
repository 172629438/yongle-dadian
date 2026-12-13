// 把 finesse-ui 的 SKILL.md 拆到 50KB 以下：reference 索引表 + §0 Brand Read 外移
const fs = require('fs');
const path = require('path');
const p = path.join(__dirname, 'SKILL.md');
const raw = fs.readFileSync(p, 'utf8');
const lines = raw.split(/\r?\n/);
const idx = (n) => n - 1; // 1-based -> 0-based

const head = lines.slice(0, idx(49));        // 1..48
const refTable = lines.slice(idx(49), idx(88)); // 49..87
const cmds = lines.slice(idx(88), idx(127));  // 88..126
const brandRead = lines.slice(idx(127), idx(313)); // 127..312
const rest = lines.slice(idx(313));           // 313..end

if (!lines[idx(49)].startsWith('The `references/*.md`')) throw new Error('49 行不匹配: ' + JSON.stringify(lines[idx(49)]));
if (!lines[87].startsWith('## Commands')) throw new Error('88 行不匹配: ' + JSON.stringify(lines[87]));
if (!lines[126].startsWith('## 0. BRAND READ')) throw new Error('127 行不匹配: ' + JSON.stringify(lines[126]));
if (!lines[312].startsWith('## 1. THE THREE DIALS')) throw new Error('313 行不匹配: ' + JSON.stringify(lines[312]));

// 1. references/_index.md
const indexDoc = `# finesse reference 索引

> 从 SKILL.md 拆出的完整路由表。选一个阶段需要的，不要一次全读。

${refTable.join('\n').replace(/^The `references\/\*\.md` files are the deep material.*$/m, 'The `references/*.md` files are the deep material. Load the one you need for the current phase — do not inline all of them.').replace(/\n---\s*$/, '')}
`;
fs.writeFileSync(path.join(__dirname, 'references', '_index.md'), indexDoc, 'utf8');

// 2. references/brand-read.md
const brandDoc = `# §0 BRAND READ（写代码前的第一步）

> 从 SKILL.md 移出的完整章节。SKILL.md 保留摘要与指针，执行时以本文件为准。

${brandRead.join('\n')}
`;
fs.writeFileSync(path.join(__dirname, 'references', 'brand-read.md'), brandDoc, 'utf8');

// 3. 新 SKILL.md
const pointerIndex = [
  '',
  '完整 reference 路由表已外移：见 `references/_index.md`（32 份按阶段加载，不要一次全读）。',
  '',
];
const pointerBrand = [
  '## 0. BRAND READ（摘要 · 全文见 references/brand-read.md）',
  '',
  '**写代码前必读** `references/brand-read.md`：判 register（brand / product / commerce / h5）→ 输出 Design Read（坐标行 + 用户可否决的 `You\'ll see:` 行 + `Images:` 行 + 两个最可能的反对 + 轮转声明）→ 断言方向，不轮询；含糊时只问一个问题。§0.D 反默认纪律与 §0.E 档位映射同在该文件。',
  '',
];
const next = [...head, ...pointerIndex, ...cmds, ...pointerBrand, ...rest].join('\n');
fs.writeFileSync(p, next, 'utf8');

const kb = (s) => (Buffer.byteLength(s, 'utf8') / 1024).toFixed(1);
console.log('新 SKILL.md =', kb(next), 'KB');
console.log('_index.md =', kb(indexDoc), 'KB');
console.log('brand-read.md =', kb(brandDoc), 'KB');
