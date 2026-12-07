"""Add keyboard stepping to the sequencing illustration in slideshow mode."""
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[1]
script='''<script id="sequencing-keyboard-navigation">
// Prime matched elements before Reveal exposes the destination slide.
// Bento's morph renderer otherwise waits for its first animation tick.
window.addEventListener('click', function (event) {
  const link = event.target instanceof Element ? event.target.closest('[data-link]') : null;
  if (!link || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const source = link.closest('.bento-present-overlay section.present .bento-slide');
  if (!source || !(source.dataset.slideId.startsWith('s04-principle') || source.dataset.slideId === 's06' || source.dataset.slideId.startsWith('s06-zoom-') || source.dataset.slideId === 's07' || source.dataset.slideId.startsWith('s07-step-') || source.dataset.slideId === 's09' || source.dataset.slideId.startsWith('s09-indel-'))) return;
  const targetId = link.dataset.link;
  if (!targetId || !(targetId.startsWith('s04-principle') || targetId === 's06' || targetId.startsWith('s06-zoom-') || targetId === 's07' || targetId.startsWith('s07-step-') || targetId === 's09' || targetId.startsWith('s09-indel-'))) return;
  const overlay = source.closest('.bento-present-overlay');
  const destination = overlay.querySelector('.bento-slide[data-slide-id="' + CSS.escape(targetId) + '"]');
  if (!destination) return;
  const doc = window.bento.read();
  const from = doc.slides.find(s => s.id === source.dataset.slideId);
  const to = doc.slides.find(s => s.id === targetId);
  if (!from || !to) return;
  const previous = new Map(from.elements.map(e => [e.id, e]));
  for (const e of to.elements) {
    const start = previous.get(e.id);
    if (!start || (start.x === e.x && start.y === e.y && start.w === e.w && start.h === e.h)) continue;
    const node = destination.querySelector('[data-el-id="' + CSS.escape(e.id) + '"]');
    if (!node) continue;
    // Reveal/GSAP can reset transforms once more while entering a state.
    // Keep the moving duplicate hidden through that setup; the pool stays visible.
    node.style.visibility = 'hidden';
    window.setTimeout(() => { node.style.visibility = ''; }, 100);
    node.style.transformOrigin = '0 0';
    node.style.transform = 'translate(' + (start.x-e.x) + 'px,' + (start.y-e.y) + 'px) scale(' + (start.w/e.w) + ',' + (start.h/e.h) + ')';
  }
}, true);
window.addEventListener('keydown', function (event) {
  if (event.key !== 'ArrowRight' && event.key !== 'ArrowLeft' && event.code !== 'Space' && event.key !== ' ') return;
  if (event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
  const target = event.target;
  if (target instanceof Element && target.closest('input, textarea, select, [contenteditable="true"]')) return;
  const slide = document.querySelector('.bento-present-overlay .slides > section.present > .bento-slide');
  if (!slide) return;
  const id = slide.getAttribute('data-slide-id');
  const isQualityOpening = id === 's18' && event.key === 'ArrowLeft' &&
    slide.querySelector('[data-el-id="report-title"].bento-step-hidden');
  const isCopyNumberStep = id === 's12-cn-depth' || id?.startsWith('s12-cn-depth-step-');
  const isDepthStep = id === 's08' || id?.startsWith('s08-depth-step-');
  const isStagedIntro = /-intro-step-\\d+$/.test(id || '');
  const isUvStep = id === 's15' || id === 's15-uv-profile';
  const isReferenceStep = id === 's08-reference' || id?.startsWith('s08-reference-step-');
  const isWorkflowStep = id === 's17-workflow' || id?.startsWith('s17-workflow-step-');
  const isStructuralStep = id === 's14' || id?.startsWith('s14-deletion-step-') ||
                           /^s14-(dup|inv|bnd)(-step-[1-3])?$/.test(id || '');
  if (!isQualityOpening && !isStagedIntro && !isDepthStep && !isReferenceStep && !isStructuralStep && !isWorkflowStep && !isUvStep && !isCopyNumberStep && id !== 's09' && !id?.startsWith('s09-indel-') && id !== 's07' && !id?.startsWith('s07-step-') && id !== 's06' && !id?.startsWith('s06-zoom-') && id !== 's04-principle' && !/^s04-principle-step-\\d+$/.test(id || '')) return;
  const control = slide.querySelector(event.key === 'ArrowLeft' ? '[data-el-id="prev-button"]' : '[data-el-id="next-label"]');
  if (!control) return;
  event.preventDefault();
  event.stopImmediatePropagation();
  if (!event.repeat) control.click();
}, true);
// Wait for Bento to initialise the reveal before moving the chromosome 16 line.
new MutationObserver(records => {
  for (const {target, oldValue} of records) {
    if (target.getAttribute('data-el-id') !== 'vaf-review-added-calculation') continue;
    const slide = target.closest('.bento-present-overlay [data-slide-id="s12-cn-vaf-check"]');
    if (!slide) continue;
    const hidden = target.classList.contains('bento-step-hidden');
    if (hidden || oldValue?.split(' ').includes('bento-step-hidden')) {
      slide.classList.toggle('bento-vaf-adjusted', !hidden);
    }
  }
}).observe(document.body, {subtree: true, attributeFilter: ['class'], attributeOldValue: true});
</script>'''
css='<style id="sequencing-navigation-style">.bento-present-overlay:has(section.present > .bento-slide[data-slide-id^="s04-principle"]) .controls,.bento-present-overlay:has(section.present > .bento-slide[data-slide-id^="s08-reference"]) .controls,.bento-present-overlay:has(section.present > .bento-slide[data-slide-id="s08"]) .controls,.bento-present-overlay:has(section.present > .bento-slide[data-slide-id^="s08-depth-step-"]) .controls,.bento-present-overlay:has(section.present > .bento-slide[data-slide-id="s06"]) .controls,.bento-present-overlay:has(section.present > .bento-slide[data-slide-id^="s06-zoom-"]) .controls,.bento-present-overlay:has(section.present > .bento-slide[data-slide-id="s07"]) .controls,.bento-present-overlay:has(section.present > .bento-slide[data-slide-id^="s07-step-"]) .controls,.bento-present-overlay:has(section.present > .bento-slide[data-slide-id="s09"]) .controls,.bento-present-overlay:has(section.present > .bento-slide[data-slide-id^="s09-indel-"]) .controls,.bento-present-overlay:has(section.present > .bento-slide[data-slide-id^="s12-cn-depth"]) .controls {display:none !important;}</style>'


def install_navigation(raw):
    for tag, identifier in (
        ('script', 'sequencing-keyboard-navigation'),
        ('style', 'sequencing-navigation-style'),
        ('style', 'signal-animation-style'),
    ):
        raw = re.sub(fr'<{tag} id="{identifier}">[\s\S]*?</{tag}>\s*', '', raw)
    signal_css = (ROOT / 'src' / 'signal-animation.css').read_text(encoding='utf-8')
    return raw.replace(
        '</body>',
        css + '\n' + script + '\n'
        + f'<style id="signal-animation-style">{signal_css}</style>\n</body>',
        1,
    )


if __name__ == '__main__':
    deck_path = ROOT / 'output' / 'Introduktion-til-klinisk-bioinformatik.bento.html'
    deck_path.write_text(install_navigation(deck_path.read_text(encoding='utf-8')), encoding='utf-8')
