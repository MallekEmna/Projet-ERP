# -*- coding: utf-8 -*-

from odoo import models, fields, api
from odoo.exceptions import ValidationError


class ProductionMachine(models.Model):
    """Machine de production avec suivi intelligent"""
    _name = 'production.machine'
    _description = 'Production Machine'
    _order = 'name'

    name = fields.Char(string='Nom de la Machine', required=True, index=True)
    code = fields.Char(string='Code Machine', required=True, copy=False, index=True)
    active = fields.Boolean(string='Active', default=True)
    
    # État de la machine
    state = fields.Selection([
        ('running', 'En fonctionnement'),
        ('stopped', 'Arrêtée'),
        ('maintenance', 'En maintenance'),
        ('idle', 'En attente'),
    ], string='État', default='idle', required=True, tracking=True)
    
    # Informations techniques
    machine_type = fields.Char(string='Type de Machine')
    manufacturer = fields.Char(string='Fabricant')
    model = fields.Char(string='Modèle')
    serial_number = fields.Char(string='Numéro de série')
    installation_date = fields.Date(string='Date d\'installation')
    
    # Métriques de performance
    total_stops = fields.Integer(string='Arrêts Totaux', compute='_compute_stop_metrics', store=True)
    total_stop_duration = fields.Float(string='Durée Totale d\'Arrêts (heures)', compute='_compute_stop_metrics', store=True)
    average_stop_duration = fields.Float(string='Durée Moyenne d\'Arrêt (min)', compute='_compute_stop_metrics')
    stop_rate = fields.Float(string='Taux d\'Arrêt (%)', compute='_compute_stop_metrics', digits=(12, 2))
    quality_issue_count = fields.Integer(string='Nombre de Défauts Qualité', compute='_compute_quality_issue_count', store=True)
    
    # OEE simplifié
    availability_rate = fields.Float(string='Taux de Disponibilité (%)', compute='_compute_oee', digits=(12, 2))
    performance_rate = fields.Float(string='Taux de Performance (%)', compute='_compute_oee', digits=(12, 2))
    quality_rate = fields.Float(string='Taux de Qualité (%)', compute='_compute_oee', digits=(12, 2))
    oee_score = fields.Float(string='Score OEE (%)', compute='_compute_oee', digits=(12, 2))
    
    # Relations
    stop_ids = fields.One2many('production.stop', 'machine_id', string='Arrêts')
    production_order_ids = fields.Many2many('mrp.production', string='Ordres de Production')
    quality_issue_ids = fields.One2many('production.quality.issue', 'machine_id', string='Défauts Qualité')
    
    # Alertes IA
    risk_level = fields.Selection([
        ('low', 'Faible'),
        ('medium', 'Moyen'),
        ('high', 'Élevé'),
        ('critical', 'Critique'),
    ], string='Niveau de Risque', compute='_compute_risk_level', store=True)
    
    last_maintenance_date = fields.Date(string='Dernière Maintenance')
    next_maintenance_date = fields.Date(string='Prochaine Maintenance Prévue')
    
    # Notes et commentaires
    notes = fields.Text(string='Notes')
    
    _sql_constraints = [
        ('code_unique', 'unique(code)', 'Le code machine doit être unique!'),
    ]

    @api.depends('quality_issue_ids')
    def _compute_quality_issue_count(self):
        """Calcule le nombre de défauts qualité"""
        for machine in self:
            machine.quality_issue_count = len(machine.quality_issue_ids)

    @api.depends('stop_ids', 'stop_ids.duration')
    def _compute_stop_metrics(self):
        """Calcule les métriques d'arrêts"""
        for machine in self:
            stops = machine.stop_ids.filtered(lambda s: s.state == 'done')
            machine.total_stops = len(stops)
            machine.total_stop_duration = sum(stops.mapped('duration')) / 60.0  # Convertir en heures
            machine.average_stop_duration = (
                machine.total_stop_duration / machine.total_stops * 60
                if machine.total_stops > 0 else 0
            )
            # Calcul du taux d'arrêt (basé sur les 30 derniers jours)
            from datetime import datetime, timedelta
            date_limit = datetime.now() - timedelta(days=30)
            recent_stops = stops.filtered(lambda s: s.date_start and fields.Datetime.from_string(s.date_start) >= date_limit)
            total_hours_30d = 30 * 24  # 720 heures
            if total_hours_30d > 0:
                machine.stop_rate = (machine.total_stop_duration / total_hours_30d) * 100
            else:
                machine.stop_rate = 0.0

    @api.depends('stop_ids', 'production_order_ids', 'quality_issue_ids')
    def _compute_oee(self):
        """Calcule les métriques OEE simplifiées"""
        for machine in self:
            # Disponibilité = (Temps disponible - Temps d'arrêt) / Temps disponible
            total_hours = 24 * 30  # 30 jours
            available_hours = total_hours - machine.total_stop_duration
            machine.availability_rate = (available_hours / total_hours * 100) if total_hours > 0 else 0
            
            # Performance = Production réelle / Production théorique (simplifié)
            orders = machine.production_order_ids.filtered(lambda o: o.state == 'done')
            if orders:
                planned_qty = sum(orders.mapped('product_qty'))
                actual_qty = sum(orders.mapped('qty_produced'))
                machine.performance_rate = (actual_qty / planned_qty * 100) if planned_qty > 0 else 0
            else:
                machine.performance_rate = 100.0
            
            # Qualité = (Total - Défauts) / Total
            quality_issues = machine.quality_issue_ids.filtered(lambda q: q.state == 'confirmed')
            if orders and actual_qty > 0:
                defect_qty = sum(quality_issues.mapped('defect_quantity'))
                machine.quality_rate = ((actual_qty - defect_qty) / actual_qty * 100) if actual_qty > 0 else 100
            else:
                machine.quality_rate = 100.0
            
            # OEE = Disponibilité × Performance × Qualité
            machine.oee_score = (
                machine.availability_rate * 
                machine.performance_rate * 
                machine.quality_rate / 10000
            )

    @api.depends('stop_ids', 'stop_ids.state', 'total_stops', 'stop_rate', 'oee_score')
    def _compute_risk_level(self):
        """Calcule le niveau de risque basé sur les métriques"""
        for machine in self:
            risk_score = 0
            
            # Critères d'évaluation du risque
            if machine.stop_rate > 20:
                risk_score += 3
            elif machine.stop_rate > 10:
                risk_score += 2
            elif machine.stop_rate > 5:
                risk_score += 1
            
            if machine.oee_score < 50:
                risk_score += 3
            elif machine.oee_score < 70:
                risk_score += 2
            elif machine.oee_score < 85:
                risk_score += 1
            
            # Arrêts récents (7 derniers jours)
            from datetime import datetime, timedelta
            date_limit = datetime.now() - timedelta(days=7)
            recent_stops = machine.stop_ids.filtered(
                lambda s: s.state == 'done' and 
                s.date_start and 
                fields.Datetime.from_string(s.date_start) >= date_limit
            )
            if len(recent_stops) > 5:
                risk_score += 2
            elif len(recent_stops) > 3:
                risk_score += 1
            
            # Détermination du niveau de risque
            if risk_score >= 6:
                machine.risk_level = 'critical'
            elif risk_score >= 4:
                machine.risk_level = 'high'
            elif risk_score >= 2:
                machine.risk_level = 'medium'
            else:
                machine.risk_level = 'low'

    def action_start_machine(self):
        """Démarre la machine"""
        self.write({'state': 'running'})

    def action_stop_machine(self):
        """Arrête la machine"""
        self.write({'state': 'stopped'})

    def action_maintenance(self):
        """Met la machine en maintenance"""
        self.write({
            'state': 'maintenance',
            'last_maintenance_date': fields.Date.today(),
        })

