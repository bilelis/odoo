"""Main desktop entry point for the HotelFlow Reservation Management System."""

from __future__ import annotations

from datetime import date
from pathlib import Path
import sys

from PySide6.QtCore import QFile, QIODevice, Qt
from PySide6.QtGui import QFont
from PySide6.QtUiTools import QUiLoader
from PySide6.QtWidgets import (
    QApplication,
    QButtonGroup,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from controllers.dashboard_controller import DashboardController
from controllers.guest_controller import GuestController
from controllers.reservation_controller import ReservationController
from controllers.room_controller import RoomController
from database.connection import initialize_database
from services.dashboard_service import DashboardService
from services.guest_service import GuestService
from services.reservation_service import ReservationService
from services.room_service import RoomService

BASE_DIR = Path(__file__).resolve().parent
VIEWS_DIR = BASE_DIR / "views"

APP_STYLESHEET = """
QMainWindow, QWidget {
    background-color: #F8FAFC;
    color: #0F172A;
    font-family: "Segoe UI", Arial, sans-serif;
    font-size: 13px;
}

QFrame#sidebar {
    background-color: #162B4D;
    border-right: 1px solid #0F172A;
}

QLabel#brandTitle {
    color: #FFFFFF;
    font-size: 20px;
    font-weight: 700;
    letter-spacing: 0.3px;
    background: transparent;
}

QLabel#brandSubtitle {
    color: #93C5FD;
    font-size: 11px;
    font-weight: 500;
    background: transparent;
}

QLabel#sidebarFooter {
    color: #94A3B8;
    font-size: 11px;
    background: transparent;
}

QPushButton[nav="true"] {
    background-color: transparent;
    color: #CBD5E1;
    border: none;
    border-radius: 6px;
    padding: 10px 14px;
    text-align: left;
    font-size: 13px;
    font-weight: 500;
}

QPushButton[nav="true"]:hover {
    background-color: #1E3A66;
    color: #FFFFFF;
}

QPushButton[nav="true"]:checked {
    background-color: #2563EB;
    color: #FFFFFF;
    font-weight: 600;
}

QFrame#topHeader {
    background-color: #FFFFFF;
    border-bottom: 1px solid #E2E8F0;
}

QLabel#headerPageTitle {
    font-size: 18px;
    font-weight: 600;
    color: #0F172A;
    background: transparent;
}

QLabel#headerDateLabel {
    color: #475569;
    font-size: 12px;
    font-weight: 500;
    background: transparent;
}

QFrame[card="panel"] {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 10px;
    padding: 16px;
}

QFrame[card="kpi"] {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-top: 3px solid #162B4D;
    border-radius: 10px;
    padding: 16px;
}

QFrame#cardAvailableRooms, QFrame#cardTodayCheckOuts {
    border-top: 3px solid #15803D;
}

QFrame#cardOccupiedRooms {
    border-top: 3px solid #2563EB;
}

QFrame#cardTodayCheckIns {
    border-top: 3px solid #D97706;
}

QFrame[card="summary"] {
    background-color: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 6px;
    padding: 10px;
}

QLabel[role="sectionTitle"] {
    font-size: 15px;
    font-weight: 600;
    color: #0F172A;
    background: transparent;
}

QLabel[role="muted"] {
    color: #64748B;
    font-size: 12px;
    background: transparent;
}

QLabel[role="kpiTitle"] {
    color: #64748B;
    font-size: 12px;
    font-weight: 600;
    background: transparent;
}

QLabel[role="kpiValue"] {
    color: #0F172A;
    font-size: 26px;
    font-weight: 700;
    background: transparent;
}

QLabel[role="kpiValueSuccess"] {
    color: #15803D;
    font-size: 26px;
    font-weight: 700;
    background: transparent;
}

QLabel[role="kpiValueAccent"] {
    color: #1D4ED8;
    font-size: 26px;
    font-weight: 700;
    background: transparent;
}

QLabel[role="summaryTotal"] {
    font-size: 14px;
    font-weight: 700;
    color: #0F172A;
    background: transparent;
}

QLabel[role="emptyState"] {
    color: #64748B;
    font-size: 13px;
    padding: 24px;
    background-color: #F8FAFC;
    border: 1px dashed #CBD5E1;
    border-radius: 6px;
}

QLabel[role="errorBanner"] {
    color: #B91C1C;
    background-color: #FEF2F2;
    border: 1px solid #FECACA;
    border-radius: 6px;
    padding: 8px 10px;
    font-size: 12px;
}

QLabel[role="availabilityOk"] {
    color: #166534;
    background-color: #DCFCE7;
    border: 1px solid #BBF7D0;
    border-radius: 6px;
    padding: 7px 10px;
    font-size: 12px;
    font-weight: 500;
}

QLabel[role="availabilityWarn"] {
    color: #991B1B;
    background-color: #FEE2E2;
    border: 1px solid #FECACA;
    border-radius: 6px;
    padding: 7px 10px;
    font-size: 12px;
    font-weight: 500;
}

QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox, QDateEdit {
    background-color: #FFFFFF;
    border: 1px solid #CBD5E1;
    border-radius: 6px;
    padding: 6px 10px;
    min-height: 20px;
    color: #0F172A;
}

QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus, QDateEdit:focus {
    border: 1px solid #2563EB;
}

QLineEdit:disabled, QComboBox:disabled, QSpinBox:disabled, QDateEdit:disabled {
    background-color: #F1F5F9;
    color: #64748B;
}

QPushButton {
    background-color: #FFFFFF;
    color: #1E293B;
    border: 1px solid #CBD5E1;
    border-radius: 6px;
    padding: 7px 14px;
    font-weight: 500;
}

QPushButton:hover {
    background-color: #F1F5F9;
}

QPushButton:disabled {
    background-color: #F8FAFC;
    color: #94A3B8;
    border-color: #E2E8F0;
}

QPushButton[variant="primary"] {
    background-color: #1E3A5F;
    color: #FFFFFF;
    border: 1px solid #1E3A5F;
    font-weight: 600;
}

QPushButton[variant="primary"]:hover {
    background-color: #2B4C7E;
}

QPushButton[variant="primary"]:disabled {
    background-color: #94A3B8;
    border-color: #94A3B8;
    color: #F8FAFC;
}

QPushButton[variant="danger"] {
    background-color: #FFFFFF;
    color: #DC2626;
    border: 1px solid #FCA5A5;
}

QPushButton[variant="danger"]:hover {
    background-color: #FEF2F2;
}

QPushButton[variant="danger"]:disabled {
    color: #94A3B8;
    border-color: #E2E8F0;
}

QTableWidget {
    background-color: #FFFFFF;
    alternate-background-color: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 6px;
    gridline-color: #E2E8F0;
    selection-background-color: #DBEAFE;
    selection-color: #0F172A;
}

QTableWidget::item {
    padding: 6px 10px;
}

QHeaderView::section {
    background-color: #F1F5F9;
    color: #334155;
    padding: 8px 10px;
    border: none;
    border-bottom: 1px solid #E2E8F0;
    font-weight: 600;
    font-size: 12px;
}
"""


def load_ui(ui_path: Path) -> QWidget:
    """Load a Qt Designer .ui XML file into a QWidget."""
    if not ui_path.is_file():
        raise FileNotFoundError(f"UI file not found: {ui_path}")

    loader = QUiLoader()
    ui_file = QFile(str(ui_path))
    if not ui_file.open(QIODevice.ReadOnly):
        raise OSError(f"Unable to open UI file: {ui_path}")
    try:
        widget = loader.load(ui_file)
    finally:
        ui_file.close()

    if widget is None:
        raise RuntimeError(f"QUiLoader failed to load: {ui_path}")
    return widget


class HotelFlowMainWindow(QMainWindow):
    """Main application window with sidebar navigation and stacked pages."""

    def __init__(self, db_path: Path | str | None = None) -> None:
        super().__init__()
        self.db_path = db_path
        self.setWindowTitle("Conglmen Hotel — HotelFlow Reception PMS")
        self.resize(1240, 760)
        self.setMinimumSize(1080, 680)

        self.dashboard_service = DashboardService(db_path=self.db_path)
        self.room_service = RoomService(db_path=self.db_path)
        self.guest_service = GuestService(db_path=self.db_path)
        self.reservation_service = ReservationService(db_path=self.db_path)

        self._build_layout()
        self._load_pages()
        self._switch_page(0, "Dashboard")

    def _build_layout(self) -> None:
        central = QWidget()
        root_layout = QHBoxLayout(central)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # Sidebar
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(215)
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(16, 22, 16, 18)
        sidebar_layout.setSpacing(6)

        brand_title = QLabel("Conglmen Hotel")
        brand_title.setObjectName("brandTitle")
        brand_subtitle = QLabel("HotelFlow Reception PMS")
        brand_subtitle.setObjectName("brandSubtitle")
        sidebar_layout.addWidget(brand_title)
        sidebar_layout.addWidget(brand_subtitle)
        sidebar_layout.addSpacing(22)

        self.nav_group = QButtonGroup(self)
        self.nav_group.setExclusive(True)
        self.nav_buttons: list[tuple[str, QPushButton]] = []

        pages = ["Dashboard", "Reservations", "Rooms", "Guests"]
        for idx, title in enumerate(pages):
            btn = QPushButton(title)
            btn.setProperty("nav", "true")
            btn.setCheckable(True)
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(lambda checked=False, i=idx, t=title: self._switch_page(i, t))
            self.nav_group.addButton(btn, idx)
            sidebar_layout.addWidget(btn)
            self.nav_buttons.append((title, btn))

        sidebar_layout.addStretch(1)
        footer = QLabel("Currency: TND\nLocal SQLite Database")
        footer.setObjectName("sidebarFooter")
        sidebar_layout.addWidget(footer)

        # Main Content Area
        content_container = QWidget()
        content_layout = QVBoxLayout(content_container)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        header = QFrame()
        header.setObjectName("topHeader")
        header.setFixedHeight(58)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(24, 0, 24, 0)

        self.lbl_page_title = QLabel("Dashboard")
        self.lbl_page_title.setObjectName("headerPageTitle")
        self.lbl_header_date = QLabel(
            f"Today: {date.today().isoformat()}  |  Currency: TND"
        )
        self.lbl_header_date.setObjectName("headerDateLabel")

        header_layout.addWidget(self.lbl_page_title)
        header_layout.addStretch(1)
        header_layout.addWidget(self.lbl_header_date)

        self.stacked_pages = QStackedWidget()

        content_layout.addWidget(header)
        content_layout.addWidget(self.stacked_pages)

        root_layout.addWidget(sidebar)
        root_layout.addWidget(content_container, 1)
        self.setCentralWidget(central)

    def _load_pages(self) -> None:
        dashboard_view = load_ui(VIEWS_DIR / "dashboard.ui")
        reservations_view = load_ui(VIEWS_DIR / "reservations.ui")
        rooms_view = load_ui(VIEWS_DIR / "rooms.ui")
        guests_view = load_ui(VIEWS_DIR / "guests.ui")

        self.dashboard_controller = DashboardController(
            dashboard_view,
            self.dashboard_service,
        )
        self.reservation_controller = ReservationController(
            reservations_view,
            self.reservation_service,
            self.room_service,
            self.guest_service,
            on_data_changed=self._on_any_data_changed,
        )
        self.room_controller = RoomController(
            rooms_view,
            self.room_service,
            on_data_changed=self._on_any_data_changed,
        )
        self.guest_controller = GuestController(
            guests_view,
            self.guest_service,
            on_data_changed=self._on_any_data_changed,
        )

        self.controllers = [
            self.dashboard_controller,
            self.reservation_controller,
            self.room_controller,
            self.guest_controller,
        ]

        self.stacked_pages.addWidget(dashboard_view)
        self.stacked_pages.addWidget(reservations_view)
        self.stacked_pages.addWidget(rooms_view)
        self.stacked_pages.addWidget(guests_view)

    def _on_any_data_changed(self) -> None:
        """Keep Dashboard and dependent dropdowns synchronized after edits."""
        self.dashboard_controller.refresh()
        self.reservation_controller.refresh()
        self.room_controller.refresh()
        self.guest_controller.refresh()

    def _switch_page(self, index: int, title: str) -> None:
        self.stacked_pages.setCurrentIndex(index)
        self.lbl_page_title.setText(title)
        self.nav_buttons[index][1].setChecked(True)
        self.controllers[index].refresh()


def main() -> int:
    """Initialize SQLite storage and launch the HotelFlow desktop application."""
    initialize_database()

    app = QApplication(sys.argv)
    app.setFont(QFont("Segoe UI", 10))
    app.setStyleSheet(APP_STYLESHEET)

    window = HotelFlowMainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
