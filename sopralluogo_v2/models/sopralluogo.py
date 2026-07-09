# -*- coding: utf-8 -*-
from odoo import models, fields, api, exceptions
from odoo.exceptions import UserError
import base64


class SopralluogoVerbale(models.Model):
    _name = 'sopralluogo.verbale'
    _description = 'Verbale di Sopralluogo'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'data_visita desc'

    # ── HEADER ──────────────────────────────────────────────────────────────
    name = fields.Char(string='Riferimento', readonly=True, default='/', copy=False, tracking=True)
    state = fields.Selection([
        ('bozza', 'Bozza'),
        ('confermato', 'Confermato'),
        ('inviato', 'Inviato al Cliente'),
    ], string='Stato', default='bozza', tracking=True, copy=False)

    data_creazione = fields.Datetime(string='Data Creazione', default=fields.Datetime.now, readonly=True)
    data_visita = fields.Datetime(string='Data Visita', required=True, tracking=True)
    tipologia_visita_id = fields.Many2one('sopralluogo.tipologia.visita', string='Tipologia Visita', tracking=True)
    tecnico_id = fields.Many2one('res.users', string='Tecnico', required=True, default=lambda self: self.env.user, tracking=True)
    partner_id = fields.Many2one('res.partner', string='Cliente', tracking=True)
    cantiere_id = fields.Many2one('sopralluogo.cantieri', string='Cantiere', required=True, domain="[('is_active','=',True)]", tracking=True)
    project_id = fields.Many2one('project.project', string='Progetto')

    # ── TAB ALLEGATI ────────────────────────────────────────────────────────
    foto_ids = fields.One2many('sopralluogo.foto.allegati', 'verbale_id', string='Foto e Allegati')

    # ── TAB ATTIVITÀ ────────────────────────────────────────────────────────
    attivita_line_ids = fields.One2many('sopralluogo.verbale.attivita', 'verbale_id', string='Attivita')

    # ── TAB RISORSE ─────────────────────────────────────────────────────────
    risorsa_line_ids = fields.One2many('sopralluogo.verbale.risorsa', 'verbale_id', string='Risorse')

    # ── TAB METEO ───────────────────────────────────────────────────────────
    temperatura = fields.Integer(string='Temperatura (C)')
    vento = fields.Float(string='Vento (km/h)', digits=(5, 1))
    condizioni_generali = fields.Selection([
        ('sereno', 'Sereno'),
        ('pioggia', 'Pioggia'),
        ('neve', 'Neve'),
        ('nebbia', 'Nebbia'),
    ], string='Condizioni Generali')

    # ── SMART BUTTONS ───────────────────────────────────────────────────────
    registro_attivita_count = fields.Integer(compute='_compute_registro_attivita_count', string='Registro Attivita')

    @api.depends('attivita_line_ids')
    def _compute_registro_attivita_count(self):
        for rec in self:
            rec.registro_attivita_count = self.env['sopralluogo.registro.attivita'].search_count([('verbale_id', '=', rec.id)])

    def action_view_registro_attivita(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Registro Attivita',
            'res_model': 'sopralluogo.registro.attivita',
            'view_mode': 'list,form',
            'domain': [('verbale_id', '=', self.id)],
        }

    # ── WORKFLOW ────────────────────────────────────────────────────────────
    def action_conferma(self):
        for rec in self:
            if not rec.attivita_line_ids and not rec.risorsa_line_ids and not rec.foto_ids:
                raise UserError('Impossibile confermare un verbale vuoto. Aggiungi almeno un elemento.')
            rec.state = 'confermato'

    def action_invia_cliente(self):
        self.ensure_one()
        if self.state != 'confermato':
            raise UserError('Il verbale deve essere confermato prima di inviarlo.')
        if not self.partner_id or not self.partner_id.email:
            raise UserError('Il cliente non ha un indirizzo email. Aggiungi un email al contatto.')

        # Genera il PDF
        report = self.env.ref('sopralluogo_v2.action_report_sopralluogo_verbale')
        pdf_content, _ = report._render_qweb_pdf(report.report_name, [self.id])
        pdf_b64 = base64.b64encode(pdf_content)
        filename = f'Verbale_{self.name.replace("/","_")}.pdf'

        # Crea allegato
        attachment = self.env['ir.attachment'].create({
            'name': filename,
            'type': 'binary',
            'datas': pdf_b64,
            'res_model': self._name,
            'res_id': self.id,
            'mimetype': 'application/pdf',
        })

        # Invia email con template o manuale
        template = self.env.ref('sopralluogo_v2.email_template_verbale', raise_if_not_found=False)
        if template:
            template.attachment_ids = [(4, attachment.id)]
            template.send_mail(self.id, force_send=True)
            template.attachment_ids = [(3, attachment.id)]
        else:
            # Fallback: apre wizard email
            return {
                'type': 'ir.actions.act_window',
                'name': 'Invia Verbale',
                'res_model': 'mail.compose.message',
                'view_mode': 'form',
                'target': 'new',
                'context': {
                    'default_model': self._name,
                    'default_res_ids': [self.id],
                    'default_attachment_ids': [attachment.id],
                    'default_partner_ids': [self.partner_id.id],
                    'default_subject': f'Verbale Sopralluogo {self.name} - {self.cantiere_id.name}',
                    'default_body': f'<p>Gentile {self.partner_id.name},</p><p>in allegato il verbale di sopralluogo <strong>{self.name}</strong> del {self.data_visita.strftime("%d/%m/%Y")} relativo al cantiere <strong>{self.cantiere_id.name}</strong>.</p><p>Cordiali saluti,<br/>{self.tecnico_id.name}</p>',
                },
            }
        self.state = 'inviato'
        self.message_post(body=f'Verbale inviato via email a {self.partner_id.email}', subtype_xmlid='mail.mt_note')
        return True

    def action_riporta_bozza(self):
        for rec in self:
            rec.state = 'bozza'

    # ── ONCHANGE ────────────────────────────────────────────────────────────
    @api.onchange('project_id')
    def _onchange_project_id(self):
        if self.project_id and self.project_id.partner_id:
            self.partner_id = self.project_id.partner_id

    # ── SEQUENZA ────────────────────────────────────────────────────────────
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', '/') == '/':
                vals['name'] = self.env['ir.sequence'].next_by_code('sopralluogo.verbale') or '/'
        records = super().create(vals_list)
        for rec in records:
            rec._sync_registro_attivita()
        return records

    def write(self, vals):
        res = super().write(vals)
        if 'attivita_line_ids' in vals:
            self._sync_registro_attivita()
        return res

    def _sync_registro_attivita(self):
        RegistroAttivita = self.env['sopralluogo.registro.attivita']
        for rec in self:
            RegistroAttivita.search([('verbale_id', '=', rec.id)]).unlink()
            for line in rec.attivita_line_ids:
                RegistroAttivita.create({
                    'verbale_id': rec.id,
                    'cantiere_id': rec.cantiere_id.id,
                    'attivita_id': line.attivita_id.id,
                    'stato_avanzamento': line.stato_avanzamento,
                    'data_registrazione': rec.data_visita.date() if rec.data_visita else fields.Date.today(),
                    'aziende_coinvolte_id': line.aziende_coinvolte_id.id,
                    'note': line.note,
                })

    def action_stampa_verbale(self):
        self.ensure_one()
        return self.env.ref('sopralluogo_v2.action_report_sopralluogo_verbale').report_action(self)


