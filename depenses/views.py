from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum
from datetime import date
import json

from .models import Transaction
from .forms  import InscriptionForm, ConnexionForm, TransactionForm


# ── MEMBRE 1 : Login & Inscription ───────────────────────────────────────────

def inscription(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = InscriptionForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Bienvenue {user.first_name} !")
            return redirect('dashboard')
        messages.error(request, "Corrige les erreurs.")
    else:
        form = InscriptionForm()
    return render(request, 'depenses/inscription.html', {'form': form})


def connexion(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = ConnexionForm(request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            return redirect('dashboard')
        messages.error(request, "Identifiants incorrects.")
    else:
        form = ConnexionForm()
    return render(request, 'depenses/connexion.html', {'form': form})


def deconnexion(request):
    logout(request)
    return redirect('connexion')


# ── MEMBRE 2 : Tableau de bord ───────────────────────────────────────────────

@login_required
def dashboard(request):
    qs = Transaction.objects.filter(utilisateur=request.user)
    total_revenus  = qs.filter(type_transaction='revenu').aggregate(t=Sum('montant'))['t'] or 0
    total_depenses = qs.filter(type_transaction='depense').aggregate(t=Sum('montant'))['t'] or 0
    solde          = total_revenus - total_depenses
    debut_mois     = date.today().replace(day=1)
    revenus_mois   = qs.filter(type_transaction='revenu',  date__gte=debut_mois).aggregate(t=Sum('montant'))['t'] or 0
    depenses_mois  = qs.filter(type_transaction='depense', date__gte=debut_mois).aggregate(t=Sum('montant'))['t'] or 0
    dep_cat        = qs.filter(type_transaction='depense').values('categorie').annotate(total=Sum('montant')).order_by('-total')
    context = {
        'total_revenus': total_revenus, 'total_depenses': total_depenses,
        'solde': solde, 'revenus_mois': revenus_mois, 'depenses_mois': depenses_mois,
        'dernieres_transactions': qs[:5],
        'labels_cat': json.dumps([d['categorie'] for d in dep_cat]),
        'data_cat':   json.dumps([float(d['total']) for d in dep_cat]),
    }
    return render(request, 'depenses/dashboard.html', context)


# ── MEMBRE 3 : Ajouter / Modifier / Supprimer ────────────────────────────────

@login_required
def ajouter_transaction(request):
    if request.method == 'POST':
        form = TransactionForm(request.POST)
        if form.is_valid():
            t = form.save(commit=False)
            t.utilisateur = request.user
            t.save()
            messages.success(request, "Transaction ajoutee !")
            return redirect('dashboard')
    else:
        form = TransactionForm(initial={'date': date.today()})
    return render(request, 'depenses/form_transaction.html', {'form': form, 'titre': 'Ajouter une transaction'})


@login_required
def modifier_transaction(request, pk):
    transaction = get_object_or_404(Transaction, pk=pk, utilisateur=request.user)
    if request.method == 'POST':
        form = TransactionForm(request.POST, instance=transaction)
        if form.is_valid():
            form.save()
            messages.success(request, "Transaction modifiee !")
            return redirect('liste_transactions')
    else:
        form = TransactionForm(instance=transaction)
    return render(request, 'depenses/form_transaction.html', {'form': form, 'titre': 'Modifier', 'transaction': transaction})


@login_required
def supprimer_transaction(request, pk):
    transaction = get_object_or_404(Transaction, pk=pk, utilisateur=request.user)
    if request.method == 'POST':
        transaction.delete()
        messages.success(request, "Transaction supprimee.")
        return redirect('liste_transactions')
    return render(request, 'depenses/confirmer_suppression.html', {'transaction': transaction})


# ── MEMBRE 4 : Liste des transactions ────────────────────────────────────────

@login_required
def liste_transactions(request):
    qs             = Transaction.objects.filter(utilisateur=request.user)
    type_filtre    = request.GET.get('type', '')
    cat_filtre     = request.GET.get('categorie', '')
    date_debut     = request.GET.get('date_debut', '')
    date_fin       = request.GET.get('date_fin', '')
    if type_filtre: qs = qs.filter(type_transaction=type_filtre)
    if cat_filtre:  qs = qs.filter(categorie=cat_filtre)
    if date_debut:  qs = qs.filter(date__gte=date_debut)
    if date_fin:    qs = qs.filter(date__lte=date_fin)
    rev = qs.filter(type_transaction='revenu').aggregate(t=Sum('montant'))['t'] or 0
    dep = qs.filter(type_transaction='depense').aggregate(t=Sum('montant'))['t'] or 0
    context = {
        'transactions': qs, 'total_revenus': rev, 'total_depenses': dep,
        'solde_filtre': rev - dep, 'type_filtre': type_filtre,
        'categorie_filtre': cat_filtre, 'date_debut': date_debut, 'date_fin': date_fin,
        'categories': Transaction.CATEGORIE_CHOICES,
    }
    return render(request, 'depenses/liste_transactions.html', context)


# ── MEMBRE 5 : Statistiques ──────────────────────────────────────────────────

@login_required
def statistiques(request):
    qs             = Transaction.objects.filter(utilisateur=request.user)
    today          = date.today()
    total_revenus  = qs.filter(type_transaction='revenu').aggregate(t=Sum('montant'))['t'] or 0
    total_depenses = qs.filter(type_transaction='depense').aggregate(t=Sum('montant'))['t'] or 0
    solde          = total_revenus - total_depenses
    taux_epargne   = round(float(solde) / float(total_revenus) * 100, 1) if total_revenus > 0 else 0
    dep_cat        = qs.filter(type_transaction='depense').values('categorie').annotate(total=Sum('montant')).order_by('-total')
    rev_cat        = qs.filter(type_transaction='revenu').values('categorie').annotate(total=Sum('montant')).order_by('-total')
    mois_labels, mois_rev, mois_dep, mois_sol = [], [], [], []
    for i in range(11, -1, -1):
        month, year = today.month - i, today.year
        while month <= 0: month += 12; year -= 1
        debut = date(year, month, 1)
        fin   = date(year + 1, 1, 1) if month == 12 else date(year, month + 1, 1)
        r = qs.filter(type_transaction='revenu',  date__gte=debut, date__lt=fin).aggregate(t=Sum('montant'))['t'] or 0
        d = qs.filter(type_transaction='depense', date__gte=debut, date__lt=fin).aggregate(t=Sum('montant'))['t'] or 0
        mois_labels.append(debut.strftime('%b %y'))
        mois_rev.append(float(r)); mois_dep.append(float(d)); mois_sol.append(float(r) - float(d))
    context = {
        'total_revenus': total_revenus, 'total_depenses': total_depenses,
        'solde': solde, 'taux_epargne': taux_epargne,
        'dep_categories': dep_cat, 'rev_categories': rev_cat,
        'mois_labels':    json.dumps(mois_labels),
        'mois_revenus':   json.dumps(mois_rev),
        'mois_depenses':  json.dumps(mois_dep),
        'mois_soldes':    json.dumps(mois_sol),
        'labels_dep_cat': json.dumps([d['categorie'] for d in dep_cat]),
        'data_dep_cat':   json.dumps([float(d['total']) for d in dep_cat]),
        'labels_rev_cat': json.dumps([r['categorie'] for r in rev_cat]),
        'data_rev_cat':   json.dumps([float(r['total']) for r in rev_cat]),
    }
    return render(request, 'depenses/statistiques.html', context)
    
def liste_transactions(request):
    transactions = Transaction.objects.all()
    # Filtres
    type_ = request.GET.get('type')
    categorie = request.GET.get('categorie')
    date_debut = request.GET.get('date_debut')
    date_fin = request.GET.get('date_fin')
    
    if type_: transactions = transactions.filter(type=type_)
    if categorie: transactions = transactions.filter(categorie=categorie)
    if date_debut: transactions = transactions.filter(date__gte=date_debut)
    if date_fin: transactions = transactions.filter(date__lte=date_fin)
    
    # Totaux
    revenus = transactions.filter(type='revenu').aggregate(Sum('montant'))['montant__sum'] or 0
    depenses = transactions.filter(type='depense').aggregate(Sum('montant'))['montant__sum'] or 0
    solde = revenus - depenses
    
    context = {
        'transactions': transactions,
        'revenus': revenus,
        'depenses': depenses,
        'solde': solde,
    }
    return render(request, 'liste_transactions.html', context)
