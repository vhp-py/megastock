// Polls the unread counter (warehouse only) and updates the bell badges.
(function () {
  'use strict';

  var config = document.getElementById('notification-config');
  if (!config) {
    return;
  }

  var url = config.dataset.url;
  var interval = parseInt(config.dataset.interval, 10) || 15000;
  var lastCount = null;
  var originalTitle = document.title;

  function render(count) {
    document.querySelectorAll('[data-notification-count]').forEach(
      function (badge) {
        badge.textContent = count > 99 ? '99+' : String(count);
        badge.hidden = count === 0;
      }
    );
    var bell = document.querySelector('[data-notification-bell]');
    if (bell) {
      bell.setAttribute(
        'aria-label',
        count === 0
          ? 'Notificações: nenhuma não lida'
          : 'Notificações: ' + count + ' não lida(s)'
      );
    }
    document.title = count > 0 ? '(' + count + ') ' + originalTitle
                               : originalTitle;
    if (lastCount !== null && count > lastCount) {
      announce(count - lastCount);
    }
    lastCount = count;
  }

  function announce(newCount) {
    var live = document.getElementById('notification-live');
    if (live) {
      live.textContent = newCount === 1
        ? 'Nova requisição recebida.'
        : newCount + ' novas requisições recebidas.';
    }
  }

  function poll() {
    if (document.hidden) {
      return;
    }
    fetch(url, {
      headers: {'X-Requested-With': 'XMLHttpRequest'},
      credentials: 'same-origin',
      cache: 'no-store'
    })
      .then(function (response) {
        if (!response.ok) {
          throw new Error(response.status);
        }
        return response.json();
      })
      .then(function (data) {
        render(data.unread);
      })
      .catch(function () {
        // Network hiccup or session expired: try again on the next tick.
      });
  }

  render(parseInt(config.dataset.initial, 10) || 0);
  setInterval(poll, interval);
  document.addEventListener('visibilitychange', function () {
    if (!document.hidden) {
      poll();
    }
  });
})();
