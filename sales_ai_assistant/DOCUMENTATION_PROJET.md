# 📚 Documentation Complète du Projet - Sales AI Assistant

## 🏗️ Structure du Projet

### Vue d'ensemble
Ce projet est une **application Odoo** qui ajoute un **Assistant IA pour les ventes** dans un environnement Docker.

```
odoo_docker/
├── docker-compose.yml          # Configuration Docker
├── addons/                     # Modules Odoo personnalisés
│   └── sales_ai_assistant/     # Module principal
│       ├── __init__.py         # Point d'entrée du module
│       ├── __manifest__.py     # Métadonnées du module
│       ├── models/             # Logique métier (Python)
│       ├── views/              # Interfaces utilisateur (XML)
│       ├── controllers/        # API REST (Python)
│       ├── security/           # Permissions d'accès
│       ├── data/               # Données de démonstration
│       └── scripts/            # Scripts utilitaires
├── odoo-data/                  # Données persistantes Odoo
└── Documentation/              # Guides et documentation
```

---

## 🐳 Architecture Docker

### Services Docker

#### 1. **Service PostgreSQL (db)**
```yaml
- Image: postgres:15
- Rôle: Base de données pour Odoo
- Port: 5432 (interne)
- Volume: odoo-db-data (persistance)
```

**Fonction** : Stocke toutes les données d'Odoo (utilisateurs, produits, commandes, etc.)

#### 2. **Service Odoo (odoo)**
```yaml
- Image: odoo:18
- Port: 8069 (exposé sur localhost)
- Dépend de: db
- Volumes:
  - ./addons → /mnt/extra-addons (modules personnalisés)
  - ./odoo-data → /var/lib/odoo (données Odoo)
```

**Fonction** : Application Odoo avec le module Sales AI Assistant

### Flux de Communication
```
[Utilisateur] 
    ↓ (HTTP)
[Odoo:8069] 
    ↓ (SQL)
[PostgreSQL:5432]
```

---

## 📦 Structure du Module Odoo

### 1. **__manifest__.py** - Métadonnées
```python
{
    "name": "Sales AI Assistant",
    "version": "18.0.1.0.2",
    "depends": ["base", "sale"],  # Dépendances
    "data": [                     # Fichiers chargés
        "security/ir.model.access.csv",
        "views/assistant_views.xml",
    ],
}
```

**Rôle** : Définit le module, ses dépendances et les fichiers à charger.

### 2. **models/assistant.py** - Cœur Métier

#### Classe principale : `SalesAiAssistant`
```python
class SalesAiAssistant(models.TransientModel):
    _name = "sales.ai.assistant"
```

**Type** : `TransientModel` (données temporaires, non stockées en base)

#### Champs
- `question` : Texte de la question de l'utilisateur
- `answer` : Réponse HTML générée

#### Méthodes principales

##### `action_ask()` - Point d'entrée
```python
def action_ask(self):
    1. Détecte l'intention de la question
    2. Appelle la fonction de réponse appropriée
    3. Retourne la réponse formatée
```

**Flux** :
```
Question → Détection intention → Handler → Réponse
```

##### `_detect_intent()` - Détection d'intention
```python
def _detect_intent(question: str):
    Analyse les mots-clés dans la question
    Retourne: (intent, payload)
```

**Intents détectés** :
- `top_products` : Top produits vendus
- `inactive_customers` : Clients inactifs
- `sales_drop` : Analyse des ventes
- `fallback` : Message d'aide

**Exemple** :
```
"Quels sont les top produits ?"
→ Détecte: "top" + "produits"
→ Intent: "top_products"
```

##### `_answer_top_products()` - Analyse des produits
```python
1. Récupère les commandes de vente récentes
2. Groupe par produit
3. Calcule quantités et chiffre d'affaires
4. Trie par CA décroissant
5. Retourne top 5 produits
```

##### `_answer_inactive_customers()` - Clients inactifs
```python
1. Récupère toutes les commandes par client
2. Trouve la dernière commande de chaque client
3. Identifie les clients sans commande depuis X jours
4. Retourne la liste des clients à relancer
```

##### `_answer_sales_drop()` - Analyse des ventes
```python
1. Calcule le CA du mois en cours
2. Calcule le CA du mois précédent
3. Calcule la variation en %
4. Affiche la tendance (↑ ou ↓)
```

