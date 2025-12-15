# -*- coding: utf-8 -*-

from odoo import models, fields, api


class ProductionDashboard(models.TransientModel):
    """Modèle transitoire pour le dashboard"""
    _name = 'production.dashboard'
    _description = 'Production Dashboard'

    # Ce modèle est utilisé uniquement pour la vue
    # Les données sont chargées via le contrôleur HTTP

