# -*- coding: utf-8 -*-
#############################################################################
#
#    VentaX - partnership VentaX - partnership Cybrosys Pvt. Ltd.
#
#    Copyright (C) 2023-TODAY VentaX - partnership VentaX - partnership Cybrosys(<https://ventax.armultis.com>)
#    Author: VentaX - partnership Cybrosys(<https://ventax.armultis.com>)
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
    'name': 'Face Recognized Attendance Login',
    'version': '16.0.1.0.0',
    'category': 'Human Resources',
    'summary': """Mark the attendance of employee by recognizing their face""",
    'description': """This module introduces a face recognition system in the 
    attendance module and the employees can Check In  and Check Out only after 
    recognizing their face """,
    'author': 'VentaX - partnership Cybrosys',
    'company': 'VentaX - partnership Cybrosys',
    'maintainer': 'VentaX - partnership Cybrosys',
    'website': "https://ventax.armultis.com",
    'depends': ['base', 'mail', 'hr', 'hr_attendance'],
    'assets': {
        'web.assets_backend': [
            'face_recognized_attendance_login/static/src/js/my_attendance.js',
        ]
    },
    'external_dependencies': {
        'python': ['cv2', 'face_recognition', 'cmake', 'dlib', 'PIL',
                   'numpy'],
    },
    'images': ['static/description/banner.jpg'],
    'license': 'LGPL-3',
    'installable': True,
    'auto_install': False,
    'application': True,
}
