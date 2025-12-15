# -*- coding: utf-8 -*-

import json
import logging
from odoo import http, fields
from odoo.http import request
from datetime import datetime, timedelta

_logger = logging.getLogger(__name__)


class DashboardController(http.Controller):
    """Contrôleur HTTP pour le dashboard"""

    @http.route('/smart_production/dashboard/data', type='json', auth='user', methods=['GET'], csrf=False)
    def dashboard_data(self, **kwargs):
        """
        Récupère les données pour le dashboard
        
        :return: Données structurées pour le dashboard
        """
        try:
            machines = request.env['production.machine'].search([])
            stops = request.env['production.stop'].search([])
            alerts = request.env['production.ai.alert'].search([
                ('state', 'in', ['new', 'read'])
            ])
            
            # Calcul des KPIs
            today = datetime.now().date()
            stops_today = stops.filtered(
                lambda s: s.state == 'done' and 
                s.date_start and 
                fields.Datetime.from_string(s.date_start).date() == today
            )
            
            # Score OEE moyen
            avg_oee = sum(machines.mapped('oee_score')) / len(machines) if machines else 0
            
            # Machines en fonctionnement
            running_machines = len(machines.filtered(lambda m: m.state == 'running'))
            
            # Données pour graphique arrêts (7 derniers jours)
            date_limit = datetime.now() - timedelta(days=7)
            recent_stops = stops.filtered(
                lambda s: s.state == 'done' and 
                s.date_start and 
                fields.Datetime.from_string(s.date_start) >= date_limit
            )
            
            stops_by_machine = {}
            for stop in recent_stops:
                machine_name = stop.machine_id.name or 'Inconnu'
                if machine_name not in stops_by_machine:
                    stops_by_machine[machine_name] = 0
                stops_by_machine[machine_name] += 1
            
            stops_data = [
                {'machine': name, 'stops': count}
                for name, count in sorted(stops_by_machine.items(), key=lambda x: x[1], reverse=True)
            ]
            
            # Données OEE par machine
            oee_data = [
                {'machine': m.name, 'oee': m.oee_score}
                for m in machines
            ]
            oee_data.sort(key=lambda x: x['oee'])
            
            # Alertes récentes
            alerts_data = [
                {
                    'name': a.name,
                    'message': a.message,
                    'level': a.level,
                    'machine': a.machine_id.name if a.machine_id else None,
                    'date': a.date.strftime('%Y-%m-%d %H:%M') if a.date else '',
                }
                for a in alerts[:10]
            ]
            
            # Machines à risque
            risk_machines = machines.filtered(lambda m: m.risk_level in ['high', 'critical'])
            risk_machines_data = [
                {
                    'name': m.name,
                    'risk_level': m.risk_level,
                    'oee': m.oee_score,
                    'stop_rate': m.stop_rate,
                }
                for m in risk_machines
            ]
            
            return {
                'success': True,
                'oee_score': round(avg_oee, 2),
                'running_machines': running_machines,
                'total_machines': len(machines),
                'stops_today': len(stops_today),
                'active_alerts': len(alerts),
                'stops_data': stops_data,
                'oee_data': oee_data,
                'alerts': alerts_data,
                'risk_machines': risk_machines_data,
            }
        except Exception as e:
            _logger.error("Erreur dashboard: %s", str(e))
            return {
                'success': False,
                'error': str(e),
            }

