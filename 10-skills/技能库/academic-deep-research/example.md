# Deep Research Example Workflow

## User Request
> "I need to understand the current state of AI coding assistants. What's the landscape, who are the players, and what should I know if I'm choosing one for my team?"

---

## Phase 1: Initial Engagement (STOP POINT)

**Clarifying Questions:**
1. What is the primary question or problem you're trying to solve — are you replacing an existing tool, or is this a first adoption?
2. What depth of analysis do you need — a quick landscape overview, or exhaustive technical and security analysis?
3. Are there specific constraints — budget limits, security requirements, or integration needs with your existing stack?

**User Response:**
> "First adoption, need exhaustive analysis for a 15-person engineering team using VS Code. Security is paramount because we handle healthcare data. Budget is flexible if the value is there."

**Reflection:**
> "So you need a comprehensive, security-focused analysis of AI coding assistants for healthcare software development. The research must prioritize security certifications, data handling practices, and HIPAA compliance considerations alongside technical capabilities. I'll investigate market players, security frameworks, real-world healthcare adoption, and implementation considerations for regulated environments."

---

## Phase 2: Research Planning (STOP POINT)

### Major Themes Identified

| Theme | Key Questions | Approach |
|-------|---------------|----------|
| **1. Market Landscape** | Who are the major players? Market share? Differentiation? | Broad search + competitive analysis |
| **2. Security & Compliance** | How is code handled? SOC 2? HIPAA? On-prem options? | Deep dive on security docs, compliance certifications |
| **3. Technical Capabilities** | Context understanding, language support, IDE integration | Feature comparison, benchmark analysis |
| **4. Healthcare-Specific** | Healthcare adoption, PHI handling, regulatory alignment | Specialized sources, case studies |
| **5. Implementation & ROI** | Setup complexity, productivity data, pricing models | Real-world reports, cost analysis |

### Expected Deliverables
- Comprehensive research paper (20-30 pages equivalent)
- APA citations throughout (1-2 per paragraph)
- Security-focused recommendations for healthcare
- Implementation roadmap

---

## Phase 3: Research Cycles (Auto-Execute, No Stops)

### Theme 1: Market Landscape — Cycle 1

**Tool:** `web_search query="AI coding assistants 2024 2025 market landscape comparison" count=20`

**Analysis:**
The search reveals a market dominated by GitHub Copilot with significant paid subscriber base, representing first-mover advantage. Competitors have emerged with differentiation around context windows and privacy. Enterprise features are becoming the primary battleground.

Initial hypotheses: (1) Market is consolidating around major players, (2) Differentiation is shifting to context understanding and privacy, (3) Enterprise features are the key battleground.

**Gaps Identified:**
- Limited independent market share data
- Unclear international market distribution
- Need deeper analysis on enterprise vs. individual adoption

---

### Theme 1: Market Landscape — Cycle 2

**Tool:** `web_fetch` on primary sources for key players

**Analysis:**
Fetching primary sources reveals nuances that challenge initial assumptions. Market segmentation by use case (individual vs. enterprise) and geographic variation emerge as important factors. The evidence suggests parallel market development rather than winner-take-all dynamics.

**Connections to Cycle 1:**
The consolidation hypothesis needs refinement — the market supports multiple successful players in different segments.

**Remaining Uncertainties:**
- Private company user numbers undisclosed
- Enterprise adoption rates poorly documented

---

*(This pattern continues for all themes. The example demonstrates the two-cycle per theme structure, analysis between tool calls, and narrative synthesis.)*
