# Copyright (c) 2025, Shivani Sahu and contributors
# For license information, please see license.txt

# import frappe
from frappe.model.document import Document


class PrescribedMedicine(Document):
	def vaidate(self):
		# self.total_tablets = self.dosage * self.frequency * self.duration
		# self.total_price = self.total_tablets * self.price_per_tablet
		pass