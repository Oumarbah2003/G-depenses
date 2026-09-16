# 💰 GestionDépenses — Application Web Django

Gestionnaire de dépenses individuelles développé avec Django, Bootstrap 5 et SQLite.

---

## 📁 Structure du projet

```
gestiodepenses/
├── manage.py
├── requirements.txt
├── db.sqlite3              ← créé automatiquement
├── gestiodepenses/         ← configuration du projet
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
└── depenses/               ← application principale
    ├── __init__.py
    ├── admin.py
    ├── forms.py
    ├── models.py
    ├── urls.py
    ├── views.py
    └── templates/
        └── depenses/
            ├── base.html
            ├── connexion.html
            ├── inscription.html
            ├── dashboard.html
            ├── form_transaction.html
            ├── liste_transactions.html
            ├── statistiques.html
            └── confirmer_suppression.html
```

---

## 🚀 Installation et lancement

### 1. Prérequis
- Python 3.10 ou plus
- pip

### 2. Installer Django
```bash
pip install -r requirements.txt
```

### 3. Créer la base de données
```bash
python manage.py makemigrations
python manage.py migrate
```

### 4. Créer un super utilisateur (pour l'admin Django)
```bash
python manage.py createsuperuser
```

### 5. Lancer le serveur
```bash
python manage.py runserver
```

### 6. Accéder à l'application
- Application : http://127.0.0.1:8000/
- Admin Django : http://127.0.0.1:8000/admin/

---

## ✅ Fonctionnalités

| Fonctionnalité | Détails |
|---|---|
| 🔐 Authentification | Inscription, connexion, déconnexion |
| ➕ Ajouter revenu/dépense | Formulaire avec catégories dynamiques |
| 📋 Liste des transactions | Filtres par type, catégorie, dates |
| ✏️ Modifier / Supprimer | CRUD complet |
| 📊 Dashboard | Solde, revenus, dépenses, graphiques |
| 📈 Statistiques | Évolution 12 mois, répartition catégories |
| 💾 Sauvegarde auto | SQLite via Django ORM |
| 📱 Responsive | Bootstrap 5, sidebar fixe |

---

## 🛠️ Technologies utilisées

- **Backend** : Python 3, Django 4.2
- **Base de données** : SQLite
- **Frontend** : Bootstrap 5, Bootstrap Icons
- **Graphiques** : Chart.js 4
- **Polices** : Google Fonts (Inter)

---

## 👥 Membres du groupe
*(À remplir)*
