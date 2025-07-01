# Copyright (c) 2025, Shivani Sahu and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class Medicine(Document):
    def validate(self):
        price_doc = frappe.db.get_value(
            "Item Price",
            {
                "item_code": self.medicine_code,
                "price_list": "Standard Selling"
            },
            "price_list_rate"
        )

        if price_doc:
            self.mrp = price_doc
        else:
            frappe.msgprint(f"No price found in 'Standard Selling' for item {self.medicine_code}")


        warehouse = frappe.db.get_value(
            "Bin",
            {"item_code": self.medicine_code, "actual_qty": [">", 0]},
            "warehouse"
        )
        if warehouse:
            self.source_warehouse = warehouse
        else:
            frappe.msgprint(f"No available quantity found in any warehouse for item {self.medicine_code}")

        
        if self.mrp and self.total_tablet_in_strip:
            try:
                self.price_per_tablet = self.mrp / self.total_tablet_in_strip
            except:
                frappe.throw("Total tablets in strip cannot be zero.")
        else:
            self.price_per_tablet = 0