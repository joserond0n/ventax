# Part of VentaX. See LICENSE file for full copyright and licensing details.

from odoo import fields
from odoo.exceptions import UserError, ValidationError
from odoo.tests import tagged, Form
from .test_ecf_common import TestL10nDoEcfCommon


@tagged('post_install_l10n', 'post_install', '-at_install')
class TestDoAccountMove(TestL10nDoEcfCommon):

    def _setup_company_do_ecf_contingency(self):
        self._setup_company_do_ecf()
        self.company.write(
            {
                "situation_in_contingency": True,
            }
        )

    def Xtest_l10n_do_out_invoice_default_values_form(self):
        """Test prueba campos computados y valores por defecto
        en formulario de Factura de cliente"""
        # self._setup_edi_company_ec()
        self._setup_company_do()
        journal = self.journal_sale.copy({"name": "Invoices Journal"})
        # self.assertTrue(self.AccountMove._fields["l10n_latam_internal_type"].store)
        form = self._l10n_do_create_form_move(
            move_type="out_invoice", internal_type="invoice", partner=self.partner_non_payer
        )
        self.assertIn(form.journal_id, journal + self.journal_sale)

    def Xtest_l10n_do_out_ecf_invoice_final_consumer_limit_amount(self):
        """Test prueba monto maximo en Factura de cliente
        emitida a consumidor final"""
        self._setup_company_do_ecf_contingency()
        self.product_a.list_price = 250001.00
        form = self._l10n_do_create_form_move(
            move_type="out_invoice",
            internal_type="invoice",
            partner=self.env.ref("l10n_do_ecf_connector.do_final_consumer"),
        )

        with self.assertRaises(UserError):
            form.save()

        self.product_a.list_price = 250
        form = self._l10n_do_create_form_move(
            move_type="out_invoice",
            internal_type="invoice",
            partner=self.env.ref("l10n_do_ecf_connector.do_final_consumer"),
        )
        invoice = form.save()
        invoice.action_post()
        self.assertEqual(invoice.state, "posted")

    def Xtest_l10n_do_out_ecf_invoice_credit_fiscal_agotado(self):
        """"""
        self._setup_company_do_ecf_contingency()
        self.product_a.list_price = 250000.00
        form = self._l10n_do_create_form_move(
            move_type="out_invoice",
            internal_type="invoice",
            partner=self.partner_taxpayer,
        )
        invoice1 = form.save()
        invoice1.action_post()

        form2 = self._l10n_do_create_form_move(
            move_type="out_invoice",
            internal_type="invoice",
            partner=self.partner_taxpayer,
        )
        invoice2 = form2.save()
        invoice2.action_post()

        form3 = self._l10n_do_create_form_move(
            move_type="out_invoice",
            internal_type="invoice",
            partner=self.partner_taxpayer,
        )

        with self.assertRaises(ValidationError):
            invoice3 = form3.save()
            invoice3.action_post()

    def test_l10n_do_out_ecf_invoice_credit_fiscal_contingency(self):
        """"""
        self._setup_company_do_ecf_contingency()
        ecf_fiscal_client = self.env.ref("l10n_do_accounting.ecf_fiscal_client")
        self.product_a.list_price = 250000.00
        form = self._l10n_do_create_form_move(
            move_type="out_invoice",
            internal_type="invoice",
            partner=self.partner_taxpayer,
        )
        invoice = form.save()
        invoice.action_post()

        self.assertEqual(invoice.state, "posted")
        self.assertEqual(invoice.l10n_do_ecf_send_state, "to_send")
        self.assertTrue(invoice.ecf_id)
        self.assertEqual(invoice.ecf_id.l10n_latam_document_type_id, ecf_fiscal_client)

    def test_l10n_do_out_ecf_invoice_consumer_supplier_contingency(self):
        """"""
        self._setup_company_do_ecf_contingency()
        ecf_fiscal_client = self.env.ref("l10n_do_accounting.ecf_consumer_supplier")
        self.product_a.list_price = 250.00
        form = self._l10n_do_create_form_move(
            move_type="out_invoice",
            internal_type="invoice",
            partner=self.partner_non_payer,
        )
        invoice = form.save()
        invoice.action_post()

        self.assertEqual(invoice.state, "posted")
        self.assertEqual(invoice.l10n_do_ecf_send_state, "to_send")
        self.assertTrue(invoice.ecf_id)
        self.assertEqual(invoice.ecf_id.l10n_latam_document_type_id, ecf_fiscal_client)
