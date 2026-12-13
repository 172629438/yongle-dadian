---
name: skill-improver
description: "审查 SKILL.md 质量（6维度）给 A/B/C/D 评级与改进建议。Triggers: skill quality review, 技能质量审查, SKILL.md 体检. NOT for 创建技能→skill-creator。"
license: MIT
default-enabled: true
---

# Skill Improver · Automated Quality Audit

## Review Dimensions

### 1. Description Quality (25%)
- Is the description the ONLY trigger mechanism? (Skill body is NOT loaded before trigger)
- Does it cover the full range of use cases?
- Are trigger phrases specific enough to avoid false activation, broad enough to catch real use?
- Does it avoid keyword-stuffing while still being discoverable?

### 2. Trigger Accuracy (20%)
- Would a user's natural language request actually trigger this skill?
- Does the description match what the skill actually does?
- Are there gaps between stated triggers and actual capability?

### 3. Content Structure (15%)
- Clear sections with actionable headers?
- Progressive disclosure (most important first)?
- Code examples where relevant?
- Avoids walls of text?

### 4. Actionable Guidance (20%)
- Does the skill tell the agent WHAT to do, not just WHAT the topic is?
- Are there MUST/ALWAYS/NEVER mandates?
- Are outputs specified (format, structure)?
- Can the agent follow instructions without interpretation?

### 5. Scope Clarity (10%)
- Is the boundary clear (what this skill does vs doesn't do)?
- Are related skills referenced?
- Is the skill self-contained or dependent on others?

### 6. Anti-Pattern Detection (10%)
- No phantom tooling (referencing tools that don't exist)
- No library-as-skill (code instead of instructions)
- No reference-manual bloat (200+ lines of education instead of guidance)
- No vague directives ("be helpful", "do good work")

## Grading Scale

| Grade | Score | Meaning |
|-------|-------|---------|
| A | 85-100 | Production-ready, minimal interpretation needed |
| B | 70-84 | Good, minor improvements needed |
| C | 55-69 | Significant gaps, fix before relying on it |
| D | <55 | Needs complete rewrite |

## Improvement Formula

For C/D grade skills:
1. **Remove > Add**: Delete 60-80% first, then add behavioral mandates
2. **Add MUST/ALWAYS/NEVER**: Specific enforceable conventions
3. **Add output schemas**: What should the agent produce?
4. **Remove education**: Delete content the model already knows
5. **Narrow scope**: One skill = one clear purpose
6. **Expand description**: Cover all real use cases

## Usage

```
Review skill: "audit the <skill-name> skill"
Improve skill: "improve the <skill-name> skill based on the audit"
Batch review: "audit all installed skills"
```

---