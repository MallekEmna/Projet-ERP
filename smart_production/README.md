# AI-Driven Smart Production Assistant for Odoo 17

## 📋 Description

Module Odoo complet et innovant pour la gestion intelligente de la production manufacturière. Ce module intègre un système d'analyse prédictive basé sur des règles, un chatbot IA pour l'assistance aux opérateurs, et un dashboard dynamique avec métriques OEE.

## 🎯 Fonctionnalités Principales

### 1. Gestion des Machines de Production
- Suivi en temps réel de l'état des machines (en fonctionnement, arrêtée, maintenance, en attente)
- Calcul automatique des métriques OEE (Disponibilité, Performance, Qualité)
- Détection automatique du niveau de risque (Faible, Moyen, Élevé, Critique)
- Historique complet des arrêts et défauts qualité

### 2. Suivi des Arrêts de Production
- Enregistrement détaillé des arrêts avec cause, durée, type et impact
- Classification automatique du niveau d'impact
- Calcul de la perte de production et impact coût
- Actions correctives et préventives

### 3. Gestion de la Qualité
- Enregistrement des défauts qualité avec gravité et type
- Analyse des causes racines
- Suivi des actions correctives et préventives
- Calcul du taux de qualité par machine et ordre

### 4. Ordres de Production Enrichis
- Extension des ordres MRP avec métriques avancées
- Suivi de l'efficacité (durée planifiée vs réelle)
- Intégration des arrêts et défauts qualité
- Recommandations IA automatiques

### 5. Chatbot IA Intelligent
- Interface conversationnelle pour poser des questions sur la production
- Réponses contextuelles basées sur les données réelles
- Support pour questions sur:
  - Machines et leur état
  - Arrêts de production
  - Qualité et défauts
  - Ordres de production
  - Performances et OEE
  - Alertes et recommandations

