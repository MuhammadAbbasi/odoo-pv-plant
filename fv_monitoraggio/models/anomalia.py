from odoo import models, fields


class FvAnomalia(models.Model):
    _name = 'fv.anomalia'
    _description = 'Anomalia Rilevata — Sessione SCADA'
    _order = 'priorita desc, id'

    sessione_id = fields.Many2one(
        'fv.sessione.scada', string='Sessione', required=True, ondelete='cascade'
    )

    titolo = fields.Char(string='Titolo Anomalia', required=True)
    tipo = fields.Selection([
        ('produzione_bassa',  'Produzione sotto attesa'),
        ('stringa_spenta',    'Stringa spenta / degradata'),
        ('inverter_fault',    'Fault Inverter'),
        ('comunicazione',     'Problema comunicazione'),
        ('tracker',           'Anomalia Tracker'),
        ('ombreggiamento',    'Ombreggiamento anomalo'),
        ('sporco',            'Moduli sporchi / sfalcio'),
        ('rete',              'Problema rete elettrica'),
        ('altro',             'Altro'),
    ], string='Tipo Anomalia', required=True)
    priorita = fields.Selection([
        ('bassa',   'Bassa'),
        ('media',   'Media'),
        ('alta',    'Alta'),
        ('urgente', 'Urgente'),
    ], string='Priorità', default='media')
    descrizione = fields.Text(string='Descrizione Dettagliata')
    stato = fields.Selection([
        ('aperta',     'Aperta'),
        ('in_corso',   'In Gestione'),
        ('risolta',    'Risolta'),
        ('monitorata', 'In Monitoraggio'),
    ], string='Stato', default='aperta')
    intervento_richiesto = fields.Boolean(string='Richiede Intervento in Campo')
    note_risoluzione = fields.Text(string='Note Risoluzione')
