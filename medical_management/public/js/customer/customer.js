frappe.ui.form.on("Customer", {
    setup(frm) {
        console.log("Setup triggered");
    },

    refresh(frm) {
        console.log("Refresh triggered");

        frm.trigger('update_patient_view');
    },
//     // custom_is_patient: function (frm) {
//     //     console.log("custom_is_patient changed");
//     //     frm.trigger('update_labels');
//     //     frm.set_df_property('prospect_name', 'hidden', 1);
//     //     frm.set_df_property('prospect_name', 'hidden', 1);
//     //     frm.set_df_property('territory', 'hidden', 1);
//     //     frm.set_df_property('lead_name', 'hidden', 1);
//     //     frm.set_df_property('account_manager', 'hidden', 1);
//     // },

    custom_is_patient(frm) {
        console.log("custom_is_patient checkbox changed");

        frm.trigger('update_patient_view');
    },

    update_patient_view(frm) {
        console.log("Updating patient-specific view");

        if (frm.doc.custom_is_patient) {
            frm.set_df_property('customer_name', 'label', 'Patient Name');
            frm.set_df_property('customer_type', 'label', 'Patient Type');
            // frm.set_df_property('customer_group', 'label', 'Patient Category');
            frm.set_df_property('is_internal_customer', 'label', 'Is Internal Patient');

            frm.set_df_property('territory', 'hidden', 1);
            frm.set_df_property('lead_name', 'hidden', 1);
            frm.set_df_property('account_manager', 'hidden', 1);
            frm.set_df_property('prospect_name', 'hidden', 1);
            frm.set_df_property('customer_group', 'hidden', 1);
            frm.set_df_property('opportunity_name', 'hidden', 1);
            frm.set_df_property('default_currency', 'hidden', 1);
            frm.set_df_property('default_price_list', 'hidden', 1);
            frm.set_df_property('default_bank_account', 'hidden', 1);
        } else {
            frm.set_df_property('customer_name', 'label', 'Customer Name');
            frm.set_df_property('customer_type', 'label', 'Customer Type');
            frm.set_df_property('customer_group', 'label', 'Customer Group');
            frm.set_df_property('is_internal_customer', 'label', 'Is Internal Customer');

            frm.set_df_property('territory', 'hidden', 0);
            frm.set_df_property('lead_name', 'hidden', 0);
            frm.set_df_property('account_manager', 'hidden', 0);
            frm.set_df_property('prospect_name', 'hidden', 0);
            frm.set_df_property('opportunity_name', 'hidden', 0);
            frm.set_df_property('default_currency', 'hidden', 0);
            frm.set_df_property('default_price_list', 'hidden', 0);
            frm.set_df_property('default_bank_account', 'hidden', 0);
        }

        frm.refresh_fields();
    }
});





// frappe.ui.form.on("Customer", {
//     refresh(frm) {
//         frm.trigger('update_labels');
//         frm.set_df_property('prospect_name', 'hidden', 1);
//         console.log("hi")
//     },
//     setup: function (frm) {
//         if (frm.doc.custom_is_patient){
//             frm.set_df_property('prospect_name', 'hidden', 1);
//         }
//     },

//     is_patient(frm) {
//         frm.trigger('update_labels');
//     },

//     update_labels(frm) {
//         if (frm.doc.custom_is_patient) {
            // frm.set_df_property('customer_name', 'label', 'Patient Name');
            // frm.set_df_property('customer_type', 'label', 'Patient Type');
            // frm.set_df_property('customer_group', 'label', 'Patient Category');
//         } else {
//             frm.set_df_property('customer_name', 'label', 'Customer Name');
//             frm.set_df_property('customer_type', 'label', 'Customer Type');
//             frm.set_df_property('customer_group', 'label', 'Customer Group');
//         }

//         frm.refresh_fields();
//     },
//     custom_is_patient:function(frm){
//         if (frm.doc.custom_is_patient){
//             frm.set_df_property('prospect_name', 'hidden', 1);
//         }

         
//     }
// });
