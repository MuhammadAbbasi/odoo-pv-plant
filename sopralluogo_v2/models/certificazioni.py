# -*- coding: utf-8 -*-
from odoo import models, fields, api
from datetime import date
from dateutil.relativedelta import relativedelta


class SopralluogoCertificazioneCatalogo(models.Model):
    """Catalogo delle tipologie di certificazioni disponibili."""
    _name = 'sopralluogo.certificazione.catalogo'
    _description = 'Catalogo Certificazioni'
    _order = 'tipologia_risorsa, name'

    name = fields.Char(string='Nome Certificazione', required=True)
    tipologia_risorsa = fields.Selection([
        ('persona', 'Persona'),
        ('mezzo', 'Mezzo - Attrezzatura'),
        ('entrambi', 'Entrambi'),
    ], string='Applicabile a', default='persona', required=True)
    durata_mesi = fields.Integer(
        string='Durata Standard (mesi)',
        help='Durata standard della certificazione in mesi. Es: 60 per 5 anni.'
    )
    note = fields.Text(string='Note / Descrizione')
    obbligatoria = fields.Boolean(string='Obbligatoria', default=False)
    certificazione_count = fields.Integer(
        string='Emissioni', compute='_compute_count'
    )

    @api.depends()
    def _compute_count(self):
        for rec in self:
            rec.certificazione_count = self.env['sopralluogo.certificazione'].search_count(
                [('catalogo_id', '=', rec.id)]
            )


class SopralluogoCertificazione(models.Model):
    """Certificazione effettiva associata a una risorsa."""
    _name = 'sopralluogo.certificazione'
    _description = 'Certificazione Risorsa'
    _order = 'data_scadenza asc'

    risorsa_id = fields.Many2one(
        'sopralluogo.risorse', string='Risorsa',
        required=True, ondelete='cascade'
    )
    catalogo_id = fields.Many2one(
        'sopralluogo.certificazione.catalogo',
        string='Tipologia Certificazione', required=True
    )
    name = fields.Char(
        related='catalogo_id.name', string='Certificazione', store=True
    )
    data_emissione = fields.Date(string='Data Prima Emissione', required=True)
    durata_mesi = fields.Integer(
        string='Durata (mesi)',
        help='Modificabile rispetto al default del catalogo.'
    )
    data_scadenza = fields.Date(
        string='Data Scadenza', compute='_compute_data_scadenza',
        store=True, readonly=False
    )
    allegato = fields.Binary(string='Certificato Allegato', attachment=True)
    allegato_nome = fields.Char(string='Nome File')
    note = fields.Text(string='Note')

    # ── STATO ───────────────────────────────────────────────────────────────
    stato = fields.Selection([
        ('valido', 'Valido'),
        ('in_scadenza', 'In Scadenza'),
        ('scaduto', 'Scaduto'),
        ('no_scadenza', 'Nessuna Scadenza'),
    ], string='Stato', compute='_compute_stato', store=True)

    giorni_alla_scadenza = fields.Integer(
        string='Giorni alla Scadenza',
        compute='_compute_stato', store=True
    )

    @api.onchange('catalogo_id')
    def _onchange_catalogo_id(self):
        if self.catalogo_id and self.catalogo_id.durata_mesi:
            self.durata_mesi = self.catalogo_id.durata_mesi

    @api.depends('data_emissione', 'durata_mesi')
    def _compute_data_scadenza(self):
        for rec in self:
            if rec.data_emissione and rec.durata_mesi:
                rec.data_scadenza = rec.data_emissione + relativedelta(months=rec.durata_mesi)
            elif not rec.durata_mesi:
                rec.data_scadenza = False

    @api.depends('data_scadenza')
    def _compute_stato(self):
        oggi = date.today()
        for rec in self:
            if not rec.data_scadenza:
                rec.stato = 'no_scadenza'
                rec.giorni_alla_scadenza = 9999
            else:
                delta = (rec.data_scadenza - oggi).days
                rec.giorni_alla_scadenza = delta
                if delta < 0:
                    rec.stato = 'scaduto'
                elif delta <= 30:
                    rec.stato = 'in_scadenza'
                else:
                    rec.stato = 'valido'

    @api.constrains('data_emissione', 'data_scadenza')
    def _check_date(self):
        for rec in self:
            if rec.data_emissione and rec.data_scadenza:
                if rec.data_scadenza < rec.data_emissione:
                    raise models.ValidationError(
                        'La data di scadenza non può essere precedente alla data di emissione.'
                    )
