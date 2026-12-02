class Carrito:
    """Carrito guardado en la sesión: {id_tabla: cantidad}"""
    KEY = 'carrito'

    def __init__(self, request):
        self.session = request.session
        self.items = self.session.setdefault(self.KEY, {})

    def agregar(self, pk, stock):
        pid = str(pk)
        self.items[pid] = min(self.items.get(pid, 0) + 1, stock)
        self.session.modified = True

    def actualizar(self, pk, cantidad):
        pid = str(pk)
        if pid in self.items:
            if cantidad <= 0:
                del self.items[pid]
            else:
                self.items[pid] = cantidad
            self.session.modified = True

    def quitar(self, pk):
        self.items.pop(str(pk), None)
        self.session.modified = True

    def vaciar(self):
        self.session[self.KEY] = {}
        self.session.modified = True

    def __len__(self):
        return sum(self.items.values())
