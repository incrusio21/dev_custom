# Copyright (c) 2026, incrucio21 and contributors
# License: MIT. See LICENSE

import frappe
from frappe import qb
from frappe.utils import create_batch

from erpnext.setup.doctype.transaction_deletion_record.transaction_deletion_record import TransactionDeletionRecord

TABLE_FIELDTYPES = ("Table", "Table MultiSelect")

# ERPNext mengirim reference_doc_names per 5000 dokumen. Klausa IN sebesar itu ke
# tabel besar (Communication / File) bisa macet, jadi dipecah lagi per batch kecil.
# Filter per dokumen TETAP dipakai, supaya data company lain tidak ikut terhapus.
REF_BATCH_SIZE = 500


class DevTransactionDeletionRecord(TransactionDeletionRecord):
    def delete_communications(self, doctype, reference_doc_names):
        for names in create_batch(reference_doc_names or [], REF_BATCH_SIZE):
            communication_names = frappe.get_all(
                "Communication",
                filters={"reference_doctype": doctype, "reference_name": ["in", names]},
                pluck="name",
            )

            for batch in create_batch(communication_names, REF_BATCH_SIZE):
                frappe.delete_doc("Communication", batch, ignore_permissions=True)

    def unlink_attachments(self, doctype, reference_doc_names):
        file = qb.DocType("File")

        for names in create_batch(reference_doc_names or [], REF_BATCH_SIZE):
            # langsung UPDATE ... WHERE, tanpa SELECT nama file terlebih dahulu
            (
                qb.update(file)
                .set(file.attached_to_doctype, None)
                .set(file.attached_to_name, None)
                .where((file.attached_to_doctype == doctype) & (file.attached_to_name.isin(names)))
            ).run()

    def delete_child_tables(self, doctype, reference_doc_names):
        if not reference_doc_names:
            return

        child_tables = frappe.get_all(
            "DocField",
            filters={"fieldtype": ["in", TABLE_FIELDTYPES], "parent": doctype},
            pluck="options",
        )

        child_tables_custom = frappe.get_all(
            "Custom Field",
            filters={"fieldtype": ["in", TABLE_FIELDTYPES], "dt": doctype},
            pluck="options",
        )

        tables = set(filter(None, child_tables + child_tables_custom))
        for names in create_batch(reference_doc_names, REF_BATCH_SIZE):
            for table in tables:
                frappe.db.delete(table, {"parent": ["in", names]})
