# -*- coding: utf-8 -*-
from odoo import models, fields, api
from datetime import date, timedelta


class SopralluogoRisorse(models.Model):
    _name = 'sopralluogo.risorse'
    _description = 'Risorse (Persone / Mezzi e Attrezzature)'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    tipologia_risorsa = fields.Selection([
        ('persona', 'Persona'),
        ('mezzo', 'Mezzo - Attrezzatura'),
    ], string='Tipologia Risorsa', required=True, tracking=True)

    name = fields.Char(string='Nome', required=True, tracking=True)
    partner_id = fields.Many2one('res.partner', string='Cliente')
    cantiere_ids = fields.Many2many(
        'sopralluogo.cantieri', domain="[('is_active', '=', True)]",
        string='Cantieri'
    )
    requisito_ids = fields.One2many(
        'sopralluogo.risorse.requisito.val', 'risorsa_id', string='Requisiti'
    )
    certificazione_ids = fields.One2many(
        'sopralluogo.certificazione', 'risorsa_id', string='Certificazioni'
    )

    is_scaduto = fields.Boolean(
        string='Ha Requisiti Scaduti', compute='_compute_is_scaduto', store=True
    )
    giorni_alla_scadenza = fields.Integer(
        string='Giorni alla prossima scadenza',
        compute='_compute_giorni_scadenza', store=True
    )
    certificazioni_scadute_count = fields.Integer(
        string='Cert. Scadute', compute='_compute_cert_stats', store=True
    )
    certificazioni_in_scadenza_count = fields.Integer(
        string='Cert. in Scadenza', compute='_compute_cert_stats', store=True
    )

    @api.depends('requisito_ids.data_scadenza')
    def _compute_is_scaduto(self):
        oggi = date.today()
        for rec in self:
            rec.is_scaduto = any(
                r.data_scadenza and r.data_scadenza < oggi
                for r in rec.requisito_ids
            )

    @api.depends('requisito_ids.data_scadenza')
    def _compute_giorni_scadenza(self):
        oggi = date.today()
        for rec in self:
            scadenze = [
                r.data_scadenza for r in rec.requisito_ids
                if r.data_scadenza and r.data_scadenza >= oggi
            ]
            rec.giorni_alla_scadenza = min(
                (d - oggi).days for d in scadenze
            ) if scadenze else 9999

    @api.depends('certificazione_ids.stato')
    def _compute_cert_stats(self):
        for rec in self:
            rec.certificazioni_scadute_count = len(
                rec.certificazione_ids.filtered(lambda c: c.stato == 'scaduto')
            )
            rec.certificazioni_in_scadenza_count = len(
                rec.certificazione_ids.filtered(lambda c: c.stato == 'in_scadenza')
            )

    @api.onchange('tipologia_risorsa')
    def _onchange_tipologia_risorsa(self):
        if not self.tipologia_risorsa:
            return
        requisiti_esistenti = self.requisito_ids.mapped('requisito_id')
        requisiti_da_aggiungere = self.env['sopralluogo.risorse.requisiti'].search([
            '|',
            ('tipologia_risorsa', '=', self.tipologia_risorsa),
            ('tipologia_risorsa', '=', ''),
        ])
        nuovi = []
        for req in requisiti_da_aggiungere:
            if req not in requisiti_esistenti:
                nuovi.append((0, 0, {'requisito_id': req.id}))
        if nuovi:
            self.requisito_ids = nuovi

    def action_view_certificazioni(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': f'Certificazioni - {self.name}',
            'res_model': 'sopralluogo.certificazione',
            'view_mode': 'list,form',
            'domain': [('risorsa_id', '=', self.id)],
            'context': {'default_risorsa_id': self.id},
        }

    def action_invia_notifica_scadenza(self):
        oggi = date.today()
        soglia = oggi + timedelta(days=30)
        for rec in self:
            req_critici = rec.requisito_ids.filtered(
                lambda r: r.data_scadenza and r.data_scadenza <= soglia
            )
            if req_critici and rec.partner_id and rec.partner_id.email:
                rec.message_post(
                    body=rec._build_scadenza_body(req_critici, oggi),
                    subject=f'Scadenze requisiti risorsa: {rec.name}',
                    partner_ids=[rec.partner_id.id],
                    subtype_xmlid='mail.mt_comment',
                )

    def _build_scadenza_body(self, requisiti, oggi):
        righe = []
        for r in requisiti:
            delta = (r.data_scadenza - oggi).days
            if delta < 0:
                stato = f'<span style="color:red;font-weight:bold">SCADUTO da {abs(delta)} giorni</span>'
            else:
                stato = f'<span style="color:orange">scade tra {delta} giorni ({r.data_scadenza.strftime("%d/%m/%Y")})</span>'
            righe.append(f'<li><b>{r.requisito_id.name}</b>: {stato}</li>')
        return f'<p>Attenzione - requisiti critici per <b>{self.name}</b>:</p><ul>{"".join(righe)}</ul>'

    @api.model
    def _cron_notifica_scadenze(self):
        oggi = date.today()
        soglia_30 = oggi + timedelta(days=30)
        risorse_critiche = self.search([
            ('requisito_ids.data_scadenza', '<=', soglia_30)
        ])
        for risorsa in risorse_critiche:
            req_critici = risorsa.requisito_ids.filtered(
                lambda r: r.data_scadenza and r.data_scadenza <= soglia_30
            )
            if not req_critici:
                continue
            righe = []
            for r in req_critici:
                delta = (r.data_scadenza - oggi).days
                if delta < 0:
                    stato = f'<span style="color:red;font-weight:bold">SCADUTO da {abs(delta)} giorni</span>'
                elif delta <= 7:
                    stato = f'<span style="color:red">scade tra {delta} giorni ({r.data_scadenza.strftime("%d/%m/%Y")})</span>'
                else:
                    stato = f'<span style="color:orange">scade tra {delta} giorni ({r.data_scadenza.strftime("%d/%m/%Y")})</span>'
                righe.append(f'<li><b>{r.requisito_id.name}</b>: {stato}</li>')
            risorsa.message_post(
                body=f'<p><b>Scadenze critiche</b> per <b>{risorsa.name}</b>:</p><ul>{"".join(righe)}</ul>',
                subject=f'Scadenze requisiti: {risorsa.name}',
                subtype_xmlid='mail.mt_comment',
            )


