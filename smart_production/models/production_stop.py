# -*- coding: utf-8 -*-

from odoo import models, fields, api
from odoo.tools.translate import _
from datetime import datetime, timedelta


class ProductionStop(models.Model):
    """Arrêt de production avec analyse détaillée"""
    _name = 'production.stop'
    _description = 'Production Stop'
    _order = 'date_start desc'

    name = fields.Char(string='Référence', required=True, copy=False, readonly=True, default=lambda self: _('New'))
    machine_id = fields.Many2one('production.machine', string='Machine', required=True, ondelete='cascade', tracking=True)
    production_order_id = fields.Many2one('mrp.production', string='Ordre de Production', tracking=True)
    
    # Dates et durées
    date_start = fields.Datetime(string='Date de Début', required=True, default=fields.Datetime.now, tracking=True)
    date_end = fields.Datetime(string='Date de Fin', tracking=True)
    duration = fields.Float(string='Durée (minutes)', compute='_compute_duration', store=True, readonly=True)
    
    # Informations sur l'arrêt
    stop_type = fields.Selection([
        ('planned', 'Planifié'),
        ('unplanned', 'Non planifié'),
        ('breakdown', 'Panne'),
        ('maintenance', 'Maintenance'),
        ('quality', 'Problème qualité'),
        ('material', 'Manque de matière'),
        ('operator', 'Opérateur'),
        ('other', 'Autre'),
    ], string='Type d\'Arrêt', required=True, default='unplanned', tracking=True)
    
    cause = fields.Text(string='Cause de l\'Arrêt', required=True)
    description = fields.Text(string='Description Détaillée')
    
    # Responsable
    operator_id = fields.Many2one('res.users', string='Opérateur', default=lambda self: self.env.user, tracking=True)
    responsible_id = fields.Many2one('res.users', string='Responsable', tracking=True)
    
    # État
    state = fields.Selection([
        ('draft', 'Brouillon'),
        ('ongoing', 'En cours'),
        ('done', 'Terminé'),
        ('cancelled', 'Annulé'),
    ], string='État', default='draft', required=True, tracking=True)
    
    # Impact
    impact_level = fields.Selection([
        ('low', 'Faible'),
        ('medium', 'Moyen'),
        ('high', 'Élevé'),
        ('critical', 'Critique'),
    ], string='Niveau d\'Impact', compute='_compute_impact_level', store=True)
    
    production_loss = fields.Float(string='Perte de Production (unités)', default=0.0)
    cost_impact = fields.Float(string='Impact Coût (€)', default=0.0)
    
    # Actions correctives
    corrective_action = fields.Text(string='Action Corrective')
    preventive_action = fields.Text(string='Action Préventive')
    
    # Liens
    quality_issue_id = fields.Many2one('production.quality.issue', string='Défaut Qualité Associé')
    
    _sql_constraints = [
        ('check_dates', 'CHECK(date_end IS NULL OR date_end >= date_start)', 
         'La date de fin doit être postérieure à la date de début!'),
    ]

    @api.model
    def create(self, vals):
        """Génère une référence unique pour l'arrêt"""
        if vals.get('name', _('New')) == _('New'):
            vals['name'] = self.env['ir.sequence'].next_by_code('production.stop') or _('New')
        return super(ProductionStop, self).create(vals)

    @api.depends('date_start', 'date_end')
    def _compute_duration(self):
        """Calcule la durée de l'arrêt en minutes"""
        for stop in self:
            if stop.date_start and stop.date_end:
                delta = fields.Datetime.from_string(stop.date_end) - fields.Datetime.from_string(stop.date_start)
                stop.duration = delta.total_seconds() / 60.0
            elif stop.date_start and stop.state == 'ongoing':
                # Calcul en temps réel si l'arrêt est en cours
                now = fields.Datetime.now()
                delta = fields.Datetime.from_string(now) - fields.Datetime.from_string(stop.date_start)
                stop.duration = delta.total_seconds() / 60.0
            else:
                stop.duration = 0.0

    @api.depends('duration', 'stop_type', 'production_loss')
    def _compute_impact_level(self):
        """Calcule le niveau d'impact de l'arrêt"""
        for stop in self:
            impact = 0
            
            # Basé sur la durée
            if stop.duration > 240:  # Plus de 4 heures
                impact += 3
            elif stop.duration > 120:  # Plus de 2 heures
                impact += 2
            elif stop.duration > 60:  # Plus d'1 heure
                impact += 1
            
            # Basé sur le type
            if stop.stop_type == 'breakdown':
                impact += 2
            elif stop.stop_type == 'unplanned':
                impact += 1
            
            # Basé sur la perte de production
            if stop.production_loss > 1000:
                impact += 2
            elif stop.production_loss > 500:
                impact += 1
            
            # Détermination du niveau
            if impact >= 5:
                stop.impact_level = 'critical'
            elif impact >= 3:
                stop.impact_level = 'high'
            elif impact >= 2:
                stop.impact_level = 'medium'
            else:
                stop.impact_level = 'low'

    def action_start(self):
        """Démarre l'arrêt"""
        self.write({
            'state': 'ongoing',
            'date_start': fields.Datetime.now(),
        })

    def action_stop(self):
        """Termine l'arrêt"""
        self.write({
            'state': 'done',
            'date_end': fields.Datetime.now(),
        })
        # Mise à jour des métriques de la machine
        if self.machine_id:
            self.machine_id._compute_stop_metrics()

    def action_cancel(self):
        """Annule l'arrêt"""
        self.write({'state': 'cancelled'})

