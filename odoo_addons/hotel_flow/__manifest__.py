{
    'name': 'HotelFlow',
    'version': '19.0.1.0.0',
    'category': 'Services/Hotel',
    'summary': 'Conglmen Hotel Reservation, Room & Guest Management (TND) — Created with Bilel Ayari and Maissa Askri',
    'description': """
HotelFlow — Conglmen Hotel Management System for Odoo 19 Community
==================================================================

Created with Bilel Ayari and Maissa Askri.

Minimal, front-desk focused hospitality suite:
- Interactive 14-day Room Tape Chart timeline with drag-and-drop & slide-over drawer
- Executive front-desk dashboard with live KPIs and room status overview
- Room rack & inventory management (Single, Double, Suite; Available, Occupied, Maintenance)
- Guest directory with reservation history and total spend tracking (TND)
- Reservation lifecycle (Pending, Confirmed, Checked In, Completed, Cancelled)
- Automatic night and total calculation in company currency (TND)
- Strict overlap conflict prevention and booked-rate preservation
    """,
    'author': 'Bilel Ayari & Maissa Askri',
    'license': 'LGPL-3',
    'depends': ['base', 'mail'],
    'data': [
        'security/hotel_security.xml',
        'security/ir.model.access.csv',
        'data/hotel_sequence.xml',
        'views/hotel_room_views.xml',
        'views/hotel_guest_views.xml',
        'views/hotel_reservation_views.xml',
        'views/hotel_housekeeping_views.xml',
        'views/hotel_maintenance_views.xml',
        'views/hotel_tape_chart_views.xml',
        'views/hotel_dashboard_views.xml',
        'views/hotel_menus.xml',
        'data/hotel_sample_data.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'hotel_flow/static/src/scss/hotel_flow.scss',
            'hotel_flow/static/src/tape_chart/tape_chart.js',
            'hotel_flow/static/src/tape_chart/tape_chart.xml',
        ],
    },
    'installable': True,
    'application': True,
    'auto_install': False,
}
