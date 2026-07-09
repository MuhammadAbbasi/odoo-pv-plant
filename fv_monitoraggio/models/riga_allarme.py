from odoo import models, fields


class FvRigaAllarme(models.Model):
    _name = 'fv.riga.allarme'
    _description = 'Allarme / Fault Code — Sessione SCADA'
    _order = 'gravita desc, id'

    sessione_id = fields.Many2one(
        'fv.sessione.scada', string='Sessione', required=True, ondelete='cascade'
    )

    inverter_label = fields.Char(string='Inverter / Dispositivo')
    fault_code = fields.Char(string='Fault Code', required=True)
    descrizione = fields.Char(string='Descrizione Allarme', required=True)
    gravita = fields.Selection([
        ('info',     'Info'),
        ('warning',  'Warning'),
        ('errore',   'Errore'),
        ('critico',  'Critico'),
    ], string='Gravità', default='warning', required=True)
    data_ora = fields.Datetime(string='Data/Ora Allarme', default=fields.Datetime.now)
    risolto = fields.Boolean(string='Risolto', default=False)
    azione_intrapresa = fields.Char(string='Azione Intrapresa')
