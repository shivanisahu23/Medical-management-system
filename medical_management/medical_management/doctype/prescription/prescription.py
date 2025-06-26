# Copyright (c) 2025, Shivani Sahu and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class Prescription(Document):

    def validate(self):
        # self.calculate_total_cost()
        self.create_patient_customer()
        # self.calculate_quantity()
        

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
                    quantity = getattr(r, "total_quantity", 1)
                    r.total_price = quantity * r.mrp
                    total_cost += r.total_price

            self.total_price = total_cost


    def on_submit(self):
        sales_order = self.create_sales_order()
        sales_invoice = self.create_sales_invoice(sales_order)

        print(f"""\n\n\n\n\n\n\n {sales_order, sales_invoice} \n\n\n\n\n\n\n""")
        self.create_delivery_note(sales_invoice, sales_order)


    def calculate_total_cost(self):
        total_cost = 0
        dosage_types = {"Tablet", "Injection", "Powder"}
        flat_types = {"Syrup", "Ointment", "Cream", "Gel", "Inhaler", "Drops", "Spray", "Lotion", "Shampoo"}

        # for r in self.medicine:
        #     t = r.type_of_medicine

        #     if t in dosage_types:
        #         r.total_price = r.dosage * r.frequency * r.duration

        for r in self.medicine:
            t = r.type_of_medicine

            if t in dosage_types:
                total_tablets = r.total_tablets or 0
                price_per_tablet = r.price_per_tablet or 0
                r.total_price = total_tablets * price_per_tablet

            elif t in flat_types:
                r.total_price = r.mrp or 0

            else:
                frappe.msgprint(f"⚠️ Unknown type: {t}. Using fallback pricing.")
                r.total_price = r.mrp or 0

            total_cost += r.total_price

        self.total_price = total_cost


    def calculate_quantity(self):
        dosage_types = {"Injection", "Powder"}
        tablet_type = "Tablet"

        for row in self.medicine:
            t = row.type_of_medicine
            if t in dosage_types:
                total = row.dosage * row.frequency * row.duration
                row.total_tablets = total
                row.total_quantity = total

            elif t == tablet_type:
                total = row.dosage * row.frequency * row.duration
                if row.is_half_tablet:
                    total_tablets = total // 2 if total % 2 == 0 else (total + 1) // 2
                else:
                    total_tablets = total
                row.total_tablets = total_tablets
                if row.total_tablet_in_strip and row.total_tablet_in_strip > 0:
                    row.total_quantity = total_tablets / row.total_tablet_in_strip
                else:
                    row.total_quantity = 0
                    frappe.msgprint(f"⚠️ total_tablet_in_strip is not set or zero for {row.medicine}")

            else:
                # row.total_tablets = 1
                row.total_quantity = 1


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
                "qty": row.total_quantity,
                "rate": row.mrp,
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


    def create_delivery_note(self, si, so):
        print(si.name, so.name)
        dn = frappe.new_doc("Delivery Note")
        dn.customer = self.patient_name
        dn.set_posting_time = 1
        dn.posting_date = self.prescription_date or frappe.utils.nowdate()

        so_details = frappe.get_all(
            "Sales Order Item",
            filters={"parent": so.name},
            fields=["name", "item_code"]
        )

        si_items = frappe.get_all(
            "Sales Invoice Item",
            filters={"parent": si.name},
            fields=["name", "item_code", "qty", "rate", "warehouse"]
        )

        for item in si_items:
            print(item.code)
            # batch_no = get_available_batch(item.item_code, item.warehouse, item.qty)

            # if not batch_no:
            #     frappe.throw(f"No available batch found for item {item.item_code} in warehouse {item.warehouse}")
            for i in so_details:
                if i.item_code == item.item_code:
                    dn.append("items", {
                        "item_code": item.item_code,
                        "qty": item.qty,
                        "rate": item.rate,
                        "warehouse": item.warehouse,
                        "against_sales_invoice": si.name,
                        "against_sales_order": so.name,
                        "so_detail": i.name,
                        "si_detail": item.name,
                        "use_serial_batch_fields":1 or 0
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


