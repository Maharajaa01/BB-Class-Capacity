from frappe.model.document import Document


class ClassCapacitySettings(Document):
	def on_update(self):
		from bb_classcapacity.students import clear_cache

		clear_cache()
