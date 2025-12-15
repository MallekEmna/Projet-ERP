# Guide d'Utilisation - Usine SOPAL
## Fabrication de Robinets

## 🏭 Vue d'Ensemble de l'Usine

L'usine SOPAL dispose de **12 machines de production** réparties sur **7 lignes de production** :

### Ligne 1: Moulage/Injection (2 machines)
- **SOPAL-MOLD-01** : Presse d'Injection Moulage Ligne 1
- **SOPAL-MOLD-02** : Presse d'Injection Moulage Ligne 2

**Fonction** : Moulage des corps de robinets en laiton

### Ligne 2: Usinage (2 machines)
- **SOPAL-CNC-01** : Centre d'Usinage CNC Ligne 1
- **SOPAL-CNC-02** : Centre d'Usinage CNC Ligne 2

**Fonction** : Usinage des filetages et perçages des robinets

### Ligne 3: Polissage (2 machines)
- **SOPAL-POL-01** : Machine de Polissage Automatique Ligne 1
- **SOPAL-POL-02** : Machine de Polissage Automatique Ligne 2

**Fonction** : Polissage automatique des surfaces de robinets

### Ligne 4: Assemblage (2 machines)
- **SOPAL-ASS-01** : Ligne d'Assemblage Automatique Ligne 1
- **SOPAL-ASS-02** : Ligne d'Assemblage Semi-Automatique Ligne 2

**Fonction** : Assemblage des robinets (joints, cartouches, poignées)

### Ligne 5: Test Qualité (2 machines)
- **SOPAL-TEST-01** : Station de Test Étanchéité Ligne 1
- **SOPAL-TEST-02** : Station de Test Fonctionnement Ligne 2

**Fonction** : Tests d'étanchéité et de fonctionnement

### Ligne 6: Finition (2 machines)
- **SOPAL-FIN-01** : Ligne de Finition Chromage Ligne 1
- **SOPAL-FIN-02** : Ligne de Finition Émaillage Ligne 2

**Fonction** : Traitement de surface et finition

### Ligne 7: Emballage (1 machine)
- **SOPAL-PACK-01** : Ligne d'Emballage Automatique Ligne 1

**Fonction** : Emballage des robinets finis

---

## 🔧 Types d'Arrêts de Production Courants

### Arrêts Planifiés
- **Maintenance préventive** : Maintenance programmée des machines
- **Changement de série** : Passage d'un type de robinet à un autre
- **Nettoyage** : Nettoyage des machines entre les séries
- **Formation** : Formation des opérateurs

### Arrêts Non Planifiés
- **Panne mécanique** : Problème mécanique sur la machine
- **Panne électrique** : Problème électrique ou électronique
- **Manque de matière première** : Rupture de stock de laiton ou autres composants
- **Problème qualité** : Arrêt pour corriger un problème qualité détecté
- **Changement d'outillage** : Remplacement d'outils usés ou cassés

---

## ⚠️ Types de Défauts Qualité Spécifiques aux Robinets

### Défauts de Dimension
- **Filetage incorrect** : Pas ou diamètre de filetage non conforme
- **Dimensions du corps** : Corps de robinet hors tolérance
- **Perçage décalé** : Perçage mal positionné ou mal dimensionné
- **Écart de longueur/hauteur** : Dimensions globales non conformes

### Défauts de Surface
- **Rayures sur le chrome** : Rayures visibles sur la finition chromée
- **Bulles dans le chromage** : Bulles ou imperfections dans le chromage
- **Inégalités de surface** : Surface non lisse ou irrégulière
- **Taches d'oxydation** : Taches ou traces d'oxydation
- **Finition non conforme** : Finition ne correspondant pas au standard

### Défauts de Couleur
- **Nuance de chrome différente** : Inhomogénéité de la couleur du chrome
- **Décoloration** : Changement de couleur anormal
- **Inhomogénéité** : Couleur non uniforme sur le robinet

### Défauts de Fonctionnalité
- **Fuite d'eau** : Problème d'étanchéité (le plus critique)
- **Poignée défectueuse** : Poignée qui ne tourne pas correctement
- **Cartouche défectueuse** : Cartouche de mélangeur défectueuse
- **Joint défectueux** : Joint d'étanchéité défectueux
- **Débit insuffisant** : Débit d'eau insuffisant
- **Bruit anormal** : Bruit lors de l'utilisation

### Défauts d'Emballage
- **Emballage endommagé** : Emballage déchiré ou abîmé
- **Pièces manquantes** : Pièces manquantes dans le kit (joints, vis, etc.)
- **Documentation manquante** : Notice ou documentation absente
- **Étiquetage incorrect** : Étiquette erronée ou manquante

