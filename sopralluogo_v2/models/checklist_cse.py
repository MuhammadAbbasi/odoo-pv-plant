# -*- coding: utf-8 -*-
from odoo import models, fields, api


class SopralluogoChecklistVoce(models.Model):
    """Catalogo voci checklist CSE - configurabile dall'utente."""
    _name = 'sopralluogo.checklist.voce'
    _description = 'Voce Checklist CSE'
    _order = 'categoria, sequence, name'

    name = fields.Char(string='Descrizione Controllo', required=True)
    categoria = fields.Selection([
        ('documentazione', 'Documentazione di Cantiere'),
        ('dpi', 'DPI - Dispositivi di Protezione Individuale'),
        ('recinzioni', 'Recinzioni e Accessi'),
        ('impianti', 'Impianti Elettrici e di Terra'),
        ('ponteggi', 'Ponteggi e Opere Provvisionali'),
        ('macchine', 'Macchine e Attrezzature'),
        ('rifiuti', 'Gestione Rifiuti e Sostanze Pericolose'),
        ('segnaletica', 'Segnaletica di Sicurezza'),
        ('presenze', 'Presenze e Idoneita Lavoratori'),
        ('emergenza', 'Emergenza e Primo Soccorso'),
        ('scavi', 'Scavi e Sbancamenti'),
        ('quota', 'Lavori in Quota'),
    ], string='Categoria', required=True)
    sequence = fields.Integer(string='Ordine', default=10)
    obbligatoria = fields.Boolean(string='Obbligatoria', default=False)
    attiva = fields.Boolean(string='Attiva', default=True)
    note_guida = fields.Text(string='Note Guida', help='Suggerimento per il CSE durante la verifica')


class SopralluogoChecklistRiga(models.Model):
    """Riga della checklist compilata nel verbale CSE."""
    _name = 'sopralluogo.checklist.riga'
    _description = 'Riga Checklist CSE Verbale'
    _order = 'categoria, sequence'

    verbale_id = fields.Many2one(
        'sopralluogo.verbale', string='Verbale',
        required=True, ondelete='cascade'
    )
    voce_id = fields.Many2one(
        'sopralluogo.checklist.voce', string='Voce',
        ondelete='restrict'
    )
    name = fields.Char(related='voce_id.name', string='Controllo', store=True)
    categoria = fields.Selection(related='voce_id.categoria', string='Categoria', store=True)
    sequence = fields.Integer(related='voce_id.sequence', store=True)
    obbligatoria = fields.Boolean(related='voce_id.obbligatoria', store=True)

    esito = fields.Selection([
        ('conforme', 'Conforme'),
        ('non_conforme', 'Non Conforme'),
        ('non_applicabile', 'N/A'),
        ('da_verificare', 'Da Verificare'),
    ], string='Esito', default='da_verificare')

    note = fields.Text(string='Note / Prescrizioni')

    @api.depends('esito')
    def _compute_color(self):
        for rec in self:
            rec.color = {
                'conforme': 10,
                'non_conforme': 1,
                'non_applicabile': 4,
                'da_verificare': 3,
            }.get(rec.esito, 0)

    color = fields.Integer(compute='_compute_color')

    @api.model_create_multi
    def create(self, vals_list):
        # Filtra righe senza voce_id per evitare ValidationError dalla vista mobile
        vals_list = [v for v in vals_list if v.get('voce_id')]
        if not vals_list:
            return self.browse()
        return super().create(vals_list)
