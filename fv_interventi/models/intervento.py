import base64
from odoo import models, fields, api


class FvIntervento(models.Model):
    _name = 'fv.intervento'
    _description = 'Intervento Fotovoltaico'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'data_intervento desc'
    _rec_name = 'name'

    # ── Riferimento ──────────────────────────────────────────────
    name = fields.Char(
        string='Riferimento', required=True, copy=False, tracking=True,
        default=lambda self: self.env['ir.sequence'].next_by_code('fv.intervento') or 'Nuovo',
    )
    state = fields.Selection([
        ('bozza',      'Bozza'),
        ('in_corso',   'In Corso'),
        ('completato', 'Completato'),
        ('approvato',  'Approvato'),
    ], string='Stato', default='bozza', tracking=True)

    # ── Dati principali ──────────────────────────────────────────
    impianto_id = fields.Many2one('fv.impianto', string='Impianto', required=True, tracking=True)
    partner_id = fields.Many2one(
        'res.partner', string='Cliente',
        related='impianto_id.partner_id', store=True, readonly=True
    )
    data_intervento = fields.Datetime(
        string='Data / Ora', default=fields.Datetime.now, required=True
    )
    tipo_intervento = fields.Selection([
        ('manutenzione_ordinaria',    'Manutenzione Ordinaria'),
        ('manutenzione_straordinaria','Manutenzione Straordinaria'),
        ('guasto',                    'Guasto / Riparazione'),
        ('collaudo',                  'Collaudo'),
        ('sfalcio',                   'Sfalcio / Pulizia'),
        ('ispezione',                 'Ispezione'),
        ('altro',                     'Altro'),
    ], string='Tipo Intervento', required=True, tracking=True)
    priorita = fields.Selection([
        ('bassa',   'Bassa'),
        ('normale', 'Normale'),
        ('alta',    'Alta'),
        ('urgente', 'Urgente'),
    ], string='Priorità', default='normale')

    # ── Personale e mezzi ────────────────────────────────────────
    tecnico_id = fields.Many2one(
        'res.users', string='Tecnico Responsabile',
        default=lambda self: self.env.user, tracking=True
    )
    veicolo_id = fields.Many2one('fleet.vehicle', string='Veicolo')
    km_percorsi = fields.Float(string='Km Percorsi')

    # ── Tempi ────────────────────────────────────────────────────
    ora_arrivo = fields.Datetime(string='Ora Arrivo')
    ora_partenza = fields.Datetime(string='Ora Partenza')
    ore_intervento = fields.Float(
        string='Ore Intervento', compute='_compute_ore', store=True
    )

    @api.depends('ora_arrivo', 'ora_partenza')
    def _compute_ore(self):
        for rec in self:
            if rec.ora_arrivo and rec.ora_partenza:
                delta = rec.ora_partenza - rec.ora_arrivo
                rec.ore_intervento = delta.total_seconds() / 3600
            else:
                rec.ore_intervento = 0.0

    # ── Descrizione tecnica ──────────────────────────────────────
    descrizione_lavori = fields.Text(string='Descrizione Lavori Eseguiti')
    causa_guasto = fields.Text(string='Causa Guasto / Anomalia')
    soluzione_adottata = fields.Text(string='Soluzione Adottata')
    lavori_residui = fields.Text(string='Lavori Residui / Note per Ufficio')

    # ── Materiali ────────────────────────────────────────────────
    riga_materiale_ids = fields.One2many(
        'fv.riga.materiale', 'intervento_id', string='Materiali Usati'
    )
    materiali_count = fields.Integer(
        string='N° Materiali', compute='_compute_materiali_count'
    )

    @api.depends('riga_materiale_ids')
    def _compute_materiali_count(self):
        for rec in self:
            rec.materiali_count = len(rec.riga_materiale_ids)

    # ── Foto ─────────────────────────────────────────────────────
    foto_ids = fields.Many2many(
        'ir.attachment',
        'fv_intervento_foto_rel',
        'intervento_id', 'attachment_id',
        string='Foto',
    )
    foto_count = fields.Integer(
        string='N° Foto', compute='_compute_foto_count'
    )

    @api.depends('foto_ids')
    def _compute_foto_count(self):
        for rec in self:
            rec.foto_count = len(rec.foto_ids)

    # ── RMA ──────────────────────────────────────────────────────
    rma_aperto = fields.Boolean(string='Ticket Fornitore Aperto')
    rma_tracking = fields.Char(string='Tracking RMA')
    rma_fornitore = fields.Char(string='Fornitore')

    # ── Azioni workflow ──────────────────────────────────────────
    def action_avvia(self):
        self.write({'state': 'in_corso', 'ora_arrivo': fields.Datetime.now()})

    def action_completa(self):
        self.ensure_one()
        vals = {'state': 'completato'}
        if not self.ora_partenza:
            vals['ora_partenza'] = fields.Datetime.now()
        self.write(vals)
        self._genera_pdf_chatter()

    def action_approva(self):
        self.write({'state': 'approvato'})

    def action_riapri(self):
        self.write({'state': 'in_corso'})

    def _genera_pdf_chatter(self):
        report = self.env.ref('fv_interventi.report_intervento_action')
        pdf_content, _ = report._render_qweb_pdf(
            'fv_interventi.report_intervento_template', [self.id]
        )
        attachment = self.env['ir.attachment'].create({
            'name': f"Intervento_{self.name}.pdf",
            'type': 'binary',
            'datas': base64.b64encode(pdf_content).decode('utf-8'),
            'res_model': self._name,
            'res_id': self.id,
            'mimetype': 'application/pdf',
        })
        self.message_post(
            body="Intervento completato. Report PDF allegato.",
            attachment_ids=[attachment.id],
        )

    def action_stampa_pdf(self):
        return self.env.ref('fv_interventi.report_intervento_action').report_action(self)
