# -*- coding: utf-8 -*-

from odoo import models, fields, api
from datetime import datetime, timedelta
import re


class ProductionChatbotService(models.TransientModel):
    """Service de traitement des questions du chatbot"""
    _name = 'production.chatbot.service'
    _description = 'Chatbot Service for Production'

    def process_question(self, question):
        """
        Traite une question et génère une réponse
        
        :param question: Question de l'utilisateur
        :return: Réponse structurée
        """
        question_lower = question.lower().strip()
        
        # Analyse de la question et routage vers le bon handler
        # Questions spécifiques sur les machines (doivent être vérifiées en premier)
        if any(word in question_lower for word in ['meilleure machine', 'meilleur machine', 'machine la plus', 'machine performante', 'top machine']):
            return self._handle_best_machine_question()
        elif any(word in question_lower for word in ['machine à risque', 'machine risquée', 'machine critique', 'machine problème']):
            return self._handle_risky_machine_question()
        elif any(word in question_lower for word in ['nombre arrêt', 'combien arrêt', 'nombre d\'arrêt', 'nombre d\'arrêts']):
            return self._handle_machine_stops_count_question(question)
        elif any(word in question_lower for word in ['machine', 'machines', 'équipement']):
            return self._handle_machine_question(question)
        elif any(word in question_lower for word in ['arrêt', 'arrêts', 'stop', 'panne']):
            return self._handle_stop_question(question)
        elif any(word in question_lower for word in ['qualité', 'défaut', 'défauts', 'problème qualité']):
            return self._handle_quality_question(question)
        elif any(word in question_lower for word in ['ordre', 'production', 'commande', 'fabrication']):
            return self._handle_order_question(question)
        elif any(word in question_lower for word in ['oee', 'efficacité', 'performance', 'kpi']):
            return self._handle_performance_question(question)
        elif any(word in question_lower for word in ['alerte', 'alertes', 'problème', 'risque']):
            return self._handle_alert_question(question)
        elif any(word in question_lower for word in ['recommandation', 'conseil', 'suggestion', 'améliorer']):
            return self._handle_recommendation_question(question)
        elif any(word in question_lower for word in ['bonjour', 'salut', 'hello', 'aide', 'help']):
            return self._handle_greeting()
        else:
            return self._handle_generic_question(question)

    def _handle_machine_question(self, question):
        """Gère les questions sur les machines"""
        question_lower = question.lower()
        
        # Questions spécifiques sur les machines
        if any(word in question_lower for word in ['meilleure', 'meilleur', 'meilleures', 'top', 'performante', 'performance']):
            return self._handle_best_machine_question()
        elif any(word in question_lower for word in ['risque', 'risquée', 'risquées', 'problème', 'problèmes', 'critique']):
            return self._handle_risky_machine_question()
        elif any(word in question_lower for word in ['arrêt', 'arrêts', 'nombre arrêt', 'combien arrêt']):
            return self._handle_machine_stops_count_question(question)
        
        # Extraction du nom de machine si présent
        machine_name = None
        machines = self.env['production.machine'].search([])
        for machine in machines:
            if machine.name.lower() in question_lower or machine.code.lower() in question_lower:
                machine_name = machine.name
                break
        
        if machine_name:
            machine = machines.filtered(lambda m: m.name == machine_name or m.code.lower() == machine_name.lower())
            if machine:
                machine = machine[0]
                response = f"📊 **Machine: {machine.name}**\n\n"
                response += f"État: {dict(machine._fields['state'].selection)[machine.state]}\n"
                response += f"Score OEE: {machine.oee_score:.1f}%\n"
                response += f"Taux d'arrêt: {machine.stop_rate:.1f}%\n"
                response += f"Arrêts totaux: {machine.total_stops}\n"
                response += f"Niveau de risque: {dict(machine._fields['risk_level'].selection)[machine.risk_level]}\n\n"
                
                if machine.risk_level in ['high', 'critical']:
                    response += "⚠️ **Alerte:** Cette machine nécessite une attention particulière.\n"
                
                # Arrêts récents
                date_limit = datetime.now() - timedelta(days=7)
                recent_stops = machine.stop_ids.filtered(
                    lambda s: s.state == 'done' and 
                    s.date_start and 
                    fields.Datetime.from_string(s.date_start) >= date_limit
                )
                if recent_stops:
                    response += f"\n🛑 Arrêts récents (7 jours): {len(recent_stops)}\n"
                
                return response
        
        # Vue d'ensemble de toutes les machines
        total_machines = len(machines)
        running = len(machines.filtered(lambda m: m.state == 'running'))
        stopped = len(machines.filtered(lambda m: m.state == 'stopped'))
        at_risk = len(machines.filtered(lambda m: m.risk_level in ['high', 'critical']))
        
        response = f"🏭 **Vue d'ensemble des machines**\n\n"
        response += f"Total: {total_machines} machines\n"
        response += f"En fonctionnement: {running}\n"
        response += f"Arrêtées: {stopped}\n"
        response += f"À risque: {at_risk}\n\n"
        
        if at_risk > 0:
            response += "⚠️ Machines nécessitant une attention:\n"
            for machine in machines.filtered(lambda m: m.risk_level in ['high', 'critical']):
                response += f"  - {machine.name} (Risque: {dict(machine._fields['risk_level'].selection)[machine.risk_level]})\n"
        
        return response
    
    def _handle_best_machine_question(self):
        """Gère les questions sur la meilleure machine"""
        machines = self.env['production.machine'].search([])
        
        if not machines:
            return "❌ Aucune machine enregistrée."
        
        # Machine avec le meilleur OEE
        best_oee_machine = max(machines, key=lambda m: m.oee_score)
        
        response = "🏆 **Machine la plus performante**\n\n"
        response += f"**{best_oee_machine.name}** ({best_oee_machine.code})\n\n"
        response += f"📊 Score OEE: {best_oee_machine.oee_score:.1f}%\n"
        response += f"✅ Disponibilité: {best_oee_machine.availability_rate:.1f}%\n"
        response += f"⚡ Performance: {best_oee_machine.performance_rate:.1f}%\n"
        response += f"🎯 Qualité: {best_oee_machine.quality_rate:.1f}%\n"
        response += f"🛑 Arrêts totaux: {best_oee_machine.total_stops}\n"
        response += f"📉 Taux d'arrêt: {best_oee_machine.stop_rate:.1f}%\n"
        response += f"🟢 État: {dict(best_oee_machine._fields['state'].selection)[best_oee_machine.state]}\n"
        
        # Top 3 machines
        top_machines = sorted(machines, key=lambda m: m.oee_score, reverse=True)[:3]
        if len(top_machines) > 1:
            response += "\n🥇 **Top 3 des machines:**\n"
            for i, machine in enumerate(top_machines, 1):
                response += f"  {i}. {machine.name}: {machine.oee_score:.1f}% OEE\n"
        
        return response
    
    def _handle_risky_machine_question(self):
        """Gère les questions sur les machines à risque"""
        machines = self.env['production.machine'].search([])
        
        if not machines:
            return "❌ Aucune machine enregistrée."
        
        # Machines à risque
        risky_machines = machines.filtered(lambda m: m.risk_level in ['high', 'critical'])
        
        if not risky_machines:
            response = "✅ **Aucune machine à risque élevé**\n\n"
            response += "Toutes les machines fonctionnent dans les normes."
            return response
        
        # Machine la plus risquée
        most_risky = max(risky_machines, key=lambda m: (
            {'low': 0, 'medium': 1, 'high': 2, 'critical': 3}.get(m.risk_level, 0),
            m.stop_rate,
            -m.oee_score
        ))
        
        response = "⚠️ **Machine à plus haut risque**\n\n"
        response += f"**{most_risky.name}** ({most_risky.code})\n\n"
        response += f"🚨 Niveau de risque: {dict(most_risky._fields['risk_level'].selection)[most_risky.risk_level]}\n"
        response += f"📊 Score OEE: {most_risky.oee_score:.1f}%\n"
        response += f"🛑 Arrêts totaux: {most_risky.total_stops}\n"
        response += f"📉 Taux d'arrêt: {most_risky.stop_rate:.1f}%\n"
        response += f"🔴 État: {dict(most_risky._fields['state'].selection)[most_risky.state]}\n"
        
        if most_risky.total_stops > 0:
            response += f"\n📋 Détails:\n"
            response += f"  - Disponibilité: {most_risky.availability_rate:.1f}%\n"
            response += f"  - Performance: {most_risky.performance_rate:.1f}%\n"
            response += f"  - Qualité: {most_risky.quality_rate:.1f}%\n"
        
        # Liste de toutes les machines à risque
        if len(risky_machines) > 1:
            response += f"\n⚠️ **Toutes les machines à risque ({len(risky_machines)}):**\n"
            for machine in sorted(risky_machines, key=lambda m: (
                {'low': 0, 'medium': 1, 'high': 2, 'critical': 3}.get(m.risk_level, 0),
                m.stop_rate
            ), reverse=True):
                response += f"  - {machine.name}: {dict(machine._fields['risk_level'].selection)[machine.risk_level]} (OEE: {machine.oee_score:.1f}%)\n"
        
        return response
    
    def _handle_machine_stops_count_question(self, question):
        """Gère les questions sur le nombre d'arrêts"""
        question_lower = question.lower()
        machines = self.env['production.machine'].search([])
        
        if not machines:
            return "❌ Aucune machine enregistrée."
        
        # Extraction du nom de machine si présent
        machine_name = None
        for machine in machines:
            if machine.name.lower() in question_lower or machine.code.lower() in question_lower:
                machine_name = machine.name
                break
        
        if machine_name:
            # Arrêts pour une machine spécifique
            machine = machines.filtered(lambda m: m.name == machine_name or m.code.lower() == machine_name.lower())
            if machine:
                machine = machine[0]
                response = f"🛑 **Arrêts pour {machine.name}**\n\n"
                response += f"Arrêts totaux: **{machine.total_stops}**\n"
                response += f"Taux d'arrêt: {machine.stop_rate:.1f}%\n"
                
                # Arrêts récents (7 jours)
                date_limit = datetime.now() - timedelta(days=7)
                recent_stops = machine.stop_ids.filtered(
                    lambda s: s.state == 'done' and 
                    s.date_start and 
                    fields.Datetime.from_string(s.date_start) >= date_limit
                )
                response += f"Arrêts récents (7 jours): {len(recent_stops)}\n"
                
                if recent_stops:
                    response += "\n📋 Détails des arrêts récents:\n"
                    for stop in recent_stops[:5]:
                        stop_type = dict(stop._fields['stop_type'].selection)[stop.stop_type]
                        response += f"  - {stop_type}: {stop.duration:.1f} min ({stop.cause[:40]}...)\n"
                
                return response
        
        # Vue d'ensemble de tous les arrêts
        total_stops = sum(machines.mapped('total_stops'))
        machines_with_stops = machines.filtered(lambda m: m.total_stops > 0)
        
        response = "🛑 **Nombre d'arrêts par machine**\n\n"
        response += f"Total d'arrêts: **{total_stops}**\n"
        response += f"Machines avec arrêts: {len(machines_with_stops)}/{len(machines)}\n\n"
        
        if machines_with_stops:
            # Top 5 machines avec le plus d'arrêts
            top_stops = sorted(machines_with_stops, key=lambda m: m.total_stops, reverse=True)[:5]
            response += "🔝 **Top 5 machines avec le plus d'arrêts:**\n"
            for i, machine in enumerate(top_stops, 1):
                response += f"  {i}. {machine.name}: {machine.total_stops} arrêts (Taux: {machine.stop_rate:.1f}%)\n"
        
        return response

    def _handle_stop_question(self, question):
        """Gère les questions sur les arrêts"""
        question_lower = question.lower()
        
        # Arrêts récents
        date_limit = datetime.now() - timedelta(days=7)
        recent_stops = self.env['production.stop'].search([
            ('state', '=', 'done'),
            ('date_start', '>=', date_limit.strftime('%Y-%m-%d'))
        ], order='date_start desc', limit=10)
        
        response = "🛑 **Arrêts de production récents (7 jours)**\n\n"
        
        if not recent_stops:
            response += "✅ Aucun arrêt enregistré cette semaine.\n"
        else:
            response += f"Total: {len(recent_stops)} arrêts\n\n"
            
            # Groupement par type
            stop_types = {}
            for stop in recent_stops:
                stop_type = dict(stop._fields['stop_type'].selection)[stop.stop_type]
                if stop_type not in stop_types:
                    stop_types[stop_type] = 0
                stop_types[stop_type] += 1
            
            response += "Répartition par type:\n"
            for stop_type, count in sorted(stop_types.items(), key=lambda x: x[1], reverse=True):
                response += f"  - {stop_type}: {count}\n"
            
            # Arrêts les plus longs
            longest_stops = sorted(recent_stops, key=lambda s: s.duration, reverse=True)[:3]
            if longest_stops:
                response += "\n⏱️ Arrêts les plus longs:\n"
                for stop in longest_stops:
                    response += f"  - {stop.machine_id.name}: {stop.duration:.1f} min ({stop.cause[:50]})\n"
        
        return response

    def _handle_quality_question(self, question):
        """Gère les questions sur la qualité"""
        date_limit = datetime.now() - timedelta(days=30)
        recent_issues = self.env['production.quality.issue'].search([
            ('state', '=', 'confirmed'),
            ('date', '>=', date_limit.strftime('%Y-%m-%d'))
        ], order='date desc', limit=10)
        
        response = "🔍 **Défauts qualité (30 jours)**\n\n"
        
        if not recent_issues:
            response += "✅ Aucun défaut qualité enregistré.\n"
        else:
            response += f"Total: {len(recent_issues)} défauts\n\n"
            
            # Par gravité
            severity_count = {}
            for issue in recent_issues:
                severity = dict(issue._fields['severity'].selection)[issue.severity]
                if severity not in severity_count:
                    severity_count[severity] = 0
                severity_count[severity] += 1
            
            response += "Par gravité:\n"
            for severity, count in sorted(severity_count.items(), key=lambda x: x[1], reverse=True):
                response += f"  - {severity}: {count}\n"
            
            # Par type
            type_count = {}
            for issue in recent_issues:
                defect_type = dict(issue._fields['defect_type'].selection)[issue.defect_type]
                if defect_type not in type_count:
                    type_count[defect_type] = 0
                type_count[defect_type] += 1
            
            response += "\nPar type:\n"
            for defect_type, count in sorted(type_count.items(), key=lambda x: x[1], reverse=True):
                response += f"  - {defect_type}: {count}\n"
        
        return response

    def _handle_order_question(self, question):
        """Gère les questions sur les ordres de production"""
        # Ordres en cours
        active_orders = self.env['mrp.production'].search([
            ('state', 'in', ['confirmed', 'progress', 'to_close'])
        ], order='date_planned_start desc', limit=10)
        
        response = "📋 **Ordres de production en cours**\n\n"
        
        if not active_orders:
            response += "Aucun ordre en cours.\n"
        else:
            response += f"Total: {len(active_orders)} ordres\n\n"
            
            for order in active_orders[:5]:
                response += f"• {order.name} - {order.product_id.name}\n"
                response += f"  État: {dict(order._fields['state'].selection)[order.state]}\n"
                if order.efficiency_rate:
                    response += f"  Efficacité: {order.efficiency_rate:.1f}%\n"
                if order.stop_count > 0:
                    response += f"  Arrêts: {order.stop_count}\n"
                response += "\n"
        
        return response

    def _handle_performance_question(self, question):
        """Gère les questions sur les performances"""
        machines = self.env['production.machine'].search([])
        
        if not machines:
            return "Aucune machine enregistrée."
        
        avg_oee = sum(machines.mapped('oee_score')) / len(machines) if machines else 0
        avg_availability = sum(machines.mapped('availability_rate')) / len(machines) if machines else 0
        avg_performance = sum(machines.mapped('performance_rate')) / len(machines) if machines else 0
        avg_quality = sum(machines.mapped('quality_rate')) / len(machines) if machines else 0
        
        response = "📊 **Indicateurs de Performance Globaux**\n\n"
        response += f"Score OEE moyen: {avg_oee:.1f}%\n"
        response += f"Disponibilité moyenne: {avg_availability:.1f}%\n"
        response += f"Performance moyenne: {avg_performance:.1f}%\n"
        response += f"Qualité moyenne: {avg_quality:.1f}%\n\n"
        
        # Machines les plus performantes
        top_machines = sorted(machines, key=lambda m: m.oee_score, reverse=True)[:3]
        if top_machines:
            response += "🏆 Machines les plus performantes:\n"
            for machine in top_machines:
                response += f"  - {machine.name}: {machine.oee_score:.1f}% OEE\n"
        
        return response

    def _handle_alert_question(self, question):
        """Gère les questions sur les alertes"""
        # Alertes non résolues
        active_alerts = self.env['production.ai.alert'].search([
            ('state', 'in', ['new', 'read'])
        ], order='date desc', limit=10)
        
        response = "⚠️ **Alertes actives**\n\n"
        
        if not active_alerts:
            response += "✅ Aucune alerte active.\n"
        else:
            response += f"Total: {len(active_alerts)} alertes\n\n"
            
            for alert in active_alerts[:5]:
                level_icon = {
                    'info': 'ℹ️',
                    'warning': '⚠️',
                    'error': '❌',
                    'critical': '🚨',
                }.get(alert.level, '⚠️')
                
                response += f"{level_icon} **{alert.name}**\n"
                response += f"  {alert.message[:100]}\n"
                if alert.machine_id:
                    response += f"  Machine: {alert.machine_id.name}\n"
                response += "\n"
        
        return response

    def _handle_recommendation_question(self, question):
        """Gère les questions sur les recommandations"""
        response = "💡 **Recommandations d'amélioration**\n\n"
        
        # Analyser les machines à risque
        machines = self.env['production.machine'].search([])
        at_risk = machines.filtered(lambda m: m.risk_level in ['high', 'critical'])
        
        if at_risk:
            response += "🔧 Machines nécessitant une attention:\n"
            for machine in at_risk:
                response += f"\n• {machine.name}:\n"
                if machine.stop_rate > 10:
                    response += f"  - Taux d'arrêt élevé ({machine.stop_rate:.1f}%): Analyser les causes récurrentes\n"
                if machine.oee_score < 70:
                    response += f"  - OEE faible ({machine.oee_score:.1f}%): Optimiser les processus\n"
                if machine.quality_rate < 95:
                    response += f"  - Qualité à améliorer ({machine.quality_rate:.1f}%): Renforcer les contrôles\n"
        else:
            response += "✅ Toutes les machines fonctionnent dans les normes.\n"
        
        return response

    def _handle_greeting(self):
        """Gère les salutations"""
        response = "👋 **Bonjour! Je suis votre assistant de production.**\n\n"
        response += "Je peux vous aider avec:\n"
        response += "• **Machine la plus performante** - Quelle machine a le meilleur OEE?\n"
        response += "• **Machine à risque** - Quelles machines nécessitent une attention?\n"
        response += "• **Nombre d'arrêts** - Combien d'arrêts par machine?\n"
        response += "• Informations sur les machines\n"
        response += "• Analyse des arrêts de production\n"
        response += "• Suivi de la qualité\n"
        response += "• Performance et OEE\n"
        response += "• Alertes et recommandations\n\n"
        response += "**Exemples de questions:**\n"
        response += "• \"Quelle est la machine la plus performante?\"\n"
        response += "• \"Quelle machine a le plus de risques?\"\n"
        response += "• \"Combien d'arrêts pour la machine Usinage 1?\"\n"
        response += "• \"Quel est le nombre d'arrêts total?\"\n\n"
        response += "Posez-moi une question!"
        
        return response

    def _handle_generic_question(self, question):
        """Gère les questions génériques"""
        response = "🤔 Je n'ai pas bien compris votre question.\n\n"
        response += "Voici ce que je peux vous aider:\n"
        response += "• **Machine la plus performante** - \"Quelle est la machine la plus performante?\"\n"
        response += "• **Machine à risque** - \"Quelle machine a le plus de risques?\"\n"
        response += "• **Nombre d'arrêts** - \"Combien d'arrêts pour [nom machine]?\" ou \"Quel est le nombre d'arrêts?\"\n"
        response += "• Questions sur les machines\n"
        response += "• Analyse des arrêts\n"
        response += "• Suivi qualité\n"
        response += "• Performance (OEE, KPIs)\n"
        response += "• Alertes et recommandations\n\n"
        response += "Essayez de reformuler votre question ou dites 'aide' pour plus d'informations."
        
        return response

    def get_production_context(self):
        """Récupère le contexte de production actuel"""
        machines = self.env['production.machine'].search([])
        active_orders = self.env['mrp.production'].search([
            ('state', 'in', ['confirmed', 'progress', 'to_close'])
        ])
        active_alerts = self.env['production.ai.alert'].search([
            ('state', 'in', ['new', 'read'])
        ])
        
        return {
            'machines_count': len(machines),
            'running_machines': len(machines.filtered(lambda m: m.state == 'running')),
            'active_orders_count': len(active_orders),
            'active_alerts_count': len(active_alerts),
            'avg_oee': sum(machines.mapped('oee_score')) / len(machines) if machines else 0,
        }

