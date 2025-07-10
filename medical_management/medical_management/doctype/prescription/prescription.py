# Copyright (c) 2025, Shivani Sahu
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from erpnext.selling.doctype.sales_order.sales_order import (
    make_delivery_note,
    make_sales_invoice
)


class Prescription(Document):

    def validate(self):
        self.create_patient_customer()

        if self.medicine:
            total_cost = 0
            for r in self.medicine:
                if r.type_of_medicine == "Tablet":
                    total_count = r.dosage * r.frequency * r.duration

                    if r.is_half_tablet:
                        total_tablets = total_count // 2 if total_count % 2 == 0 else (total_count + 1) // 2
                    else:
                        total_tablets = total_count

                    r.total_tablets = total_tablets

                    if r.total_tablet_in_strip and r.total_tablet_in_strip > 0:
                        r.total_quantity = total_tablets / r.total_tablet_in_strip
                    else:
                        r.total_quantity = 0

                    r.total_price = total_tablets * r.price_per_tablet
                    total_cost += r.total_price

                elif r.type_of_medicine in ["Injection", "Powder"]:
                    r.total_quantity = r.dosage * r.frequency * r.duration
                    r.total_price = r.total_quantity * r.mrp
                    r.is_half_tablet = 0
                    total_cost += r.total_price

                else:
                    r.is_half_tablet = 0
                    r.total_quantity = 1
                    r.total_price = r.total_quantity * r.mrp
                    total_cost += r.total_price

            self.total_price = total_cost

    def on_submit(self):
        sales_order = self.create_sales_order()

        delivery_note = make_delivery_note(sales_order.name)
        delivery_note.set_posting_time = 1
        delivery_note.posting_date = self.prescription_date or frappe.utils.nowdate()
        delivery_note.custom_prescription_reference_no = self.name
        delivery_note.flags.ignore_permissions = True
        delivery_note.insert()
        delivery_note.submit()

        sales_invoice = make_sales_invoice(sales_order.name)
        sales_invoice.set_posting_time = 1
        sales_invoice.posting_date = self.prescription_date or frappe.utils.nowdate()
        sales_invoice.due_date = self.prescription_date or frappe.utils.nowdate()
        sales_invoice.custom_prescription_reference_no = self.name
        for r in sales_invoice.items:
            r.delivery_note = delivery_note.name
        sales_invoice.flags.ignore_permissions = True
        sales_invoice.insert()
        sales_invoice.submit()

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
        so = frappe.new_doc("Sales Order")
        so.customer = self.patient_name
        so.set_posting_time = 1
        so.transaction_date = self.prescription_date or frappe.utils.nowdate()
        so.custom_prescription_reference_no = self.name

        for row in self.medicine:
            warehouse = frappe.db.get_value(
                "Bin",
                {"item_code": row.medicine, "actual_qty": [">", 0]},
                ["warehouse"]
            )

            if not warehouse:
                frappe.throw(f"No stock available for item {row.medicine}")

            so.append("items", {
                "item_code": row.medicine,
                "qty": row.total_quantity,
                "rate": row.mrp,
                "amount": row.total_price,
                "delivery_date": self.prescription_date or frappe.utils.nowdate(),
                "warehouse": warehouse
            })

        so.flags.ignore_permissions = True
        so.insert()
        so.submit()
        return so


# class Prescription(Document):

#     def validate(self):
#         self.create_patient_customer()

#         if self.medicine:
#             total_cost = 0
#             for r in self.medicine:
#                 if r.type_of_medicine == "Tablet":
#                     total_count = r.dosage * r.frequency * r.duration

#                     if r.is_half_tablet:
#                         total_tablets = total_count // 2 if total_count % 2 == 0 else (total_count + 1) // 2
#                     else:
#                         total_tablets = total_count

#                     r.total_tablets = total_tablets

#                     if r.total_tablet_in_strip and r.total_tablet_in_strip > 0:
#                         r.total_quantity = total_tablets / r.total_tablet_in_strip
#                     else:
#                         r.total_quantity = 0

#                     r.total_price = total_tablets * r.price_per_tablet
#                     total_cost += r.total_price

#                 elif r.type_of_medicine in ["Injection", "Powder"]:
#                     r.total_quantity = r.dosage * r.frequency * r.duration
#                     r.total_price = r.total_quantity * r.mrp
#                     r.is_half_tablet = 0
#                     total_cost += r.total_price

#                 else:
#                     r.is_half_tablet = 0
#                     r.total_quantity = 1
#                     r.total_price = r.total_quantity * r.mrp
#                     total_cost += r.total_price

#             self.total_price = total_cost

#     def on_submit(self):
#         sales_order = self.create_sales_order()

#         delivery_note = make_delivery_note(sales_order.name)
#         delivery_note.set_posting_time = 1
#         delivery_note.posting_date = self.prescription_date or frappe.utils.nowdate()
#         delivery_note.custom_prescription_reference_no = self.name
#         for r in delivery_note.items:
#             r.against_sales_order = sales_order
#         delivery_note.flags.ignore_permissions = True
#         # delivery_note.against_sales_order = sales_order
#         delivery_note.insert()
#         delivery_note.submit()

#         sales_invoice = make_sales_invoice(sales_order.name)
#         sales_invoice.set_posting_time = 1
#         sales_invoice.posting_date = self.prescription_date or frappe.utils.nowdate()
#         sales_invoice.due_date = self.prescription_date or frappe.utils.nowdate()
#         sales_invoice.custom_prescription_reference_no = self.name
#         for r in sales_invoice.items:
#             r.sales_order = sales_order
#             r.delivery_note = delivery_note
#         sales_invoice.flags.ignore_permissions = True
#         sales_invoice.insert()
#         sales_invoice.submit()

#     sales_order = ""
#     def create_patient_customer(self):
#         if not self.patient_name:
#             return

#         existing_customer = frappe.db.exists("Customer", {"customer_name": self.patient_name})
#         if not existing_customer:
#             customer = frappe.new_doc("Customer")
#             customer.customer_name = self.patient_name
#             customer.customer_type = "Individual"
#             customer.custom_is_patient = 1
#             customer.save(ignore_permissions=True)
#         else:
#             frappe.db.set_value("Customer", self.patient_name, "custom_is_patient", 1)

#     def create_sales_order(self):
#         so = frappe.new_doc("Sales Order")
#         so.customer = self.patient_name
#         so.set_posting_time = 1
#         so.transaction_date = self.prescription_date or frappe.utils.nowdate()
#         so.custom_prescription_refrence_no = self.name

#         for row in self.medicine:
#             warehouse = frappe.db.get_value(
#                 "Bin",
#                 {"item_code": row.medicine, "actual_qty": [">", 0]},
#                 ["warehouse"]
#             )

#             if not warehouse:
#                 frappe.throw(f"No stock available for item {row.medicine}")

#             so.append("items", {
#                 "item_code": row.medicine,
#                 "qty": row.total_quantity,
#                 "rate": row.mrp,
#                 "amount": row.total_price,
#                 "delivery_date": self.prescription_date or frappe.utils.nowdate(),
#                 "warehouse": warehouse
#             })

#         so.flags.ignore_permissions = True
#         so.insert()
#         so.submit()
#         sales_order = so.name
#         return so







