# -*- coding: utf-8 -*-
{
    'name': "VentaXBot - HR",
    'summary': """Bridge module between hr and mailbot.""",
    'description': """This module adds the VentaXBot state and notifications in the user form modified by hr.""",
    'website': "https://www.ventax.net.do/app/discuss",
    'category': 'Productivity/Discuss',
    'version': '1.0',
    'depends': ['mail_bot', 'hr'],
    'installable': True,
    'auto_install': True,
    'data': [
        'views/res_users_views.xml',
    ],
    'author': 'VentaX S.A.',
    'license': 'LGPL-3',
}
