"""Controller connecting the Rooms view (.ui) with RoomService."""

from __future__ import annotations

import sqlite3
from typing import Callable

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QDoubleSpinBox,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QWidget,
)

from controllers import configure_table, format_tnd, make_status_item
from services.room_service import RoomService


class RoomController:
    """Manages room listing, search, filtering, form editing, and safe deletion."""

    def __init__(
        self,
        view: QWidget,
        room_service: RoomService,
        on_data_changed: Callable[[], None] | None = None,
    ) -> None:
        self.view = view
        self.room_service = room_service
        self.on_data_changed = on_data_changed
        self._editing_room_id: int | None = None

        self.txt_search = self.view.findChild(QLineEdit, "txtRoomSearch")
        self.cmb_type_filter = self.view.findChild(QComboBox, "cmbRoomTypeFilter")
        self.btn_new = self.view.findChild(QPushButton, "btnNewRoom")
        self.btn_delete = self.view.findChild(QPushButton, "btnDeleteRoom")
        self.btn_refresh = self.view.findChild(QPushButton, "btnRefreshRooms")
        self.tbl_rooms = self.view.findChild(QTableWidget, "tblRooms")
        self.lbl_empty = self.view.findChild(QLabel, "lblEmptyRooms")

        self.lbl_form_title = self.view.findChild(QLabel, "lblRoomFormTitle")
        self.txt_room_number = self.view.findChild(QLineEdit, "txtRoomNumber")
        self.cmb_room_type = self.view.findChild(QComboBox, "cmbRoomType")
        self.spn_capacity = self.view.findChild(QSpinBox, "spnRoomCapacity")
        self.spn_price = self.view.findChild(QDoubleSpinBox, "spnRoomPrice")
        self.cmb_status = self.view.findChild(QComboBox, "cmbRoomStatus")
        self.lbl_error = self.view.findChild(QLabel, "lblRoomError")
        self.btn_save = self.view.findChild(QPushButton, "btnSaveRoom")
        self.btn_clear = self.view.findChild(QPushButton, "btnClearRoomForm")

        configure_table(
            self.tbl_rooms,
            ["Room No.", "Type", "Capacity", "Price / Night", "Status", "Created At"],
            resize_to_contents_cols=(0, 2, 4),
        )
        self._connect_signals()
        self.clear_form()
        self.refresh()

    def _connect_signals(self) -> None:
        self.txt_search.textChanged.connect(self.refresh)
        self.cmb_type_filter.currentTextChanged.connect(self.refresh)
        self.btn_new.clicked.connect(self._start_new_room)
        self.btn_refresh.clicked.connect(self.refresh)
        self.btn_delete.clicked.connect(self.delete_selected_room)
        self.btn_save.clicked.connect(self.save_room)
        self.btn_clear.clicked.connect(self.clear_form)
        self.tbl_rooms.itemSelectionChanged.connect(self._on_selection_changed)

    def _set_error(self, message: str = "") -> None:
        has_error = bool(message.strip())
        self.lbl_error.setText(message)
        self.lbl_error.setVisible(has_error)

    def _start_new_room(self) -> None:
        self.clear_form()
        self.txt_room_number.setFocus()

    def clear_form(self) -> None:
        """Reset the room form to creation mode."""
        self._editing_room_id = None
        self.tbl_rooms.clearSelection()
        self.lbl_form_title.setText("Add Room")
        self.btn_save.setText("Save Room")
        self.txt_room_number.clear()
        self.cmb_room_type.setCurrentText("Single")
        self.spn_capacity.setValue(1)
        self.spn_price.setValue(140.00)
        self.cmb_status.setCurrentText("Available")
        self._set_error("")

    def _get_selected_room_id(self) -> int | None:
        selected = self.tbl_rooms.selectionModel().selectedRows()
        if not selected:
            return None
        first_item = self.tbl_rooms.item(selected[0].row(), 0)
        if first_item is None:
            return None
        return first_item.data(Qt.UserRole)

    def _on_selection_changed(self) -> None:
        room_id = self._get_selected_room_id()
        if room_id is None:
            return
        try:
            room = self.room_service.get_room(room_id)
        except (ValueError, sqlite3.Error):
            return

        self._editing_room_id = room.id
        self.lbl_form_title.setText(f"Edit Room {room.room_number}")
        self.btn_save.setText("Update Room")
        self.txt_room_number.setText(room.room_number)
        self.cmb_room_type.setCurrentText(room.room_type)
        self.spn_capacity.setValue(room.capacity)
        self.spn_price.setValue(room.price_per_night)
        self.cmb_status.setCurrentText(room.status)
        self._set_error("")

    def refresh(self) -> None:
        """Reload rooms table using the active search and room-type filters."""
        search_text = self.txt_search.text()
        room_type = self.cmb_type_filter.currentText()

        try:
            rooms = self.room_service.list_rooms(search=search_text, room_type=room_type)
        except (ValueError, sqlite3.Error):
            QMessageBox.warning(
                self.view,
                "Database Error",
                "Unable to load rooms from the database.",
            )
            return

        self.tbl_rooms.blockSignals(True)
        self.tbl_rooms.setRowCount(0)
        has_rows = len(rooms) > 0
        self.tbl_rooms.setVisible(has_rows)
        self.lbl_empty.setVisible(not has_rows)

        for row_idx, room in enumerate(rooms):
            self.tbl_rooms.insertRow(row_idx)
            values = [
                room.room_number,
                room.room_type,
                str(room.capacity),
                format_tnd(room.price_per_night),
            ]
            for col_idx, text in enumerate(values):
                cell = QTableWidgetItem(text)
                if col_idx == 0:
                    cell.setData(Qt.UserRole, room.id)
                if col_idx in (0, 2):
                    cell.setTextAlignment(Qt.AlignCenter)
                elif col_idx == 3:
                    cell.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                self.tbl_rooms.setItem(row_idx, col_idx, cell)

            self.tbl_rooms.setItem(row_idx, 4, make_status_item(room.status))
            self.tbl_rooms.setItem(row_idx, 5, QTableWidgetItem(room.created_at or ""))
        self.tbl_rooms.blockSignals(False)

    def save_room(self) -> None:
        """Validate form fields and create or update the room."""
        self._set_error("")
        room_number = self.txt_room_number.text()
        room_type = self.cmb_room_type.currentText()
        capacity = self.spn_capacity.value()
        price = self.spn_price.value()
        status = self.cmb_status.currentText()

        try:
            if self._editing_room_id is None:
                self.room_service.create_room(
                    room_number=room_number,
                    room_type=room_type,
                    capacity=capacity,
                    price_per_night=price,
                    status=status,
                )
            else:
                self.room_service.update_room(
                    room_id=self._editing_room_id,
                    room_number=room_number,
                    room_type=room_type,
                    capacity=capacity,
                    price_per_night=price,
                    status=status,
                )
        except ValueError as exc:
            self._set_error(str(exc))
            return
        except sqlite3.Error:
            self._set_error("A database error occurred while saving the room.")
            return

        self.clear_form()
        self.refresh()
        if self.on_data_changed is not None:
            self.on_data_changed()

    def delete_selected_room(self) -> None:
        """Confirm and safely delete the selected room if it has no reservations."""
        room_id = self._get_selected_room_id()
        if room_id is None:
            QMessageBox.information(
                self.view,
                "No Room Selected",
                "Please select a room from the table to delete.",
            )
            return

        selected_row = self.tbl_rooms.selectionModel().selectedRows()[0].row()
        room_number = self.tbl_rooms.item(selected_row, 0).text()

        reply = QMessageBox.question(
            self.view,
            "Confirm Room Deletion",
            f"Are you sure you want to delete Room {room_number}?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if reply != QMessageBox.Yes:
            return

        try:
            self.room_service.delete_room(room_id)
        except ValueError as exc:
            QMessageBox.warning(self.view, "Cannot Delete Room", str(exc))
            return
        except sqlite3.Error:
            QMessageBox.warning(
                self.view,
                "Database Error",
                "Unable to delete the selected room due to a database error.",
            )
            return

        self.clear_form()
        self.refresh()
        if self.on_data_changed is not None:
            self.on_data_changed()
