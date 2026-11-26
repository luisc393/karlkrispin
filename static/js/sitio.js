// Menú móvil y filtros (obra por género, textos por medio).
(function () {
  var btn = document.querySelector('.menu-btn');
  var menu = document.getElementById('menu');
  if (btn && menu) {
    btn.addEventListener('click', function () {
      var abierto = menu.classList.toggle('abierto');
      btn.setAttribute('aria-expanded', abierto ? 'true' : 'false');
    });
  }

  var lista = document.querySelector('[data-filtrable]');
  if (!lista) return;
  var campo = lista.getAttribute('data-filtrable');
  var botones = document.querySelectorAll('.filtro');
  botones.forEach(function (b) {
    b.addEventListener('click', function () {
      var valor = b.getAttribute('data-filtro');
      botones.forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      Array.prototype.forEach.call(lista.children, function (item) {
        item.hidden = !(valor === '*' || item.getAttribute('data-' + campo) === valor);
      });
    });
  });
})();
