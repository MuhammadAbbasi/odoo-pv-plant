from odoo import models, fields


class FvAnomaliaExt(models.Model):
    """Estende fv.anomalia con collegamento diretto a un intervento."""
    _inherit = 'fv.anomalia'

    intervento_id = fields.Many2one(
        'fv.intervento',
        string='Intervento Generato',
        help='Intervento in campo generato da questa anomalia',
        tracking=True,
    )

    def action_genera_intervento(self):
        """Crea un intervento in campo da questa singola anomalia."""
        self.ensure_one()

        prio_map = {
            'urgente': 'urgente',
            'alta':    'alta',
            'media':   'normale',
            'bassa':   'bassa',
        }
        tipo_map = {
            'inverter_fault':    'guasto',
            'stringa_spenta':    'manutenzione_straordinaria',
            'produzione_bassa':  'ispezione',
            'comunicazione':     'ispezione',
            'tracker':           'manutenzione_straordinaria',
            'ombreggiamento':    'ispezione',
            'sporco':            'sfalcio',
            'rete':              'ispezione',
            'altro':             'ispezione',
        }

        sessione = self.sessione_id
        impianto = self.env['fv.impianto'].search(
            [('partner_id', '=', sessione.impianto_id.id)], limit=1
        ) if sessione else False

        vals = {
            'default_tipo_intervento': tipo_map.get(self.tipo, 'ispezione'),
            'default_priorita': prio_map.get(self.priorita, 'normale'),
            'default_causa_guasto': f'{self.titolo}\n\n{self.descrizione or ""}',
            'default_lavori_residui': f'Anomalia SCADA: {self.titolo} — da sessione {sessione.name if sessione else ""}',
        }
        if sessione:
            vals['default_sessione_origine_id'] = sessione.id
        if impianto:
            vals['default_impianto_id'] = impianto.id

        return {
            'type': 'ir.actions.act_window',
            'name': 'Intervento da Anomalia',
            'res_model': 'fv.intervento',
            'view_mode': 'form',
            'target': 'new',
            'context': vals,
        }
