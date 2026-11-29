"""Shared UI formatting and table helpers for HotelFlow controllers."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QBrush, QColor, QFont
from PySide6.QtWidgets import QHeaderView, QTableWidget, QTableWidgetItem

STATUS_COLORS: dict[str, tuple[str, str]] = {
    "Available": ("#DCFCE7", "#166534"),
    "Occupied": ("#DBEAFE", "#1E40AF"),
    "Maintenance": ("#FEF3C7", "#92400E"),
    "Pending": ("#FEF3C7", "#92400E"),
    "Confirmed": ("#DBEAFE", "#1E40AF"),
    "Checked In": ("#DCFCE7", "#166534"),
    "Completed": ("#F1F5F9", "#334155"),
    "Cancelled": ("#FEE2E2", "#991B1B"),
}


def format_tnd(amount: float) -> str:
    """Format a monetary amount in Tunisian Dinars (TND)."""
    return f"{float(amount):,.2f} TND"


def make_status_item(status: str) -> QTableWidgetItem:
    """Create a centered, color-coded table cell for room or reservation status."""
    item = QTableWidgetItem(status)
    item.setTextAlignment(Qt.AlignCenter)
    font = QFont()
    font.setBold(True)
    item.setFont(font)

    bg_hex, fg_hex = STATUS_COLORS.get(status, ("#F1F5F9", "#334155"))
    item.setBackground(QBrush(QColor(bg_hex)))
    item.setForeground(QBrush(QColor(fg_hex)))
    return item


def configure_table(
    table: QTableWidget,
    headers: list[str],
    resize_to_contents_cols: tuple[int, ...] = (),
) -> None:
    """Apply consistent HotelFlow PMS headers, row height, and column sizing."""
    table.setColumnCount(len(headers))
    table.setHorizontalHeaderLabels(headers)
    table.verticalHeader().setVisible(False)
    table.verticalHeader().setDefaultSectionSize(38)
    table.setFocusPolicy(Qt.NoFocus)

    header = table.horizontalHeader()
    header.setSectionResizeMode(QHeaderView.Stretch)
    for col in resize_to_contents_cols:
        header.setSectionResizeMode(col, QHeaderView.ResizeToContents)
