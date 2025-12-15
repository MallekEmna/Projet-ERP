# -*- coding: utf-8 -*-

from odoo import models, fields, api
from odoo.addons.mrp.models.mrp_production import MrpProduction


class ProductionOrderEnhanced(models.Model):
    """Extension des ordres de production MRP avec métriques avancées"""
    _inherit = 'mrp.production'

    # Métriques de temps
    planned_duration = fields.Float(string='Durée Planifiée (heures)', compute='_compute_duration_metrics', store=True)
    actual_duration = fields.Float(string='Durée Réelle (heures)', compute='_compute_duration_metrics', store=True)
    efficiency_rate = fields.Float(string='Taux d\'Efficacité (%)', compute='_compute_duration_metrics', digits=(12, 2))
    
    # Suivi des arrêts
    stop_count = fields.Integer(string='Nombre d\'Arrêts', compute='_compute_stop_metrics', store=True)
    total_stop_duration = fields.Float(string='Durée Totale d\'Arrêts (min)', compute='_compute_stop_metrics', store=True)
    stop_ids = fields.One2many('production.stop', 'production_order_id', string='Arrêts')
    
    # Suivi qualité
    quality_issue_count = fields.Integer(string='Nombre de Défauts Qualité', compute='_compute_quality_metrics', store=True)
    quality_issue_ids = fields.One2many('production.quality.issue', 'production_order_id', string='Défauts Qualité')
    quality_rate = fields.Float(string='Taux de Qualité (%)', compute='_compute_quality_metrics', digits=(12, 2))
    
    # Machines associées
    machine_ids = fields.Many2many('production.machine', string='Machines Utilisées', compute='_compute_machines', store=True)
    
    # Alertes et recommandations
    ai_alert_ids = fields.Many2many('production.ai.alert', string='Alertes IA', compute='_compute_ai_alerts')
    ai_recommendations = fields.Text(string='Recommandations IA', compute='_compute_ai_recommendations')
    
    # Métriques de performance
    on_time_delivery = fields.Boolean(string='Livraison à Temps', compute='_compute_delivery_metrics', store=True)
    delay_days = fields.Integer(string='Jours de Retard', compute='_compute_delivery_metrics', store=True)

    @api.depends('date_deadline', 'date_start', 'date_finished')
    def _compute_duration_metrics(self):
        """Calcule les métriques de durée"""
        for order in self:
            # Durée planifiée - Utiliser la date de début réelle si disponible, sinon estimer
            if order.date_start and order.date_deadline:
                delta_planned = order.date_deadline - order.date_start
                order.planned_duration = delta_planned.total_seconds() / 3600.0
            else:
                order.planned_duration = 0.0
            
            # Durée réelle
            if order.date_start and order.date_finished:
                delta_actual = order.date_finished - order.date_start
                order.actual_duration = delta_actual.total_seconds() / 3600.0
            elif order.date_start:
                # En cours, calculer jusqu'à maintenant
                now = fields.Datetime.now()
                delta_actual = now - order.date_start
                order.actual_duration = delta_actual.total_seconds() / 3600.0
            else:
                order.actual_duration = 0.0
            
            # Taux d'efficacité
            if order.planned_duration > 0:
                order.efficiency_rate = (order.planned_duration / order.actual_duration * 100) if order.actual_duration > 0 else 0
            else:
                order.efficiency_rate = 100.0

    @api.depends('stop_ids', 'stop_ids.state', 'stop_ids.duration')
    def _compute_stop_metrics(self):
        """Calcule les métriques d'arrêts"""
        for order in self:
            stops = order.stop_ids.filtered(lambda s: s.state == 'done')
            order.stop_count = len(stops)
            order.total_stop_duration = sum(stops.mapped('duration'))

    @api.depends('quality_issue_ids', 'quality_issue_ids.state', 'qty_produced')
    def _compute_quality_metrics(self):
        """Calcule les métriques qualité"""
        for order in self:
            issues = order.quality_issue_ids.filtered(lambda q: q.state == 'confirmed')
            order.quality_issue_count = len(issues)
            
            if order.qty_produced > 0:
                defect_qty = sum(issues.mapped('defect_quantity'))
                order.quality_rate = ((order.qty_produced - defect_qty) / order.qty_produced * 100) if order.qty_produced > 0 else 100
            else:
                order.quality_rate = 100.0

    @api.depends('stop_ids', 'stop_ids.machine_id')
    def _compute_machines(self):
        """Identifie les machines utilisées"""
        for order in self:
            machines = order.stop_ids.mapped('machine_id')
            order.machine_ids = machines

    @api.depends('date_deadline', 'date_finished', 'state')
    def _compute_delivery_metrics(self):
        """Calcule les métriques de livraison"""
        for order in self:
            if order.date_deadline and order.date_finished:
                planned = order.date_deadline
                actual = order.date_finished
                if actual <= planned:
                    order.on_time_delivery = True
                    order.delay_days = 0
                else:
                    order.on_time_delivery = False
                    delta = actual - planned
                    order.delay_days = delta.days
            else:
                order.on_time_delivery = False
                order.delay_days = 0

    def _compute_ai_alerts(self):
        """Génère les alertes IA pour l'ordre"""
        for order in self:
            alerts = self.env['production.ai.alert']
            # Logique d'alerte basée sur les règles
            rule_model = self.env['production.ai.rule']
            alerts = rule_model.check_order_rules(order)
            order.ai_alert_ids = alerts

    def _compute_ai_recommendations(self):
        """Génère des recommandations IA pour l'ordre"""
        for order in self:
            recommendations = []
            
            if order.efficiency_rate < 80:
                recommendations.append("⚠️ Efficacité faible: Optimiser les temps de production")
            
            if order.stop_count > 3:
                recommendations.append("⚠️ Nombre d'arrêts élevé: Analyser les causes récurrentes")
            
            if order.quality_rate < 95:
                recommendations.append("⚠️ Qualité à améliorer: Renforcer les contrôles qualité")
            
            if order.delay_days > 0:
                recommendations.append("⚠️ Retard de livraison: Réviser le planning")
            
            if not recommendations:
                recommendations.append("✅ Production dans les normes")
            
            order.ai_recommendations = "\n".join(recommendations)

