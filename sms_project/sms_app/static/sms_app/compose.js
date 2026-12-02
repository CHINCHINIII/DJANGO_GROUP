// Live character counter, SMS part estimate, preview and contact picker for the Send page.
(function () {
  const msg = document.getElementById('id_message');
  const to = document.getElementById('id_recipient');
  if (!msg || !to) return;
  const picker = document.getElementById('contact-picker');
  const charCount = document.getElementById('char-count');
  const segCount = document.getElementById('segment-count');
  const previewBody = document.getElementById('preview-body');
  const previewTo = document.getElementById('preview-to');
  const form = document.getElementById('sms-form');
  const max = parseInt(msg.getAttribute('maxlength'), 10);

  // GSM-7 basic character set; anything else (emoji, ñ in some cases) forces Unicode: 70 chars per part.
  const GSM = /^[@£$¥èéùìòÇ\nØø\rÅåΔ_ΦΓΛΩΠΨΣΘΞÆæßÉ !"#¤%&'()*+,\-./0-9:;<=>?¡A-ZÄÖÑÜ§¿a-zäöñüà^{}\\\[~\]|€]*$/;

  function parts(text) {
    if (!text.length) return { n: 0, gsm: true };
    const gsm = GSM.test(text);
    const single = gsm ? 160 : 70, multi = gsm ? 153 : 67;
    return { n: text.length <= single ? 1 : Math.ceil(text.length / multi), gsm };
  }

  function update() {
    const text = msg.value;
    charCount.textContent = `${text.length} / ${max}`;
    charCount.classList.toggle('near', text.length > max * 0.9);
    const p = parts(text);
    segCount.textContent = `${p.n} SMS part${p.n === 1 ? '' : 's'}${p.n && !p.gsm ? ' (Unicode: 70 characters per part)' : ''}`;
    if (text.trim()) {
      previewBody.textContent = text;
    } else {
      previewBody.innerHTML = '<span class="placeholder">Your message will appear here as the recipient will read it.</span>';
    }
    previewTo.textContent = to.value.trim() || 'no number yet';
  }

  msg.addEventListener('input', update);
  to.addEventListener('input', update);
  if (picker) {
    picker.addEventListener('change', () => {
      if (picker.value) { to.value = picker.value; update(); }
    });
  }
  form.addEventListener('submit', () => {
    const btn = document.getElementById('send-btn');
    btn.disabled = true;
    btn.querySelector('span').textContent = 'Sending…';
  });
  // Re-enable the button if the page is restored from the back/forward cache.
  window.addEventListener('pageshow', () => {
    const btn = document.getElementById('send-btn');
    btn.disabled = false;
    btn.querySelector('span').textContent = 'Send SMS';
  });
  update();
})();
