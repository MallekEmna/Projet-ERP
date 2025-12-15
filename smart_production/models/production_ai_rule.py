# -*- coding: utf-8 -*-

from odoo import models, fields, api
from odoo.exceptions import ValidationError
from datetime import datetime, timedelta


class ProductionAIRule(models.Model):
    """Règles IA pour l'analyse prédictive"""
    _name = 'production.ai.rule'
    _description = 'AI Rule for Production Analysis'
    _order = 'priority desc, name'

    name = fields.Char(string='Nom de la Règle', required=True)
    description = fields.Text(string='Description')
    active = fields.Boolean(string='Active', default=True)
    priority = fields.Integer(string='Priorité', default=5)
    
    # Type de règle
    rule_type = fields.Selection([
        ('machine_risk', 'Risque Machine'),
        ('stop_alert', 'Alerte Arrêt'),
        ('quality_alert', 'Alerte Qualité'),
        ('efficiency_alert', 'Alerte Efficacité'),
        ('predictive', 'Prédictif'),
    ], string='Type de Règle', required=True)
    
    # Conditions
    condition_type = fields.Selection([
        ('stop_count', 'Nombre d\'Arrêts'),
        ('stop_duration', 'Durée d\'Arrêt'),
        ('stop_rate', 'Taux d\'Arrêt'),
        ('oee_score', 'Score OEE'),
        ('quality_rate', 'Taux de Qualité'),
        ('efficiency_rate', 'Taux d\'Efficacité'),
        ('delay_days', 'Jours de Retard'),
        ('defect_count', 'Nombre de Défauts'),
    ], string='Type de Condition', required=True)
    
    operator = fields.Selection([
        ('>', 'Supérieur à'),
        ('>=', 'Supérieur ou égal à'),
        ('<', 'Inférieur à'),
        ('<=', 'Inférieur ou égal à'),
        ('==', 'Égal à'),
        ('!=', 'Différent de'),
    ], string='Opérateur', required=True, default='>')
    
    threshold_value = fields.Float(string='Valeur Seuil', required=True)
    time_period_days = fields.Integer(string='Période (jours)', default=7, 
                                      help='Période d\'analyse en jours')
    
    # Action
    alert_message = fields.Text(string='Message d\'Alerte', required=True)
    alert_level = fields.Selection([
        ('info', 'Information'),
        ('warning', 'Avertissement'),
        ('error', 'Erreur'),
        ('critical', 'Critique'),
    ], string='Niveau d\'Alerte', required=True, default='warning')
    
    # Recommandation
    recommendation = fields.Text(string='Recommandation')

    def check_machine_rules(self, machine):
        """Vérifie les règles pour une machine donnée"""
        self.ensure_one()
        alerts = self.env['production.ai.alert']
        
        if not self.active:
            return alerts
        
        # Récupération des données selon le type de condition
        value = self._get_condition_value(machine)
        
        # Évaluation de la condition
        if self._evaluate_condition(value):
            # Création de l'alerte
            alert = self.env['production.ai.alert'].create({
                'name': self.name,
                'rule_id': self.id,
                'machine_id': machine.id,
                'message': self.alert_message,
                'level': self.alert_level,
                'recommendation': self.recommendation,
            })
            alerts |= alert
        
        return alerts

    def check_order_rules(self, order):
        """Vérifie les règles pour un ordre de production"""
        self.ensure_one()
        alerts = self.env['production.ai.alert']
        
        if not self.active:
            return alerts
        
        # Récupération des données selon le type de condition
        value = self._get_condition_value(order)
        
        # Évaluation de la condition
        if self._evaluate_condition(value):
            # Création de l'alerte
            alert = self.env['production.ai.alert'].create({
                'name': self.name,
                'rule_id': self.id,
                'production_order_id': order.id,
                'message': self.alert_message,
                'level': self.alert_level,
                'recommendation': self.recommendation,
            })
            alerts |= alert
        
        return alerts

    def _get_condition_value(self, record):
        """Récupère la valeur à évaluer selon le type de condition"""
        if self.condition_type == 'stop_count':
            date_limit = datetime.now() - timedelta(days=self.time_period_days)
            if hasattr(record, 'stop_ids'):
                stops = record.stop_ids.filtered(
                    lambda s: s.state == 'done' and 
                    s.date_start and 
                    fields.Datetime.from_string(s.date_start) >= date_limit
                )
                return len(stops)
            return 0
        
        elif self.condition_type == 'stop_duration':
            date_limit = datetime.now() - timedelta(days=self.time_period_days)
            if hasattr(record, 'stop_ids'):
                stops = record.stop_ids.filtered(
                    lambda s: s.state == 'done' and 
                    s.date_start and 
                    fields.Datetime.from_string(s.date_start) >= date_limit
                )
                return sum(stops.mapped('duration'))
            return 0
        
        elif self.condition_type == 'stop_rate':
            if hasattr(record, 'stop_rate'):
                return record.stop_rate
            return 0
        
        elif self.condition_type == 'oee_score':
            if hasattr(record, 'oee_score'):
                return record.oee_score
            return 100
        
        elif self.condition_type == 'quality_rate':
            if hasattr(record, 'quality_rate'):
                return record.quality_rate
            return 100
        
        elif self.condition_type == 'efficiency_rate':
            if hasattr(record, 'efficiency_rate'):
                return record.efficiency_rate
            return 100
        
        elif self.condition_type == 'delay_days':
            if hasattr(record, 'delay_days'):
                return record.delay_days
            return 0
        
        elif self.condition_type == 'defect_count':
            date_limit = datetime.now() - timedelta(days=self.time_period_days)
            if hasattr(record, 'quality_issue_ids'):
                issues = record.quality_issue_ids.filtered(
                    lambda q: q.state == 'confirmed' and 
                    q.date and 
                    fields.Datetime.from_string(q.date) >= date_limit
                )
                return len(issues)
            return 0
        
        return 0

    def _evaluate_condition(self, value):
        """Évalue la condition avec l'opérateur et le seuil"""
        if self.operator == '>':
            return value > self.threshold_value
        elif self.operator == '>=':
            return value >= self.threshold_value
        elif self.operator == '<':
            return value < self.threshold_value
        elif self.operator == '<=':
            return value <= self.threshold_value
        elif self.operator == '==':
            return abs(value - self.threshold_value) < 0.01  # Tolérance pour les floats
        elif self.operator == '!=':
            return abs(value - self.threshold_value) >= 0.01
        return False

    @api.model
    def evaluate_all_rules(self, records):
        """Évalue toutes les règles actives pour un ensemble d'enregistrements"""
        active_rules = self.search([('active', '=', True)])
        all_alerts = self.env['production.ai.alert']
        
        for record in records:
            for rule in active_rules:
                if rule.rule_type in ['machine_risk', 'stop_alert'] and hasattr(record, '_name') and record._name == 'production.machine':
                    alerts = rule.check_machine_rules(record)
                    all_alerts |= alerts
                elif rule.rule_type in ['quality_alert', 'efficiency_alert'] and hasattr(record, '_name') and record._name == 'mrp.production':
                    alerts = rule.check_order_rules(record)
                    all_alerts |= alerts
        
        return all_alerts


