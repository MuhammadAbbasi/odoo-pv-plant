# -*- coding: utf-8 -*-
from odoo import models, fields, api


class SopralluogoAttivita(models.Model):
    _name = 'sopralluogo.attivita'
    _description = 'Attività di Cantiere'
    _inherit = ['mail.thread']

    name = fields.Char(string='Nome Attività', required=True)

    cantiere_ids = fields.One2many(
        'sopralluogo.cronoprogramma', 'attivita_id',
        string='Cantieri Associati'
    )

    registro_attivita_ids = fields.One2many(
        'sopralluogo.registro.attivita', 'attivita_id',
        string='Registro Attività'
    )

    registro_attivita_count = fields.Integer(
        string='Registro Attività', compute='_compute_registro_count'
    )

    @api.depends('registro_attivita_ids')
    def _compute_registro_count(self):
        for rec in self:
            rec.registro_attivita_count = len(rec.registro_attivita_ids)

    def action_view_registro_attivita(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Registro Attività',
            'res_model': 'sopralluogo.registro.attivita',
            'view_mode': 'list,form',
            'domain': [('attivita_id', '=', self.id)],
        }
