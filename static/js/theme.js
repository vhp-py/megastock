// Theme toggle (dark is the default). The initial theme is applied by an
// inline script in <head> to avoid a flash of the wrong theme.
(function () {
  'use strict';

  var STORAGE_KEY = 'theme';
  var root = document.documentElement;

  function save(theme) {
    try {
      localStorage.setItem(STORAGE_KEY, theme);
    } catch (error) {
      // Storage may be blocked; the theme still changes for this page.
    }
  }

  function updateButtons(theme) {
    var label = theme === 'dark' ? 'Ativar tema claro' : 'Ativar tema escuro';
    document.querySelectorAll('[data-theme-toggle]').forEach(function (btn) {
      btn.setAttribute('aria-label', label);
      btn.setAttribute('title', label);
      btn.setAttribute('aria-pressed', String(theme === 'light'));
    });
  }

  function setTheme(theme) {
    root.dataset.theme = theme;
    save(theme);
    updateButtons(theme);
  }

  document.addEventListener('DOMContentLoaded', function () {
    updateButtons(root.dataset.theme || 'dark');
    document.querySelectorAll('[data-theme-toggle]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        setTheme(root.dataset.theme === 'light' ? 'dark' : 'light');
      });
    });
  });
})();
