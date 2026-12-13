// Extract all design tokens from CSS for computable analysis
(function() {
  const tokens = { colors: new Set(), spacings: new Set(), fonts: new Set(), radii: new Set() };
  for (const sheet of document.styleSheets) {
    try {
      for (const rule of sheet.cssRules) {
        if (rule.style) {
          for (let i = 0; i < rule.style.length; i++) {
            const prop = rule.style[i];
            const val = rule.style.getPropertyValue(prop);
            if (prop.startsWith('--color')) tokens.colors.add(val);
            if (prop.startsWith('--spacing')) tokens.spacings.add(val);
            if (prop.startsWith('--font')) tokens.fonts.add(val);
            if (prop.startsWith('--radius')) tokens.radii.add(val);
          }
        }
      }
    } catch(e) {}
  }
  console.log('DESIGN_TOKENS:', JSON.stringify({
    color_count: tokens.colors.size,
    spacing_count: tokens.spacings.size,
    font_count: tokens.fonts.size,
    radius_count: tokens.radii.size,
    verdict: tokens.colors.size >= 3 && tokens.spacings.size >= 4 ? 'WELL_TOKENIZED' : 'NEEDS_MORE_TOKENS'
  }));
})();
