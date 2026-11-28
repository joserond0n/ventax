# Part of VentaX. See LICENSE file for full copyright and licensing details.

from odoo.exceptions import UserError
from odoo.tests import tagged
from .test_common import TestL10nDoCommon


@tagged('post_install_l10n', 'post_install', '-at_install')
class TestL10nDoEcfCommon(TestL10nDoCommon):

    def _setup_company_do_ecf(self):
        self._setup_company_do()
        self.company.write(
            {
                "l10n_do_ecf_issuer": True,
            }
        )

        self.partner_contact.write(
            {
                "l10n_do_dgii_tax_payer_type": "taxpayer",
                "street": "SN",
                "email": "adelbeltran03@gmail.com",
            }
        )

        Interface = self.env["ecf.settings"].with_company(self.company).sudo()
        ecf_setting = Interface.create({"name": "TEST",
                                        "user": "demo@netvux.com",
                                        "key": "REDACTED-BY-SNAPSHOT-POLICY",
                                        })
        self.company.write(
            {
                "ecf_config": ecf_setting.id,
            }
        )
        self.FiscalSequence = self.env["account.fiscal.sequence"].with_company(self.company).sudo()

        fs_e31 = self.FiscalSequence.create({"name": "E31",
                                             "fiscal_type_id": self.env.ref(
                                                 "l10n_do_accounting.ecf_fiscal_client").id,
                                             "sequence_start": 3600,
                                             "sequence_end": 3601,
                                             })

        fs_e31._action_confirm()
        self.fs_e31 = fs_e31

        fs_e32 = self.FiscalSequence.create({"name": "E32",
                                             "fiscal_type_id": self.env.ref(
                                                 "l10n_do_accounting.ecf_consumer_supplier").id,
                                             "sequence_start": 3600,
                                             "sequence_end": 5000,
                                             })

        fs_e32._action_confirm()
        self.fs_e32 = fs_e32
