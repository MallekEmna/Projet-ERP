from datetime import datetime, timedelta, date

from odoo import api, fields, models, _


class SalesAiAssistant(models.TransientModel):
    """Lightweight rule-based assistant to support sales users.

    The model is transient so each question/answer is ephemeral and does not
    bloat the database. All logic is contained here to be reusable both from
    the UI (button) and the HTTP controller.
    """

    _name = "sales.ai.assistant"
    _description = "Assistant IA pour les ventes"

    question = fields.Text(string="Question", required=True)
    answer = fields.Html(string="Réponse", readonly=True)

    # --- Public API -----------------------------------------------------
    def action_ask(self):
        """Compute the answer based on the detected intent."""
        for wizard in self:
            intent, payload = wizard._detect_intent(wizard.question or "")
            handler = {
                "top_products": wizard._answer_top_products,
                "inactive_customers": wizard._answer_inactive_customers,
                "sales_drop": wizard._answer_sales_drop,
            }.get(intent, wizard._answer_fallback)

            wizard.answer = handler(payload)
        return {
            "type": "ir.actions.act_window",
            "res_model": "sales.ai.assistant",
            "view_mode": "form",
            "res_id": self.id,
            "target": "new",
        }

    # --- Intent detection -----------------------------------------------
    def _detect_intent(self, question: str):
        """Improved keyword-based intent detection (French and English friendly).

        Returns a tuple (intent_key, payload)
        """
        text = (question or "").lower().strip()
        
        if not text:
            return "fallback", {}

        # Extract days/period first (supports days, weeks, months, years)
        days = self._extract_days(text, default=90)

        # TOP PRODUCTS - More specific detection
        # Must contain product-related keywords AND ranking keywords
        top_products_keywords = [
            "top", "meilleur", "meilleures", "meilleurs", "best", "plus vendu", 
            "plus vendus", "mieux vendu", "mieux vendus", "se vend", "se vendent"
        ]
        product_keywords = [
            "produit", "produits", "product", "products", "article", "articles",
            "item", "items", "vente", "ventes", "sales"
        ]
        
        has_top_keyword = any(k in text for k in top_products_keywords)
        has_product_keyword = any(k in text for k in product_keywords)
        
        # Check for top products intent (must have both ranking and product keywords)
        if has_top_keyword and has_product_keyword:
            return "top_products", {"days": days}

        # INACTIVE CUSTOMERS - More comprehensive detection
        inactive_keywords = [
            "inactif", "inactifs", "inactive", "inactives",
            "pas command", "pas commandé", "pas commande", "no order", "no orders",
            "dormant", "dormants", "relancer", "relance", "à relancer",
            "n'a pas", "n'ont pas", "haven't", "hasn't",
            "sans commande", "sans commandes", "without order",
            "client", "clients", "customer", "customers", "clientèle"
        ]
        
        if any(k in text for k in inactive_keywords):
            return "inactive_customers", {"days": days}

        # SALES DROP/TREND - Enhanced detection
        sales_drop_keywords = [
            "baisse", "drop", "chute", "chute des ventes", "sales drop",
            "moins", "diminution", "decrease", "decline",
            "mois précédent", "mois precedent", "previous month", "last month",
            "comparaison", "compare", "comparer", "comparison",
            "tendance", "trend", "évolution", "evolution",
            "comment vont", "how are", "comment se portent",
            "ventes mensuelles", "monthly sales", "ca mensuel", "monthly revenue"
        ]
        
        if any(k in text for k in sales_drop_keywords):
            return "sales_drop", {}

        return "fallback", {}

    @staticmethod
    def _extract_days(text: str, default: int = 90) -> int:
        """Extract a number of days from the text if present.
        
        Supports: days, weeks, months, years in French and English.
        Examples: "30 jours", "2 mois", "1 an", "3 weeks", "2 months"
        """
        import re
        
        # Remove punctuation for better matching
        text_clean = re.sub(r'[^\w\s]', ' ', text.lower())
        tokens = text_clean.split()
        
        # Look for number + time unit patterns
        for i, token in enumerate(tokens):
            if token.isdigit():
                num = int(token)
                # Check next token for time unit
                if i + 1 < len(tokens):
                    unit = tokens[i + 1]
                    
                    # Days / Jours
                    if unit in ["jour", "jours", "day", "days", "j"]:
                        return num
                    
                    # Weeks / Semaines
                    elif unit in ["semaine", "semaines", "week", "weeks", "sem"]:
                        return num * 7
                    
                    # Months / Mois
                    elif unit in ["mois", "month", "months"]:
                        return num * 30  # Approximate
                    
                    # Years / Années
                    elif unit in ["an", "ans", "année", "années", "year", "years", "a"]:
                        return num * 365
                
                # If just a number without unit, assume days
                return num
        
        # Check for standalone numbers (assume days)
        for token in tokens:
            if token.isdigit():
                num = int(token)
                # Only use if it's a reasonable number (1-365)
                if 1 <= num <= 365:
                    return num
        
        return default

    # --- Answer builders -----------------------------------------------
    def _answer_top_products(self, payload) -> str:
        """Compute top-selling products by quantity and revenue."""
        days = payload.get("days", 30)
        date_from = fields.Date.to_date(datetime.utcnow() - timedelta(days=days))

        domain = [
            ("state", "in", ["sale", "done"]),
            ("order_id.date_order", ">=", date_from),
        ]
        # Group by product to get quantities and revenue; read_group keeps it fast.
        groups = self.env["sale.order.line"].read_group(
            domain,
            ["product_id", "product_uom_qty:sum", "price_total:sum"],
            ["product_id"],
        )

        if not groups:
            return _(
                "<p>Aucune vente récente sur les %(days)s derniers jours.</p>",
                days=days,
            )

        # Sort by price_total (revenue) descending and take top 5
        groups_sorted = sorted(
            groups,
            key=lambda g: g.get("price_total", 0),
            reverse=True
        )[:5]

        lines = [
            _(
                "<li>%s — Qté: %.2f | CA: %.2f</li>",
                g["product_id"][1],
                g["product_uom_qty"],
                g["price_total"],
            )
            for g in groups_sorted
        ]
        return _(
            "<p>Top produits sur %(days)s jours :</p><ul>%(lines)s</ul>",
            days=days,
            lines="".join(lines),
        )

    def _answer_inactive_customers(self, payload) -> str:
        """Find customers with no orders within the given window."""
        days = payload.get("days", 90)
        cutoff = fields.Datetime.to_datetime(datetime.utcnow() - timedelta(days=days))

        sale_obj = self.env["sale.order"]
        # Fetch last order date per customer.
        groups = sale_obj.read_group(
            [("state", "in", ["sale", "done"])],
            ["partner_id", "date_order:max"],
            ["partner_id"],
        )

        inactive_names = []
        for g in groups:
            last_date = g.get("date_order_max")
            if not last_date or last_date < cutoff:
                inactive_names.append(g["partner_id"][1])

        if not inactive_names:
            return _(
                "<p>Aucun client inactif identifié sur %(days)s jours.</p>",
                days=days,
            )

        names = "".join(_("<li>%s</li>", name) for name in inactive_names[:15])
        footer = ""
        if len(inactive_names) > 15:
            footer = _("<p>... et %(extra)s autres.</p>", extra=len(inactive_names) - 15)

        return _(
            "<p>Clients à relancer (aucune commande depuis %(days)s jours) :</p>"
            "<ul>%(names)s</ul>%(footer)s",
            days=days,
            names=names,
            footer=footer,
        )

    def _answer_sales_drop(self, payload) -> str:
        """Detect a drop between current and previous month."""
        now = fields.Datetime.now()
        # Calculer le début du mois en cours
        start_current = datetime(now.year, now.month, 1)
        # Calculer la fin du mois en cours (maintenant)
        end_current = now
        
        # Calculer le mois précédent
        if now.month == 1:
            start_previous = datetime(now.year - 1, 12, 1)
            end_previous = datetime(now.year, 1, 1) - timedelta(seconds=1)
        else:
            start_previous = datetime(now.year, now.month - 1, 1)
            end_previous = datetime(now.year, now.month, 1) - timedelta(seconds=1)

        sale_obj = self.env["sale.order"]
        
        def _month_total(start_dt, end_dt):
            """Calculate total sales for a given period using order lines."""
            # Utiliser les lignes de commande comme pour top_products pour plus de précision
            sale_line_obj = self.env["sale.order.line"]
            domain = [
                ("state", "in", ["sale", "done"]),
                ("order_id.date_order", ">=", start_dt),
                ("order_id.date_order", "<=", end_dt),
            ]
            result = sale_line_obj.read_group(domain, ["price_total:sum"], [])
            if result and result[0].get("price_total"):
                return float(result[0].get("price_total"))
            
            # Si aucun résultat, essayer avec les commandes directement
            domain_order = [
                ("state", "in", ["sale", "done"]),
                ("date_order", ">=", start_dt),
                ("date_order", "<=", end_dt),
            ]
            result_order = sale_obj.read_group(domain_order, ["amount_total:sum"], [])
            if result_order and result_order[0].get("amount_total_sum"):
                return float(result_order[0].get("amount_total_sum"))
            
            return 0.0

        current_total = _month_total(start_current, end_current)
        previous_total = _month_total(start_previous, end_previous)
        previous_month_name = start_previous.strftime('%B %Y')
        
        # Si le mois précédent est à 0, chercher le dernier mois avec des données
        if previous_total == 0 and current_total == 0:
            # Chercher les 3 derniers mois pour trouver des données
            months_data = []
            for i in range(1, 4):
                check_year = now.year
                check_month = now.month - i
                while check_month <= 0:
                    check_month += 12
                    check_year -= 1
                
                month_start = datetime(check_year, check_month, 1)
                if check_month == 12:
                    month_end = datetime(check_year + 1, 1, 1) - timedelta(seconds=1)
                else:
                    month_end = datetime(check_year, check_month + 1, 1) - timedelta(seconds=1)
                
                month_total = _month_total(month_start, month_end)
                if month_total > 0:
                    months_data.append({
                        'start': month_start,
                        'end': month_end,
                        'total': month_total,
                        'month_name': month_start.strftime('%B %Y')
                    })
            
            if months_data:
                # Si on a trouvé des données mais pas pour le mois en cours, utiliser le dernier mois trouvé
                if current_total == 0 and len(months_data) >= 2:
                    # Utiliser les 2 derniers mois trouvés
                    previous_month = months_data[0]
                    current_month = months_data[1] if len(months_data) > 1 else months_data[0]
                    previous_total = previous_month['total']
                    current_total = current_month['total']
                    previous_month_name = previous_month['month_name']
                    current_month_name = current_month['month_name']
                else:
                    # Utiliser le dernier mois avec des données comme référence
                    previous_month = months_data[0]
                    previous_total = previous_month['total']
                    previous_month_name = previous_month['month_name']
            elif current_total == 0:
                # Aucune donnée du tout
                current_month_name = start_current.strftime('%B %Y')
                return _(
                    "<p><strong>Chiffre d'affaires mensuel :</strong></p>"
                    "<ul>"
                    "<li><strong>Mois en cours (%s) :</strong> %.2f DT</li>"
                    "<li>Aucune donnée disponible pour ce mois.</li>"
                    "</ul>",
                    current_month_name,
                    current_total,
                )

        # S'assurer que current_month_name est défini
        if 'current_month_name' not in locals():
            current_month_name = start_current.strftime('%B %Y')

        # Calcul de la variation
        if previous_total > 0:
            variation = ((current_total - previous_total) / previous_total) * 100
            trend = "↓" if variation < 0 else "↑"
            trend_text = "Baisse" if variation < 0 else "Hausse"
        else:
            variation = 0.0
            trend = "→"
            trend_text = "Stable"

        return _(
            "<p><strong>Chiffre d'affaires mensuel :</strong></p>"
            "<ul>"
            "<li><strong>Mois en cours (%s) :</strong> %.2f DT</li>"
            "<li><strong>Mois précédent (%s) :</strong> %.2f DT</li>"
            "<li><strong>Tendance :</strong> %s %s %.1f%%</li>"
            "</ul>"
            "<p><em>Comparaison basée sur les commandes confirmées.</em></p>",
            current_month_name,
            current_total,
            previous_month_name,
            previous_total,
            trend_text,
            trend,
            abs(variation),
        )

    def _answer_fallback(self, payload) -> str:
        """Generic help text with examples."""
        return _(
            "<p><strong>Je peux répondre à ces questions :</strong></p>"
            "<ul>"
            "<li><strong>Top produits :</strong> \"Quels sont les top produits ?\", \"Meilleurs produits vendus\", \"Top produits 60 jours\"</li>"
            "<li><strong>Clients inactifs :</strong> \"Clients inactifs\", \"Clients inactifs 30 jours\", \"Relancer les clients\"</li>"
            "<li><strong>Analyse des ventes :</strong> \"Baisse des ventes\", \"Tendance des ventes\", \"Comparaison mois précédent\"</li>"
            "</ul>"
            "<p><strong>Astuces :</strong></p>"
            "<ul>"
            "<li>Vous pouvez mentionner une période : \"30 jours\", \"2 mois\", \"1 an\"</li>"
            "<li>Les questions peuvent être en français ou en anglais</li>"
            "<li>Exemples : \"Top produits sur 60 jours\", \"Clients inactifs depuis 2 mois\"</li>"
            "</ul>"
        )

