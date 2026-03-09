from django.db import models
from django.contrib.auth.models import User


class Transaction(models.Model):
    TYPE_CHOICES = [
        ('revenu', 'Revenu'),
        ('depense', 'Depense'),
    ]
    CATEGORIE_CHOICES = [
        ('salaire', 'Salaire'),
        ('freelance', 'Freelance'),
        ('investissement', 'Investissement'),
        ('cadeau', 'Cadeau'),
        ('autre_revenu', 'Autre revenu'),
        ('alimentation', 'Alimentation'),
        ('transport', 'Transport'),
        ('logement', 'Logement'),
        ('sante', 'Sante'),
        ('education', 'Education'),
        ('loisirs', 'Loisirs'),
        ('vetements', 'Vetements'),
        ('factures', 'Factures'),
        ('autre_depense', 'Autre depense'),
    ]

    utilisateur      = models.ForeignKey(User, on_delete=models.CASCADE, related_name='transactions')
    type_transaction = models.CharField(max_length=10, choices=TYPE_CHOICES)
    categorie        = models.CharField(max_length=20, choices=CATEGORIE_CHOICES)
    montant          = models.DecimalField(max_digits=12, decimal_places=2)
    description      = models.CharField(max_length=200)
    date             = models.DateField()
    created_at       = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date', '-created_at']

    def __str__(self):
        return f"{self.type_transaction} - {self.description} ({self.montant})"
