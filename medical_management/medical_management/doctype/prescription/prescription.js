// Copyright (c) 2025, Shivani Sahu and contributors
// For license information, please see license.txt

frappe.ui.form.on('Prescription', {
    refresh: function(frm) {
        if (frm.doc.docstatus === 1) {
            frm.add_custom_button(__('Payment Entry'), function () {
                frappe.new_doc('Payment Entry');
            }, __('Create'));
        }
    },
    onload(frm) {
        frm.set_query('patient_name', function () {
            return {
                filters: {
                    custom_is_patient: 1
                }
            };
        });
    }
});


