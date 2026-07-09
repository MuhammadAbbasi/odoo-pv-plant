# -*- coding: utf-8 -*-
from odoo import models, fields, api


class SopralluogoCantieri(models.Model):
    _name = 'sopralluogo.cantieri'
    _description = 'Cantieri'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Cantiere', required=True, tracking=True)
    is_active = fields.Boolean(string='E Attivo', default=True, tracking=True)

    cronoprogramma_ids = fields.One2many('sopralluogo.cronoprogramma', 'cantiere_id', string='Cronoprogramma')
    sopralluogo_ids = fields.One2many('sopralluogo.verbale', 'cantiere_id', string='Sopralluoghi')

    # ── COMPUTED DASHBOARD ──────────────────────────────────────────────────
    sopralluogo_count = fields.Integer(string='Sopralluoghi', compute='_compute_stats', store=True)
    ultimo_sopralluogo = fields.Date(string='Ultimo Sopralluogo', compute='_compute_stats', store=True)
    attivita_count = fields.Integer(string='Attivita', compute='_compute_stats', store=True)
    avanzamento_medio = fields.Float(string='Avanz. Medio (%)', compute='_compute_stats', store=True, digits=(5,1))
    risorse_count = fields.Integer(string='Risorse', compute='_compute_risorse', store=True)
    risorse_scadute_count = fields.Integer(string='Risorse Scadute', compute='_compute_risorse', store=True)
    registro_attivita_count = fields.Integer(string='Registro Attivita', compute='_compute_registro_attivita_count')

    @api.depends('sopralluogo_ids', 'sopralluogo_ids.data_visita', 'cronoprogramma_ids', 'cronoprogramma_ids.stato_avanzamento')
    def _compute_stats(self):
        for rec in self:
            verbali = rec.sopralluogo_ids
            rec.sopralluogo_count = len(verbali)
            if verbali:
                date_visita = verbali.mapped('data_visita')
                rec.ultimo_sopralluogo = max(d.date() for d in date_visita if d)
            else:
                rec.ultimo_sopralluogo = False

            crono = rec.cronoprogramma_ids
            rec.attivita_count = len(crono)
            if crono:
                rec.avanzamento_medio = sum(c.stato_avanzamento for c in crono) / len(crono)
            else:
                rec.avanzamento_medio = 0.0

    def _compute_risorse(self):
        for rec in self:
            risorse = self.env['sopralluogo.risorse'].search([('cantiere_ids', 'in', rec.id)])
            rec.risorse_count = len(risorse)
            rec.risorse_scadute_count = len(risorse.filtered('is_scaduto'))

    def _compute_registro_attivita_count(self):
        for rec in self:
            rec.registro_attivita_count = self.env['sopralluogo.registro.attivita'].search_count(
                [('cantiere_id', '=', rec.id)]
            )

    def action_view_sopralluogo(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Sopralluoghi',
            'res_model': 'sopralluogo.verbale',
            'view_mode': 'list,form',
            'domain': [('cantiere_id', '=', self.id)],
            'context': {'default_cantiere_id': self.id},
        }

    def action_view_registro_attivita(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Registro Attivita',
            'res_model': 'sopralluogo.registro.attivita',
            'view_mode': 'list,form',
            'domain': [('cantiere_id', '=', self.id)],
            'context': {'default_cantiere_id': self.id},
        }

    def action_stampa_riepilogo(self):
        self.ensure_one()
        return self.env.ref('sopralluogo_v2.action_report_riepilogo_cantiere').report_action(self)


class SopralluogoCronoprogramma(models.Model):
    _name = 'sopralluogo.cronoprogramma'
    _description = 'Cronoprogramma Cantiere'

    cantiere_id = fields.Many2one('sopralluogo.cantieri', string='Cantiere', required=True, ondelete='cascade')
    attivita_id = fields.Many2one('sopralluogo.attivita', string='Attivita', required=True)
    data_inizio_prevista = fields.Date(string='Data Inizio Prevista')
    data_fine_prevista = fields.Date(string='Data Fine Prevista')
    data_inizio_effettiva = fields.Date(string='Data Inizio Effettiva')
    data_fine_effettiva = fields.Date(string='Data Fine Effettiva')
    stato_avanzamento = fields.Float(
        string='Stato Avanzamento (%)', digits=(5, 2),
        compute='_compute_stato_avanzamento', store=True
    )
    aziende_coinvolte_id = fields.Many2one('res.partner', string='Aziende Coinvolte')

    @api.depends('attivita_id', 'cantiere_id')
    def _compute_stato_avanzamento(self):
        for rec in self:
            ultimo = self.env['sopralluogo.registro.attivita'].search([
                ('attivita_id', '=', rec.attivita_id.id),
                ('cantiere_id', '=', rec.cantiere_id.id),
            ], order='data_registrazione desc', limit=1)
            rec.stato_avanzamento = ultimo.stato_avanzamento if ultimo else 0.0


    def action_view_risorse(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Risorse',
            'res_model': 'sopralluogo.risorse',
            'view_mode': 'list,form',
            'domain': [('cantiere_ids', 'in', self.id)],
        }

    def action_view_risorse_scadute(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Risorse Scadute',
            'res_model': 'sopralluogo.risorse',
            'view_mode': 'list,form',
            'domain': [('cantiere_ids', 'in', self.id), ('is_scaduto', '=', True)],
        }