---

## 📊 Métriques OEE pour SOPAL

### Objectifs OEE par Ligne

| Ligne | Disponibilité | Performance | Qualité | OEE Cible |
|-------|---------------|-------------|---------|-----------|
| Moulage | >90% | >85% | >98% | >75% |
| Usinage | >85% | >80% | >99% | >67% |
| Polissage | >88% | >82% | >97% | >70% |
| Assemblage | >90% | >85% | >98% | >75% |
| Test | >95% | >90% | >99% | >85% |
| Finition | >85% | >80% | >96% | >65% |
| Emballage | >92% | >88% | >99% | >80% |

### Seuils d'Alerte SOPAL

- **OEE < 70%** : Alerte - Performance en dessous de l'objectif
- **OEE < 60%** : Alerte critique - Intervention urgente requise
- **Taux d'arrêt > 10%** : Alerte - Trop d'arrêts non planifiés
- **Taux de qualité < 97%** : Alerte - Qualité en dessous du standard SOPAL
- **Arrêts > 5 sur 7 jours** : Alerte critique - Problème récurrent

---

## 🎯 Processus de Production Typique

### 1. Moulage (Ligne 1)
- **Durée moyenne** : 2-3 minutes par pièce
- **Défauts courants** : Bulles, dimensions incorrectes
- **Contrôle qualité** : Vérification dimensions et surface

### 2. Usinage (Ligne 2)
- **Durée moyenne** : 5-8 minutes par pièce
- **Défauts courants** : Filetage incorrect, perçage décalé
- **Contrôle qualité** : Vérification filetages et perçages

### 3. Polissage (Ligne 3)
- **Durée moyenne** : 3-5 minutes par pièce
- **Défauts courants** : Rayures, inégalités de surface
- **Contrôle qualité** : Inspection visuelle de la surface

### 4. Assemblage (Ligne 4)
- **Durée moyenne** : 4-6 minutes par pièce
- **Défauts courants** : Joints mal montés, cartouches défectueuses
- **Contrôle qualité** : Test de fonctionnement manuel

### 5. Test Qualité (Ligne 5)
- **Durée moyenne** : 2-3 minutes par pièce
- **Défauts courants** : Fuites, problèmes de fonctionnement
- **Contrôle qualité** : Test d'étanchéité et fonctionnement

### 6. Finition (Ligne 6)
- **Durée moyenne** : 10-15 minutes par pièce (chromage)
- **Défauts courants** : Bulles chromage, décoloration
- **Contrôle qualité** : Inspection visuelle de la finition

### 7. Emballage (Ligne 7)
- **Durée moyenne** : 1-2 minutes par pièce
- **Défauts courants** : Emballage endommagé, pièces manquantes
- **Contrôle qualité** : Vérification du contenu

---

## 💡 Recommandations d'Utilisation

### Pour les Opérateurs
1. **Enregistrer les arrêts immédiatement** : Dès qu'une machine s'arrête
2. **Décrire précisément la cause** : Aider à l'analyse des problèmes récurrents
3. **Signaler les défauts qualité rapidement** : Permettre une action corrective immédiate
4. **Utiliser le chatbot IA** : Poser des questions sur l'état des machines

### Pour les Responsables Production
1. **Consulter le dashboard quotidiennement** : Suivre les KPIs en temps réel
2. **Analyser les alertes IA** : Identifier les problèmes avant qu'ils ne s'aggravent
3. **Suivre les tendances OEE** : Détecter les baisses de performance
4. **Planifier les maintenances** : Baser sur les données réelles des machines

### Pour les Responsables Qualité
1. **Analyser les défauts récurrents** : Identifier les causes racines
2. **Suivre les taux de qualité par machine** : Cibler les machines problématiques
3. **Mettre en place des actions préventives** : Basées sur les données historiques
4. **Utiliser les recommandations IA** : Pour améliorer la qualité globale

---

## 🔍 Exemples de Questions au Chatbot IA

- "Quelles machines sont en arrêt actuellement ?"
- "Combien d'arrêts avons-nous eu cette semaine sur la ligne de moulage ?"
- "Quelle machine a le meilleur score OEE ?"
- "Y a-t-il des alertes actives pour les fuites d'eau ?"
- "Quels sont les défauts qualité les plus fréquents cette semaine ?"
- "Quelle est la performance de la ligne d'assemblage aujourd'hui ?"

---

## 📞 Support

Pour toute question ou problème avec le module Smart Production dans l'usine SOPAL, contactez l'équipe IT ou consultez la documentation complète dans le module.

---

**Dernière mise à jour** : 2024
**Version du module** : 18.0.1.0.0




