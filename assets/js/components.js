/* ==========================================================================
   Components: contact form + certificate lightbox (native <dialog>).
   Add real EmailJS ids below only if EmailJS is configured for this site;
   otherwise the form opens the visitor's mail client with the message filled in.
   ========================================================================== */
(() => {
  'use strict';

  const EMAILJS_CONFIG = { serviceId: '', templateId: '', publicKey: '' };
  const CONTACT_EMAIL = 'eng.mohammadalsharawi@gmail.com';
  const hasEmailJS = () => Boolean(EMAILJS_CONFIG.serviceId && EMAILJS_CONFIG.templateId && EMAILJS_CONFIG.publicKey && window.emailjs);

  /* ---------- contact form ---------------------------------------------- */
  function initContactForm() {
    const form = document.getElementById('contact-form');
    if (!form) return;
    const status = form.querySelector('.form__status');
    const button = form.querySelector('button[type="submit"]');
    const say = (msg, kind) => {
      status.textContent = msg;
      status.className = 'form__status' + (kind ? ' is-' + kind : '');
    };

    form.addEventListener('input', e => e.target.closest('.field')?.classList.remove('is-invalid'));

    form.addEventListener('submit', async event => {
      event.preventDefault();
      const data = new FormData(form);
      const name = String(data.get('name') || '').trim();
      const email = String(data.get('email') || '').trim();
      const subject = String(data.get('subject') || '').trim() || 'Portfolio contact';
      const message = String(data.get('message') || '').trim();

      const invalid = [];
      if (!name) invalid.push('name');
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) invalid.push('email');
      if (!message) invalid.push('message');
      form.querySelectorAll('.field').forEach(f => f.classList.toggle('is-invalid', invalid.includes(f.querySelector('input, textarea').name)));
      if (invalid.length) {
        say(form.dataset.errorText || 'Please fill in your name, a valid email and your message.', 'error');
        form.querySelector(`[name="${invalid[0]}"]`).focus();
        return;
      }

      button.disabled = true;
      say('…', '');
      try {
        if (hasEmailJS()) {
          window.emailjs.init({ publicKey: EMAILJS_CONFIG.publicKey });
          await window.emailjs.send(EMAILJS_CONFIG.serviceId, EMAILJS_CONFIG.templateId, { from_name: name, from_email: email, subject, message });
          form.reset();
          say(form.dataset.okText || 'Thank you — your message was sent.', 'ok');
        } else {
          const body = `${message}\n\n— ${name} (${email})`;
          window.location.href = `mailto:${CONTACT_EMAIL}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
          say(form.dataset.mailText || 'Opening your email app…', 'ok');
        }
      } catch (err) {
        console.error('Contact form error:', err);
        say(form.dataset.failText || 'The message could not be sent. Please use the email link instead.', 'error');
      } finally {
        button.disabled = false;
      }
    });
  }

  /* ---------- certificate lightbox -------------------------------------- */
  function initLightbox() {
    const dialog = document.getElementById('lightbox');
    const triggers = Array.from(document.querySelectorAll('[data-lightbox]'));
    if (!dialog || !triggers.length) return;
    if (typeof dialog.showModal !== 'function') {          // very old browsers: open the image itself
      triggers.forEach(t => t.addEventListener('click', () => window.open(t.dataset.full, '_blank', 'noopener')));
      return;
    }
    const img = dialog.querySelector('.lightbox__img img');
    const title = dialog.querySelector('.lightbox__title');
    const date = dialog.querySelector('.lightbox__date');
    const desc = dialog.querySelector('.lightbox__desc');
    const count = dialog.querySelector('.lightbox__count');
    let index = 0;
    let opener = null;

    const show = i => {
      index = (i + triggers.length) % triggers.length;
      const t = triggers[index];
      img.src = t.dataset.full;
      img.alt = t.dataset.title;
      img.width = Number(t.dataset.w) || 1100;
      img.height = Number(t.dataset.h) || 800;
      title.textContent = t.dataset.title;
      date.textContent = t.dataset.date;
      desc.textContent = t.dataset.desc;
      count.textContent = `${String(index + 1).padStart(2, '0')} / ${String(triggers.length).padStart(2, '0')}`;
    };

    triggers.forEach((t, i) => t.addEventListener('click', () => {
      opener = t;
      show(i);
      dialog.showModal();
      document.body.classList.add('is-locked');
    }));
    dialog.querySelector('[data-lb-prev]').addEventListener('click', () => show(index - 1));
    dialog.querySelector('[data-lb-next]').addEventListener('click', () => show(index + 1));
    dialog.querySelector('.lightbox__close').addEventListener('click', () => dialog.close());
    dialog.addEventListener('click', e => { if (e.target === dialog) dialog.close(); });   // backdrop click
    dialog.addEventListener('close', () => {
      document.body.classList.remove('is-locked');
      img.removeAttribute('src');
      opener && opener.focus({ preventScroll: true });
    });
    dialog.addEventListener('keydown', e => {
      if (e.key === 'ArrowRight') show(index + (document.dir === 'rtl' ? -1 : 1));
      if (e.key === 'ArrowLeft') show(index + (document.dir === 'rtl' ? 1 : -1));
    });
  }

  const boot = () => { initContactForm(); initLightbox(); };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
