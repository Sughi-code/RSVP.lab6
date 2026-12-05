(() => {
  const control = document.querySelector('#redirect-control');
  const button = document.querySelector('#cancel-redirect');
  const status = document.querySelector('#redirect-status');
  const timer = setTimeout(() => window.location.replace('/'), 20000);
  control.hidden = false;
  button.addEventListener('click', () => {
    clearTimeout(timer);
    control.hidden = true;
    status.textContent = 'Automatic return cancelled.';
  }, { once: true });
})();
