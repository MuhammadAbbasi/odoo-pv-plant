{
    'name': 'FV Monitoraggio SCADA',
    'version': '2.0.0',
    'summary': 'Monitoraggio remoto impianti FV — log SCADA, anomalie, report settimanale/mensile',
    'description': '''
        Modulo A176LAB per il monitoraggio backoffice impianti fotovoltaici.
        - Log accessi piattaforme SCADA con data/ora e operatore
        - Annotazione produzione, allarmi, fault codes inverter
        - Monitoraggio stringhe e tracker
        - Screenshot allegati per anomalie
        - Report settimanale e mensile per impianto
        - Dashboard ore backoffice
    ''',
    'author': 'A176LAB S.r.l.',
    'category': 'Field Service',
    'depends': ['mail', 'web', 'base'],
    'data': [
        'security/ir.model.access.csv',
        'data/sequences.xml',
        'views/sessione_views.xml',
        'views/anomalia_views.xml',
        'views/dashboard_views.xml',
        'views/menu.xml',
        'report/report_sessione.xml',
        'report/report_mensile.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'fv_monitoraggio/static/src/css/mon_styles.css',
        ],
    },
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}
