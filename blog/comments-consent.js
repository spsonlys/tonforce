/* Disqus loads only on an explicit, per-page choice. No consent cookies or tracking are set by this script. */
(function () {
  'use strict';
  var consent = document.getElementById('comment-consent');
  var actions = document.getElementById('comment-consent-actions');
  var allow = document.getElementById('comments-allow');
  var decline = document.getElementById('comments-decline');
  var revoke = document.getElementById('comments-revoke');
  var status = document.getElementById('comments-status');
  if (!consent || !actions || !allow || !decline || !revoke || !status) return;
  var loading = false;

  decline.addEventListener('click', function () {
    status.textContent = consent.dataset.declined;
  });

  allow.addEventListener('click', function () {
    if (loading) return;
    loading = true;
    status.textContent = '';
    actions.hidden = true;
    revoke.hidden = false;
    revoke.focus();
    var script = document.createElement('script');
    script.src = 'https://tonforce.disqus.com/embed.js';
    script.setAttribute('data-timestamp', Date.now());
    script.onerror = function () {
      loading = false;
      script.remove();
      actions.hidden = false;
      revoke.hidden = true;
      status.textContent = consent.dataset.error;
      allow.focus();
    };
    (document.head || document.body).appendChild(script);
  });

  // A fresh page has no consent and will not load Disqus or access its cookies.
  revoke.addEventListener('click', function () {
    window.location.reload();
  });
})();
