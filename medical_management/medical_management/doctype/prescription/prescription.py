# Copyright (c) 2025, Shivani Sahu and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class Prescription(Document):

    def validate(self):
        self.calculate_total_cost()
        self.create_patient_customer()

    def on_submit(self):
        sales_order = self.create_sales_order()
        sales_invoice = self.create_sales_invoice(sales_order)

        print(f"""\n\n\n\n\n\n\n {sales_order, sales_invoice} \n\n\n\n\n\n\n""")
        self.create_delivery_note(sales_invoice)

    def calculate_total_cost(self):
        total_cost = 0
        for r in self.medicine:
            if r.is_half_tablet == 1:
                r.total_tablets = 0.5 * r.frequency * r.duration
            else:
                r.total_tablets = r.dosage * r.frequency * r.duration

            r.total_price = r.total_tablets * r.price_per_tablet
            total_cost += r.total_price

        self.total_price = total_cost

    def create_patient_customer(self):
        if not self.patient_name:
            return

        existing_customer = frappe.db.exists("Customer", {"customer_name": self.patient_name})
        if not existing_customer:
            customer = frappe.new_doc("Customer")
            customer.customer_name = self.patient_name
            customer.customer_type = "Individual"
            customer.custom_is_patient = 1
            customer.save(ignore_permissions=True)
        else:
            frappe.db.set_value("Customer", self.patient_name, "custom_is_patient", 1)

    def create_sales_order(self):
        so = frappe.new_doc("Sales Order") # obj 
        so.customer = self.patient_name
        so.set_posting_time = 1
        so.transaction_date = self.prescription_date or frappe.utils.nowdate()

        for row in self.medicine:
            so.append("items", {
                "item_code": row.medicine,
                "qty": row.total_tablets,
                "rate": row.price_per_tablet,
                "delivery_date": self.prescription_date or frappe.utils.nowdate(),
                "warehouse": row.warehouse
            })

        so.flags.ignore_permissions = True
        so.insert()
        so.submit()
        return so

    def create_sales_invoice(self, so):
        si = frappe.new_doc("Sales Invoice")
        si.customer = self.patient_name
        si.set_posting_time = 1
        si.posting_date = self.prescription_date or frappe.utils.nowdate()
        si.due_date = self.prescription_date or frappe.utils.nowdate()

        # so.items use this


        so_items = frappe.get_all(
            "Sales Order Item",
            filters={"parent": so.name},
            fields=["name", "item_code", "qty", "rate", "warehouse"]
        )

        for item in so_items:
            si.append("items", {
                "item_code": item.item_code,
                "qty": item.qty,
                "rate": item.rate,
                "sales_order": so.name,
                "so_detail": item.name,
                "warehouse": item.warehouse
            })

        si.flags.ignore_permissions = True
        si.save()
        si.submit()
        return si

    def create_delivery_note(self, si):
        dn = frappe.new_doc("Delivery Note")
        dn.customer = self.patient_name
        dn.set_posting_time = 1
        dn.posting_date = self.prescription_date or frappe.utils.nowdate()

        si_items = frappe.get_all(
            "Sales Invoice Item",
            filters={"parent": si.name},
            fields=["name", "item_code", "qty", "rate", "warehouse"]
        )

        for item in si_items:
            # batch_no = get_available_batch(item.item_code, item.warehouse, item.qty)

            # if not batch_no:
            #     frappe.throw(f"No available batch found for item {item.item_code} in warehouse {item.warehouse}")

            dn.append("items", {
                "item_code": item.item_code,
                "qty": item.qty,
                "rate": item.rate,
                "warehouse": item.warehouse,
                "against_sales_invoice": si.name,
                # "sales_invoice": si.name,
                "si_detail": item.name,
                "use_serial_batch_fields":1
                # "batch_no": batch_no
            })

        dn.flags.ignore_permissions = True
        dn.insert()
        dn.submit()
        return dn
    

def get_available_batch(item_code, warehouse, qty):
    batches = frappe.db.get_all(
        "Batch",
        filters={"item": item_code, "disabled": 0},
        fields=["name"]
    )
    for batch in batches:
        available_qty = frappe.db.get_value(
            "Stock Ledger Entry",
            {"batch_no": batch.name, "item_code": item_code, "warehouse": warehouse}
        )
        if available_qty and available_qty >= qty:
            return batch.name
    return None







