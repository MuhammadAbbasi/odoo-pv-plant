from odoo import models, fields


class FvImpianto(models.Model):
    _name = 'fv.impianto'
    _description = 'Impianto Fotovoltaico'
    _inherit = ['mail.thread']
    _order = 'name'
    _rec_name = 'name'

    name = fields.Char(string='Nome Impianto', required=True, tracking=True)
    partner_id = fields.Many2one('res.partner', string='Cliente / Proprietario')
    indirizzo = fields.Char(string='Indirizzo')
    comune = fields.Char(string='Comune')
    provincia = fields.Char(string='Provincia')
    potenza_kwp = fields.Float(string='Potenza (kWp)')
    numero_moduli = fields.Integer(string='N° Moduli')
    numero_inverter = fields.Integer(string='N° Inverter')
    numero_stringhe = fields.Integer(string='N° Stringhe')
    data_installazione = fields.Date(string='Data Installazione')
    note = fields.Text(string='Note Tecniche')
    active = fields.Boolean(default=True)

    intervento_ids = fields.One2many(
        'fv.intervento', 'impianto_id', string='Interventi'
    )
    interventi_count = fields.Integer(
        string='N° Interventi', compute='_compute_interventi_count'
    )

    def _compute_interventi_count(self):
        for rec in self:
            rec.interventi_count = len(rec.intervento_ids)

    def action_open_interventi(self):
        return {
            'type': 'ir.actions.act_window',
            'name': f'Interventi — {self.name}',
            'res_model': 'fv.intervento',
            'view_mode': 'list,kanban,form',
            'domain': [('impianto_id', '=', self.id)],
        }
