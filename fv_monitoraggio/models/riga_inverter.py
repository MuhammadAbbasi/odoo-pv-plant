from odoo import models, fields


class FvRigaInverter(models.Model):
    _name = 'fv.riga.inverter'
    _description = 'Dati Inverter — Sessione SCADA'
    _order = 'sequence, id'

    sequence = fields.Integer(default=10)
    sessione_id = fields.Many2one(
        'fv.sessione.scada', string='Sessione', required=True, ondelete='cascade'
    )

    # Identificazione
    inverter_label = fields.Char(string='Inverter', required=True, placeholder='es. INV-01')
    seriale = fields.Char(string='Seriale')
    marca_modello = fields.Char(string='Marca / Modello')

    # Produzione
    potenza_kw = fields.Float(string='Potenza (kW)', digits=(8, 2))
    energia_giorno_kwh = fields.Float(string='Energia Oggi (kWh)', digits=(8, 2))
    energia_totale_mwh = fields.Float(string='Energia Totale (MWh)', digits=(10, 3))

    # Elettrico DC
    tensione_dc_v = fields.Float(string='Tensione DC (V)', digits=(7, 1))
    corrente_dc_a = fields.Float(string='Corrente DC (A)', digits=(7, 2))

    # Elettrico AC
    tensione_ac_v = fields.Float(string='Tensione AC (V)', digits=(7, 1))
    corrente_ac_a = fields.Float(string='Corrente AC (A)', digits=(7, 2))
    frequenza_hz = fields.Float(string='Frequenza (Hz)', digits=(5, 2))

    # Stato
    temperatura_c = fields.Float(string='Temperatura (°C)', digits=(5, 1))
    stato = fields.Selection([
        ('ok',      'OK'),
        ('warning', 'Warning'),
        ('fault',   'Fault'),
        ('off',     'Spento'),
    ], string='Stato', default='ok')
    fault_code = fields.Char(string='Fault Code')
    note = fields.Char(string='Note')

    # Stringhe (opzionale)
    stringhe_attive = fields.Integer(string='Stringhe Attive')
    stringhe_totali = fields.Integer(string='Stringhe Totali')
