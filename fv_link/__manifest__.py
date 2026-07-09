{
    'name': 'FV Link — Interventi + Monitoraggio',
    'version': '1.0.0',
    'summary': 'Collegamento bidirezionale tra Interventi Campo e Monitoraggio SCADA',
    'description': '''
        Modulo bridge A176LAB che collega fv_interventi e fv_monitoraggio:
        - Sessione SCADA → genera intervento in campo con un click
        - Anomalia SCADA → genera intervento in campo
        - Intervento → visualizza sessioni SCADA collegate (pre/post)
        - Smart button bidirezionali su entrambi i moduli
        - Storico monitoraggio visibile dal form intervento
    ''',
    'author': 'A176LAB S.r.l.',
    'category': 'Field Service',
    'depends': ['fv_interventi', 'fv_monitoraggio'],
    'data': [
        'security/ir.model.access.csv',
        'views/link_intervento_views.xml',
        'views/link_sessione_views.xml',
    ],
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}
