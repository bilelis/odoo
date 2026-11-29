"""Controller connecting the Guests view (.ui) with GuestService."""

from __future__ import annotations

import sqlite3
from typing import Callable

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QWidget,
)

from controllers import configure_table, format_tnd, make_status_item
from services.guest_service import GuestService


class GuestController:
    """Manages guest directory, editing, search, and reservation history."""

    def __init__(
        self,
        view: QWidget,
        guest_service: GuestService,
        on_data_changed: Callable[[], None] | None = None,
    ) -> None:
        self.view = view
        self.guest_service = guest_service
        self.on_data_changed = on_data_changed
        self._editing_guest_id: int | None = None

        self.txt_search = self.view.findChild(QLineEdit, "txtGuestSearch")
        self.btn_new = self.view.findChild(QPushButton, "btnNewGuest")
        self.btn_refresh = self.view.findChild(QPushButton, "btnRefreshGuests")
        self.tbl_guests = self.view.findChild(QTableWidget, "tblGuests")
        self.lbl_empty_guests = self.view.findChild(QLabel, "lblEmptyGuests")

        self.lbl_form_title = self.view.findChild(QLabel, "lblGuestFormTitle")
        self.txt_name = self.view.findChild(QLineEdit, "txtGuestName")
        self.txt_email = self.view.findChild(QLineEdit, "txtGuestEmail")
        self.txt_phone = self.view.findChild(QLineEdit, "txtGuestPhone")
        self.txt_identity = self.view.findChild(QLineEdit, "txtGuestIdentity")
        self.lbl_error = self.view.findChild(QLabel, "lblGuestError")
        self.btn_save = self.view.findChild(QPushButton, "btnSaveGuest")
        self.btn_clear = self.view.findChild(QPushButton, "btnClearGuestForm")

        self.lbl_details_summary = self.view.findChild(QLabel, "lblGuestDetailsSummary")
        self.tbl_history = self.view.findChild(QTableWidget, "tblGuestHistory")
        self.lbl_empty_history = self.view.findChild(QLabel, "lblEmptyHistory")

        configure_table(
            self.tbl_guests,
            ["Full Name", "Email", "Phone", "Identity No.", "Created At"],
        )
        configure_table(
            self.tbl_history,
            ["Ref", "Room", "Check-In", "Check-Out", "Total", "Status"],
            resize_to_contents_cols=(1, 5),
        )
        self._connect_signals()
        self.clear_form()
        self.refresh()

    def _connect_signals(self) -> None:
        self.txt_search.textChanged.connect(self.refresh)
        self.btn_new.clicked.connect(self._start_new_guest)
        self.btn_refresh.clicked.connect(self.refresh)
        self.btn_save.clicked.connect(self.save_guest)
        self.btn_clear.clicked.connect(self.clear_form)
        self.tbl_guests.itemSelectionChanged.connect(self._on_selection_changed)

    def _set_error(self, message: str = "") -> None:
        has_error = bool(message.strip())
        self.lbl_error.setText(message)
        self.lbl_error.setVisible(has_error)

    def _start_new_guest(self) -> None:
        self.clear_form()
        self.txt_name.setFocus()

    def clear_form(self) -> None:
        """Reset the guest form and history panel."""
        self._editing_guest_id = None
        self.tbl_guests.clearSelection()
        self.lbl_form_title.setText("Add Guest")
        self.btn_save.setText("Save Guest")
        self.txt_name.clear()
        self.txt_email.clear()
        self.txt_phone.clear()
        self.txt_identity.clear()
        self._set_error("")

        self.lbl_details_summary.setText(
            "Select a guest from the table to inspect details and booking history."
        )
        self.tbl_history.setRowCount(0)
        self.tbl_history.setVisible(False)
        self.lbl_empty_history.setVisible(True)

    def _get_selected_guest_id(self) -> int | None:
        selected = self.tbl_guests.selectionModel().selectedRows()
        if not selected:
            return None
        first_item = self.tbl_guests.item(selected[0].row(), 0)
        if first_item is None:
            return None
        return first_item.data(Qt.UserRole)

    def _on_selection_changed(self) -> None:
        guest_id = self._get_selected_guest_id()
        if guest_id is None:
            return

        try:
            guest = self.guest_service.get_guest(guest_id)
            history = self.guest_service.get_guest_reservation_history(guest_id)
        except (ValueError, sqlite3.Error):
            return

        self._editing_guest_id = guest.id
        self.lbl_form_title.setText(f"Edit Guest: {guest.full_name}")
        self.btn_save.setText("Update Guest")
        self.txt_name.setText(guest.full_name)
        self.txt_email.setText(guest.email or "")
        self.txt_phone.setText(guest.phone or "")
        self.txt_identity.setText(guest.identity_number or "")
        self._set_error("")

        self.lbl_details_summary.setText(
            f"{guest.full_name}  |  Phone: {guest.phone or '—'}  |  "
            f"Email: {guest.email or '—'}  |  ID: {guest.identity_number or '—'}"
        )

        self.tbl_history.setRowCount(0)
        has_history = len(history) > 0
        self.tbl_history.setVisible(has_history)
        self.lbl_empty_history.setVisible(not has_history)

        for row_idx, item in enumerate(history):
            self.tbl_history.insertRow(row_idx)
            values = [
                item["reservation_reference"],
                item["room_number"],
                item["check_in_date"],
                item["check_out_date"],
                format_tnd(item["total_price"]),
            ]
            for col_idx, text in enumerate(values):
                cell = QTableWidgetItem(str(text))
                if col_idx in (1, 2, 3):
                    cell.setTextAlignment(Qt.AlignCenter)
                elif col_idx == 4:
                    cell.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                self.tbl_history.setItem(row_idx, col_idx, cell)
            self.tbl_history.setItem(row_idx, 5, make_status_item(str(item["status"])))

    def refresh(self) -> None:
        """Reload guests table matching the current search input."""
        search_text = self.txt_search.text()
        try:
            guests = self.guest_service.list_guests(search=search_text)
        except (ValueError, sqlite3.Error):
            QMessageBox.warning(
                self.view,
                "Database Error",
                "Unable to load guests from the database.",
            )
            return

        selected_id = self._editing_guest_id
        self.tbl_guests.blockSignals(True)
        self.tbl_guests.setRowCount(0)
        has_rows = len(guests) > 0
        self.tbl_guests.setVisible(has_rows)
        self.lbl_empty_guests.setVisible(not has_rows)

        row_to_reselect: int | None = None
        for row_idx, guest in enumerate(guests):
            self.tbl_guests.insertRow(row_idx)
            values = [
                guest.full_name,
                guest.email or "—",
                guest.phone or "—",
                guest.identity_number or "—",
                guest.created_at or "",
            ]
            for col_idx, text in enumerate(values):
                cell = QTableWidgetItem(text)
                if col_idx == 0:
                    cell.setData(Qt.UserRole, guest.id)
                self.tbl_guests.setItem(row_idx, col_idx, cell)
            if selected_id is not None and guest.id == selected_id:
                row_to_reselect = row_idx
        self.tbl_guests.blockSignals(False)

        if row_to_reselect is not None:
            self.tbl_guests.selectRow(row_to_reselect)

    def save_guest(self) -> None:
        """Validate form fields and create or update the guest."""
        self._set_error("")
        full_name = self.txt_name.text()
        email = self.txt_email.text()
        phone = self.txt_phone.text()
        identity = self.txt_identity.text()

        try:
            if self._editing_guest_id is None:
                self.guest_service.create_guest(
                    full_name=full_name,
                    email=email,
                    phone=phone,
                    identity_number=identity,
                )
            else:
                self.guest_service.update_guest(
                    guest_id=self._editing_guest_id,
                    full_name=full_name,
                    email=email,
                    phone=phone,
                    identity_number=identity,
                )
        except ValueError as exc:
            self._set_error(str(exc))
            return
        except sqlite3.Error:
            self._set_error("A database error occurred while saving the guest.")
            return

        self.clear_form()
        self.refresh()
        if self.on_data_changed is not None:
            self.on_data_changed()
