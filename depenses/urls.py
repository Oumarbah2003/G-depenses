from django.urls import path
from . import views

urlpatterns = [
    path('', views.connexion, name='accueil'),
    path('inscription/', views.inscription, name='inscription'),
    path('login/', views.connexion, name='connexion'),
    path('logout/', views.deconnexion, name='deconnexion'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('transactions/', views.liste_transactions, name='liste_transactions'),
    path('transactions/ajouter/', views.ajouter_transaction, name='ajouter_transaction'),
    path('transactions/modifier/<int:pk>/', views.modifier_transaction, name='modifier_transaction'),
    path('transactions/supprimer/<int:pk>/', views.supprimer_transaction, name='supprimer_transaction'),
    path('transactions/archiver/<int:annee>/', views.archiver_annee, name='archiver_annee'),
    path('statistiques/', views.statistiques, name='statistiques'),
]
