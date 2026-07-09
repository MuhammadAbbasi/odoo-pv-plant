# -*- coding: utf-8 -*-
from odoo import models, fields


class SopralluogoRisorseRequisiti(models.Model):
    _name = 'sopralluogo.risorse.requisiti'
    _description = 'Requisiti per le Risorse'

    name = fields.Char(string='Nome Requisito', required=True)
    tipologia_risorsa = fields.Selection([
        ('persona', 'Persona'),
        ('mezzo', 'Mezzo - Attrezzatura'),
        ('', 'Entrambi'),
    ], string='Tipologia Risorsa', default='')
    ha_scadenza = fields.Boolean(string='Ha Scadenza', default=False)
    obbligatorio = fields.Boolean(string='Obbligatorio', default=False)
