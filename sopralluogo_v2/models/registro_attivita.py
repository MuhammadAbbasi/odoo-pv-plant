# -*- coding: utf-8 -*-
from odoo import models, fields


class SopralluogoRegistroAttivita(models.Model):
    _name = 'sopralluogo.registro.attivita'
    _description = 'Registro Attività Sopralluogo'
    _order = 'data_registrazione desc'

    verbale_id = fields.Many2one(
        'sopralluogo.verbale', string='Verbale', readonly=True, ondelete='cascade'
    )
    cantiere_id = fields.Many2one(
        'sopralluogo.cantieri', string='Cantiere', readonly=True
    )
    attivita_id = fields.Many2one(
        'sopralluogo.attivita', string='Attività', readonly=True
    )
    stato_avanzamento = fields.Float(
        string='Stato Avanzamento (%)', readonly=True, digits=(5, 2)
    )
    data_registrazione = fields.Date(string='Data Registrazione', readonly=True)
    aziende_coinvolte_id = fields.Many2one(
        'res.partner', string='Aziende Coinvolte', readonly=True
    )
    note = fields.Text(string='Note', readonly=True)
