# -*- coding: utf-8 -*-
#############################################################################
#
#    VentaX - partnership Cybrosys Pvt. Ltd.
#
#    Copyright (C) 2023-TODAY VentaX - partnership Cybrosys(<https://ventax.armultis.com>)
#    Author: Sreeshanth V S (<https://ventax.armultis.com>)
#
#    You can modify it under the terms of the GNU LESSER
#    GENERAL PUBLIC LICENSE (LGPL v3), Version 3.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU LESSER GENERAL PUBLIC LICENSE (LGPL v3) for more details.
#
#    You should have received a copy of the GNU LESSER GENERAL PUBLIC LICENSE
#    (LGPL v3) along with this program.
#    If not, see <http://www.gnu.org/licenses/>.
#
#############################################################################
{
    'name': "ISO 27001 Document Evaluation",
    "version": "16.0.1.0.1",
    "category": "Documents Management",
    "summary": "Manager can approve or reject documents",
    "description": "User can create and upload various document for approvals."
                   "Manager can approve or reject documents.",
    'author': 'VentaX - partnership Cybrosys',
    'company': 'VentaX - partnership Cybrosys',
    'maintainer': 'VentaX - partnership Cybrosys',
    'website': "https://ventax.armultis.com",
    'depends': ['mail'],
    'data': [
        'security/document_approval_security.xml',
        'security/ir.model.access.csv',
        'views/document_approval_team_views.xml',
        'views/document_approval_views.xml',
        'wizards/document_approve_views.xml',
        'wizards/document_reject_views.xml',
        'wizards/document_approval_signature_views.xml',
        'views/document_approval_menus.xml'
    ],
    'images': ['static/description/banner.png'],
    'license': 'LGPL-3',
    'installable': True,
    'auto_install': False,
    'application': True,
}
