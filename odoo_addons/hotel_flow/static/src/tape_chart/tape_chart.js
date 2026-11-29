import { Component, onWillStart, useState } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { standardActionServiceProps } from "@web/webclient/actions/action_service";

function parseIsoDate(isoStr) {
    const [y, m, d] = isoStr.split("-").map(Number);
    return new Date(Date.UTC(y, m - 1, d));
}

function addDaysIso(isoStr, delta) {
    const dt = parseIsoDate(isoStr);
    dt.setUTCDate(dt.getUTCDate() + delta);
    return dt.toISOString().slice(0, 10);
}

function diffDaysIso(aIso, bIso) {
    const msPerDay = 86400000;
    return Math.round((parseIsoDate(bIso) - parseIsoDate(aIso)) / msPerDay);
}

export class HotelTapeChart extends Component {
    static template = "hotel_flow.HotelTapeChart";
    static props = { ...standardActionServiceProps };

    setup() {
        this.orm = useService("orm");
        this.actionService = useService("action");
        this.notification = useService("notification");

        this.state = useState({
            loading: true,
            startDate: null,
            days: 14,
            roomType: "all",
            search: "",
            data: {
                hotel_name: "Conglmen Hotel",
                today: "",
                day_columns: [],
                rooms: [],
                reservations: [],
                currency_name: "TND",
                decimal_places: 3,
                metrics: {
                    total_rooms: 0,
                    available_rooms: 0,
                    occupied_rooms: 0,
                    maintenance_rooms: 0,
                    dirty_rooms: 0,
                    open_maintenance: 0,
                    occupancy_pct: 0,
                    arrivals_today: 0,
                    departures_today: 0,
                },
            },
            barsByRoom: {},
            selectedReservation: null,
            draggingBarId: null,
            dropTargetKey: null,
            busyAction: false,
        });

        onWillStart(async () => {
            await this.loadData();
        });
    }

    async loadData() {
        this.state.loading = true;
        try {
            const result = await this.orm.call(
                "hotel.reservation",
                "get_tape_chart_data",
                [],
                {
                    start_date_str: this.state.startDate,
                    days: this.state.days,
                    room_type: this.state.roomType,
                    search: this.state.search,
                }
            );
            this.state.startDate = result.start_date;
            this.state.data = result;
            this._rebuildBars();

            if (this.state.selectedReservation) {
                const updated = result.reservations.find(
                    (r) => r.id === this.state.selectedReservation.id
                );
                this.state.selectedReservation = updated || null;
            }
        } catch (err) {
            this.notification.add(this._extractError(err), { type: "danger" });
        } finally {
            this.state.loading = false;
        }
    }

    _rebuildBars() {
        const barsByRoom = {};
        const { rooms, reservations, start_date: startDate, days } = this.state.data;
        for (const room of rooms) {
            barsByRoom[room.id] = [];
        }

        const halfDayOffset = 0.35;
        for (const res of reservations) {
            if (!barsByRoom[res.room_id]) {
                continue;
            }
            const rawStart = diffDaysIso(startDate, res.check_in_date) + halfDayOffset;
            const rawEnd = diffDaysIso(startDate, res.check_out_date) + halfDayOffset;

            const clippedStart = Math.max(0, rawStart);
            const clippedEnd = Math.min(days, rawEnd);
            if (clippedEnd <= clippedStart) {
                continue;
            }

            const leftPct = (clippedStart / days) * 100;
            const widthPct = ((clippedEnd - clippedStart) / days) * 100;
            const continuesLeft = rawStart < 0;
            const continuesRight = rawEnd > days;

            barsByRoom[res.room_id].push({
                ...res,
                continuesLeft,
                continuesRight,
                draggable: res.status === "pending" || res.status === "confirmed",
                style: `left: calc(${leftPct.toFixed(4)}% + ${continuesLeft ? 0 : 2}px); width: calc(${widthPct.toFixed(4)}% - ${(continuesLeft ? 0 : 2) + (continuesRight ? 0 : 3)}px);`,
            });
        }
        this.state.barsByRoom = barsByRoom;
    }

    _extractError(err) {
        return (
            err?.data?.message ||
            err?.data?.arguments?.[0] ||
            err?.message ||
            "Operation could not be completed."
        );
    }

    formatMoney(amount) {
        const decimals = this.state.data.decimal_places ?? 3;
        const num = Number(amount || 0).toFixed(decimals);
        return `${num} ${this.state.data.currency_name || "TND"}`;
    }

    get gridColumnsStyle() {
        return `grid-template-columns: repeat(${this.state.days}, minmax(68px, 1fr));`;
    }

    get windowRangeLabel() {
        const cols = this.state.data.day_columns;
        if (!cols.length) {
            return "";
        }
        const first = cols[0];
        const last = cols[cols.length - 1];
        return `${first.month} ${first.day_num} — ${last.month} ${last.day_num}`;
    }

