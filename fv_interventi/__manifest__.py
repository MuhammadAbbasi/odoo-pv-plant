{
    'name': 'FV Interventi Campo',
    'version': '2.0.0',
    'summary': 'Gestione interventi fotovoltaico — campo mobile + ufficio desktop',
    'description': '''
        Modulo A176LAB per la gestione interventi su impianti fotovoltaici.
        - Vista campo ottimizzata per tablet/smartphone
        - Tracciamento materiali e ricambi con codice e quantità
        - Fotografie georeferenziate
        - Report settimanale e mensile per impianto
        - Dashboard kanban con stati workflow
    ''',
    'author': 'A176LAB S.r.l.',
    'category': 'Field Service',
    'depends': ['fleet', 'mail', 'web', 'base'],
    'data': [
        'security/ir.model.access.csv',
        'data/sequences.xml',
        'views/impianto_views.xml',
        'views/intervento_views.xml',
        'views/materiale_views.xml',
        'views/mobile_views.xml',
        'views/menu.xml',
        'report/report_intervento.xml',
        'report/report_settimanale.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'fv_interventi/static/src/css/fv_styles.css',
        ],
    },
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}
