from datetime import date
from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from django.db.models import Sum
from .models import Transaction

class InscriptionForm(UserCreationForm):
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={
        'class': 'form-control',
        'placeholder': 'Votre email'
    }))
    first_name = forms.CharField(max_length=50, required=True, widget=forms.TextInput(attrs={
        'class': 'form-control',
        'placeholder': 'Prénom'
    }))
    last_name = forms.CharField(max_length=50, required=True, widget=forms.TextInput(attrs={
        'class': 'form-control',
        'placeholder': 'Nom'
    }))

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({'class': 'form-control', 'placeholder': "Nom d'utilisateur"})
        self.fields['password1'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Mot de passe'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Confirmer le mot de passe'})


class ConnexionForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({'class': 'form-control', 'placeholder': "Nom d'utilisateur"})
        self.fields['password'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Mot de passe'})


class TransactionForm(forms.ModelForm):
    CATEGORIES_REVENU = [
        ('salaire', 'Salaire'),
        ('freelance', 'Freelance'),
        ('investissement', 'Investissement'),
        ('cadeau', 'Cadeau'),
        ('aide_familiale', 'Aide familiale'),
        ('autre_revenu', 'Autre revenu'),
    ]
    CATEGORIES_DEPENSE = [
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

    class Meta:
        model = Transaction
        fields = ['type_transaction', 'categorie', 'montant', 'description', 'date']
        widgets = {
            'type_transaction': forms.Select(attrs={'class': 'form-select', 'id': 'id_type_transaction'}),
            'categorie': forms.Select(attrs={'class': 'form-select', 'id': 'id_categorie'}),
            'montant': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Montant', 'min': '0', 'step': '0.01'}),
            'description': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Description courte'}),
            'date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }
        
    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        # Empêche de sélectionner une date future directement dans le widget
        self.fields['date'].widget.attrs['max'] = date.today().isoformat()

    def clean_date(self):
        transaction_date = self.cleaned_data.get('date')
        if transaction_date and transaction_date > date.today():
            raise forms.ValidationError("La date de la transaction ne peut pas être postérieure à aujourd'hui.")
        return transaction_date

    def clean(self):
        cleaned_data = super().clean()
        type_transaction = cleaned_data.get('type_transaction')
        montant = cleaned_data.get('montant')

        if self.user and type_transaction == 'depense' and montant:
            transactions = Transaction.objects.filter(utilisateur=self.user)
            if self.instance.pk:
                transactions = transactions.exclude(pk=self.instance.pk)
            total_revenus = transactions.filter(type_transaction='revenu').aggregate(
                total=Sum('montant'))['total'] or 0
            total_depenses = transactions.filter(type_transaction='depense').aggregate(
                total=Sum('montant'))['total'] or 0
            solde_disponible = total_revenus - total_depenses

            if montant > solde_disponible:
                raise forms.ValidationError(
                    f"Solde insuffisant : vous ne pouvez pas dépenser plus que votre revenu disponible "
                    f"({solde_disponible} GNF)."
                )
        return cleaned_data