    async shiftDays(delta) {
        this.state.startDate = addDaysIso(this.state.startDate, delta);
        await this.loadData();
    }

    async goToToday() {
        this.state.startDate = null;
        await this.loadData();
    }

    async setWindowDays(days) {
        if (this.state.days === days) {
            return;
        }
        this.state.days = days;
        await this.loadData();
    }

    async onRoomTypeChange(ev) {
        this.state.roomType = ev.target.value;
        await this.loadData();
    }

    async onSearchInput(ev) {
        this.state.search = ev.target.value;
        await this.loadData();
    }

    openNewReservationModal(roomId = null, checkInDate = null) {
        const context = {};
        if (roomId) {
            context.default_room_id = roomId;
        }
        if (checkInDate) {
            context.default_check_in_date = checkInDate;
            context.default_check_out_date = addDaysIso(checkInDate, 1);
        }
        this.actionService.doAction(
            {
                type: "ir.actions.act_window",
                name: "New Reservation",
                res_model: "hotel.reservation",
                views: [[false, "form"]],
                view_mode: "form",
                target: "new",
                context,
            },
            {
                onClose: async () => {
                    await this.loadData();
                },
            }
        );
    }

    onEmptyCellClick(room, dateStr) {
        if (room.status === "maintenance") {
            this.notification.add(
                `Room ${room.room_number} is currently under Maintenance.`,
                { type: "warning" }
            );
            return;
        }
        this.openNewReservationModal(room.id, dateStr);
    }

    onBarClick(bar) {
        this.state.selectedReservation = bar;
    }

    closeDrawer() {
        this.state.selectedReservation = null;
    }

    openFullFolio(reservationId) {
        this.actionService.doAction({
            type: "ir.actions.act_window",
            name: "Reservation Folio",
            res_model: "hotel.reservation",
            res_id: reservationId,
            views: [[false, "form"]],
            view_mode: "form",
            target: "current",
        });
    }

    async runLifecycleAction(methodName, label) {
        const res = this.state.selectedReservation;
        if (!res || this.state.busyAction) {
            return;
        }
        this.state.busyAction = true;
        try {
            await this.orm.call("hotel.reservation", methodName, [[res.id]]);
            this.notification.add(`${res.name}: ${label}`, { type: "success" });
            await this.loadData();
        } catch (err) {
            this.notification.add(this._extractError(err), { type: "danger" });
        } finally {
            this.state.busyAction = false;
        }
    }

    onBarDragStart(ev, bar) {
        if (!bar.draggable) {
            ev.preventDefault();
            return;
        }
        this.state.draggingBarId = bar.id;
        ev.dataTransfer.effectAllowed = "move";
        ev.dataTransfer.setData("text/plain", String(bar.id));
    }

    onBarDragEnd() {
        this.state.draggingBarId = null;
        this.state.dropTargetKey = null;
    }

    onCellDragOver(ev, roomId, dateStr) {
        if (!this.state.draggingBarId) {
            return;
        }
        const key = `${roomId}:${dateStr}`;
        if (this.state.dropTargetKey !== key) {
            this.state.dropTargetKey = key;
        }
    }

    async onCellDrop(ev, roomId, dateStr) {
        const resId =
            this.state.draggingBarId ||
            Number(ev.dataTransfer.getData("text/plain"));
        this.state.draggingBarId = null;
        this.state.dropTargetKey = null;
        if (!resId) {
            return;
        }

        try {
            const moved = await this.orm.call(
                "hotel.reservation",
                "move_or_resize_reservation",
                [resId, roomId, dateStr]
            );
            this.notification.add(
                `Moved ${moved.name} to Room ${moved.room_number} (${moved.check_in_date} → ${moved.check_out_date}).`,
                { type: "success" }
            );
            await this.loadData();
        } catch (err) {
            this.notification.add(this._extractError(err), { type: "danger" });
        }
    }

    async toggleRoomHousekeeping(room) {
        if (this.state.busyAction) {
            return;
        }
        const isDirty = room.housekeeping_state === "dirty" || room.housekeeping_state === "cleaning";
        const method = isDirty ? "action_mark_clean" : "action_mark_dirty";
        this.state.busyAction = true;
        try {
            await this.orm.call("hotel.room", method, [[room.id]]);
            this.notification.add(
                `Room ${room.room_number} marked ${isDirty ? "Clean & Ready" : "Dirty / To Clean"}.`,
                { type: "success" }
            );
            await this.loadData();
        } catch (err) {
            this.notification.add(this._extractError(err), { type: "danger" });
        } finally {
            this.state.busyAction = false;
        }
    }
}

registry.category("actions").add("hotel_flow.tape_chart", HotelTapeChart);
