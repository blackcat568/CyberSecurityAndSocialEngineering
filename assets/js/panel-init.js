(function() {
  const panel = document.getElementById('article-panel');
  const toggle = document.getElementById('panel-toggle');
  if (!panel || !toggle) return;

  // Ширина экрана (в пикселях), до которой панель закрывается при клике снаружи.
  // 1024px охватывает смартфоны и планшеты (включая горизонтальную ориентацию).
  const MOBILE_BREAKPOINT = 1024;

  // Определяем язык: сначала <html lang="...">, затем fallback по URL
  function detectLang() {
    const htmlLang = (document.documentElement.lang || '').toLowerCase();
    if (htmlLang.startsWith('ru')) return 'ru';
    if (htmlLang.startsWith('en')) return 'en';
    const path = window.location.pathname.toLowerCase();
    return path.includes('-rus') ? 'ru' : 'en';
  }

  const lang = detectLang();
  const labels = {
    ru: { open: '📚 Статьи',   close: '📚 Свернуть' },
    en: { open: '📚 Articles', close: '📚 Collapse' }
  };

  let isOpen = false;

  // Единая функция управления состоянием панели
  function setPanelState(open) {
    isOpen = open;
    panel.style.left = isOpen ? '0px' : '-320px';
    toggle.textContent = isOpen ? labels[lang].close : labels[lang].open;
  }

  // Ставим стартовый текст кнопки (на случай, если в HTML стоит не тот)
  toggle.textContent = labels[lang].open;

  // Клик по самой кнопке
  toggle.addEventListener('click', function() {
    setPanelState(!isOpen);
  });

  // Закрытие при клике вне панели на узких экранах
  document.addEventListener('click', function(event) {
    // 1. Если панель уже закрыта — ничего не делаем
    if (!isOpen) return;

    // 2. На широких экранах оставляем панель открытой
    if (window.innerWidth > MOBILE_BREAKPOINT) return;

    // 3. Не закрываем, если пользователь просто выделил текст в статье мышью
    const selection = window.getSelection();
    if (selection && selection.toString().length > 0) return;

    // 4. Проверяем, что клик был НЕ внутри панели и НЕ по кнопке открытия
    const isClickInsidePanel = panel.contains(event.target);
    const isClickOnToggle = toggle.contains(event.target);

    if (!isClickInsidePanel && !isClickOnToggle) {
      setPanelState(false);
    }
  });
  
  // Оптимизированное скрытие кнопки при скролле (через requestAnimationFrame без тормозов на длинных статьях)
  let lastY = window.scrollY;
  let upDistance = 0;
  let isHidden = false; // Запоминаем текущее состояние кнопки, чтобы не дёргать DOM лишний раз
  let ticking = false;  // Защита от запуска чаще 1 раза за кадр анимации

  window.addEventListener('scroll', function() {
    if (ticking) return;
    ticking = true;

    window.requestAnimationFrame(function() {
      if (window.innerWidth > MOBILE_BREAKPOINT || isOpen) {
        if (isHidden) {
          toggle.classList.remove('is-hidden');
          isHidden = false;
        }
        lastY = window.scrollY;
        ticking = false;
        return;
      }

      const currentY = window.scrollY;
      const diff = currentY - lastY;

      if (diff > 0 && currentY > 50) {
        upDistance = 0;
        if (!isHidden) {
          toggle.classList.add('is-hidden');
          isHidden = true;
        }
      } else if (diff < 0) {
        upDistance += Math.abs(diff);
        if ((upDistance > 15 || currentY <= 50) && isHidden) {
          toggle.classList.remove('is-hidden');
          isHidden = false;
        }
      }

      lastY = currentY;
      ticking = false;
    });
  }, { passive: true });


})();
