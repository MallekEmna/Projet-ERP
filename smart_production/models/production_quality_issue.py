# -*- coding: utf-8 -*-

from odoo import models, fields, api
from odoo.tools.translate import _


class ProductionQualityIssue(models.Model):
    """Défaut qualité avec analyse"""
    _name = 'production.quality.issue'
    _description = 'Production Quality Issue'
    _order = 'date desc'

    name = fields.Char(string='Référence', required=True, copy=False, readonly=True, default=lambda self: _('New'))
    date = fields.Datetime(string='Date', required=True, default=fields.Datetime.now, tracking=True)
    
    # Contexte
    production_order_id = fields.Many2one('mrp.production', string='Ordre de Production', required=True, ondelete='cascade', tracking=True)
    machine_id = fields.Many2one('production.machine', string='Machine', tracking=True)
    product_id = fields.Many2one('product.product', string='Produit', related='production_order_id.product_id', store=True)
    
    # Informations sur le défaut
    defect_type = fields.Selection([
        ('dimension', 'Dimension'),
        ('surface', 'Surface'),
        ('color', 'Couleur'),
        ('weight', 'Poids'),
        ('functionality', 'Fonctionnalité'),
        ('packaging', 'Emballage'),
        ('other', 'Autre'),
    ], string='Type de Défaut', required=True, tracking=True)
    
    severity = fields.Selection([
        ('low', 'Faible'),
        ('medium', 'Moyen'),
        ('high', 'Élevé'),
        ('critical', 'Critique'),
    ], string='Gravité', required=True, default='medium', tracking=True)
    
    description = fields.Text(string='Description du Défaut', required=True)
    defect_quantity = fields.Float(string='Quantité Défectueuse', required=True, default=1.0)
    total_quantity = fields.Float(string='Quantité Totale', related='production_order_id.qty_produced', store=True)
    
    # Responsable
    detected_by = fields.Many2one('res.users', string='Détecté par', default=lambda self: self.env.user, tracking=True)
    responsible_id = fields.Many2one('res.users', string='Responsable', tracking=True)
    
    # État
    state = fields.Selection([
        ('draft', 'Brouillon'),
        ('confirmed', 'Confirmé'),
        ('in_progress', 'En traitement'),
        ('resolved', 'Résolu'),
        ('cancelled', 'Annulé'),
    ], string='État', default='draft', required=True, tracking=True)
    
    # Actions
    root_cause = fields.Text(string='Cause Racine')
    corrective_action = fields.Text(string='Action Corrective')
    preventive_action = fields.Text(string='Action Préventive')
    
    # Impact
    cost_impact = fields.Float(string='Impact Coût (€)', default=0.0)
    rework_required = fields.Boolean(string='Retouche Requise', default=False)
    scrap_required = fields.Boolean(string='Mise au Rebut Requise', default=False)
    
    # Lien avec arrêt
    stop_id = fields.Many2one('production.stop', string='Arrêt Associé')

    @api.model
    def create(self, vals):
        """Génère une référence unique"""
        if vals.get('name', _('New')) == _('New'):
            vals['name'] = self.env['ir.sequence'].next_by_code('production.quality.issue') or _('New')
        return super(ProductionQualityIssue, self).create(vals)

    def action_confirm(self):
        """Confirme le défaut qualité"""
        self.write({'state': 'confirmed'})

    def action_resolve(self):
        """Résout le défaut qualité"""
        self.write({'state': 'resolved'})

    def action_cancel(self):
        """Annule le défaut qualité"""
        self.write({'state': 'cancelled'})

