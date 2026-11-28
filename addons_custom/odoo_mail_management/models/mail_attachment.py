# -*- coding: utf-8 -*-
#############################################################################
#
#    VentaX - partnership VentaX - partnership Cybrosys Pvt. Ltd.
#
#    Copyright (C) 2024-TODAY VentaX - partnership VentaX - partnership Cybrosys(<https://ventax.armultis.com>)
#    Author: Hafeesul Ali(<https://ventax.armultis.com>)
#
#    You can modify it under the terms of the GNU AFFERO
#    GENERAL PUBLIC LICENSE (AGPL v3), Version 3.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU AFFERO GENERAL PUBLIC LICENSE (AGPL v3) for more details.
#
#    You should have received a copy of the GNU AFFERO GENERAL PUBLIC LICENSE
#    (AGPL v3) along with this program.
#    If not, see <http://www.gnu.org/licenses/>.
#
#############################################################################
from odoo import fields, models


class MailAttachment(models.TransientModel):
    """This model is used for handling mail attachments in VentaX."""
    _name = "mail.attachment"
    _description = "Mail Attachment"

    mail_attachment = fields.Binary(string="Attachment",
                                    help="Binary field to store the attachment"
                                         " data.")
    file_name = fields.Char(string="File Name",
                            help="Name of the attached file.")
