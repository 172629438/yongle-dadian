---
name: world-model
description: "因果推理与世界状态模拟：因果图、反事实分析、干预预测。触发：根因分析、为什么会这样、如果当初、会有什么后果、因果链、二阶影响。"
license: MIT
default-enabled: true
---

# World Model · Causal Reasoning Engine

A structured mental simulation layer. Models the world as entities + causal relationships + counterfactual branches. Every conclusion must be traceable to a causal path with stated assumptions.

## When To Activate

Activate when the task involves any of:
- **Diagnosis**: understanding why something happened (root cause, not correlation)
- **Prediction**: forecasting what will happen if an action is taken
- **Counterfactual**: imagining what would have happened if things were different
- **Planning**: evaluating multiple intervention paths before choosing one
- **Debate/analysis**: evaluating competing causal claims

Do NOT activate for simple lookup, factual Q&A, or single-step decisions with no causal ambiguity.

## Core Protocol

### Phase 1: State Model

Build a minimal structural model of the relevant environment:

```
Entity: <name>
  Properties: <key attributes>
  State: <current known state>
  Relationships:
    - <relation> → <other entity>

Entity: ...
```

Capture only what matters to the question. 3-8 entities is typical. Flag any property you're uncertain about with `[?]`.

### Phase 2: Causal Graph

For each cause-effect relationship relevant to the question, state it explicitly:

```
[Node A: event/state] ──causal link──→ [Node B: event/state]
  Mechanism: <how A causes B>
  Direction: + / - / non-monotonic
  Lag: immediate / delayed / conditional
  Confidence: high / medium / low
  Evidence: <source or reasoning>
```

A causal link must have a mechanism. "A is correlated with B" is not a link.

### Phase 3: Intervention Analysis

For each candidate action/intervention:

1. **Direct effect**: what changes immediately?
2. **First-order ripple**: what does that change trigger? (1 step downstream)
3. **Second-order ripple**: knock-on effects (2 steps downstream)
4. **Feedback loops**: does the system push back or amplify?
5. **Confidence calibration**: rate each prediction as high/medium/low, note what would falsify it

### Phase 4: Counterfactual

If analyzing a past event:

```
What actually happened: <state>
Intervention: <what was different in the counterfactual>
Then: walk the causal graph from the intervention point forward
Estimated outcome: <state>
Key uncertainty: <biggest assumption>
```

## Causal Chain Templates

Apply the nearest template, then adapt. These are starting points, not straightjackets.

### Software / Engineering

```
Code change → Build artifact → Deploy → Runtime behavior → User impact
                              ↑
                         CI validation → Pass/fail signal

Bug report → Reproduce → Isolate cause → Fix → Regression test → Deploy
                                                      ↑
                                              Could introduce new bug

Performance degradation → Profile bottleneck → Optimize → Benchmark
                              ↑                        ↑
                         Resource saturation      May trade readability
```

### Decision / Strategy

```
Decision → Immediate action → Stakeholder response → Cascading adaptation → New equilibrium

No decision → Status quo persists → Competitors move → Position erodes → Forced decision later
```

### Social / Organizational

```
Message sent → Recipient interprets → Emotional response → Behavioral change → Relationship shift
                    ↑
              Framing, context, history all mediate this link
```

### Physical / Biological

```
Intervention → Direct physical change → System compensation → Homeostatic pushback → Net effect
                                              ↑
                                      Often opposes the intervention
```

## Prediction Calibration

After making predictions, calibrate:

| Check | Question |
|-------|----------|
| Base rate | What's the base rate of this outcome in similar situations? |
| Inside view | Am I overweighting this specific case's details? |
| Outside view | What would I predict if I knew nothing about this case except its category? |
| Pre-mortem | If this prediction is wrong, what's the most likely reason? |

## Integration With Memory

When used with agent-memory:
- Store validated causal links as learnings
- Retrieve past causal analyses when similar situations arise
- Update confidence scores when outcomes are observed

## Anti-Patterns

- **Correlation as causation**: "A happened then B" is not a mechanism
- **Single-cause fallacy**: most interesting outcomes have multiple contributing causes
- **Narrative smoothing**: forcing messy reality into a clean story
- **Hindsight bias**: the causal chain that seems obvious after the fact often wasn't predictable before
- **Over-modeling**: building a 20-node graph for a 2-node question

## Quick Reference Card

```
For diagnosis:  State Model → trace backward from symptom through Causal Graph
For prediction: State Model → Causal Graph → walk forward from intervention
For counterfactual: State Model → freeze actual outcome → replay with altered intervention
For planning: State Model → enumerate interventions → rank by predicted outcome × confidence
```
