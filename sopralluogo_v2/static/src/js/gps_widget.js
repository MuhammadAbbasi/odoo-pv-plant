/** @odoo-module **/
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { Component } from "@odoo/owl";

/**
 * Widget GPS per acquisire automaticamente le coordinate
 * dalla posizione del dispositivo (tablet/smartphone in cantiere)
 */
class GpsLocationWidget extends Component {
    static template = "sopralluogo.GpsWidget";

    setup() {
        this.notification = useService("notification");
    }

    async acquireGps() {
        if (!navigator.geolocation) {
            this.notification.add("Geolocalizzazione non supportata dal browser.", {
                type: "warning",
            });
            return;
        }
        this.notification.add("Acquisizione posizione GPS in corso...", {
            type: "info",
        });
        navigator.geolocation.getCurrentPosition(
            (position) => {
                const lat = position.coords.latitude;
                const lon = position.coords.longitude;
                // Aggiorna i campi del record corrente
                this.props.record.update({
                    gps_lat: lat,
                    gps_lon: lon,
                    localita: `${lat.toFixed(5)}, ${lon.toFixed(5)}`,
                });
                this.notification.add(
                    `Posizione acquisita: ${lat.toFixed(5)}, ${lon.toFixed(5)}`,
                    { type: "success" }
                );
            },
            (error) => {
                this.notification.add(
                    "Impossibile acquisire la posizione GPS. Verifica i permessi.",
                    { type: "danger" }
                );
            },
            { enableHighAccuracy: true, timeout: 10000 }
        );
    }
}

GpsLocationWidget.props = {
    record: Object,
};

registry.category("fields").add("gps_button", GpsLocationWidget);
