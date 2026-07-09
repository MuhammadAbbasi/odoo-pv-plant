# -*- coding: utf-8 -*-
from odoo import models, fields


class SopralluogoTipologiaVisita(models.Model):
    _name = 'sopralluogo.tipologia.visita'
    _description = 'Tipologia Visita in Cantiere'

    name = fields.Char(string='Descrizione', required=True)
