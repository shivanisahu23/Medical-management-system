frappe.ui.form.on('Item', {
    refresh(frm) {
        toggle_fields(frm);
    },
    custom_is_medicine(frm) {
        toggle_fields(frm);
    }
});

function toggle_fields(frm) {
    frappe.msgprint('Toggling fields...');

    let show = frm.doc.custom_is_medicine;
    frm.set_df_property('custom_salt_composition', 'hidden', !show);
    frm.set_df_property('custom_dosage', 'hidden', !show);
    frm.set_df_property('custom_type', 'hidden', !show);
    frm.set_df_property('custom_is_prescription_required', 'hidden', !show);
    frm.set_df_property('custom_side_effects_if_any', 'hidden', !show);
}



// frappe.ui.form.on('Item', {
//     refresh: function(frm) {
//         toggle_fields(frm);
//     },
//     is_medicine: function(frm) {
//         toggle_fields(frm);
//     }
// });

// function toggle_fields(frm) {
//     if (frm.doc.is_medicine) {
//         frm.set_df_property('custom_salt_composition', 'hidden', 0);
//         frm.set_df_property('custom_dosage', 'hidden', 0);
//         frm.set_df_property('custom_type', 'hidden', 0);
//         frm.set_df_property('custom_is_prescription_required', 'hidden', 0);
//         frm.set_df_property('custom_side_effects_if_any', 'hidden', 0);
//     } else {
//         frm.set_df_property('custom_salt_composition', 'hidden', 1);
//         frm.set_df_property('custom_dosage', 'hidden', 1);
//         frm.set_df_property('custom_type', 'hidden', 1);
//         frm.set_df_property('custom_is_prescription_required', 'hidden', 1);
//         frm.set_df_property('custom_side_effects_if_any', 'hidden', 1);
//     }
// }




// frappe.ui.form.on('Item', {
//     refresh: function(frm) {
//         if (frm.doc.is_medicine) {
//             frm.set_df_property('custom_salt_composition', 'hidden', 0);
//             frm.set_df_property('custom_dosage', 'hidden', 0);
//             frm.set_df_property('custom_type', 'hidden', 0);
//             frm.set_df_property('custom_is_prescription_required', 'hidden', 0);
//             frm.set_df_property('custom_side_effects_if_any', 'hidden', 0);
//         } else {
//             frm.set_df_property('salt_composition', 'hidden', 1);
//             frm.set_df_property('dosage', 'hidden', 1);
//             frm.set_df_property('custom_type', 'hidden', 1);
//             frm.set_df_property('custom_is_prescription_required', 'hidden', 1);
//             frm.set_df_property('custom_side_effects_if_any', 'hidden', 1);
//         }
//         // toggle_fields(frm);
//     },
//     // is_medicine: function(frm) {
//     //     toggle_fields(frm);
//     // }
// });

// // function toggle_fields(frm) {
    
// // }
