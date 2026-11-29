"""Controller connecting the Dashboard view (.ui) with DashboardService."""

from __future__ import annotations

import sqlite3

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QLabel,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QWidget,
)

from controllers import configure_table, make_status_item
from services.dashboard_service import DashboardService


class DashboardController:
    """Manages Dashboard KPI cards and today's check-in/check-out table."""

    def __init__(self, view: QWidget, dashboard_service: DashboardService) -> None:
        self.view = view
        self.dashboard_service = dashboard_service

        self.lbl_total_rooms = self.view.findChild(QLabel, "lblTotalRooms")
        self.lbl_available_rooms = self.view.findChild(QLabel, "lblAvailableRooms")
        self.lbl_occupied_rooms = self.view.findChild(QLabel, "lblOccupiedRooms")
        self.lbl_total_reservations = self.view.findChild(
            QLabel, "lblTotalReservations"
        )
        self.lbl_today_check_ins = self.view.findChild(QLabel, "lblTodayCheckIns")
        self.lbl_today_check_outs = self.view.findChild(QLabel, "lblTodayCheckOuts")

        self.btn_refresh = self.view.findChild(QPushButton, "btnRefreshDashboard")
        self.tbl_today = self.view.findChild(QTableWidget, "tblTodayActivity")
        self.lbl_empty_today = self.view.findChild(QLabel, "lblEmptyToday")

        configure_table(
            self.tbl_today,
            ["Reference", "Guest", "Room", "Activity", "Check-In", "Check-Out", "Status"],
            resize_to_contents_cols=(2, 6),
        )
        self.btn_refresh.clicked.connect(self.refresh)
        self.refresh()

    def refresh(self) -> None:
        """Reload all KPI counters and today's activity list from SQLite."""
        try:
            kpis = self.dashboard_service.get_kpis()
            activity = self.dashboard_service.get_today_activity()
        except (ValueError, sqlite3.Error):
            QMessageBox.warning(
                self.view,
                "Database Error",
                "Unable to load dashboard metrics from the database.",
            )
            return

        self.lbl_total_rooms.setText(str(kpis["total_rooms"]))
        self.lbl_available_rooms.setText(str(kpis["available_rooms"]))
        self.lbl_occupied_rooms.setText(str(kpis["occupied_rooms"]))
        self.lbl_total_reservations.setText(str(kpis["total_reservations"]))
        self.lbl_today_check_ins.setText(str(kpis["today_check_ins"]))
        self.lbl_today_check_outs.setText(str(kpis["today_check_outs"]))

        self.tbl_today.setRowCount(0)
        has_rows = len(activity) > 0
        self.tbl_today.setVisible(has_rows)
        self.lbl_empty_today.setVisible(not has_rows)

        for row_idx, item in enumerate(activity):
            self.tbl_today.insertRow(row_idx)
            values = [
                item["reservation_reference"],
                item["guest_name"],
                item["room_number"],
                item["activity_type"],
                item["check_in_date"],
                item["check_out_date"],
            ]
            for col_idx, text in enumerate(values):
                cell = QTableWidgetItem(str(text))
                if col_idx in (2, 4, 5):
                    cell.setTextAlignment(Qt.AlignCenter)
                self.tbl_today.setItem(row_idx, col_idx, cell)
            self.tbl_today.setItem(row_idx, 6, make_status_item(str(item["status"])))
