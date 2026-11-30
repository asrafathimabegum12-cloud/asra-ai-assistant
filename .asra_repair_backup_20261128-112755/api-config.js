/* Shared API address for local development and Render deployment. */
(function () {
  const isLocal = ['localhost', '127.0.0.1'].includes(window.location.hostname);
  window.API_BASE = isLocal ? 'http://127.0.0.1:8018' : window.location.origin;
})();
