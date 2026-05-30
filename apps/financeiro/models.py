from django.db import models


class Conta(models.Model):
    descricao = models.CharField(max_length=200)

    def __str__(self):
        return self.descricao
