// ===== Кликабельный короткий код (копирование в один клик) =====
document.addEventListener('click', function (e) {
  const el = e.target.closest('.copy-click');
  if (!el) return;
  const text = el.textContent.trim();
  navigator.clipboard.writeText(text).then(() => {
    const old = el.textContent;
    el.textContent = '✓ скопировано';
    el.classList.add('copied');
    setTimeout(() => {
      el.textContent = old;
      el.classList.remove('copied');
    }, 1200);
  });
});
// ===== Конец кликабельного кода =====
