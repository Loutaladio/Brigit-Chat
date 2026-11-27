/* Brigi+ Chat : interactions progressives sans framework. */
(function () {
  "use strict";

  // Installe le service worker uniquement sur une origine HTTP(S), jamais sur file://.
  if ("serviceWorker" in navigator && (location.protocol === "http:" || location.protocol === "https:")) {
    window.addEventListener("load", () => navigator.serviceWorker.register("/static/service-worker.js").catch(() => {}));
  }

  // Installation PWA : le bouton reste visible pour donner le réflexe
  // d'installation et affiche une procédure adaptée si le navigateur ne
  // fournit pas la fenêtre d'installation automatique.
  let deferredInstallPrompt = null;
  const installButtons = document.querySelectorAll("[data-install-app]");
  const installHelp = document.querySelector("[data-install-help]");
  const isStandalone = window.matchMedia("(display-mode: standalone)").matches || window.navigator.standalone === true;
  if (isStandalone) installButtons.forEach((button) => { button.hidden = true; });
  window.addEventListener("beforeinstallprompt", (event) => {
    event.preventDefault();
    deferredInstallPrompt = event;
  });
  installButtons.forEach((button) => button.addEventListener("click", async () => {
    if (!deferredInstallPrompt) {
      if (installHelp) installHelp.hidden = false;
      return;
    }
    deferredInstallPrompt.prompt();
    const choice = await deferredInstallPrompt.userChoice;
    deferredInstallPrompt = null;
    if (choice.outcome === "accepted") button.hidden = true;
  }));
  window.addEventListener("appinstalled", () => installButtons.forEach((button) => { button.hidden = true; }));

  // Ferme automatiquement les messages temporaires.
  document.querySelectorAll(".toast").forEach((toast) => setTimeout(() => toast.classList.add("toast-hide"), 5000));

  // Confirme les suppressions côté client, la permission étant déjà vérifiée côté serveur.
  document.querySelectorAll("[data-confirm]").forEach((form) => form.addEventListener("submit", (event) => {
    if (!window.confirm(form.dataset.confirm)) event.preventDefault();
  }));

  // Like AJAX : le bouton reste utilisable avec un rechargement classique si JS échoue.
  document.querySelectorAll("[data-like-form]").forEach((form) => form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const button = form.querySelector("button");
    const card = form.closest("[data-post-card]");
    const count = form.querySelector(".like-count");
    const label = form.querySelector(".like-label");
    const heart = form.querySelector("[data-red-heart]");
    button.disabled = true;
    try {
      const response = await fetch(form.action, { method: "POST", body: new FormData(form), headers: { "X-Requested-With": "XMLHttpRequest", Accept: "application/json" } });
      if (!response.ok) throw new Error("Like impossible");
      const data = await response.json();
      count.textContent = data.count;
      button.classList.toggle("liked", data.liked);
      label.textContent = data.liked ? "Je n'aime plus" : "J'aime";
      button.setAttribute("aria-label", data.liked ? "Retirer mon appréciation" : "J'aime cette publication");
      heart.classList.toggle("is-visible", data.red_heart);
      if (data.red_heart) { heart.classList.remove("heart-pop"); void heart.offsetWidth; heart.classList.add("heart-pop"); }
      const meta = card && card.querySelector(".post-meta span");
      if (meta) meta.textContent = `${data.count} appréciation${data.count > 1 ? "s" : ""}`;
    } catch (error) { form.submit(); }
    button.disabled = false;
  }));

  // Déploie les champs de réponse d'un commentaire, sans multiplier les états complexes.
  document.querySelectorAll("[data-reply-toggle]").forEach((toggle) => toggle.addEventListener("click", () => {
    const target = document.getElementById(toggle.dataset.replyToggle);
    if (target) { target.classList.toggle("is-open"); if (target.classList.contains("is-open")) target.querySelector("input")?.focus(); }
  }));

  // Suivi d'un membre en direct : l'état est toujours contrôlé côté serveur.
  document.querySelectorAll("[data-follow-form]").forEach((form) => form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const button = form.querySelector("button");
    button.disabled = true;
    try {
      const response = await fetch(form.action, {method: "POST", body: new FormData(form), headers: {"X-Requested-With": "XMLHttpRequest", Accept: "application/json"}});
      if (!response.ok) throw new Error("follow");
      const data = await response.json();
      button.textContent = data.following ? "Abonné" : "Suivre";
      button.classList.toggle("button-primary", !data.following);
      button.classList.toggle("button-ghost", data.following);
    } catch (_) { form.submit(); }
    button.disabled = false;
  }));
})();
