<script lang="ts">
    import { lang } from "$lib/i18n";

    let {
        start = "",
        end = "",
        startPlaceholder = "Start Date",
        endPlaceholder = "End Date",
        between = "To",
        onchange = (_start: string, _end: string) => {},
    }: {
        start?: string;
        end?: string;
        startPlaceholder?: string;
        endPlaceholder?: string;
        between?: string;
        onchange?: (start: string, end: string) => void;
    } = $props();

    let open = $state(false);
    let cursor = $state(new Date(new Date().getFullYear(), new Date().getMonth(), 1));
    let draftStart = $state<Date | null>(null);
    let draftEnd = $state<Date | null>(null);
    let startTime = $state("");
    let endTime = $state("");

    const weekdays = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];
    const right = $derived(new Date(cursor.getFullYear(), cursor.getMonth() + 1, 1));

    function parse(value: string): Date | null {
        const match = /^(\d{4})-(\d{2})-(\d{2})/.exec(value);
        if (!match) return null;
        return new Date(Number(match[1]), Number(match[2]) - 1, Number(match[3]));
    }

    function timeOf(value: string): string {
        return /^(\d{4}-\d{2}-\d{2})T(\d{2}:\d{2})/.exec(value)?.[2] ?? "";
    }

    function show(value: string, placeholder: string): string {
        return value ? value.replace("T", " ").slice(0, 19) : placeholder;
    }

    function monthLabel(date: Date): string {
        const month = new Intl.DateTimeFormat($lang, { month: "long" }).format(date);
        const titled = month.charAt(0).toUpperCase() + month.slice(1);
        return `${date.getFullYear()} ${titled}`;
    }

    function days(anchor: Date): Date[] {
        const first = new Date(anchor.getFullYear(), anchor.getMonth(), 1);
        const grid = new Date(first);
        grid.setDate(1 - first.getDay());
        return Array.from({ length: 42 }, (_, index) => {
            const day = new Date(grid);
            day.setDate(grid.getDate() + index);
            return day;
        });
    }

    function sameDay(left: Date, rightDay: Date): boolean {
        return (
            left.getFullYear() === rightDay.getFullYear() &&
            left.getMonth() === rightDay.getMonth() &&
            left.getDate() === rightDay.getDate()
        );
    }

    function midnight(date: Date): number {
        return new Date(date.getFullYear(), date.getMonth(), date.getDate()).getTime();
    }

    function inRange(day: Date): boolean {
        if (!draftStart || !draftEnd) return false;
        const value = midnight(day);
        return value > midnight(draftStart) && value < midnight(draftEnd);
    }

    function openPanel() {
        draftStart = parse(start);
        draftEnd = parse(end);
        startTime = timeOf(start);
        endTime = timeOf(end);
        const base = draftStart ?? new Date();
        cursor = new Date(base.getFullYear(), base.getMonth(), 1);
        open = true;
    }

    function pick(day: Date) {
        const chosen = new Date(day.getFullYear(), day.getMonth(), day.getDate());
        if (!draftStart || draftEnd) {
            draftStart = chosen;
            draftEnd = null;
            return;
        }
        if (midnight(chosen) < midnight(draftStart)) {
            draftEnd = draftStart;
            draftStart = chosen;
            return;
        }
        draftEnd = chosen;
    }

    function stamp(date: Date | null, time: string): string {
        if (!date) return "";
        const month = String(date.getMonth() + 1).padStart(2, "0");
        const day = String(date.getDate()).padStart(2, "0");
        const datePart = `${date.getFullYear()}-${month}-${day}`;
        if (!/^\d{2}:\d{2}/.test(time)) return datePart;
        return `${datePart}T${time.length === 5 ? `${time}:00` : time}`;
    }

    function confirm() {
        onchange(stamp(draftStart, startTime), stamp(draftEnd, endTime));
        open = false;
    }

    function clearRange() {
        draftStart = null;
        draftEnd = null;
        startTime = "";
        endTime = "";
        onchange("", "");
        open = false;
    }

    function shift(months: number) {
        cursor = new Date(cursor.getFullYear(), cursor.getMonth() + months, 1);
    }
</script>

