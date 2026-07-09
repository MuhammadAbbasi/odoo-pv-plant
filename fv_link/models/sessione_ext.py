from odoo import models, fields, api


class FvSessioneExt(models.Model):
    """Estende fv.sessione.scada aggiungendo il collegamento con gli interventi."""
    _inherit = 'fv.sessione.scada'

    # ── Collegamento interventi ───────────────────────────────────
    intervento_origine_id = fields.Many2one(
        'fv.intervento',
        string='Intervento di Riferimento',
        help='Intervento che ha generato o a cui è collegata questa sessione',
        tracking=True,
    )
    intervento_ids = fields.Many2many(
        'fv.intervento',
        'fv_link_intervento_sessione_rel',
        'sessione_id', 'intervento_id',
        string='Interventi Collegati',
    )
    interventi_count = fields.Integer(
        string='Interventi',
        compute='_compute_interventi_count',
    )

    @api.depends('intervento_ids')
    def _compute_interventi_count(self):
        for rec in self:
            rec.interventi_count = len(rec.intervento_ids)

    def action_open_interventi(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': f'Interventi — {self.name}',
            'res_model': 'fv.intervento',
            'view_mode': 'list,form',
            'domain': [('id', 'in', self.intervento_ids.ids)],
        }

    def action_genera_intervento(self):
        """Crea un intervento in campo a partire da questa sessione SCADA."""
        self.ensure_one()

        # Determina tipo intervento in base allo stato impianto
        tipo_map = {
            'alarm':    'guasto',
            'warning':  'ispezione',
            'offline':  'ispezione',
            'parziale': 'manutenzione_straordinaria',
            'ok':       'manutenzione_ordinaria',
        }
        tipo = tipo_map.get(self.stato_impianto, 'ispezione')

        # Determina priorità
        prio_map = {
            'alarm':    'urgente',
            'warning':  'alta',
            'offline':  'alta',
            'parziale': 'normale',
            'ok':       'bassa',
        }
        priorita = prio_map.get(self.stato_impianto, 'normale')

        # Costruisce la descrizione anomalie
        anomalie_testo = ''
        if self.anomalia_ids:
            righe = []
            for an in self.anomalia_ids.filtered(lambda a: a.stato != 'risolta'):
                righe.append(f'- {an.titolo} ({dict(an._fields["tipo"].selection).get(an.tipo, "")})')
            if righe:
                anomalie_testo = 'Anomalie SCADA rilevate:\n' + '\n'.join(righe)

        allarmi_testo = ''
        if self.riga_allarme_ids:
            righe = []
            for al in self.riga_allarme_ids.filtered(lambda a: not a.risolto):
                righe.append(f'- [{al.fault_code}] {al.descrizione} ({al.inverter_label or ""})')
            if righe:
                allarmi_testo = 'Allarmi attivi:\n' + '\n'.join(righe)

        causa = '\n\n'.join(filter(None, [anomalie_testo, allarmi_testo]))

        # Cerca l'impianto in fv.impianto partendo dal partner
        impianto = self.env['fv.impianto'].search(
            [('partner_id', '=', self.impianto_id.id)], limit=1
        )

        intervento_vals = {
            'tipo_intervento': tipo,
            'priorita': priorita,
            'causa_guasto': causa or f'Anomalia rilevata durante monitoraggio {self.name}',
            'lavori_residui': f'Generato da sessione SCADA {self.name} del {self.data_accesso.strftime("%d/%m/%Y %H:%M") if self.data_accesso else ""}',
            'sessione_origine_id': self.id,
        }
        if impianto:
            intervento_vals['impianto_id'] = impianto.id

        return {
            'type': 'ir.actions.act_window',
            'name': 'Nuovo Intervento da SCADA',
            'res_model': 'fv.intervento',
            'view_mode': 'form',
            'target': 'new',
            'context': {f'default_{k}': v for k, v in intervento_vals.items()},
        }
