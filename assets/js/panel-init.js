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
  
  // Скрытие кнопки при скролле вниз и возврат при прокрутке вверх (только на экранах <= 1024px)
  let lastY = window.scrollY;
  let upDistance = 0; // Дистанция непрерывного скролла вверх (в пикселях)

  window.addEventListener('scroll', function() {
    if (window.innerWidth > MOBILE_BREAKPOINT || isOpen) return; // На ПК и при открытой панели не прячем

    const currentY = window.scrollY;
    const diff = currentY - lastY; // > 0 скролл вниз, < 0 скролл вверх

    if (diff > 0 && currentY > 50) {
      // Вниз (ниже 50px от верха): сбрасываем счётчик подъёма и прячем кнопку
      upDistance = 0;
      toggle.classList.add('is-hidden');
    } else if (diff < 0) {
      // Вверх: копим дистанцию; при сдвиге > 15px (чувствительность) или у верха страницы — показываем
      upDistance += Math.abs(diff);
      if (upDistance > 15 || currentY <= 50) {
        toggle.classList.remove('is-hidden');
      }
    }

    lastY = currentY;
  }, { passive: true });

})();