class ProductionAIAlert(models.Model):
    """Alertes générées par les règles IA"""
    _name = 'production.ai.alert'
    _description = 'AI Generated Alert'
    _order = 'date desc'

    name = fields.Char(string='Titre', required=True)
    rule_id = fields.Many2one('production.ai.rule', string='Règle', ondelete='cascade')
    date = fields.Datetime(string='Date', required=True, default=fields.Datetime.now)
    
    # Contexte
    machine_id = fields.Many2one('production.machine', string='Machine')
    production_order_id = fields.Many2one('mrp.production', string='Ordre de Production')
    
    # Contenu
    message = fields.Text(string='Message', required=True)
    level = fields.Selection([
        ('info', 'Information'),
        ('warning', 'Avertissement'),
        ('error', 'Erreur'),
        ('critical', 'Critique'),
    ], string='Niveau', required=True)
    
    recommendation = fields.Text(string='Recommandation')
    
    # État
    state = fields.Selection([
        ('new', 'Nouvelle'),
        ('read', 'Lue'),
        ('acknowledged', 'Reconnue'),
        ('resolved', 'Résolue'),
    ], string='État', default='new', required=True)
    
    acknowledged_by = fields.Many2one('res.users', string='Reconnue par')
    acknowledged_date = fields.Datetime(string='Date de Reconnaissance')

    def action_acknowledge(self):
        """Reconnaît l'alerte"""
        self.write({
            'state': 'acknowledged',
            'acknowledged_by': self.env.user.id,
            'acknowledged_date': fields.Datetime.now(),
        })

    def action_resolve(self):
        """Résout l'alerte"""
        self.write({'state': 'resolved'})

