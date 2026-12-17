# Copyright (c) 2026, incrucio21 and contributors
# License: MIT. See LICENSE

import frappe 
from frappe import qb
from frappe.utils import create_batch

from erpnext.setup.doctype.transaction_deletion_record.transaction_deletion_record import TransactionDeletionRecord

class DevTransactionDeletionRecord(TransactionDeletionRecord):
    def delete_communications(self, doctype, reference_doc_names):
        communications = frappe.get_all(
            "Communication",
            filters={"reference_doctype": doctype},
        )
        communication_names = [c.name for c in communications]

        if not communication_names:
            return

        for batch in create_batch(communication_names, self.batch_size):
            frappe.delete_doc("Communication", batch, ignore_permissions=True)

    def unlink_attachments(self, doctype, reference_doc_names):
            files = frappe.get_all(
                "File",
                filters={"attached_to_doctype": doctype},
            )
            file_names = [c.name for c in files]
    
            if not file_names:
                return
    
            file = qb.DocType("File")
    
            for batch in create_batch(file_names, self.batch_size):
                qb.update(file).set(file.attached_to_doctype, None).set(file.attached_to_name, None).where(
                    file.name.isin(batch)
                ).run()

    def delete_child_tables(self, doctype, reference_doc_names):
        child_tables = frappe.get_all(
            "DocField", filters={"fieldtype": "Table", "parent": doctype}, pluck="options"
        )

        child_tables_custom = frappe.get_all(
            "Custom Field", filters={"fieldtype": "Table", "dt": doctype}, pluck="options"
        )

        for table in child_tables + child_tables_custom:
            frappe.db.delete(table, {"parent": ["in", reference_doc_names]})