### 3. **views/assistant_views.xml** - Interface Utilisateur

#### Structure
```xml
<odoo>
    <!-- Action : Définit l'action à exécuter -->
    <record id="action_sales_ai_assistant" model="ir.actions.act_window">
        <field name="res_model">sales.ai.assistant</field>
        <field name="view_mode">form</field>
    </record>
    
    <!-- Menu : Ajoute l'entrée dans le menu -->
    <menuitem 
        id="menu_sales_ai_assistant_root"
        name="Assistant IA"
        parent="sale.menu_sale_report"
        action="action_sales_ai_assistant"
    />
    
    <!-- Vue Formulaire : Interface utilisateur -->
    <record id="view_sales_ai_assistant_form" model="ir.ui.view">
        <field name="arch" type="xml">
            <form>
                <field name="question"/>
                <button name="action_ask" string="Analyser"/>
                <field name="answer"/>
            </form>
        </field>
    </record>
</odoo>
```

**Résultat** : Interface avec champ de question, bouton "Analyser", et zone de réponse.

### 4. **controllers/assistant_controller.py** - API REST

```python
class SalesAiAssistantController(http.Controller):
    @http.route("/sales_ai_assistant/ask", type="json", auth="user")
    def ask(self, question):
        assistant = env["sales.ai.assistant"].create({"question": question})
        assistant.action_ask()
        return {"answer": assistant.answer}
```

**Rôle** : Expose une API JSON pour utilisation programmatique.

**Endpoint** : `POST /sales_ai_assistant/ask`
**Format** : `{"question": "..."}`
**Réponse** : `{"answer": "<html>..."}`

### 5. **security/ir.model.access.csv** - Permissions

```csv
id,name,model_id:id,group_id:id,perm_read,perm_write,perm_create
access_sales_ai_assistant,sales.ai.assistant,model_sales_ai_assistant,sales_team.group_sale_salesman,1,1,1
```

**Rôle** : Définit qui peut utiliser le module (groupe "Vendeurs").

---

## 🔄 Fonctionnement Global

### Flux Complet : De la Question à la Réponse

```
1. UTILISATEUR
   ↓
   Ouvre: Ventes → Rapports → Assistant IA
   ↓
   Tape: "Quels sont les top produits ?"
   ↓
   Clique: "Analyser"

2. INTERFACE (assistant_views.xml)
   ↓
   Appelle: action_ask() sur le modèle

3. MODÈLE (assistant.py)
   ↓
   _detect_intent("Quels sont les top produits ?")
   ↓
   Analyse: "top" + "produits" → Intent: "top_products"
   ↓
   Appelle: _answer_top_products()

4. ANALYSE DES DONNÉES
   ↓
   Requête SQL → Commandes de vente
   ↓
   Groupement par produit
   ↓
   Calcul quantités et CA
   ↓
   Tri et sélection top 5

5. GÉNÉRATION RÉPONSE
   ↓
   Format HTML avec résultats
   ↓
   Retour à l'interface

6. AFFICHAGE
   ↓
   L'utilisateur voit la réponse formatée
```

### Exemple Concret

**Question** : "Clients inactifs 60 jours"

1. **Détection** :
   - Mots-clés : "inactifs", "clients", "60"
   - Intent : `inactive_customers`
   - Période : 60 jours

2. **Analyse** :
   ```sql
   SELECT partner_id, MAX(date_order) 
   FROM sale_order 
   WHERE state IN ('sale', 'done')
   GROUP BY partner_id
   ```

3. **Filtrage** :
   - Clients avec dernière commande > 60 jours
   - Liste des noms

4. **Réponse** :
   ```html
   <p>Clients à relancer (aucune commande depuis 60 jours) :</p>
   <ul>
     <li>Client A</li>
     <li>Client B</li>
   </ul>
   ```

---

## 🎯 Fonctionnalités

### 1. **Top Produits Vendus**
- **Question** : "Quels sont les top produits ?"
- **Analyse** : Produits les plus vendus par CA
- **Période** : Configurable (défaut: 30 jours)
- **Résultat** : Top 5 avec quantités et CA

### 2. **Clients Inactifs**
- **Question** : "Clients inactifs 60 jours"
- **Analyse** : Clients sans commande depuis X jours
- **Période** : Configurable (défaut: 90 jours)
- **Résultat** : Liste des clients à relancer

