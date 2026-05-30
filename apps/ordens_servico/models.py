from django.db import models


class OrdemServico(models.Model):
    titulo = models.CharField(max_length=200)

    def __str__(self):
        return self.titulo
