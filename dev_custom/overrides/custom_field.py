# Copyright (c) 2025, incrucio21 and contributors
# License: MIT. See LICENSE

import frappe
from frappe import _
from  frappe.custom.doctype.custom_field.custom_field import CustomField
from frappe.utils import cstr, random_string

class CustomField(CustomField):
    
    def set_fieldname(self):
        restricted = (
            "name",
            "parent",
            "creation",
            "modified",
            "modified_by",
            "parentfield",
            "parenttype",
            "file_list",
            "flags",
            "docstatus",
        )
        if not self.fieldname:
            label = self.label
            if not label:
                if self.fieldtype in ["Section Break", "Column Break", "Tab Break"]:
                    label = self.fieldtype + "_" + str(random_string(5))
                else:
                    frappe.throw(_("Label is mandatory"))

            # remove special characters from fieldname
            self.fieldname = "".join(
                [c for c in cstr(label).replace(" ", "_") if c.isdigit() or c.isalpha() or c == "_"]
            )
            self.fieldname = f"{self.fieldname}"

        # fieldnames should be lowercase
        self.fieldname = self.fieldname.lower()

        if self.fieldname in restricted:
            self.fieldname = self.fieldname + "1"

    def validate(self):
        super().validate()
        from dev_custom.modules.utils import export_customizations
        default_module = frappe.db.get_single_value("Developer Setting","default_module")
        if self.module:
            export_customizations(self.module, self.dt, 1, 1, 1)
        if default_module:
            export_customizations(default_module, self.dt, 1, 1, 1)



def export_custom(doc,method):
    from dev_custom.modules.utils import export_customizations
    export_customizations(doc.module, doc.dt, 1, 1, 1)