### 3. **Analyse des Ventes**
- **Question** : "Baisse des ventes"
- **Analyse** : Comparaison mois en cours vs précédent
- **Résultat** : CA, variation %, tendance

### 4. **Détection Intelligente**
- Support français et anglais
- Extraction de périodes (jours, semaines, mois, années)
- Détection d'intention par mots-clés
- Message d'aide si question non reconnue

---

## 🔐 Sécurité et Permissions

### Accès
- **Groupe** : `sales_team.group_sale_salesman` (Vendeurs)
- **Permissions** : Lecture, écriture, création
- **Authentification** : Requise (utilisateur connecté)

### Données
- **Modèle Transient** : Les questions/réponses ne sont pas stockées
- **Accès aux données** : Seulement les commandes confirmées
- **Isolation** : Chaque utilisateur voit ses propres données (selon permissions)

---

## 📊 Technologies Utilisées

### Backend
- **Python 3.12** : Langage principal
- **Odoo 18** : Framework ERP
- **PostgreSQL 15** : Base de données
- **ORM Odoo** : Accès aux données

### Frontend
- **XML Views** : Définition des interfaces
- **JavaScript** : Interactivité (géré par Odoo)
- **HTML** : Formatage des réponses

### Infrastructure
- **Docker** : Conteneurisation
- **Docker Compose** : Orchestration
- **Volumes** : Persistance des données

---

## 🚀 Cycle de Vie d'une Requête

```
┌─────────────────┐
│   UTILISATEUR   │
│  Pose question  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   INTERFACE     │
│  (assistant_    │
│   views.xml)    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│     MODÈLE      │
│  (assistant.py) │
│  action_ask()   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  DÉTECTION      │
│  _detect_intent()│
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│    HANDLER      │
│  _answer_*()    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   BASE DE       │
│   DONNÉES       │
│  (PostgreSQL)   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   TRAITEMENT    │
│  Calculs, tri   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│    RÉPONSE      │
│  Format HTML    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   AFFICHAGE     │
│  Interface      │
└─────────────────┘
```

---

## 📝 Points Clés

### Architecture
- **Modulaire** : Séparation claire des responsabilités
- **Extensible** : Facile d'ajouter de nouvelles intentions
- **Réutilisable** : Logique partagée entre UI et API

### Performance
- **TransientModel** : Pas de stockage inutile
- **Requêtes optimisées** : Utilisation de `read_group()` pour agrégations
- **Limite de résultats** : Top 5 produits, max 15 clients

### Maintenabilité
- **Code structuré** : Méthodes claires et documentées
- **Gestion d'erreurs** : Fallback si question non reconnue
- **Internationalisation** : Support français et anglais

---

## 🔧 Extension Possible

Pour ajouter une nouvelle fonctionnalité :

1. **Ajouter l'intent** dans `_detect_intent()`
2. **Créer la méthode** `_answer_nouvelle_fonction()`
3. **Ajouter au handler** dans `action_ask()`
4. **Tester** avec des questions

**Exemple** : Ajouter "Meilleurs clients"
```python
# Dans _detect_intent()
if "meilleur client" in text:
    return "top_customers", {}

# Nouvelle méthode
def _answer_top_customers(self, payload):
    # Logique d'analyse
    return "<p>Top clients...</p>"

# Dans action_ask()
"top_customers": wizard._answer_top_customers,
```

---

## 📚 Fichiers de Documentation

- `GUIDE_INSTALLATION.md` : Comment installer le module
- `GUIDE_UTILISATION.md` : Comment utiliser l'assistant
- `GUIDE_AJOUTER_VENTES_ACHATS.md` : Comment créer des données
- `QUESTIONS_TEST_ASSISTANT.md` : Questions de test
- `AMELIORATIONS_MODEL.md` : Améliorations apportées

---

## ✅ Résumé

**Ce projet est un module Odoo qui ajoute un assistant intelligent pour analyser les ventes, avec :**
- ✅ Détection d'intention par mots-clés
- ✅ Analyse de données en temps réel
- ✅ Interface utilisateur intuitive
- ✅ API REST pour intégration
- ✅ Support bilingue (FR/EN)
- ✅ Architecture Docker pour déploiement facile

**L'assistant répond à 3 types de questions principales :**
1. Top produits vendus
2. Clients inactifs
3. Analyse des ventes mensuelles

