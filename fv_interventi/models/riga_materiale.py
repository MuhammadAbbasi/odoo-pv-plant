from odoo import models, fields


class FvRigaMateriale(models.Model):
    _name = 'fv.riga.materiale'
    _description = 'Riga Materiale Intervento FV'
    _order = 'sequence, id'

    sequence = fields.Integer(default=10)
    intervento_id = fields.Many2one(
        'fv.intervento', string='Intervento', required=True, ondelete='cascade'
    )
    codice = fields.Char(string='Codice', required=True)
    descrizione = fields.Char(string='Descrizione / Componente', required=True)
    quantita = fields.Float(string='Quantità', default=1.0)
    unita_misura = fields.Selection([
        ('pz',  'Pz'),
        ('mt',  'mt'),
        ('kg',  'kg'),
        ('lt',  'lt'),
        ('set', 'Set'),
    ], string='U.M.', default='pz')
    note = fields.Char(string='Note')
    provenienza = fields.Selection([
        ('magazzino',   'Da Magazzino'),
        ('acquistato',  'Acquistato in Loco'),
        ('rma',         'In Garanzia / RMA'),
    ], string='Provenienza', default='magazzino')
