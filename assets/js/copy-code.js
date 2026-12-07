// assets/js/copy-code.js
document.addEventListener('DOMContentLoaded', () => {
  // Находим все блоки кода по CSS-классам: .code-block (новые) и .historical-fact (старые, обратная совместимость)
  const blocks = document.querySelectorAll('.code-block, .historical-fact');

  blocks.forEach((block) => {
    // Создаём кнопку
    const btn = document.createElement('button');
    btn.className = 'copy-code-btn';
    btn.textContent = 'Copy';
    btn.setAttribute('aria-label', 'Copy code to clipboard');
    btn.type = 'button';

    // Обработчик клика
    btn.addEventListener('click', async () => {
      // Находим <code> внутри блока
      const codeEl = block.querySelector('code');
      if (!codeEl) return;

      // Получаем текст кода (без HTML-тегов)
      const text = codeEl.innerText;

      try {
        // Копируем в буфер обмена
        await navigator.clipboard.writeText(text);

        // Меняем текст кнопки на «Copied!» на 2 секунды
        btn.textContent = 'Copied!';
        btn.classList.add('copied');

        setTimeout(() => {
          btn.textContent = 'Copy';
          btn.classList.remove('copied');
        }, 2000);
      } catch (err) {
        // Fallback для старых браузеров или если clipboard API недоступен
        const textarea = document.createElement('textarea');
        textarea.value = text;
        textarea.style.position = 'fixed';
        textarea.style.opacity = '0';
        document.body.appendChild(textarea);
        textarea.select();
        try {
          document.execCommand('copy');
          btn.textContent = 'Copied!';
          btn.classList.add('copied');
          setTimeout(() => {
            btn.textContent = 'Copy';
            btn.classList.remove('copied');
          }, 2000);
        } catch (e) {
          btn.textContent = 'Error';
          setTimeout(() => { btn.textContent = 'Copy'; }, 2000);
        }
        document.body.removeChild(textarea);
      }
    });

    // Добавляем кнопку в блок
    block.appendChild(btn);
  });
});
