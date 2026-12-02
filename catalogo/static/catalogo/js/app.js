// Cierra automáticamente los avisos del carrito a los 4 segundos.
document.querySelectorAll('.alert').forEach(function (aviso) {
  setTimeout(function () { bootstrap.Alert.getOrCreateInstance(aviso).close(); }, 4000);
});
