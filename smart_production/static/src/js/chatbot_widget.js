/** @odoo-module **/

import { Component, useState, onWillStart } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class SmartProductionChatbot extends Component {
    setup() {
        this.rpc = useService("rpc");
        this.state = useState({
            messages: [],
            inputValue: "",
            isLoading: false,
        });

        onWillStart(async () => {
            // Message de bienvenue
            this.state.messages.push({
                type: "bot",
                content: "👋 Bonjour! Je suis votre assistant de production. Posez-moi une question sur les machines, les arrêts, la qualité ou les performances!",
                timestamp: new Date(),
            });
        });
    }

    async sendMessage() {
        if (!this.state.inputValue.trim() || this.state.isLoading) {
            return;
        }

        const question = this.state.inputValue.trim();
        
        // Ajouter le message de l'utilisateur
        this.state.messages.push({
            type: "user",
            content: question,
            timestamp: new Date(),
        });

        // Réinitialiser l'input
        this.state.inputValue = "";
        this.state.isLoading = true;

        try {
            // Appel RPC au backend
            const response = await this.rpc("/smart_production/chatbot/ask", {
                question: question,
            });

            if (response.success) {
                this.state.messages.push({
                    type: "bot",
                    content: response.response,
                    timestamp: new Date(),
                });
            } else {
                this.state.messages.push({
                    type: "bot",
                    content: "❌ Erreur: " + (response.error || "Une erreur s'est produite"),
                    timestamp: new Date(),
                });
            }
        } catch (error) {
            console.error("Erreur chatbot:", error);
            this.state.messages.push({
                type: "bot",
                content: "❌ Erreur de connexion. Veuillez réessayer.",
                timestamp: new Date(),
            });
        } finally {
            this.state.isLoading = false;
            // Scroll vers le bas
            this.scrollToBottom();
        }
    }

    handleKeyPress(ev) {
        if (ev.key === "Enter" && !ev.shiftKey) {
            ev.preventDefault();
            this.sendMessage();
        }
    }

    scrollToBottom() {
        // Scroll vers le bas après un court délai pour permettre le rendu
        setTimeout(() => {
            const messagesContainer = document.querySelector(".chatbot-messages");
            if (messagesContainer) {
                messagesContainer.scrollTop = messagesContainer.scrollHeight;
            }
        }, 100);
    }

    formatMessage(content) {
        // Formatage simple du markdown
        return content
            .replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>")
            .replace(/\*(.*?)\*/g, "<em>$1</em>")
            .replace(/\n/g, "<br/>");
    }
}

SmartProductionChatbot.template = "smart_production.ChatbotWidget";
SmartProductionChatbot.props = {};

registry.category("actions").add("smart_production_chatbot", SmartProductionChatbot);

