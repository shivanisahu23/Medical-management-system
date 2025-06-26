// Copyright (c) 2025, Shivani Sahu and contributors
// For license information, please see license.txt

frappe.ui.form.on('Prescription', {
    refresh: function(frm) {
        if (frm.doc.docstatus === 1) {
            frm.add_custom_button(__('Payment Entry'), function() {
                frappe.new_doc('Payment Entry', {
                    payment_type: 'Receive',
                    party_type: 'Customer',
                    party: frm.doc.patient_name,
                    party_name: frm.doc.patient_name,
                    paid_amount: frm.doc.total_price,
                    received_amount: frm.doc.total_price,
                    reference_date: frm.doc.modified,
                    refrence_no: frm.doc.name
                });
            }, __('Create'));
        }
    },
    onload: function(frm) {
        frm.set_query('patient_name', function() {
            return {
                filters: {
                    custom_is_patient: 1
                }
            };
        });
    }
});


