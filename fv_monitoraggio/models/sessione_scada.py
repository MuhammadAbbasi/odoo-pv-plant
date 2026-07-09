import base64
from odoo import models, fields, api


class FvSessioneScada(models.Model):
    _name = 'fv.sessione.scada'
    _description = 'Sessione Monitoraggio SCADA'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'data_accesso desc'
    _rec_name = 'name'

    # ── Riferimento ──────────────────────────────────────────────
    name = fields.Char(
        string='Riferimento', required=True, copy=False,
        default=lambda self: self.env['ir.sequence'].next_by_code('fv.sessione.scada') or 'Nuovo',
    )

    # ── Accesso ──────────────────────────────────────────────────
    data_accesso = fields.Datetime(
        string='Data / Ora Accesso', default=fields.Datetime.now, required=True, tracking=True
    )
    operatore_id = fields.Many2one(
        'res.users', string='Operatore',
        default=lambda self: self.env.user, tracking=True
    )
    piattaforma = fields.Selection([
        ('solarview',   'SolarView'),
        ('solaredge',   'SolarEdge'),
        ('sma_sunny',   'SMA Sunny Portal'),
        ('fronius',     'Fronius Solar.web'),
        ('huawei',      'Huawei FusionSolar'),
        ('goodwe',      'GoodWe SEMS'),
        ('fimer',       'FIMER Aurora Vision'),
        ('custom',      'Altro / Custom'),
    ], string='Piattaforma SCADA', required=True)
    piattaforma_custom = fields.Char(string='Nome Piattaforma (se Altro)')
    impianto_id = fields.Many2one(
        'res.partner', string='Impianto / Cliente', required=True, tracking=True
    )
    durata_minuti = fields.Integer(string='Durata (min)', default=15)

    # ── Produzione ───────────────────────────────────────────────
    produzione_giornaliera_kwh = fields.Float(string='Produzione Giornaliera (kWh)', digits=(10, 2))
    produzione_mensile_kwh = fields.Float(string='Produzione Mensile (kWh)', digits=(10, 2))
    potenza_istantanea_kw = fields.Float(string='Potenza Istantanea (kW)', digits=(10, 2))
    irraggiamento_wm2 = fields.Float(string='Irraggiamento (W/m²)', digits=(10, 1))
    temperatura_moduli = fields.Float(string='Temp. Moduli (°C)', digits=(5, 1))
    pr_performance_ratio = fields.Float(string='PR — Performance Ratio (%)', digits=(5, 2))

    # ── Stato generale ───────────────────────────────────────────
    stato_impianto = fields.Selection([
        ('ok',       'OK — Tutto Regolare'),
        ('warning',  'Warning — Anomalia Minore'),
        ('alarm',    'Allarme — Intervento Necessario'),
        ('offline',  'Offline / Non Raggiungibile'),
        ('parziale', 'Produzione Parziale'),
    ], string='Stato Impianto', required=True, default='ok', tracking=True)
    note_generali = fields.Text(string='Note / Osservazioni Generali')

    # ── Tracker ──────────────────────────────────────────────────
    has_tracker = fields.Boolean(string='Impianto con Tracker')
    stato_tracker = fields.Selection([
        ('ok',       'OK'),
        ('fermo',    'Fermo / In Allarme'),
        ('manuale',  'In Modalità Manuale'),
        ('offline',  'Offline'),
    ], string='Stato Tracker', invisible='not has_tracker')
    note_tracker = fields.Text(string='Note Tracker', invisible='not has_tracker')

    # ── Relazioni ────────────────────────────────────────────────
    riga_inverter_ids = fields.One2many(
        'fv.riga.inverter', 'sessione_id', string='Dati Inverter'
    )
    riga_allarme_ids = fields.One2many(
        'fv.riga.allarme', 'sessione_id', string='Allarmi / Fault Codes'
    )
    anomalia_ids = fields.One2many(
        'fv.anomalia', 'sessione_id', string='Anomalie'
    )
    screenshot_ids = fields.Many2many(
        'ir.attachment',
        'fv_sessione_screenshot_rel',
        'sessione_id', 'attachment_id',
        string='Screenshot',
    )

    # ── Computed ─────────────────────────────────────────────────
    allarmi_count = fields.Integer(
        string='N° Allarmi', compute='_compute_counts', store=True
    )
    anomalie_count = fields.Integer(
        string='N° Anomalie', compute='_compute_counts', store=True
    )
    inverter_count = fields.Integer(
        string='N° Inverter', compute='_compute_counts', store=True
    )

    @api.depends('riga_allarme_ids', 'anomalia_ids', 'riga_inverter_ids')
    def _compute_counts(self):
        for rec in self:
            rec.allarmi_count = len(rec.riga_allarme_ids)
            rec.anomalie_count = len(rec.anomalia_ids)
            rec.inverter_count = len(rec.riga_inverter_ids)

    # ── Azioni ───────────────────────────────────────────────────
    def action_stampa_pdf(self):
        return self.env.ref('fv_monitoraggio.report_sessione_action').report_action(self)
