# -*- coding: utf-8 -*-
{
    'name': 'AI-Driven Smart Production Assistant',
    'version': '18.0.1.0.0',
    'category': 'Manufacturing',
    'summary': 'Intelligent Production Management with AI Chatbot, Predictive Analytics and Automation',
    'description': """
AI-Driven Smart Production Assistant
=====================================

This module provides an advanced production management system with:

* Enhanced Production Orders with detailed tracking
* Machine Monitoring and Stop Tracking
* Quality Issue Management
* AI-Powered Chatbot for production queries
* Predictive Analytics Engine (rule-based)
* Dynamic Dashboard with OEE metrics
* Real-time KPIs and Alerts

Features:
---------
* Smart Production Tracking
* Machine Stop Analysis
* Quality Defect Management
* AI Chatbot Assistant
* Predictive Maintenance Alerts
* Production Efficiency Dashboard
* Automated Rule-Based Analytics
    """,
    'author': 'Smart Production Team',
    'website': 'https://www.odoo.com',
    'license': 'LGPL-3',
    'depends': [
        'base',
        'mrp',
        'stock',
        'web',
    ],
    'data': [
        'security/ir.model.access.csv',
        'data/sequences_data.xml',
        'data/ai_rules_data.xml',
        'data/sopal_demo_data.xml',
        'data/sopal_base_data.xml',
        'data/sopal_test_data.xml',
        'data/sopal_complete_test_data.xml',
        'data/sopal_full_monitoring_data.xml',
        'data/sopal_inventory_data.xml',
        'views/production_stop_views.xml',
        'views/production_quality_issue_views.xml',
        'views/production_ai_rule_views.xml',
        'views/production_machine_views.xml',
        'views/production_order_enhanced_views.xml',
        'views/dashboard_views.xml',
        'views/menu_views.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'smart_production/static/src/js/chatbot_widget.js',
            'smart_production/static/src/js/dashboard_widget.js',
            'smart_production/static/src/css/smart_production.css',
            'smart_production/static/src/xml/chatbot_templates.xml',
        ],
    },
    'installable': True,
    'application': True,
    'auto_install': False,
}

