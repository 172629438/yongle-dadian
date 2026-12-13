// responsive-validator.js
const breakpoints = [320, 480, 768, 1024, 1280, 1440];
const results = [];
let idx = 0;

function test(w) {
  const iframe = document.createElement('iframe');
  iframe.style.cssText = `position:fixed;top:0;left:0;width:${w}px;height:100vh;border:none;z-index:99999`;
  iframe.src = window.location.href;
  document.body.appendChild(iframe);

  iframe.onload = () => {
    const doc = iframe.contentDocument;
    const overflowX = doc.documentElement.scrollWidth - w;
    const hasHorizontalScroll = overflowX > 5;
    const elementsOutside = Array.from(doc.querySelectorAll('*')).filter(el => {
      const r = el.getBoundingClientRect();
      return r.right > w + 10 || r.left < -10;
    }).length;

    results.push({ width: w, overflowX, hasHorizontalScroll, elementsOutsideViewport: elementsOutside });
    document.body.removeChild(iframe);

    idx++;
    if (idx < breakpoints.length) test(breakpoints[idx]);
    else console.log('RESPONSIVE_REPORT:', JSON.stringify({ breakpoints: results, all_pass: results.every(r => !r.hasHorizontalScroll) }));
  };
}
test(breakpoints[0]);
