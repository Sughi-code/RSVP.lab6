(() => {
  const restricted = [...document.querySelectorAll('[data-copy-limit]')];
  const message = document.querySelector('#copy-status');
  if (!restricted.length || !message) return;

  const show = () => {
    message.hidden = false;
    message.textContent = 'Copying is disabled for this text. You can share the page link or use a linked edition.';
  };

  document.addEventListener('copy', (event) => {
    if (event.target instanceof Element && event.target.closest('input, textarea, [contenteditable]')) return;
    const selection = document.getSelection();
    if (!selection || selection.isCollapsed) return;
    const range = selection.getRangeAt(0);
    if (restricted.some((paragraph) => range.intersectsNode(paragraph)) ||
        (range.commonAncestorContainer.parentElement || document.body).closest('main')) {
      event.preventDefault();
      show();
    }
  });

  document.addEventListener('dragstart', (event) => {
    if (event.target instanceof Element && event.target.closest('main')) {
      event.preventDefault();
      show();
    }
  });
})();
