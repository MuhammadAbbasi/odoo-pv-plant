# -*- coding: utf-8 -*-
from odoo import models, fields, api
from odoo.exceptions import UserError


class WizardAggiungiAttivita(models.TransientModel):
    _name = 'sopralluogo.wizard.attivita'
    _description = 'Wizard Aggiungi Attivita Mobile'

    verbale_id = fields.Many2one('sopralluogo.verbale', required=True)
    cantiere_id = fields.Many2one(related='verbale_id.cantiere_id', readonly=True)
    attivita_id = fields.Many2one('sopralluogo.attivita', string='Attivita', required=True)
    stato_avanzamento = fields.Float(string='Avanzamento (%)', default=0)
    aziende_coinvolte_id = fields.Many2one('res.partner', string='Azienda')
    note = fields.Text(string='Note')
    riga_esistente_id = fields.Many2one('sopralluogo.verbale.attivita',
                                        string='Riga esistente', readonly=True)

    @api.onchange('attivita_id')
    def _onchange_attivita_id(self):
        if self.attivita_id and self.verbale_id:
            riga = self.verbale_id.attivita_line_ids.filtered(
                lambda r: r.attivita_id.id == self.attivita_id.id
            )
            if riga:
                self.stato_avanzamento = riga[0].stato_avanzamento
                self.aziende_coinvolte_id = riga[0].aziende_coinvolte_id
                self.note = riga[0].note
                self.riga_esistente_id = riga[0].id
            else:
                self.riga_esistente_id = False

    def action_salva(self):
        # Cerca se l'attività è già presente nel verbale
        riga_esistente = self.verbale_id.attivita_line_ids.filtered(
            lambda r: r.attivita_id.id == self.attivita_id.id
        )
        if riga_esistente:
            # Aggiorna la riga esistente
            riga_esistente[0].write({
                'stato_avanzamento': self.stato_avanzamento,
                'aziende_coinvolte_id': self.aziende_coinvolte_id.id or False,
                'note': self.note,
            })
        else:
            # Crea nuova riga
            self.verbale_id.write({
                'attivita_line_ids': [(0, 0, {
                    'attivita_id': self.attivita_id.id,
                    'stato_avanzamento': self.stato_avanzamento,
                    'aziende_coinvolte_id': self.aziende_coinvolte_id.id or False,
                    'note': self.note,
                })]
            })
        return {'type': 'ir.actions.act_window_close'}


class WizardAggiungiRisorsa(models.TransientModel):
    _name = 'sopralluogo.wizard.risorsa'
    _description = 'Wizard Aggiungi Risorsa Mobile'

    verbale_id = fields.Many2one('sopralluogo.verbale', required=True)
    cantiere_id = fields.Many2one(related='verbale_id.cantiere_id', readonly=True)
    risorsa_id = fields.Many2one('sopralluogo.risorse', string='Risorsa', required=True)
    tipologia_risorsa = fields.Selection(related='risorsa_id.tipologia_risorsa', readonly=True)
    ruolo = fields.Char(string='Ruolo')
    firma = fields.Binary(string='Firma')
    is_scaduto = fields.Boolean(related='risorsa_id.is_scaduto', readonly=True)

    @api.onchange('risorsa_id')
    def _onchange_risorsa_id(self):
        if self.risorsa_id and self.verbale_id:
            riga = self.verbale_id.risorsa_line_ids.filtered(
                lambda r: r.risorsa_id.id == self.risorsa_id.id
            )
            if riga:
                self.ruolo = riga[0].ruolo
                self.firma = riga[0].firma

    def action_salva(self):
        # Cerca se la risorsa è già presente nel verbale
        riga_esistente = self.verbale_id.risorsa_line_ids.filtered(
            lambda r: r.risorsa_id.id == self.risorsa_id.id
        )
        if riga_esistente:
            # Aggiorna la riga esistente
            riga_esistente[0].write({
                'ruolo': self.ruolo,
                'firma': self.firma or riga_esistente[0].firma,
            })
        else:
            # Crea nuova riga
            self.verbale_id.write({
                'risorsa_line_ids': [(0, 0, {
                    'risorsa_id': self.risorsa_id.id,
                    'ruolo': self.ruolo,
                    'firma': self.firma,
                })]
            })
        return {'type': 'ir.actions.act_window_close'}
