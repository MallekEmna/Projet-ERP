# -*- coding: utf-8 -*-

import json
import logging
from odoo import http
from odoo.http import request
from datetime import datetime, timedelta

_logger = logging.getLogger(__name__)


class ChatbotController(http.Controller):
    """Contrôleur HTTP pour le chatbot IA"""

    @http.route('/smart_production/chatbot/ask', type='json', auth='user', methods=['POST'], csrf=False)
    def chatbot_ask(self, question, **kwargs):
        """
        Endpoint pour poser une question au chatbot
        
        :param question: Question de l'utilisateur
        :return: Réponse structurée du chatbot
        """
        try:
            chatbot_service = request.env['production.chatbot.service']
            response = chatbot_service.process_question(question)
            return {
                'success': True,
                'response': response,
            }
        except Exception as e:
            _logger.error("Erreur chatbot: %s", str(e))
            return {
                'success': False,
                'error': str(e),
                'response': "Désolé, une erreur s'est produite. Veuillez réessayer.",
            }

    @http.route('/smart_production/chatbot/context', type='json', auth='user', methods=['GET'], csrf=False)
    def chatbot_context(self, **kwargs):
        """
        Récupère le contexte de production pour le chatbot
        
        :return: Contexte actuel (machines, ordres, alertes)
        """
        try:
            chatbot_service = request.env['production.chatbot.service']
            context = chatbot_service.get_production_context()
            return {
                'success': True,
                'context': context,
            }
        except Exception as e:
            _logger.error("Erreur récupération contexte: %s", str(e))
            return {
                'success': False,
                'error': str(e),
            }