class SopralluogoRisorseRequisitoVal(models.Model):
    _name = 'sopralluogo.risorse.requisito.val'
    _description = 'Valore Requisito per Risorsa'

    risorsa_id = fields.Many2one(
        'sopralluogo.risorse', string='Risorsa', required=True, ondelete='cascade'
    )
    requisito_id = fields.Many2one(
        'sopralluogo.risorse.requisiti', string='Requisito', required=True
    )
    ha_scadenza = fields.Boolean(
        related='requisito_id.ha_scadenza', readonly=True, store=True
    )
    obbligatorio = fields.Selection(
        [('si', 'Si'), ('no', 'No')], string='Obbligatorio', default='no'
    )
    data_scadenza = fields.Date(string='Data Scadenza')
    is_scaduto = fields.Boolean(
        string='Scaduto', compute='_compute_scaduto', store=True
    )
    giorni_alla_scadenza = fields.Integer(
        string='Giorni alla Scadenza', compute='_compute_scaduto', store=True
    )

    @api.depends('data_scadenza')
    def _compute_scaduto(self):
        oggi = date.today()
        for rec in self:
            if rec.data_scadenza:
                rec.is_scaduto = rec.data_scadenza < oggi
                rec.giorni_alla_scadenza = (rec.data_scadenza - oggi).days
            else:
                rec.is_scaduto = False
                rec.giorni_alla_scadenza = 9999

    @api.constrains('data_scadenza', 'obbligatorio', 'ha_scadenza')
    def _check_data_scadenza_obbligatoria(self):
        for rec in self:
            if rec.obbligatorio == 'si' and rec.ha_scadenza and not rec.data_scadenza:
                raise models.ValidationError(
                    f'Il requisito "{rec.requisito_id.name}" e obbligatorio: '
                    f'inserire la data di scadenza.'
                )
