from odoo import models, fields, api


class FvInterventoExt(models.Model):
    """Estende fv.intervento aggiungendo il collegamento con le sessioni SCADA."""
    _inherit = 'fv.intervento'

    # ── Collegamento sessioni SCADA ───────────────────────────────
    sessione_origine_id = fields.Many2one(
        'fv.sessione.scada',
        string='Sessione SCADA di Origine',
        help='Sessione di monitoraggio che ha generato questo intervento',
        tracking=True,
    )
    sessione_ids = fields.Many2many(
        'fv.sessione.scada',
        'fv_link_intervento_sessione_rel',
        'intervento_id', 'sessione_id',
        string='Sessioni SCADA Collegate',
        help='Sessioni di monitoraggio pre/post intervento collegate',
    )
    sessioni_count = fields.Integer(
        string='Sessioni SCADA',
        compute='_compute_sessioni_count',
    )

    @api.depends('sessione_ids')
    def _compute_sessioni_count(self):
        for rec in self:
            rec.sessioni_count = len(rec.sessione_ids)

    def action_open_sessioni(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': f'Sessioni SCADA — {self.name}',
            'res_model': 'fv.sessione.scada',
            'view_mode': 'list,form',
            'domain': [('id', 'in', self.sessione_ids.ids)],
        }

    def action_crea_sessione_post(self):
        """Crea una nuova sessione SCADA di verifica post-intervento."""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Nuova Sessione SCADA Post-Intervento',
            'res_model': 'fv.sessione.scada',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_impianto_id': self.partner_id.id if self.partner_id else False,
                'default_note_generali': f'Sessione post-intervento per {self.name}',
                'default_intervento_origine_id': self.id,
            },
        }
