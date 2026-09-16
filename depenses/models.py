from django.db import models
from django.contrib.auth.models import User


class Transaction(models.Model):
    TYPE_CHOICES = [
        ('revenu', 'Revenu'),
        ('depense', 'Dépense'),
    ]

    CATEGORIE_CHOICES = [
        # Revenus
        ('salaire', 'Salaire'),
        ('freelance', 'Freelance'),
        ('investissement', 'Investissement'),
        ('cadeau', 'Cadeau'),
        ('aide_familiale', 'Aide familiale'),
        ('autre_revenu', 'Autre revenu'),
        # Dépenses
        ('alimentation', 'Alimentation'),
        ('transport', 'Transport'),
        ('logement', 'Logement'),
        ('sante', 'Santé'),
        ('education', 'Éducation'),
        ('loisirs', 'Loisirs'),
        ('vetements', 'Vêtements'),
        ('factures', 'Factures'),
        ('autre_depense', 'Autre dépense'),
    ]

    utilisateur = models.ForeignKey(User, on_delete=models.CASCADE, related_name='transactions')
    type_transaction = models.CharField(max_length=10, choices=TYPE_CHOICES)
    categorie = models.CharField(max_length=20, choices=CATEGORIE_CHOICES)
    montant = models.DecimalField(max_digits=12, decimal_places=2)
    description = models.CharField(max_length=200)
    date = models.DateField()
    archive = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date', '-created_at']

    def __str__(self):
        return f"{self.get_type_transaction_display()} - {self.description} ({self.montant} GNF)"
