// Copyright (c) 2025, Shivani Sahu and contributors
// For license information, please see license.txt

frappe.ui.form.on('Prescription', {
    refresh: function(frm) {
        if (frm.doc.docstatus === 1) {
            frappe.call({
                method: "frappe.client.get_list",
                args: {
                    doctype: "Payment Entry",
                    filters: {
                        custom_prescription_reference_no: frm.doc.name
                    },
                    fields: ["name"]
                },
                callback: function(r) {
                    if (!r.message || r.message.length === 0) {
                        frm.add_custom_button(__('Payment Entry'), function() {
                            
                            frappe.call({
                                method: "frappe.client.get_list",
                                args: {
                                    doctype: "Sales Invoice",
                                    filters: {
                                        custom_prescription_reference_no: frm.doc.name
                                    },
                                    fields: ["name"]
                                },
                                callback: function(res) {
                                    var invoice_name = "";
                                    if (res.message) {
                                        for (var i = 0; i < res.message.length; i++) {
                                            invoice_name = res.message[i].name;
                                            break;
                                        }
                                    }

                                    frappe.new_doc("Payment Entry", {
                                        payment_type: "Receive",
                                        party_type: "Customer",
                                        party: frm.doc.patient_name,
                                        party_name: frm.doc.patient_name,
                                        paid_amount: frm.doc.total_price,
                                        received_amount: frm.doc.total_price,
                                        reference_date: frm.doc.modified,
                                        custom_prescription_reference_no: frm.doc.name,
                                        reference_no: invoice_name
                                    });
                                }
                            });

                        }, __('Create'));
                    }
                }
            });
        }
    },

    onload: function(frm) {
        frm.set_query("patient_name", function() {
            return {
                filters: {
                    custom_is_patient: 1
                }
            };
        });
    }
});

