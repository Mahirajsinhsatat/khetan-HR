# Copyright (c) 2024, jignasha and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe import _

class AdditionalPayment(Document):
	def validate(self):
		if self.type == "Advance":
			self.validate_advance_limit()
	
	def validate_advance_limit(self):
		"""
		Validate that an employee can have maximum 2 advance payments per month
		"""
		# Get the first and last day of the posting month
		from frappe.utils import getdate, get_first_day, get_last_day
		
		posting_date = getdate(self.posting_date)
		first_day = get_first_day(posting_date)
		last_day = get_last_day(posting_date)
		
		# Count existing advance payments for this employee in the same month
		filters = {
			"employee": self.employee,
			"type": "Advance",
			"posting_date": ["between", [first_day, last_day]],
			"docstatus": ["!=", 2]  # Exclude cancelled documents
		}
		
		# Exclude current document if it's being updated
		if not self.is_new():
			filters["name"] = ["!=", self.name]
		
		existing_advances = frappe.db.count("Additional Payment", filters)
		
		# Check if limit exceeded
		if existing_advances >= 2:
			month_year = posting_date.strftime("%B %Y")
			frappe.throw(
				_("Employee {0} ({1}) has already been assigned {2} advance payment(s) in {3}. Maximum 2 advances per month are allowed.").format(
					self.employee,
					self.employee_name,
					existing_advances,
					month_year
				),
				title=_("Advance Limit Exceeded")
			)