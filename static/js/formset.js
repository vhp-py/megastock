// Dynamic item rows for the requisition formset (prefix "items").
// - "+ Adicionar item" clones the empty form template;
// - the remove button deletes a row and renumbers the remaining ones;
// - the stock balance of the selected product is shown under the select;
// - choosing a manager fills in the manager's department.
(function () {
  'use strict';

  var PREFIX = 'items';

  function totalInput() {
    return document.getElementById('id_' + PREFIX + '-TOTAL_FORMS');
  }

  function maxForms() {
    var input = document.getElementById('id_' + PREFIX + '-MAX_NUM_FORMS');
    return input ? parseInt(input.value, 10) : 1000;
  }

  function rows() {
    return Array.prototype.slice.call(
      document.querySelectorAll('[data-item-row]')
    );
  }

  function renumber() {
    var pattern = new RegExp(PREFIX + '-(\\d+|__prefix__)-');
    rows().forEach(function (row, index) {
      row.querySelectorAll('[name], [id], [for]').forEach(function (el) {
        ['name', 'id', 'for'].forEach(function (attr) {
          var value = el.getAttribute(attr);
          if (value) {
            el.setAttribute(
              attr, value.replace(pattern, PREFIX + '-' + index + '-')
            );
          }
        });
      });
      var number = row.querySelector('[data-item-number]');
      if (number) {
        number.textContent = String(index + 1);
      }
    });
    totalInput().value = String(rows().length);
    updateButtons();
  }

  function updateButtons() {
    var count = rows().length;
    rows().forEach(function (row) {
      var remove = row.querySelector('[data-remove-item]');
      if (remove) {
        remove.disabled = count <= 1;
      }
    });
    var add = document.querySelector('[data-add-item]');
    if (add) {
      add.disabled = count >= maxForms();
    }
  }

  function showStock(select) {
    var row = select.closest('[data-item-row]');
    var target = row && row.querySelector('[data-stock-info]');
    if (!target) {
      return;
    }
    var option = select.options[select.selectedIndex];
    if (!option || !option.value) {
      target.textContent = '';
      target.classList.remove('is-low');
      return;
    }
    var stock = option.dataset.stock;
    var unit = option.dataset.unit || '';
    var low = option.dataset.low === '1';
    target.textContent = 'Saldo atual: ' + stock + ' ' + unit +
      (low ? ' — estoque baixo' : '');
    target.classList.toggle('is-low', low);
  }

  function addRow() {
    var template = document.getElementById('item-template');
    var list = document.querySelector('[data-items]');
    if (!template || !list || rows().length >= maxForms()) {
      return;
    }
    var index = rows().length;
    var html = template.innerHTML.replace(/__prefix__/g, String(index));
    list.insertAdjacentHTML('beforeend', html);
    renumber();
    var newRow = rows()[index];
    var select = newRow.querySelector('select');
    if (select) {
      select.focus();
    }
  }

  function syncDepartment(managerSelect) {
    var department = document.getElementById('id_department');
    var option = managerSelect.options[managerSelect.selectedIndex];
    if (department && option && option.dataset.department) {
      department.value = option.dataset.department;
    }
  }

  document.addEventListener('DOMContentLoaded', function () {
    if (!totalInput()) {
      return;
    }

    document.addEventListener('click', function (event) {
      var add = event.target.closest('[data-add-item]');
      if (add) {
        event.preventDefault();
        addRow();
        return;
      }
      var remove = event.target.closest('[data-remove-item]');
      if (remove && rows().length > 1) {
        event.preventDefault();
        remove.closest('[data-item-row]').remove();
        renumber();
      }
    });

    document.addEventListener('change', function (event) {
      if (event.target.matches('.js-product-select')) {
        showStock(event.target);
      }
      if (event.target.id === 'id_manager') {
        syncDepartment(event.target);
      }
    });

    document.querySelectorAll('.js-product-select').forEach(showStock);
    updateButtons();

    // Prevent double submission (two clicks = two requisitions).
    var form = document.querySelector('[data-requisition-form]');
    if (form) {
      form.addEventListener('submit', function () {
        var button = form.querySelector('[type="submit"]');
        if (button) {
          button.disabled = true;
          button.textContent = 'Enviando…';
        }
      });
    }
  });
})();
