/* Messagerie progressive : envoi instantané et polling court compatible SQLite. */
(function () {
  "use strict";
  const page = document.querySelector('[data-chat-page][data-conversation-id]');
  if (!page) return;
  const conversationId = page.dataset.conversationId;
  const messages = document.querySelector('[data-chat-messages]');
  const form = document.querySelector('[data-message-form]');
  if (!messages || !form) return;
  let lastId = Number(page.dataset.lastMessageId || 0);
  const csrf = form.querySelector('[name=csrfmiddlewaretoken]').value;
  const render = (item) => {
    if (document.querySelector(`[data-message-id="${item.id}"]`)) return;
    const article = document.createElement('article');
    article.className = `chat-message ${item.mine ? 'mine' : ''}`;
    article.dataset.messageId = item.id;
    const attachment = item.attachment ? `<a class="chat-attachment" href="${item.attachment}" target="_blank">▣ Ouvrir la pièce jointe</a>` : '';
    article.innerHTML = `<div class="chat-bubble">${item.body ? `<p>${item.body.replace(/[&<>]/g, (c) => ({'&':'&amp;','<':'&lt;','>':'&gt;'}[c])).replace(/\n/g, '<br>')}</p>` : ''}${attachment}<time>${item.created_at}${item.mine ? ' · ✓✓' : ''}</time></div>`;
    messages.appendChild(article);
    lastId = Math.max(lastId, Number(item.id));
  };
  const poll = async () => {
    try {
      const response = await fetch(`/discussions/${conversationId}/messages/?after=${lastId}`, {headers: {'X-Requested-With': 'XMLHttpRequest'}});
      if (!response.ok) return;
      const data = await response.json();
      data.messages.forEach(render);
      if (data.messages.length) messages.scrollTop = messages.scrollHeight;
    } catch (_) { /* la prochaine itération reprend automatiquement */ }
  };
  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    const submit = form.querySelector('.chat-send');
    const body = form.querySelector('input[name=body]');
    if (!body.value.trim() && !form.querySelector('input[type=file]').files.length) return;
    submit.disabled = true;
    try {
      const response = await fetch(form.action, {method: 'POST', body: new FormData(form), headers: {'X-Requested-With': 'XMLHttpRequest', Accept: 'application/json'}});
      if (!response.ok) throw new Error('send');
      const data = await response.json();
      render(data.message);
      body.value = '';
      form.querySelector('input[type=file]').value = '';
      messages.scrollTop = messages.scrollHeight;
    } catch (_) { form.submit(); }
    submit.disabled = false;
  });
  messages.scrollTop = messages.scrollHeight;
  window.setInterval(poll, 2000);
})();
