"""Controller connecting the Reservations view (.ui) with ReservationService."""

from __future__ import annotations

import sqlite3
from typing import Callable

from PySide6.QtCore import QDate, Qt
from PySide6.QtWidgets import (
    QComboBox,
    QDateEdit,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QFrame,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from controllers import configure_table, format_tnd, make_status_item
from models.reservation import calculate_nights, calculate_total_price
from models.room import Room
from services.guest_service import GuestService
from services.reservation_service import ReservationService
from services.room_service import RoomService


class ReservationController:
    """Manages reservation CRUD, lifecycle actions, pricing preview, and folio details."""

    def __init__(
        self,
        view: QWidget,
        reservation_service: ReservationService,
        room_service: RoomService,
        guest_service: GuestService,
        on_data_changed: Callable[[], None] | None = None,
    ) -> None:
        self.view = view
        self.reservation_service = reservation_service
        self.room_service = room_service
        self.guest_service = guest_service
        self.on_data_changed = on_data_changed

        self._editing_reservation_id: int | None = None
        self._editing_room_id: int | None = None
        self._editing_locked_price: float | None = None
        self._rooms_by_id: dict[int, Room] = {}

        self.txt_search = self.view.findChild(QLineEdit, "txtReservationSearch")
        self.cmb_status_filter = self.view.findChild(
            QComboBox, "cmbReservationStatusFilter"
        )
        self.btn_new = self.view.findChild(QPushButton, "btnNewReservation")
        self.btn_refresh = self.view.findChild(QPushButton, "btnRefreshReservations")

        self.btn_confirm = self.view.findChild(QPushButton, "btnConfirmReservation")
        self.btn_check_in = self.view.findChild(QPushButton, "btnCheckInReservation")
        self.btn_check_out = self.view.findChild(QPushButton, "btnCheckOutReservation")
        self.btn_cancel = self.view.findChild(QPushButton, "btnCancelReservation")
        self.btn_details = self.view.findChild(
            QPushButton, "btnViewReservationDetails"
        )

        self.tbl_reservations = self.view.findChild(QTableWidget, "tblReservations")
        self.lbl_empty = self.view.findChild(QLabel, "lblEmptyReservations")

        self.lbl_form_title = self.view.findChild(QLabel, "lblReservationFormTitle")
        self.cmb_guest = self.view.findChild(QComboBox, "cmbReservationGuest")
        self.cmb_room = self.view.findChild(QComboBox, "cmbReservationRoom")
        self.date_check_in = self.view.findChild(QDateEdit, "dateCheckIn")
        self.date_check_out = self.view.findChild(QDateEdit, "dateCheckOut")
        self.spn_guests = self.view.findChild(QSpinBox, "spnReservationGuests")
        self.cmb_initial_status = self.view.findChild(QComboBox, "cmbInitialStatus")

        self.lbl_rate_preview = self.view.findChild(QLabel, "lblRatePreview")
        self.lbl_nights_preview = self.view.findChild(QLabel, "lblNightsPreview")
        self.lbl_total_preview = self.view.findChild(QLabel, "lblTotalPreview")
        self.lbl_availability = self.view.findChild(QLabel, "lblAvailabilityStatus")
        self.lbl_error = self.view.findChild(QLabel, "lblReservationError")
        self.btn_save = self.view.findChild(QPushButton, "btnSaveReservation")
        self.btn_clear = self.view.findChild(QPushButton, "btnClearReservationForm")

        configure_table(
            self.tbl_reservations,
            [
                "Reference",
                "Guest",
                "Room",
                "Check-In",
                "Check-Out",
                "Nights",
                "Guests",
                "Rate / Night",
                "Total",
                "Status",
            ],
            resize_to_contents_cols=(2, 5, 6, 9),
        )
        self._connect_signals()
        self.refresh()
        self.clear_form()

    def _connect_signals(self) -> None:
        self.txt_search.textChanged.connect(self.refresh_table)
        self.cmb_status_filter.currentTextChanged.connect(self.refresh_table)
        self.btn_new.clicked.connect(self.clear_form)
        self.btn_refresh.clicked.connect(self.refresh)

        self.btn_confirm.clicked.connect(self.confirm_selected)
        self.btn_check_in.clicked.connect(self.check_in_selected)
        self.btn_check_out.clicked.connect(self.check_out_selected)
        self.btn_cancel.clicked.connect(self.cancel_selected)
        self.btn_details.clicked.connect(self.view_selected_details)

        self.tbl_reservations.itemSelectionChanged.connect(self._on_selection_changed)
        self.cmb_room.currentIndexChanged.connect(self._update_pricing_and_availability)
        self.date_check_in.dateChanged.connect(self._update_pricing_and_availability)
        self.date_check_out.dateChanged.connect(self._update_pricing_and_availability)

        self.btn_save.clicked.connect(self.save_reservation)
        self.btn_clear.clicked.connect(self.clear_form)

    def _set_error(self, message: str = "") -> None:
        has_error = bool(message.strip())
        self.lbl_error.setText(message)
        self.lbl_error.setVisible(has_error)

    def _set_availability_badge(self, text: str, available: bool) -> None:
        self.lbl_availability.setText(text)
        self.lbl_availability.setProperty(
            "role", "availabilityOk" if available else "availabilityWarn"
        )
        self.lbl_availability.style().unpolish(self.lbl_availability)
        self.lbl_availability.style().polish(self.lbl_availability)

    def _load_form_options(self) -> None:
        """Refresh Guest and Room dropdown options from SQLite."""
        current_guest_id = self.cmb_guest.currentData()
        current_room_id = self.cmb_room.currentData()

        guests = self.guest_service.list_guests()
        rooms = self.room_service.list_rooms()
        self._rooms_by_id = {room.id: room for room in rooms if room.id is not None}

        self.cmb_guest.blockSignals(True)
        self.cmb_guest.clear()
        for guest in guests:
            label = guest.full_name
            if guest.phone:
                label += f" ({guest.phone})"
            self.cmb_guest.addItem(label, guest.id)
        if current_guest_id is not None:
            idx = self.cmb_guest.findData(current_guest_id)
            if idx >= 0:
                self.cmb_guest.setCurrentIndex(idx)
        self.cmb_guest.blockSignals(False)

        self.cmb_room.blockSignals(True)
        self.cmb_room.clear()
        for room in rooms:
            label = (
                f"Room {room.room_number} — {room.room_type} "
                f"(Max {room.capacity}, {format_tnd(room.price_per_night)}/night)"
            )
            if room.status == "Maintenance":
                label += " [Maintenance]"
            self.cmb_room.addItem(label, room.id)
        if current_room_id is not None:
            idx = self.cmb_room.findData(current_room_id)
            if idx >= 0:
                self.cmb_room.setCurrentIndex(idx)
        self.cmb_room.blockSignals(False)

    def _update_workflow_buttons(self, status: str | None = None) -> None:
        has_selection = status is not None
        self.btn_details.setEnabled(has_selection)
        self.btn_confirm.setEnabled(status == "Pending")
        self.btn_check_in.setEnabled(status == "Confirmed")
        self.btn_check_out.setEnabled(status == "Checked In")
        self.btn_cancel.setEnabled(status in ("Pending", "Confirmed"))

    def clear_form(self) -> None:
        """Reset the reservation form to new-booking mode."""
        self._editing_reservation_id = None
        self._editing_room_id = None
        self._editing_locked_price = None
        self.tbl_reservations.clearSelection()

        self.lbl_form_title.setText("New Reservation")
        self.btn_save.setText("Save Reservation")
        self.btn_save.setEnabled(True)

        self.cmb_guest.setEnabled(True)
        self.cmb_room.setEnabled(True)
        self.date_check_in.setEnabled(True)
        self.date_check_out.setEnabled(True)
        self.spn_guests.setEnabled(True)
        self.cmb_initial_status.setEnabled(True)
        self.cmb_initial_status.setCurrentText("Pending")

        today = QDate.currentDate()
        self.date_check_in.setDate(today)
        self.date_check_out.setDate(today.addDays(1))
        self.spn_guests.setValue(1)

        if self.cmb_guest.count() > 0:
            self.cmb_guest.setCurrentIndex(0)
        if self.cmb_room.count() > 0:
            self.cmb_room.setCurrentIndex(0)

        self._set_error("")
        self._update_workflow_buttons(None)
        self._update_pricing_and_availability()

    def _update_pricing_and_availability(self) -> None:
        room_id = self.cmb_room.currentData()
        if (
            self._editing_reservation_id is not None
            and self._editing_locked_price is not None
            and room_id == self._editing_room_id
        ):
            rate = self._editing_locked_price
        elif room_id in self._rooms_by_id:
            rate = self._rooms_by_id[room_id].price_per_night
        else:
            rate = 0.0

        check_in_str = self.date_check_in.date().toString("yyyy-MM-dd")
        check_out_str = self.date_check_out.date().toString("yyyy-MM-dd")

        self.lbl_rate_preview.setText(format_tnd(rate))
        try:
            nights = calculate_nights(check_in_str, check_out_str)
            total = calculate_total_price(nights, rate)
            self.lbl_nights_preview.setText(str(nights))
            self.lbl_total_preview.setText(format_tnd(total))
        except ValueError:
            self.lbl_nights_preview.setText("Invalid dates")
            self.lbl_total_preview.setText("—")

        if room_id is None:
            self._set_availability_badge("Create or select a room first.", False)
            return

        if not self.btn_save.isEnabled():
            self._set_availability_badge("Closed reservation (read-only).", True)
            return

        is_available, message = self.reservation_service.check_room_availability(
            room_id,
            check_in_str,
            check_out_str,
            exclude_reservation_id=self._editing_reservation_id,
        )
        self._set_availability_badge(message, is_available)

    def _get_selected_reservation_id(self) -> int | None:
        selected = self.tbl_reservations.selectionModel().selectedRows()
        if not selected:
            return None
        first_item = self.tbl_reservations.item(selected[0].row(), 0)
        if first_item is None:
            return None
        return first_item.data(Qt.UserRole)

    def _on_selection_changed(self) -> None:
        reservation_id = self._get_selected_reservation_id()
        if reservation_id is None:
            self._update_workflow_buttons(None)
            return

        try:
            record = self.reservation_service.get_reservation(reservation_id)
        except (ValueError, sqlite3.Error):
            self._update_workflow_buttons(None)
            return

        self._editing_reservation_id = record["id"]
        self._editing_room_id = record["room_id"]
        self._editing_locked_price = float(record["price_per_night"])
        status = record["status"]

        self.lbl_form_title.setText(f"Edit {record['reservation_reference']}")
        self.btn_save.setText("Update Reservation")
        self._set_error("")

        guest_idx = self.cmb_guest.findData(record["guest_id"])
        if guest_idx >= 0:
            self.cmb_guest.setCurrentIndex(guest_idx)

        room_idx = self.cmb_room.findData(record["room_id"])
        if room_idx >= 0:
            self.cmb_room.setCurrentIndex(room_idx)

        self.date_check_in.setDate(
            QDate.fromString(record["check_in_date"], "yyyy-MM-dd")
        )
        self.date_check_out.setDate(
            QDate.fromString(record["check_out_date"], "yyyy-MM-dd")
        )
        self.spn_guests.setValue(int(record["number_of_guests"]))

        self.cmb_initial_status.setEnabled(False)
        if status in ("Pending", "Confirmed"):
            self.cmb_initial_status.setCurrentText(status)

        is_terminal = status in ("Completed", "Cancelled")
        is_checked_in = status == "Checked In"
        self.cmb_guest.setEnabled(not is_terminal and not is_checked_in)
        self.cmb_room.setEnabled(not is_terminal and not is_checked_in)
        self.date_check_in.setEnabled(not is_terminal and not is_checked_in)
        self.date_check_out.setEnabled(not is_terminal)
        self.spn_guests.setEnabled(not is_terminal)
        self.btn_save.setEnabled(not is_terminal)

        self._update_workflow_buttons(status)
        self._update_pricing_and_availability()

    def refresh(self) -> None:
        """Reload room/guest options and the reservations table."""
        try:
            self._load_form_options()
        except (ValueError, sqlite3.Error):
            QMessageBox.warning(
                self.view,
                "Database Error",
                "Unable to load guests or rooms from the database.",
            )
            return
        self.refresh_table()
        self._update_pricing_and_availability()

    def refresh_table(self) -> None:
        """Reload reservations matching search text and status filter."""
        search_text = self.txt_search.text()
        status_filter = self.cmb_status_filter.currentText()

        try:
            reservations = self.reservation_service.list_reservations(
                search=search_text,
                status=status_filter,
            )
        except (ValueError, sqlite3.Error):
            QMessageBox.warning(
                self.view,
                "Database Error",
                "Unable to load reservations from the database.",
            )
            return

        selected_id = self._editing_reservation_id
        self.tbl_reservations.blockSignals(True)
        self.tbl_reservations.setRowCount(0)
        has_rows = len(reservations) > 0
        self.tbl_reservations.setVisible(has_rows)
        self.lbl_empty.setVisible(not has_rows)

        row_to_reselect: int | None = None
        for row_idx, item in enumerate(reservations):
            self.tbl_reservations.insertRow(row_idx)
            values = [
                item["reservation_reference"],
                item["guest_name"],
                item["room_number"],
                item["check_in_date"],
                item["check_out_date"],
                str(item["total_nights"]),
                str(item["number_of_guests"]),
                format_tnd(item["price_per_night"]),
                format_tnd(item["total_price"]),
            ]
            for col_idx, text in enumerate(values):
                cell = QTableWidgetItem(str(text))
                if col_idx == 0:
                    cell.setData(Qt.UserRole, item["id"])
                if col_idx in (2, 3, 4, 5, 6):
                    cell.setTextAlignment(Qt.AlignCenter)
                elif col_idx in (7, 8):
                    cell.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                self.tbl_reservations.setItem(row_idx, col_idx, cell)

            self.tbl_reservations.setItem(
                row_idx, 9, make_status_item(str(item["status"]))
            )
            if selected_id is not None and item["id"] == selected_id:
                row_to_reselect = row_idx
        self.tbl_reservations.blockSignals(False)

        if row_to_reselect is not None:
            self.tbl_reservations.selectRow(row_to_reselect)
        else:
            self._update_workflow_buttons(None)

    def save_reservation(self) -> None:
        """Create or update a reservation after validation."""
        self._set_error("")
        guest_id = self.cmb_guest.currentData()
        room_id = self.cmb_room.currentData()

        if guest_id is None:
            self._set_error("Please create or select a guest first.")
            return
        if room_id is None:
            self._set_error("Please create or select a room first.")
            return

        check_in_date = self.date_check_in.date().toString("yyyy-MM-dd")
        check_out_date = self.date_check_out.date().toString("yyyy-MM-dd")
        number_of_guests = self.spn_guests.value()
        initial_status = self.cmb_initial_status.currentText()

        try:
            if self._editing_reservation_id is None:
                self.reservation_service.create_reservation(
                    guest_id=guest_id,
                    room_id=room_id,
                    check_in_date=check_in_date,
                    check_out_date=check_out_date,
                    number_of_guests=number_of_guests,
                    status=initial_status,
                )
            else:
                self.reservation_service.update_reservation(
                    reservation_id=self._editing_reservation_id,
                    guest_id=guest_id,
                    room_id=room_id,
                    check_in_date=check_in_date,
                    check_out_date=check_out_date,
                    number_of_guests=number_of_guests,
                )
        except ValueError as exc:
            self._set_error(str(exc))
            return
        except sqlite3.Error:
            self._set_error("A database error occurred while saving the reservation.")
            return

        self.clear_form()
        self.refresh()
        if self.on_data_changed is not None:
            self.on_data_changed()

    def _run_status_action(
        self,
        action: Callable[[int], object],
        *,
        confirm_title: str | None = None,
        confirm_message: str | None = None,
    ) -> None:
        reservation_id = self._get_selected_reservation_id()
        if reservation_id is None:
            QMessageBox.information(
                self.view,
                "No Reservation Selected",
                "Please select a reservation from the table first.",
            )
            return

        if confirm_title and confirm_message:
            reply = QMessageBox.question(
                self.view,
                confirm_title,
                confirm_message,
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No,
            )
            if reply != QMessageBox.Yes:
                return

        try:
            action(reservation_id)
        except ValueError as exc:
            QMessageBox.warning(self.view, "Action Not Allowed", str(exc))
            return
        except sqlite3.Error:
            QMessageBox.warning(
                self.view,
                "Database Error",
                "Unable to update the reservation status due to a database error.",
            )
            return

        self.refresh()
        self._on_selection_changed()
        if self.on_data_changed is not None:
            self.on_data_changed()

    def confirm_selected(self) -> None:
        """Confirm the selected Pending reservation."""
        self._run_status_action(self.reservation_service.confirm_reservation)

    def check_in_selected(self) -> None:
        """Check in the selected Confirmed reservation."""
        self._run_status_action(self.reservation_service.check_in_reservation)

    def check_out_selected(self) -> None:
        """Check out the selected Checked In reservation."""
        self._run_status_action(self.reservation_service.check_out_reservation)

    def cancel_selected(self) -> None:
        """Ask confirmation and cancel the selected reservation."""
        reservation_id = self._get_selected_reservation_id()
        if reservation_id is None:
            QMessageBox.information(
                self.view,
                "No Reservation Selected",
                "Please select a reservation from the table first.",
            )
            return
        ref = self.tbl_reservations.item(
            self.tbl_reservations.selectionModel().selectedRows()[0].row(), 0
        ).text()
        self._run_status_action(
            self.reservation_service.cancel_reservation,
            confirm_title="Confirm Cancellation",
            confirm_message=f"Cancel reservation {ref}? The room will become available for these dates.",
        )

    def view_selected_details(self) -> None:
        """Display a structured reservation folio dialog."""
        reservation_id = self._get_selected_reservation_id()
        if reservation_id is None:
            QMessageBox.information(
                self.view,
                "No Reservation Selected",
                "Please select a reservation from the table to view details.",
            )
            return

        try:
            details = self.reservation_service.get_reservation(reservation_id)
        except (ValueError, sqlite3.Error):
            QMessageBox.warning(
                self.view,
                "Error",
                "Unable to load reservation details.",
            )
            return

        dialog = QDialog(self.view)
        dialog.setWindowTitle(f"Reservation Folio — {details['reservation_reference']}")
        dialog.setMinimumWidth(440)

        root = QVBoxLayout(dialog)
        root.setContentsMargins(20, 20, 20, 18)
        root.setSpacing(14)

        title = QLabel(f"Reservation {details['reservation_reference']}")
        title.setProperty("role", "sectionTitle")
        root.addWidget(title)

        card = QFrame()
        card.setProperty("card", "panel")
        form = QFormLayout(card)
        form.setVerticalSpacing(8)
        rows = [
            ("Status", details["status"]),
            ("Guest", details["guest_name"]),
            ("Phone", details["guest_phone"] or "—"),
            ("Email", details["guest_email"] or "—"),
            ("Identity No.", details["guest_identity_number"] or "—"),
            (
                "Room",
                f"Room {details['room_number']} ({details['room_type']}, "
                f"Capacity: {details['room_capacity']})",
            ),
            ("Check-In", details["check_in_date"]),
            ("Check-Out", details["check_out_date"]),
            ("Guests", str(details["number_of_guests"])),
            ("Booked Rate / Night", format_tnd(details["price_per_night"])),
            ("Total Nights", str(details["total_nights"])),
            ("Total Price", format_tnd(details["total_price"])),
            ("Created At", details["created_at"]),
        ]
        for label_text, value_text in rows:
            lbl = QLabel(label_text)
            lbl.setProperty("role", "muted")
            val = QLabel(str(value_text))
            val.setTextInteractionFlags(Qt.TextSelectableByMouse)
            if label_text in ("Total Price", "Status"):
                val.setProperty("role", "summaryTotal")
            form.addRow(lbl, val)
        root.addWidget(card)

        buttons = QDialogButtonBox(QDialogButtonBox.Close)
        buttons.rejected.connect(dialog.close)
        root.addWidget(buttons)
        dialog.exec()
