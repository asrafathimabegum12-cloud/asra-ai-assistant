/* Shared API configuration for local development and Render deployment. */
(() => {
  const host = window.location.hostname;
  const isLocal = host === 'localhost' || host === '127.0.0.1';
  window.API_BASE = isLocal && window.location.port !== '8018'
    ? 'http://127.0.0.1:8018'
    : window.location.origin;
  window.apiUrl = (path) => `${window.API_BASE}${path.startsWith('/') ? path : `/${path}`}`;
})();