### 6. Moteur de Règles IA Prédictif
- Système de règles configurable pour détecter les anomalies
- Types de règles:
  - Risque machine (OEE faible, taux d'arrêt élevé)
  - Alertes arrêts (nombre ou durée excessive)
  - Alertes qualité (taux de qualité faible)
  - Alertes efficacité (retards, performance faible)
- Génération automatique d'alertes avec recommandations

### 7. Dashboard Analytics
- KPIs en temps réel:
  - Score OEE moyen
  - Machines actives
  - Arrêts du jour
  - Alertes actives
- Graphiques visuels:
  - Arrêts par machine (7 jours)
  - OEE par machine
- Liste des alertes IA récentes
- Machines à risque identifiées

## 🏗️ Architecture

### Structure du Module

```
smart_production/
├── __init__.py
├── __manifest__.py
├── models/
│   ├── __init__.py
│   ├── production_machine.py          # Modèle Machine
│   ├── production_stop.py             # Modèle Arrêt
│   ├── production_order_enhanced.py   # Extension Ordres MRP
│   ├── production_quality_issue.py    # Modèle Défaut Qualité
│   ├── production_ai_rule.py          # Modèle Règles IA + Alertes
│   ├── production_chatbot_service.py   # Service Chatbot
│   └── production_dashboard.py        # Modèle Dashboard
├── controllers/
│   ├── __init__.py
│   ├── chatbot_controller.py          # Contrôleur Chatbot HTTP
│   └── dashboard_controller.py        # Contrôleur Dashboard HTTP
├── views/
│   ├── menu_views.xml                 # Menus
│   ├── production_machine_views.xml   # Vues Machines
│   ├── production_stop_views.xml      # Vues Arrêts
│   ├── production_order_enhanced_views.xml  # Vues Ordres
│   ├── production_quality_issue_views.xml  # Vues Qualité
│   ├── production_ai_rule_views.xml   # Vues Règles IA
│   └── dashboard_views.xml            # Vues Dashboard
├── static/
│   └── src/
│       ├── js/
│       │   ├── chatbot_widget.js      # Widget Chatbot OWL
│       │   └── dashboard_widget.js     # Widget Dashboard OWL
│       ├── css/
│       │   └── smart_production.css    # Styles CSS
│       └── xml/
│           └── chatbot_templates.xml   # Templates OWL
├── security/
│   └── ir.model.access.csv            # Droits d'accès
├── data/
│   └── ai_rules_data.xml               # Règles IA par défaut
└── README.md                           # Documentation
```

### Modèles de Données

#### production.machine
- Informations techniques (nom, code, type, fabricant)
- État (running, stopped, maintenance, idle)
- Métriques OEE (disponibilité, performance, qualité)
- Niveau de risque calculé automatiquement
- Relations: arrêts, ordres de production, défauts qualité

#### production.stop
- Machine et ordre de production associés
- Type d'arrêt (planifié, non planifié, panne, maintenance, etc.)
- Dates de début/fin et durée calculée
- Cause et description
- Impact (production loss, cost impact)
- Actions correctives et préventives

#### production.quality.issue
- Ordre de production et machine associés
- Type de défaut (dimension, surface, couleur, etc.)
- Gravité (faible, moyen, élevé, critique)
- Quantité défectueuse
- Cause racine et actions

#### production.ai.rule
- Configuration de règles d'analyse
- Conditions (type, opérateur, seuil, période)
- Actions (message d'alerte, recommandation)
- Priorité et activation

#### production.ai.alert
- Alertes générées par les règles
- Contexte (machine ou ordre)
- Niveau (info, warning, error, critical)
- État (nouvelle, lue, reconnue, résolue)

### Chatbot IA

Le chatbot utilise un système de traitement de questions basé sur des mots-clés et des patterns:

1. **Analyse de la question**: Détection du type de question (machine, arrêt, qualité, etc.)
2. **Routage**: Redirection vers le handler approprié
3. **Récupération des données**: Requêtes aux modèles Odoo
4. **Génération de réponse**: Formatage structuré avec emojis et mise en forme

**Endpoints**:
- `/smart_production/chatbot/ask` (POST): Pose une question
- `/smart_production/chatbot/context` (GET): Récupère le contexte

### Moteur de Règles IA

Le moteur évalue périodiquement les règles actives:

1. **Évaluation des conditions**: Calcul des valeurs selon le type de condition
2. **Comparaison avec seuils**: Application des opérateurs (>, <, ==, etc.)
3. **Génération d'alertes**: Création automatique d'alertes si conditions remplies
4. **Recommandations**: Suggestions d'actions basées sur les règles

**Types de conditions supportées**:
- Nombre d'arrêts
- Durée d'arrêt
- Taux d'arrêt
- Score OEE
- Taux de qualité
- Taux d'efficacité
- Jours de retard
- Nombre de défauts

## 🚀 Installation

1. Copier le module dans le répertoire `addons` d'Odoo
2. Mettre à jour la liste des modules: `odoo-bin -u all -d votre_base`
3. Activer le mode développeur
4. Aller dans Apps et rechercher "Smart Production"
5. Installer le module

## 📖 Utilisation

### Configuration Initiale

1. **Créer les machines de production**:
   - Menu: Smart Production > Production > Machines
   - Créer une machine avec code unique, nom, type

2. **Configurer les règles IA** (optionnel):
   - Menu: Smart Production > Intelligence Artificielle > Règles IA
   - Les règles par défaut sont déjà créées
   - Modifier les seuils selon vos besoins

### Utilisation Quotidienne

1. **Enregistrer les arrêts**:
   - Menu: Smart Production > Production > Arrêts de Production
   - Créer un arrêt, associer la machine, indiquer la cause
   - Démarrer l'arrêt, puis le terminer

2. **Enregistrer les défauts qualité**:
   - Menu: Smart Production > Qualité > Défauts Qualité
   - Créer un défaut, associer l'ordre et la machine
   - Indiquer le type, la gravité, la quantité

3. **Consulter le dashboard**:
   - Menu: Smart Production > Intelligence Artificielle > Dashboard IA
   - Visualiser les KPIs, graphiques et alertes

4. **Utiliser le chatbot**:
   - Menu: Smart Production > Intelligence Artificielle > Chatbot IA
   - Poser des questions en langage naturel

### Exemples de Questions au Chatbot

- "Quelles sont les machines en fonctionnement?"
- "Combien d'arrêts avons-nous eu cette semaine?"
- "Quelle machine a le meilleur score OEE?"
- "Y a-t-il des alertes actives?"
- "Quelles sont les recommandations pour améliorer la production?"

## 🔧 Personnalisation

### Ajouter une Règle IA Personnalisée

1. Aller dans: Smart Production > Intelligence Artificielle > Règles IA
2. Créer une nouvelle règle
3. Configurer:
   - Type de règle
   - Condition (type, opérateur, seuil, période)
   - Message d'alerte
   - Recommandation

### Modifier les Seuils OEE

Les seuils peuvent être modifiés dans les règles IA ou directement dans le code des méthodes `_compute_risk_level` et `_compute_oee`.

## 🎨 Améliorations Futures

### Fonctionnalités Bonus Proposées

1. **Prévision des Arrêts**:
   - Analyse des patterns historiques
   - Détection de tendances (augmentation des arrêts)
   - Alerte préventive avant panne

2. **Planification Intelligente**:
   - Optimisation automatique du planning
   - Suggestion de réorganisation des ordres
   - Prise en compte des risques machines

3. **Maintenance Préventive**:
   - Calcul automatique des dates de maintenance
   - Alertes basées sur les heures de fonctionnement
   - Historique de maintenance

4. **Intégration Machine Learning** (avancé):
   - Remplacement des règles par un modèle ML
   - Prédiction plus précise des pannes
   - Optimisation continue des paramètres

## 📊 Métriques et KPIs

### OEE (Overall Equipment Effectiveness)

Le module calcule automatiquement:
- **Disponibilité** = (Temps disponible - Temps d'arrêt) / Temps disponible
- **Performance** = Production réelle / Production théorique
- **Qualité** = (Total - Défauts) / Total
- **OEE Global** = Disponibilité × Performance × Qualité

### Niveau de Risque Machine

Calculé automatiquement basé sur:
- Taux d'arrêt (>20% = critique, >10% = élevé, >5% = moyen)
- Score OEE (<50 = critique, <70 = élevé, <85 = moyen)
- Nombre d'arrêts récents (7 jours)

## 🔒 Sécurité

Les droits d'accès sont configurés dans `security/ir.model.access.csv`:
- Utilisateurs: lecture/écriture sur machines, arrêts, défauts
- Administrateurs: accès complet y compris règles IA

## 🐛 Dépannage

### Le chatbot ne répond pas
- Vérifier que le contrôleur est bien chargé
- Vérifier les logs Odoo pour les erreurs
- S'assurer que les modèles sont bien installés

### Les métriques OEE ne se calculent pas
- Vérifier que les arrêts sont terminés (state='done')
- Vérifier que les ordres de production ont des dates
- Vérifier les relations entre machines et ordres

### Les alertes ne se génèrent pas
- Vérifier que les règles IA sont actives
- Vérifier les seuils des règles
- Exécuter manuellement l'évaluation des règles

## 📝 Notes Techniques

- Compatible Odoo 17
- Utilise OWL pour les widgets frontend
- API REST pour le chatbot et dashboard
- Calculs en temps réel via computed fields
- Support des séquences pour références automatiques

## 👥 Support

Pour toute question ou problème, consulter:
- La documentation Odoo officielle
- Les logs Odoo pour les erreurs détaillées
- Le code source pour comprendre l'implémentation

## 📄 Licence

LGPL-3

---

**Développé avec ❤️ pour améliorer la gestion de production**

