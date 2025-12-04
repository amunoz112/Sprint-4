from django.db import models
from pedidos.models import Pedido


class ItemPedido(models.Model):
    pedido = models.ForeignKey(
        Pedido,
        on_delete=models.CASCADE,
        related_name='items'
    )
    producto_id = models.IntegerField(help_text="ID del producto en el servicio de productos")
    cantidad = models.PositiveIntegerField()
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"Item de {self.pedido.codigo} (x{self.cantidad})"

    @property
    def subtotal(self):
        return self.cantidad * self.precio_unitario