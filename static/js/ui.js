// Small UI helpers: mobile sidebar, toasts, dialogs, double-submit guard.
(function () {
  'use strict';

  function closeSidebar() {
    document.querySelectorAll('.sidebar, .sidebar-backdrop').forEach(
      function (el) {
        el.classList.remove('is-open');
      }
    );
    var toggle = document.querySelector('[data-sidebar-toggle]');
    if (toggle) {
      toggle.setAttribute('aria-expanded', 'false');
    }
  }

  function dismissToast(toast) {
    toast.classList.add('is-leaving');
    setTimeout(function () {
      toast.remove();
    }, 200);
  }

  document.addEventListener('DOMContentLoaded', function () {
    var toggle = document.querySelector('[data-sidebar-toggle]');
    if (toggle) {
      toggle.addEventListener('click', function () {
        var sidebar = document.querySelector('.sidebar');
        var open = !sidebar.classList.contains('is-open');
        sidebar.classList.toggle('is-open', open);
        document.querySelector('.sidebar-backdrop')
          .classList.toggle('is-open', open);
        toggle.setAttribute('aria-expanded', String(open));
      });
    }
    var backdrop = document.querySelector('.sidebar-backdrop');
    if (backdrop) {
      backdrop.addEventListener('click', closeSidebar);
    }
    document.addEventListener('keydown', function (event) {
      if (event.key === 'Escape') {
        closeSidebar();
      }
    });

    // Toasts close by themselves (errors stay longer).
    document.querySelectorAll('.toast').forEach(function (toast) {
      var delay = toast.classList.contains('toast--danger') ? 12000 : 6000;
      setTimeout(function () {
        dismissToast(toast);
      }, delay);
      var close = toast.querySelector('.toast__close');
      if (close) {
        close.addEventListener('click', function () {
          dismissToast(toast);
        });
      }
    });

    // <button data-dialog-open="id"> opens <dialog id="id">.
    document.addEventListener('click', function (event) {
      var opener = event.target.closest('[data-dialog-open]');
      if (opener) {
        var dialog = document.getElementById(opener.dataset.dialogOpen);
        if (dialog && dialog.showModal) {
          event.preventDefault();
          dialog.showModal();
          var field = dialog.querySelector('textarea, input, select');
          if (field) {
            field.focus();
          }
        }
      }
      var closer = event.target.closest('[data-dialog-close]');
      if (closer) {
        closer.closest('dialog').close();
      }
    });

    // Forms marked data-once can be submitted a single time.
    document.querySelectorAll('form[data-once]').forEach(function (form) {
      form.addEventListener('submit', function (event) {
        if (form.dataset.submitted) {
          event.preventDefault();
          return;
        }
        form.dataset.submitted = '1';
        form.querySelectorAll('[type="submit"]').forEach(function (btn) {
          btn.setAttribute('aria-disabled', 'true');
        });
      });
    });
  });
})();
