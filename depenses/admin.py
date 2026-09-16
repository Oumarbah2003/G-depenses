from django.contrib import admin
from .models import Transaction


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ['utilisateur', 'type_transaction', 'categorie', 'montant', 'description', 'date']
    list_filter = ['type_transaction', 'categorie', 'date']
    search_fields = ['description', 'utilisateur__username']
    date_hierarchy = 'date'
