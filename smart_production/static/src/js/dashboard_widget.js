/** @odoo-module **/

import { Component, useState, onWillStart, onMounted } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class SmartProductionDashboard extends Component {
    setup() {
        this.rpc = useService("rpc");
        this.state = useState({
            oeeScore: 0,
            runningMachines: 0,
            totalMachines: 0,
            stopsToday: 0,
            activeAlerts: 0,
            stopsData: [],
            oeeData: [],
            alerts: [],
            riskMachines: [],
        });

        onWillStart(async () => {
            await this.loadDashboardData();
        });

        onMounted(() => {
            this.renderCharts();
        });
    }

    async loadDashboardData() {
        try {
            // Charger les données via RPC
            const data = await this.rpc("/smart_production/dashboard/data", {});
            
            if (data.success) {
                this.state.oeeScore = data.oee_score || 0;
                this.state.runningMachines = data.running_machines || 0;
                this.state.totalMachines = data.total_machines || 0;
                this.state.stopsToday = data.stops_today || 0;
                this.state.activeAlerts = data.active_alerts || 0;
                this.state.stopsData = data.stops_data || [];
                this.state.oeeData = data.oee_data || [];
                this.state.alerts = data.alerts || [];
                this.state.riskMachines = data.risk_machines || [];
                
                // Rendre les graphiques après le chargement
                setTimeout(() => this.renderCharts(), 500);
            }
        } catch (error) {
            console.error("Erreur chargement dashboard:", error);
        }
    }

    renderCharts() {
        // Graphique des arrêts par machine
        this.renderStopsChart();
        
        // Graphique OEE par machine
        this.renderOEEChart();
    }

    renderStopsChart() {
        const container = document.getElementById("stops_chart");
        if (!container || !this.state.stopsData.length) {
            return;
        }

        // Utilisation de Chart.js si disponible, sinon affichage simple
        const ctx = document.createElement("canvas");
        container.innerHTML = "";
        container.appendChild(ctx);

        // Graphique simple avec des barres
        const maxStops = Math.max(...this.state.stopsData.map(d => d.stops), 1);
        const barHeight = 30;
        const spacing = 10;

        this.state.stopsData.forEach((data, index) => {
            const bar = document.createElement("div");
            bar.style.display = "flex";
            bar.style.alignItems = "center";
            bar.style.marginBottom = "10px";

            const label = document.createElement("span");
            label.textContent = data.machine;
            label.style.width = "150px";
            label.style.fontSize = "12px";

            const barContainer = document.createElement("div");
            barContainer.style.flex = "1";
            barContainer.style.height = `${barHeight}px`;
            barContainer.style.backgroundColor = "#e0e0e0";
            barContainer.style.borderRadius = "4px";
            barContainer.style.position = "relative";
            barContainer.style.marginLeft = "10px";

            const barFill = document.createElement("div");
            barFill.style.height = "100%";
            barFill.style.width = `${(data.stops / maxStops) * 100}%`;
            barFill.style.backgroundColor = data.stops > 5 ? "#f44336" : "#4caf50";
            barFill.style.borderRadius = "4px";
            barFill.style.display = "flex";
            barFill.style.alignItems = "center";
            barFill.style.justifyContent = "flex-end";
            barFill.style.paddingRight = "5px";
            barFill.style.color = "white";
            barFill.style.fontSize = "11px";
            barFill.textContent = data.stops;

            barContainer.appendChild(barFill);
            bar.appendChild(label);
            bar.appendChild(barContainer);
            container.appendChild(bar);
        });
    }

    renderOEEChart() {
        const container = document.getElementById("oee_chart");
        if (!container || !this.state.oeeData.length) {
            return;
        }

        container.innerHTML = "";

        this.state.oeeData.forEach((data) => {
            const machineCard = document.createElement("div");
            machineCard.style.display = "flex";
            machineCard.style.alignItems = "center";
            machineCard.style.marginBottom = "15px";
            machineCard.style.padding = "10px";
            machineCard.style.border = "1px solid #e0e0e0";
            machineCard.style.borderRadius = "4px";

            const label = document.createElement("span");
            label.textContent = data.machine;
            label.style.width = "150px";
            label.style.fontSize = "12px";
            label.style.fontWeight = "bold";

            const progressContainer = document.createElement("div");
            progressContainer.style.flex = "1";
            progressContainer.style.height = "25px";
            progressContainer.style.backgroundColor = "#e0e0e0";
            progressContainer.style.borderRadius = "4px";
            progressContainer.style.position = "relative";
            progressContainer.style.marginLeft = "10px";
            progressContainer.style.overflow = "hidden";

            const progressFill = document.createElement("div");
            progressFill.style.height = "100%";
            progressFill.style.width = `${data.oee}%`;
            
            // Couleur selon le score OEE
            if (data.oee >= 85) {
                progressFill.style.backgroundColor = "#4caf50";
            } else if (data.oee >= 70) {
                progressFill.style.backgroundColor = "#ff9800";
            } else {
                progressFill.style.backgroundColor = "#f44336";
            }
            
            progressFill.style.display = "flex";
            progressFill.style.alignItems = "center";
            progressFill.style.justifyContent = "center";
            progressFill.style.color = "white";
            progressFill.style.fontSize = "11px";
            progressFill.style.fontWeight = "bold";
            progressFill.textContent = `${data.oee.toFixed(1)}%`;

            progressContainer.appendChild(progressFill);
            machineCard.appendChild(label);
            machineCard.appendChild(progressContainer);
            container.appendChild(machineCard);
        });
    }
}

SmartProductionDashboard.template = "smart_production.DashboardWidget";
SmartProductionDashboard.props = {};

registry.category("actions").add("smart_production_dashboard", SmartProductionDashboard);

