from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from .models import Transaction


class InscriptionForm(UserCreationForm):
    email      = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email'}))
    first_name = forms.CharField(max_length=50, required=True, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Prenom'}))
    last_name  = forms.CharField(max_length=50, required=True, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom'}))

    class Meta:
        model  = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({'class': 'form-control', 'placeholder': "Nom d utilisateur"})
        self.fields['password1'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Mot de passe'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Confirmer'})


class ConnexionForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({'class': 'form-control', 'placeholder': "Nom d utilisateur"})
        self.fields['password'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Mot de passe'})


class TransactionForm(forms.ModelForm):
    class Meta:
        model  = Transaction
        fields = ['type_transaction', 'categorie', 'montant', 'description', 'date']
        widgets = {
            'type_transaction': forms.Select(attrs={'class': 'form-select'}),
            'categorie':        forms.Select(attrs={'class': 'form-select'}),
            'montant':          forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'step': '0.01'}),
            'description':      forms.TextInput(attrs={'class': 'form-control'}),
            'date':             forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }
