import frappe
from frappe import _

@frappe.whitelist()
def get_all_items():
    return frappe.get_all(
        "Item",
        fields=["name", "item_name", "standard_rate", "custom_is_medicine"],
        filters={"disabled": 0}
    )



@frappe.whitelist()
def place_order(items, customer_info):
    try:
        items = frappe.parse_json(items)
        customer_info = frappe.parse_json(customer_info)

        if not items:
            return {"status": "no_items"}

        email = customer_info.get("email")
        phone = customer_info.get("phone")
        full_name = f"{customer_info.get('first_name')} {customer_info.get('middle_name') or ''} {customer_info.get('last_name')}".strip()

        customer_name = frappe.db.get_value("Customer", {"custom_email": email}, "name")
        if not customer_name:
            customer = frappe.new_doc("Customer")
            customer.customer_name = full_name
            customer.customer_type = "Individual"
            customer.customer_group = "Individual"
            customer.territory = "India"
            customer.custom_email = email
            customer.phone = phone
            customer.insert(ignore_permissions=True)
            customer_name = customer.name

        sales_order = frappe.new_doc("Sales Order")
        sales_order.customer = customer_name
        sales_order.set_warehouse = frappe.db.get_value("Warehouse", {"is_group": 0}, "name")

        for item in items:
            sales_order.append("items", {
                "item_code": item.get("name"),
                "item_name": item.get("item_name"),
                "qty": int(item.get("qty") or 1),
                "rate": item.get("standard_rate") or 0,
                "delivery_date": frappe.utils.nowdate()
            })

        sales_order.save(ignore_permissions=True)
        sales_order.submit()

        return {"status": "success", "sales_order": sales_order.name}

    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "Place Order Failed")
        return {"status": "fail"}