class SopralluogoVerbaleAttivita(models.Model):
    _name = 'sopralluogo.verbale.attivita'
    _description = 'Riga Attivita nel Verbale'

    verbale_id = fields.Many2one('sopralluogo.verbale', string='Verbale', required=True, ondelete='cascade')
    attivita_id = fields.Many2one('sopralluogo.attivita', string='Attivita', required=True)
    stato_avanzamento = fields.Float(string='Avanzamento (%)', digits=(5, 2))
    aziende_coinvolte_id = fields.Many2one('res.partner', string='Azienda Coinvolta')
    note = fields.Text(string='Note')

    _sql_constraints = [
        ('attivita_verbale_unique',
         'UNIQUE(verbale_id, attivita_id)',
         'Questa attivita e gia presente nel verbale.')
    ]


class SopralluogoVerbaleRisorsa(models.Model):
    _name = 'sopralluogo.verbale.risorsa'
    _description = 'Riga Risorsa nel Verbale'

    verbale_id = fields.Many2one('sopralluogo.verbale', string='Verbale', required=True, ondelete='cascade')
    risorsa_id = fields.Many2one('sopralluogo.risorse', string='Risorsa', required=True)
    tipologia_risorsa = fields.Selection(related='risorsa_id.tipologia_risorsa', string='Tipologia', readonly=True)
    ruolo = fields.Char(string='Ruolo')
    firma = fields.Binary(string='Firma')
    data_ora_firma = fields.Datetime(string='Data e Ora Firma', readonly=True)
    is_scaduto = fields.Boolean(related='risorsa_id.is_scaduto', string='Scaduto', readonly=True)

    @api.onchange('risorsa_id')
    def _onchange_risorsa_id(self):
        """Avvisa se la risorsa e gia presente nel verbale."""
        if self.risorsa_id and self.verbale_id:
            duplicato = self.verbale_id.risorsa_line_ids.filtered(
                lambda r: r.risorsa_id == self.risorsa_id and r.id != self._origin.id
            )
            if duplicato:
                return {
                    'warning': {
                        'title': 'Risorsa gia presente',
                        'message': f'"{self.risorsa_id.name}" e gia nel verbale con ruolo "{duplicato[0].ruolo or "non specificato"}". Puoi comunque aggiungere con un ruolo diverso.',
                    }
                }

    @api.onchange('firma')
    def _onchange_firma(self):
        if self.firma:
            self.data_ora_firma = fields.Datetime.now()