<div class="date-range">
    <button type="button" class="trigger" onclick={openPanel}>
        <svg viewBox="0 0 24 24" aria-hidden="true">
            <circle cx="12" cy="12" r="8" fill="none" stroke="currentColor" stroke-width="1.6"></circle>
            <path d="M12 8v5l3 2" fill="none" stroke="currentColor" stroke-width="1.6"></path>
        </svg>
        <span class:placeholder={!start}>{show(start, startPlaceholder)}</span>
        <span class="to">{between}</span>
        <span class:placeholder={!end}>{show(end, endPlaceholder)}</span>
    </button>
    {#if open}
        <button type="button" class="backdrop" aria-label="Close" onclick={() => (open = false)}></button>
        <div class="panel">
            {#each [cursor, right] as month, index}
                <section>
                    <div class="nav">
                        {#if index === 0}
                            <button type="button" onclick={() => shift(-12)} aria-label="Previous year">«</button>
                            <button type="button" onclick={() => shift(-1)} aria-label="Previous month">‹</button>
                        {/if}
                        <strong>{monthLabel(month)}</strong>
                        {#if index === 1}
                            <button type="button" onclick={() => shift(1)} aria-label="Next month">›</button>
                            <button type="button" onclick={() => shift(12)} aria-label="Next year">»</button>
                        {/if}
                    </div>
                    <div class="fields">
                        <input
                            placeholder={index === 0 ? startPlaceholder : endPlaceholder}
                            value={index === 0
                                ? draftStart
                                    ? stamp(draftStart, "").slice(0, 10)
                                    : ""
                                : draftEnd
                                  ? stamp(draftEnd, "").slice(0, 10)
                                  : ""}
                            readonly
                        />
                        <input
                            placeholder={index === 0 ? "Start Time" : "End Time"}
                            value={index === 0 ? startTime : endTime}
                            oninput={(event) => {
                                const value = event.currentTarget.value;
                                if (index === 0) startTime = value;
                                else endTime = value;
                            }}
                        />
                    </div>
                    <div class="weekdays">
                        {#each weekdays as weekday}<span>{weekday}</span>{/each}
                    </div>
                    <div class="grid">
                        {#each days(month) as day}
                            <button
                                type="button"
                                class:outside={day.getMonth() !== month.getMonth()}
                                class:today={sameDay(day, new Date())}
                                class:chosen={(draftStart && sameDay(day, draftStart)) || (draftEnd && sameDay(day, draftEnd))}
                                class:range={inRange(day)}
                                onclick={() => pick(day)}
                            >
                                {day.getDate()}
                            </button>
                        {/each}
                    </div>
                </section>
            {/each}
            <div class="actions">
                <button type="button" class="clear" onclick={clearRange}>Clear</button>
                <button type="button" class="ok" onclick={confirm}>OK</button>
            </div>
        </div>
    {/if}
</div>

<style>
    .date-range {
        position: relative;
        width: 100%;
    }

    .trigger {
        display: flex;
        align-items: center;
        gap: 8px;
        width: 100%;
        min-width: 0;
        height: 40px;
        padding: 0 12px;
        border: 1px solid #dcdfe6;
        border-radius: 4px;
        background: white;
        color: #606266;
        font: inherit;
        cursor: pointer;
        text-align: left;
        overflow: hidden;
    }

    .trigger span {
        min-width: 0;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
    }

    .trigger svg {
        width: 14px;
        height: 14px;
        color: #a8abb2;
        flex: none;
    }

    .placeholder,
    .to {
        color: #a8abb2;
    }

    .to {
        margin: 0 4px;
    }

    .backdrop {
        position: fixed;
        inset: 0;
        z-index: 20;
        border: 0;
        background: transparent;
        cursor: default;
    }

    .panel {
        position: absolute;
        z-index: 21;
        top: 44px;
        left: 0;
        display: flex;
        flex-wrap: wrap;
        gap: 16px;
        width: max-content;
        max-width: calc(100vw - 280px);
        padding: 12px 16px 16px;
        background: white;
        border: 1px solid #e4e7ed;
        border-radius: 4px;
        box-shadow: 0 2px 12px rgba(0, 0, 0, 0.12);
    }

    section {
        width: 292px;
    }

    .nav {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 8px;
        margin-bottom: 8px;
        color: #606266;
    }

    .nav strong {
        flex: 1;
        text-align: center;
        font-weight: 500;
    }

    .nav button,
    .clear {
        border: 0;
        background: transparent;
        color: #606266;
        cursor: pointer;
        font: inherit;
    }

    .fields {
        display: flex;
        gap: 8px;
        margin-bottom: 8px;
    }

    .weekdays,
    .grid {
        display: grid;
        grid-template-columns: repeat(7, 1fr);
        text-align: center;
    }

    .weekdays {
        color: #606266;
        font-size: 12px;
        margin-bottom: 4px;
    }

    .grid button {
        height: 32px;
        border: 0;
        border-radius: 16px;
        background: transparent;
        color: #606266;
        cursor: pointer;
        font: inherit;
    }

    .outside {
        color: #c0c4cc;
    }

    .range {
        background: #f2f0f7;
        border-radius: 0;
    }

    .chosen {
        background: #463075;
        color: white;
    }

    .today:not(.chosen) {
        color: #463075;
        box-shadow: inset 0 0 0 1px #463075;
    }

    .actions {
        display: flex;
        justify-content: flex-end;
        align-items: center;
        gap: 12px;
        width: 100%;
    }

    .ok {
        min-width: 56px;
        height: 32px;
        border: 0;
        border-radius: 4px;
        background: #463075;
        color: white;
        cursor: pointer;
    }
</style>
