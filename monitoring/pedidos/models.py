from django.db import models


class Pedido(models.Model):
    codigo = models.CharField(max_length=20, unique=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    monto_total = models.DecimalField(max_digits=10, decimal_places=2)
    
    ESTADO_CHOICES = [
        ('PEND', 'Pendiente'),
        ('PAG', 'Pagado'),
        ('CANC', 'Cancelado'),
    ]
    estado = models.CharField(
        max_length=4,
        choices=ESTADO_CHOICES,
        default='PEND'
    )

    def __str__(self):
        return f"Pedido {self.codigo}"
