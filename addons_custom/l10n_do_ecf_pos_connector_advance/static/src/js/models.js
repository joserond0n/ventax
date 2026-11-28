import { PosOrder } from "@point_of_sale/app/models/pos_order";
import { patch } from "@web/core/utils/patch";


patch(PosOrder.prototype, {
    setup(_defaultObj, options) {
        super.setup(...arguments);
    },
    export_for_printing(baseUrl, headerData) {
        const result = super.export_for_printing(...arguments);
        if (!this.is_do_country()){
            return result;
        }

//        if (this.get_partner()) {
//            result.partner = this.get_partner();
//        }
//        result.l10n_latam_document_type_id = this.l10n_latam_document_type_id;
        result.l10n_do_ecf_security_code = this.l10n_do_ecf_security_code;
        result.l10n_do_ecf_sign_date = this.l10n_do_ecf_sign_date;
        result.QR_code = this.QR_code;
        return result;
    },
    wait_for_push_order() {
        var result = super.wait_for_push_order(...arguments);
        result = Boolean(result || this.is_do_country());
        return result;
    },
});