class SopralluogoVerbaleStampa(models.Model):
    _inherit = 'sopralluogo.verbale'

    def action_stampa_dl(self):
        self.ensure_one()
        return self.env.ref('sopralluogo_v2.action_report_sopralluogo_dl').report_action(self)

    def action_stampa_cse(self):
        self.ensure_one()
        return self.env.ref('sopralluogo_v2.action_report_sopralluogo_cse').report_action(self)

    def action_stampa_verbale(self):
        """Sceglie automaticamente DL, CSE o generico in base alla tipologia visita."""
        self.ensure_one()
        nome = (self.tipologia_visita_id.name or '').upper()
        if 'CSE' in nome or 'SICUREZZA' in nome or 'COORDINATORE' in nome:
            return self.env.ref('sopralluogo_v2.action_report_sopralluogo_cse').report_action(self)
        elif 'DL' in nome or 'DIREZIONE' in nome or 'LAVORI' in nome:
            return self.env.ref('sopralluogo_v2.action_report_sopralluogo_dl').report_action(self)
        else:
            return self.env.ref('sopralluogo_v2.action_report_sopralluogo_verbale').report_action(self)


class SopralluogoVerbaleChecklist(models.Model):
    _inherit = 'sopralluogo.verbale'

    checklist_ids = fields.One2many(
        'sopralluogo.checklist.riga', 'verbale_id',
        string='Checklist CSE'
    )

    checklist_totale = fields.Integer(
        string='Totale Voci', compute='_compute_checklist_stats'
    )
    checklist_conformi = fields.Integer(
        string='Conformi', compute='_compute_checklist_stats'
    )
    checklist_non_conformi = fields.Integer(
        string='Non Conformi', compute='_compute_checklist_stats'
    )
    checklist_percentuale = fields.Float(
        string='% Conformita', compute='_compute_checklist_stats', digits=(5, 1)
    )

    @api.depends('checklist_ids.esito')
    def _compute_checklist_stats(self):
        for rec in self:
            righe = rec.checklist_ids.filtered(
                lambda r: r.esito != 'non_applicabile'
            )
            totale = len(righe)
            conformi = len(righe.filtered(lambda r: r.esito == 'conforme'))
            non_conformi = len(righe.filtered(lambda r: r.esito == 'non_conforme'))
            rec.checklist_totale = totale
            rec.checklist_conformi = conformi
            rec.checklist_non_conformi = non_conformi
            rec.checklist_percentuale = (conformi / totale * 100) if totale else 0.0

    def action_genera_checklist_cse(self):
        """Genera automaticamente le righe checklist dal catalogo attivo."""
        self.ensure_one()
        # Salva prima se il record e' nuovo
        if not self.id:
            raise UserError('Salva il verbale prima di generare la checklist.')
        voci_esistenti = self.checklist_ids.mapped('voce_id')
        voci_da_aggiungere = self.env['sopralluogo.checklist.voce'].search([
            ('attiva', '=', True)
        ])
        nuove = []
        for voce in voci_da_aggiungere:
            if voce not in voci_esistenti:
                nuove.append((0, 0, {'voce_id': voce.id}))
        if nuove:
            self.write({'checklist_ids': nuove})
            # Ricarica la vista corrente
            return {
                'type': 'ir.actions.act_window',
                'res_model': self._name,
                'res_id': self.id,
                'view_mode': 'form',
                'views': [(False, 'form')],
                'target': 'current',
                'flags': {'mode': 'edit'},
            }
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Checklist gia completa',
                'message': 'Tutte le voci sono gia presenti.',
                'type': 'info',
            }
        }


class SopralluogoVerbaleWizard(models.Model):
    _inherit = 'sopralluogo.verbale'

    def action_apri_wizard_attivita(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Aggiungi Attivita',
            'res_model': 'sopralluogo.wizard.attivita',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_verbale_id': self.id},
        }

    def action_apri_wizard_risorsa(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Aggiungi Risorsa',
            'res_model': 'sopralluogo.wizard.risorsa',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_verbale_id': self.id},
        }
