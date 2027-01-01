(() => {
  const cards = Array.from(document.querySelectorAll('#levels .levels > div'));
  if (!cards.length || !('IntersectionObserver' in window) ||
      window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  // Content is always visible without JavaScript; only decorative movement is added.
  const order = new Map(cards.map((card, index) => [card, index]));
  const observer = new IntersectionObserver(entries => {
    entries.filter(entry => entry.isIntersecting)
      .sort((a, b) => order.get(a.target) - order.get(b.target))
      .forEach((entry, index) => {
        const card = entry.target;
        card.style.setProperty('--tonforce-level-delay', Math.min(index, 7) * 55 + 'ms');
        card.classList.add('level-entered');
        observer.unobserve(card);
      });
  }, {threshold: 0.16, rootMargin: '0px 0px -3% 0px'});
  cards.forEach(card => observer.observe(card));
})();
