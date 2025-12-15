from odoo import http
from odoo.http import request


class SalesAiAssistantController(http.Controller):
    """Minimal JSON endpoint to reuse the same business logic as the wizard."""

    @http.route("/sales_ai_assistant/ask", type="json", auth="user", methods=["POST"])
    def ask(self, question):
        # Reuse the transient model so logic stays in one place.
        assistant = request.env["sales.ai.assistant"].create({"question": question})
        assistant.action_ask()
        return {"answer": assistant.answer}

