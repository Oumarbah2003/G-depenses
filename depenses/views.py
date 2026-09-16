from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Q
from django.urls import reverse
from django.utils import timezone
from datetime import date, timedelta
import json

from .models import Transaction
from .forms import InscriptionForm, ConnexionForm, TransactionForm

MOIS_FR = ['Jan', 'Fév', 'Mar', 'Avr', 'Mai', 'Juin', 'Juil', 'Août', 'Sep', 'Oct', 'Nov', 'Déc']
CATEGORIE_DISPLAY = dict(Transaction.CATEGORIE_CHOICES)

# ─────────────────────────────────────────
# AUTH VIEWS
# ─────────────────────────────────────────

def inscription(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = InscriptionForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Bienvenue {user.first_name} ! Votre compte a été créé avec succès.")
            return redirect('dashboard')
        else:
            messages.error(request, "Veuillez corriger les erreurs ci-dessous.")
    else:
        form = InscriptionForm()
    return render(request, 'depenses/inscription.html', {'form': form})


def connexion(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = ConnexionForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Bonjour {user.first_name or user.username} ! Vous êtes connecté.")
            return redirect('dashboard')
        else:
            messages.error(request, "Nom d'utilisateur ou mot de passe incorrect.")
    else:
        form = ConnexionForm()
    return render(request, 'depenses/connexion.html', {'form': form})


def deconnexion(request):
    logout(request)
    messages.info(request, "Vous avez été déconnecté.")
    return redirect('connexion')


# ─────────────────────────────────────────
# DASHBOARD
# ─────────────────────────────────────────

@login_required
def dashboard(request):
    transactions = Transaction.objects.filter(utilisateur=request.user, archive=False)

    # Calculs globaux
    total_revenus = transactions.filter(type_transaction='revenu').aggregate(
        total=Sum('montant'))['total'] or 0
    total_depenses = transactions.filter(type_transaction='depense').aggregate(
        total=Sum('montant'))['total'] or 0
    solde = total_revenus - total_depenses

    # Mois en cours
    today = date.today()
    annee_courante = today.year
    debut_mois = today.replace(day=1)
    transactions_mois = transactions.filter(date__gte=debut_mois)
    revenus_mois = transactions_mois.filter(type_transaction='revenu').aggregate(
        total=Sum('montant'))['total'] or 0
    depenses_mois = transactions_mois.filter(type_transaction='depense').aggregate(
        total=Sum('montant'))['total'] or 0

    # 5 dernières transactions
    dernieres_transactions = transactions[:5]

    # Données graphique circulaire : toutes les transactions par catégorie, année en cours
    categories_annee = transactions.filter(
        date__year=annee_courante
    ).values('categorie').annotate(total=Sum('montant')).order_by('-total')

    labels_cat = [CATEGORIE_DISPLAY.get(c['categorie'], c['categorie']) for c in categories_annee]
    data_cat = [float(c['total']) for c in categories_annee]

    # Données graphique à bâtons : revenus vs dépenses, mois par mois, depuis janvier de l'année en cours
    mois_labels = []
    mois_revenus = []
    mois_depenses = []
    for m in range(1, today.month + 1):
        mois_debut = date(annee_courante, m, 1)
        if m == 12:
            mois_fin = date(annee_courante + 1, 1, 1)
        else:
            mois_fin = date(annee_courante, m + 1, 1)

        rev = transactions.filter(
            type_transaction='revenu', date__gte=mois_debut, date__lt=mois_fin
        ).aggregate(total=Sum('montant'))['total'] or 0
        dep = transactions.filter(
            type_transaction='depense', date__gte=mois_debut, date__lt=mois_fin
        ).aggregate(total=Sum('montant'))['total'] or 0

        mois_labels.append(MOIS_FR[m - 1])
        mois_revenus.append(float(rev))
        mois_depenses.append(float(dep))

    context = {
        'total_revenus': total_revenus,
        'total_depenses': total_depenses,
        'solde': solde,
        'revenus_mois': revenus_mois,
        'depenses_mois': depenses_mois,
        'dernieres_transactions': dernieres_transactions,
        'annee_courante': annee_courante,
        'labels_cat': json.dumps(labels_cat),
        'data_cat': json.dumps(data_cat),
        'mois_labels': json.dumps(mois_labels),
        'mois_revenus': json.dumps(mois_revenus),
        'mois_depenses': json.dumps(mois_depenses),
    }
    return render(request, 'depenses/dashboard.html', context)

# ─────────────────────────────────────────
# TRANSACTIONS
# ─────────────────────────────────────────

@login_required
def liste_transactions(request):
    toutes_transactions = Transaction.objects.filter(utilisateur=request.user)
    today = date.today()

    # Filtres
    type_filtre = request.GET.get('type', '')
    categorie_filtre = request.GET.get('categorie', '')
    date_debut = request.GET.get('date_debut', '')
    date_fin = request.GET.get('date_fin', '')
    annee_filtre = request.GET.get('annee', '')

    if annee_filtre:
        # Filtrer par année affiche aussi les transactions déjà archivées de cette année
        transactions = toutes_transactions.filter(date__year=annee_filtre)
    else:
        # Par défaut, on n'affiche que les transactions actives (non archivées)
        transactions = toutes_transactions.filter(archive=False)

    if type_filtre:
        transactions = transactions.filter(type_transaction=type_filtre)
    if categorie_filtre:
        transactions = transactions.filter(categorie=categorie_filtre)
    if date_debut:
        transactions = transactions.filter(date__gte=date_debut)
    if date_fin:
        transactions = transactions.filter(date__lte=date_fin)

    total_revenus = transactions.filter(type_transaction='revenu').aggregate(
        total=Sum('montant'))['total'] or 0
    total_depenses = transactions.filter(type_transaction='depense').aggregate(
        total=Sum('montant'))['total'] or 0

    # Années disponibles pour le filtre (basé sur toutes les transactions de l'utilisateur)
    annees_disponibles = sorted({t.year for t in toutes_transactions.dates('date', 'year')}, reverse=True)

    peut_archiver = False
    if annee_filtre:
        annee_filtre_int = int(annee_filtre)
        peut_archiver = (
            annee_filtre_int < today.year and
            toutes_transactions.filter(date__year=annee_filtre_int, archive=False).exists()
        )

    context = {
        'transactions': transactions,
        'total_revenus': total_revenus,
        'total_depenses': total_depenses,
        'solde_filtre': total_revenus - total_depenses,
        'type_filtre': type_filtre,
        'categorie_filtre': categorie_filtre,
        'date_debut': date_debut,
        'date_fin': date_fin,
        'annee_filtre': annee_filtre,
        'annees_disponibles': annees_disponibles,
        'annee_courante': today.year,
        'peut_archiver': peut_archiver,
        'categories': Transaction.CATEGORIE_CHOICES,
    }
    return render(request, 'depenses/liste_transactions.html', context)


@login_required
def archiver_annee(request, annee):
    if request.method == 'POST':
        transactions = Transaction.objects.filter(
            utilisateur=request.user, date__year=annee, archive=False
        )
        nombre = transactions.update(archive=True)
        if nombre:
            messages.success(request, f"{nombre} transaction(s) de l'année {annee} archivée(s) avec succès.")
        else:
            messages.info(request, f"Aucune transaction active à archiver pour l'année {annee}.")
    return redirect(f"{reverse('liste_transactions')}?annee={annee}")

@login_required
def ajouter_transaction(request):
    if request.method == 'POST':
        form = TransactionForm(request.POST, user=request.user)
        if form.is_valid():
            transaction = form.save(commit=False)
            transaction.utilisateur = request.user
            transaction.save()
            type_label = "Revenu" if transaction.type_transaction == 'revenu' else "Dépense"
            messages.success(request, f"{type_label} de {transaction.montant} ajouté(e) avec succès !")
            return redirect('dashboard')
        else:
            messages.error(request, "Veuillez corriger les erreurs.")
    else:
        form = TransactionForm(initial={'date': date.today()}, user=request.user)
    return render(request, 'depenses/form_transaction.html', {'form': form, 'titre': 'Ajouter une transaction'})


@login_required
def modifier_transaction(request, pk):
    transaction = get_object_or_404(Transaction, pk=pk, utilisateur=request.user)
    if request.method == 'POST':
        form = TransactionForm(request.POST, instance=transaction, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Transaction modifiée avec succès !")
            return redirect('liste_transactions')
        else:
            messages.error(request, "Veuillez corriger les erreurs.")
    else:
        form = TransactionForm(instance=transaction, user=request.user)
    return render(request, 'depenses/form_transaction.html', {'form': form, 'titre': 'Modifier la transaction', 'transaction': transaction})


@login_required
def supprimer_transaction(request, pk):
    transaction = get_object_or_404(Transaction, pk=pk, utilisateur=request.user)
    if request.method == 'POST':
        transaction.delete()
        messages.success(request, "Transaction supprimée.")
        return redirect('liste_transactions')
    return render(request, 'depenses/confirmer_suppression.html', {'transaction': transaction})


# ─────────────────────────────────────────
# STATISTIQUES
# ─────────────────────────────────────────

@login_required
def statistiques(request):
    transactions = Transaction.objects.filter(utilisateur=request.user, archive=False)
    today = date.today()

    # Stats globales
    total_revenus = transactions.filter(type_transaction='revenu').aggregate(
        total=Sum('montant'))['total'] or 0
    total_depenses = transactions.filter(type_transaction='depense').aggregate(
        total=Sum('montant'))['total'] or 0
    solde = total_revenus - total_depenses
    taux_epargne = (float(solde) / float(total_revenus) * 100) if total_revenus > 0 else 0

    # Dépenses par catégorie
    dep_categories = transactions.filter(type_transaction='depense').values(
        'categorie').annotate(total=Sum('montant')).order_by('-total')

    # Revenus par catégorie
    rev_categories = transactions.filter(type_transaction='revenu').values(
        'categorie').annotate(total=Sum('montant')).order_by('-total')

    # Évolution sur 12 mois
    mois_labels, mois_revenus, mois_depenses, mois_soldes = [], [], [], []
    for i in range(11, -1, -1):
        d = today.replace(day=1)
        month = d.month - i
        year = d.year
        while month <= 0:
            month += 12
            year -= 1
        mois_debut = date(year, month, 1)
        if month == 12:
            mois_fin = date(year + 1, 1, 1)
        else:
            mois_fin = date(year, month + 1, 1)

        rev = transactions.filter(
            type_transaction='revenu', date__gte=mois_debut, date__lt=mois_fin
        ).aggregate(total=Sum('montant'))['total'] or 0
        dep = transactions.filter(
            type_transaction='depense', date__gte=mois_debut, date__lt=mois_fin
        ).aggregate(total=Sum('montant'))['total'] or 0

        mois_labels.append(mois_debut.strftime('%b %y'))
        mois_revenus.append(float(rev))
        mois_depenses.append(float(dep))
        mois_soldes.append(float(rev) - float(dep))

    context = {
        'total_revenus': total_revenus,
        'total_depenses': total_depenses,
        'solde': solde,
        'taux_epargne': round(taux_epargne, 1),
        'dep_categories': dep_categories,
        'rev_categories': rev_categories,
        'mois_labels': json.dumps(mois_labels),
        'mois_revenus': json.dumps(mois_revenus),
        'mois_depenses': json.dumps(mois_depenses),
        'mois_soldes': json.dumps(mois_soldes),
        'labels_dep_cat': json.dumps([d['categorie'].replace('_', ' ').title() for d in dep_categories]),
        'data_dep_cat': json.dumps([float(d['total']) for d in dep_categories]),
        'labels_rev_cat': json.dumps([r['categorie'].replace('_', ' ').title() for r in rev_categories]),
        'data_rev_cat': json.dumps([float(r['total']) for r in rev_categories]),
    }
    return render(request, 'depenses/statistiques.html', context)
