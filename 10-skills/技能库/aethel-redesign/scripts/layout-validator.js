// layout-validator.js
(function() {
  const report = { elements: [], violations: [] };
  const viewport = { w: window.innerWidth, h: window.innerHeight };

  // Extract all major layout elements
  document.querySelectorAll('header,main,footer,nav,aside,section,article,div[class*="container"],div[class*="wrapper"]').forEach(el => {
    const rect = el.getBoundingClientRect();
    const style = getComputedStyle(el);
    report.elements.push({
      tag: el.tagName,
      class: el.className?.slice(0, 50),
      rect: { x: +rect.x.toFixed(1), y: +rect.y.toFixed(1), w: +rect.width.toFixed(1), h: +rect.height.toFixed(1) },
      display: style.display, position: style.position,
      overflow: style.overflow, zIndex: style.zIndex
    });

    // Overflow detection
    if (rect.width > viewport.w + 10) violations.push({type:'HORIZONTAL_OVERFLOW', element: el.className, width: rect.width, viewport: viewport.w});
    if (rect.right > viewport.w && style.position !== 'fixed') violations.push({type:'OFFSCREEN_RIGHT', element: el.className});
    if (rect.left < -10) violations.push({type:'OFFSCREEN_LEFT', element: el.className});
  });

  // CSS Variable consistency check
  const usedVars = new Set();
  document.querySelectorAll('*').forEach(el => {
    const style = getComputedStyle(el);
    for (let i = 0; i < style.length; i++) {
      const val = style.getPropertyValue(style[i]);
      const matches = val.match(/var\(--[\w-]+\)/g);
      if (matches) matches.forEach(m => usedVars.add(m));
    }
  });

  const declaredVars = new Set();
  for (const sheet of document.styleSheets) {
    try {
      for (const rule of sheet.cssRules) {
        if (rule.style) {
          for (let i = 0; i < rule.style.length; i++) {
            if (rule.style[i].startsWith('--')) declaredVars.add('--' + rule.style[i]);
          }
        }
      }
    } catch(e) {} // cross-origin stylesheet
  }

  const missingVars = [...usedVars].filter(v => !declaredVars.has(v.replace('var(','').replace(')','')));

  report.css_variables = {
    declared: declaredVars.size,
    used: usedVars.size,
    missing: missingVars,
    consistency_score: declaredVars.size > 0 ? (1 - missingVars.length / usedVars.size) * 100 : 100
  };

  // Spacing consistency
  const margins = new Set(), paddings = new Set();
  document.querySelectorAll('*').forEach(el => {
    const s = getComputedStyle(el);
    margins.add(s.marginTop); margins.add(s.marginBottom);
    paddings.add(s.paddingTop); paddings.add(s.paddingBottom);
  });
  report.spacing = {
    unique_margins: [...margins].filter(m => m !== '0px').length,
    unique_paddings: [...paddings].filter(p => p !== '0px').length,
    score: [...margins, ...paddings].filter(v => v !== '0px').length <= 8 ? 'GOOD' : 'TOO_MANY_UNIQUE_VALUES'
  };

  console.log('LAYOUT_REPORT:', JSON.stringify({ violations, element_count: report.elements.length, ...report }, null, 2));
})();
