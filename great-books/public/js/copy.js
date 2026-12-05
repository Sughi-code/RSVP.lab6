(() => {
  const restricted = [...document.querySelectorAll('[data-copy-limit]')];
  const message = document.querySelector('#copy-status');
  if (!restricted.length || !message) return;

  document.addEventListener('copy', (event) => {
    if (event.target instanceof Element && event.target.closest('input, textarea, [contenteditable]')) return;
    const selection = document.getSelection();
    if (!selection || selection.isCollapsed) return;
    const range = selection.getRangeAt(0);
    if (restricted.some((paragraph) => range.intersectsNode(paragraph))) {
      event.preventDefault();
      message.hidden = false;
      message.textContent = 'Copying is disabled for this annotation. You can share the page link or use a linked edition.';
    }
  });
})();
