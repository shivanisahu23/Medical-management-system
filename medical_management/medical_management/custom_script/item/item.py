import frappe

def validate(doc, method):
    create_medicine_record(doc, method)


def create_medicine_record(doc, method):
    if doc.custom_is_medicine == 1:
        existing_medicine = frappe.get_all(
            "Medicine",
            filters={"medicine_code": doc.item_code},
            fields=["name"]
        )
        if not existing_medicine:
            medicine_doc = frappe.new_doc("Medicine")
            medicine_doc.medicine_name = doc.item_name
            medicine_doc.medicine_code = doc.item_code
            medicine_doc.packing_type = doc.custom_type
            medicine_doc.brand_name = doc.brand
            medicine_doc.description = doc.description
            medicine_doc.insert()
            frappe.msgprint(f"✅ Medicine record created for: {doc.item_name}")
        else:
            medicine_doc = frappe.get_doc("Medicine", existing_medicine[0].name)
            medicine_doc.medicine_name = doc.item_name
            medicine_doc.medicine_code = doc.item_code
            medicine_doc.packing_type = doc.custom_type
            medicine_doc.brand_name = doc.brand
            medicine_doc.description = doc.description
            medicine_doc.save()
            frappe.msgprint(f"ℹ️ Medicine record updated for: {doc.item_name}")

    else:
        frappe.msgprint("ℹ️ This item is not marked as a medicine.")

