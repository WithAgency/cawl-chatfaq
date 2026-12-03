<script lang="ts">
    import { onMount } from "svelte";
    import DateRange from "$lib/components/DateRange.svelte";
    import Loader from "$lib/components/Loader.svelte";
    import ThemeFields from "$lib/components/ThemeFields.svelte";
    import { countLabel, lang, translate } from "$lib/i18n";
    import { apiFetch } from "$lib/api-fetch";

    interface Choice {
        value: string;
        label: string;
    }

    interface FilterSpec {
        type: "search" | "bool" | "date" | "select";
        placeholder: string;
        field: string;
        startPlaceholder?: string;
        endPlaceholder?: string;
        between?: string;
        choices?: Choice[];
        endpoint?: string;
    }

    interface Section {
        title: string;
        fields: string[];
    }

    interface Column {
        key: string;
        label: string;
        sortable?: boolean;
    }

    interface SchemaProp {
        type?: string;
        readOnly?: boolean;
        title?: string;
        reference?: boolean;
        multiple?: boolean;
        choices?: { value: string; label: string }[];
    }

    interface Item {
        id?: string;
        name?: string;
        [key: string]: unknown;
    }

    interface ExtraAction {
        label: string;
        disabled?: (item: Item) => boolean;
        run: (item: Item) => void;
    }

    const REF_ENDPOINTS: Record<string, string> = {
        fsm_def: "/back/api/fsm/definitions/",
        knowledge_base: "/back/api/language-model/knowledge-bases/",
        theme: "/back/api/widget/themes/",
        groups: "/back/api/people/groups/",
        user_permissions: "/back/api/people/permissions/",
    };

    const LONG_FIELDS = new Set([
        "prompt",
        "content",
        "metadata",
        "custom_css",
        "custom_i_framed_msgs",
        "initial_conversation_metadata",
        "script",
    ]);

    let {
        readableName,
        apiUrl,
        titleProps = ["name"],
        cardProps = undefined,
        columns = [],
        filters = [],
        sections = null,
        excludeFields = [],
        secretFields = ["password", "api_key"],
        readOnly = false,
        query = {},
        explanation = "",
        themeField = false,
        itemActionTestId = null,
        itemActionLabel = "",
        onItemAction = (_item: Item) => {},
        extraAction = null,
        onOpen = null,
    }: {
        readableName: string;
        apiUrl: string;
        titleProps?: string[];
        cardProps?: Record<string, string>;
        columns?: Column[];
        filters?: FilterSpec[];
        sections?: Section[] | null;
        excludeFields?: string[];
        secretFields?: string[];
        readOnly?: boolean;
        query?: Record<string, string>;
        explanation?: string;
        themeField?: boolean;
        itemActionTestId?: ((item: Item) => string) | null;
        itemActionLabel?: string;
        onItemAction?: (item: Item) => void;
        extraAction?: ExtraAction | null;
        onOpen?: ((item: Item) => void) | null;
    } = $props();

    let items = $state<Item[]>([]);
    let total = $state(0);
    let listReady = $state(false);
    let loadToken = 0;
    let mode = $state<"list" | "write">("list");
    let tableMode = $state(false);
    let editingId = $state<string | null>(null);
    let form = $state<Record<string, unknown>>({});
    let properties = $state<Record<string, SchemaProp>>({});
    let requiredFields = $state<string[]>([]);
    let searchValues = $state<Record<string, string>>({});
    let choices = $state<Record<string, Choice[]>>({});
    let refNames = $state<Record<string, Record<string, string>>>({});
    let saveError = $state("");
    let deleting = $state<Item | null>(null);
    let openSelect = $state("");
    let dropUp = $state(false);
    let searchTimer: ReturnType<typeof setTimeout> | undefined;

    const useCards = $derived(cardProps !== undefined && !tableMode);
    const showToggles = $derived(cardProps !== undefined && columns.length > 0);
    const countText = $derived(countLabel($lang, items.length, readableName));

    function titleOf(item: Item): string {
        return titleProps
            .map((key) => item[key])
            .filter((value) => value !== undefined && value !== null && value !== "")
            .join(" ");
    }

    function names(): string[] {
        if (sections) {
            return sections.flatMap((section) => section.fields);
        }
        const fromSchema = Object.entries(properties)
            .filter(([name, prop]) => !prop.readOnly && !excludeFields.includes(name) && name !== "id" && name !== "data")
            .map(([name]) => name);
        return fromSchema.length ? fromSchema : ["name"];
    }

    function shown(item: Item, key: string): string {
        const value = item[key];
        if (value && typeof value === "object" && !Array.isArray(value) && "name" in value) {
            return String((value as { name?: unknown }).name ?? "");
        }
        if (Array.isArray(value)) {
            return value
                .map((entry) =>
                    entry && typeof entry === "object" && "name" in entry
                        ? String((entry as { name?: unknown }).name ?? "")
                        : String(entry ?? ""),
                )
                .filter(Boolean)
                .join(", ");
        }
        if (value === undefined || value === null || value === "") return "";
        return refNames[key]?.[String(value)] ?? String(value);
    }

    async function loadList() {
        const token = ++loadToken;
        try {
            const params = new URLSearchParams({ limit: "50", offset: "0" });
            for (const [key, value] of Object.entries(query)) {
                if (value) params.set(key, value);
            }
            for (const filter of filters) {
                if (filter.type === "date") {
                    const start = searchValues[`${filter.field}__gte`];
                    const end = searchValues[`${filter.field}__lte`];
                    if (start) params.set(`${filter.field}__gte`, start);
                    if (end) params.set(`${filter.field}__lte`, end);
                    continue;
                }
                const value = searchValues[filter.field];
                if (value) params.set(filter.field, value);
            }
            const response = await apiFetch(`${apiUrl}?${params}`);
            if (token !== loadToken) return;
            if (!response.ok) {
                items = [];
                total = 0;
                return;
            }
            const body = await response.json();
            if (token !== loadToken) return;
            items = Array.isArray(body) ? body : (body.results ?? []);
            total = Array.isArray(body) ? items.length : (body.count ?? items.length);
        } catch {
            if (token !== loadToken) return;
            items = [];
            total = 0;
        } finally {
            if (token === loadToken) listReady = true;
        }
    }

    async function loadSchema() {
        const response = await apiFetch("/back/api/schema/?format=json");
        if (!response.ok) return;
        const openapi = await response.json();
        const normalize = (value: string) => value.replace(/\/$/, "").replace(/^\/back/, "");
        const wanted = normalize(apiUrl);
        const path = Object.keys(openapi.paths ?? {}).find((key) => normalize(key) === wanted);
        const ref = path
            ? openapi.paths[path]?.post?.requestBody?.content?.["application/json"]?.schema?.$ref
            : undefined;
        const schemaName = ref?.split("/").pop();
        const schema = schemaName ? openapi.components?.schemas?.[schemaName] : undefined;
        const schemas = openapi.components?.schemas ?? {};
        const raw = (schema?.properties ?? {}) as Record<string, Record<string, unknown>>;
        const nextProps: Record<string, SchemaProp> = {};
        for (const [name, info] of Object.entries(raw)) {
            const items = info.items;
            const itemRef =
                items && typeof items === "object" && typeof (items as { $ref?: unknown }).$ref === "string"
                    ? String((items as { $ref: string }).$ref)
                    : "";
            const ref = typeof info.$ref === "string" ? info.$ref : itemRef;
            const target = ref ? schemas[ref.split("/").pop() ?? ""] : undefined;
            const enums = Array.isArray(target?.enum)
                ? target.enum
                : Array.isArray(info.enum)
                  ? info.enum
                  : undefined;
            const enumerated = Array.isArray(target?.enum) || Array.isArray(info.enum);
            nextProps[name] = {
                type: typeof info.type === "string" ? info.type : target?.type,
                readOnly: info.readOnly === true,
                title: typeof info.title === "string" ? info.title : undefined,
                reference: Boolean(ref) && !enumerated && name in REF_ENDPOINTS,
                multiple: info.type === "array" && Boolean(itemRef),
                choices: enums?.map((value: unknown) => ({ value: String(value), label: String(value) })),
            };
        }
        properties = nextProps;
        requiredFields = Array.isArray(schema?.required) ? schema.required : [];
        applyReferenceChoices();
    }

    async function loadRefs() {
        const next: Record<string, Record<string, string>> = {};
        await Promise.all(
            Object.entries(REF_ENDPOINTS).map(async ([field, endpoint]) => {
                const map: Record<string, string> = {};
                let offset = 0;
                while (true) {
                    const response = await apiFetch(`${endpoint}?limit=200&offset=${offset}`);
                    if (!response.ok) return;
                    const body = await response.json();
                    const results = Array.isArray(body) ? body : (body.results ?? []);
                    for (const item of results) {
                        map[String(item.id)] = String(item.name ?? item.fsm_name ?? item.id ?? "");
                    }
                    const count = Array.isArray(body) ? results.length : Number(body.count ?? results.length);
                    offset += results.length;
                    if (!results.length || offset >= count) break;
                }
                next[field] = map;
            }),
        );
        refNames = next;
        applyReferenceChoices();
    }

    function applyReferenceChoices() {
        let changed = false;
        const next: Record<string, SchemaProp> = {};
        for (const [name, prop] of Object.entries(properties)) {
            if (!prop.reference) {
                next[name] = prop;
                continue;
            }
            const options = Object.entries(refNames[name] ?? {})
                .map(([value, label]) => ({ value, label }))
                .sort((left, right) => left.label.localeCompare(right.label));
            const current = prop.choices ?? [];
            const same =
                current.length === options.length &&
                options.every((option, index) => current[index]?.value === option.value && current[index]?.label === option.label);
            next[name] = same ? prop : { ...prop, choices: options };
            if (!same) changed = true;
        }
        if (changed) properties = next;
    }

    function startAdd() {
        editingId = null;
        form = {};
        saveError = "";
        mode = "write";
    }

    async function startEdit(item: Item) {
        if (onOpen) {
            onOpen(item);
            return;
        }
        editingId = String(item.id);
        const response = await apiFetch(`${apiUrl}${item.id}/`);
        const body = response.ok ? await response.json() : item;
        const next: Record<string, unknown> = {};
        for (const name of names()) {
            const value = body[name];
            if (value === undefined || value === null) next[name] = "";
            else if (typeof value === "boolean") next[name] = value ? "true" : "false";
            else if (Array.isArray(value)) {
                next[name] = value.map((entry) =>
                    String(entry && typeof entry === "object" && "id" in entry ? entry.id : entry),
                );
            } else if (typeof value === "object") next[name] = value;
            else next[name] = String(value);
        }
        if (body.data && typeof body.data === "object") next.data = body.data;
        form = next;
        saveError = "";
        mode = "write";
    }

    async function save() {
        const payload: Record<string, unknown> = {};
        for (const name of names()) {
            const value = form[name];
            const type = properties[name]?.type;
            if (type === "boolean") {
                if (value === "true") payload[name] = true;
                else if (editingId) payload[name] = false;
                continue;
            }
            if (type === "array") {
                const list = Array.isArray(value)
                    ? value
                    : typeof value === "string"
                      ? value.split(",")
                      : [];
                if (!list.length && !editingId) continue;
                payload[name] = list
                    .map((part) => String(part).trim())
                    .filter(Boolean)
                    .map((part) => (/^\d+$/.test(part) ? Number(part) : part));
                continue;
            }
            if (value === undefined || value === "") continue;
            if (type === "integer" || type === "number") payload[name] = Number(value);
            else payload[name] = value;
        }
        if (themeField && form.data && typeof form.data === "object") payload.data = form.data;
        const response = await apiFetch(editingId ? `${apiUrl}${editingId}/` : apiUrl, {
            method: editingId ? "PUT" : "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
        });
        if (!response.ok) {
            saveError = translate($lang, "errorsavingitem");
            return;
        }
        mode = "list";
        await loadList();
    }

    async function confirmDelete() {
        if (!deleting?.id) return;
        const response = await apiFetch(`${apiUrl}${deleting.id}/`, { method: "DELETE" });
        deleting = null;
        if (response.ok) {
            mode = "list";
            editingId = null;
            await loadList();
        }
    }

    function onSearch(field: string, value: string) {
        searchValues = { ...searchValues, [field]: value };
        clearTimeout(searchTimer);
        searchTimer = setTimeout(() => {
            loadList();
        }, 250);
    }

    function inputType(name: string): string {
        if (secretFields.includes(name)) return "password";
        const type = properties[name]?.type;
        if (type === "integer" || type === "number") return "number";
        return "text";
    }

    function isBool(name: string): boolean {
        return properties[name]?.type === "boolean";
    }

    function isRequired(name: string): boolean {
        return requiredFields.includes(name);
    }

    function choicesOf(name: string): { value: string; label: string }[] {
        return properties[name]?.choices ?? [];
    }

    function selectedValues(name: string): string[] {
        const value = form[name];
        if (Array.isArray(value)) return value.map(String);
        if (value === undefined || value === null || value === "") return [];
        return [String(value)];
    }

    function selectedLabel(name: string): string {
        return selectedValues(name)
            .map((value) => choicesOf(name).find((choice) => choice.value === value)?.label ?? value)
            .join(", ");
    }

    function openField(name: string, target: HTMLElement) {
        if (openSelect === name) {
            openSelect = "";
            return;
        }
        const rect = target.getBoundingClientRect();
        dropUp = rect.bottom + 280 > window.innerHeight;
        openSelect = name;
    }

    function choose(name: string, choiceValue: string) {
        if (properties[name]?.multiple) {
            const current = selectedValues(name);
            form[name] = current.includes(choiceValue)
                ? current.filter((value) => value !== choiceValue)
                : [...current, choiceValue];
            return;
        }
        form[name] = choiceValue;
        openSelect = "";
    }

    function isLong(name: string): boolean {
        return LONG_FIELDS.has(name);
    }

    function fieldValue(name: string): string {
        const value = form[name];
        return value === undefined || value === null ? "" : String(value);
    }

    function cell(item: Item, key: string): string {
        return shown(item, key);
    }

    function themeValue(): Record<string, unknown> | null {
        return typeof form.data === "object" && form.data !== null ? (form.data as Record<string, unknown>) : null;
    }

    async function loadChoices() {
        const next: Record<string, Choice[]> = {};
        for (const filter of filters) {
            if (filter.type !== "select") continue;
            if (filter.choices) {
                next[filter.field] = filter.choices;
                continue;
            }
            if (!filter.endpoint) continue;
            const response = await apiFetch(`${filter.endpoint}?limit=50&offset=0`);
            if (!response.ok) continue;
            const body = await response.json();
            const results = Array.isArray(body) ? body : (body.results ?? []);
            next[filter.field] = results.map((item: Item) => ({
                value: String(item.id ?? ""),
                label: String(item.name ?? item.id ?? ""),
            }));
        }
        choices = next;
    }

    onMount(() => {
        loadSchema();
        loadChoices();
        loadRefs();
        loadList();
        const closeSelect = () => {
            openSelect = "";
        };
        document.addEventListener("click", closeSelect);
        return () => document.removeEventListener("click", closeSelect);
    });
</script>

<div class="resource" class:is-pending={!listReady && mode === "list"}>
    {#if explanation}
        <div class="text-explanation">{@html explanation}</div>
    {/if}
    {#if filters.length}
        <div class="filters">
            {#each filters as filter}
                <div class={filter.type} data-testid={`filter ${filter.type === "date" ? filter.field : filter.placeholder}`}>
                    {#if filter.type === "search"}
                        <input
                            data-testid={`search ${filter.placeholder}`}
                            placeholder={filter.placeholder}
                            value={searchValues[filter.field] ?? ""}
                            oninput={(event) => onSearch(filter.field, event.currentTarget.value)}
                        />
                    {:else if filter.type === "date"}
                        <DateRange
                            start={searchValues[`${filter.field}__gte`] ?? ""}
                            end={searchValues[`${filter.field}__lte`] ?? ""}
                            startPlaceholder={filter.startPlaceholder ?? ""}
                            endPlaceholder={filter.endPlaceholder ?? ""}
                            between={filter.between ?? ""}
                            onchange={(start, end) => {
                                searchValues = {
                                    ...searchValues,
                                    [`${filter.field}__gte`]: start,
                                    [`${filter.field}__lte`]: end,
                                };
                                onSearch(`${filter.field}__gte`, start);
                            }}
                        />
                    {:else if filter.type === "select"}
                        <select
                            value={searchValues[filter.field] ?? ""}
                            onchange={(event) => onSearch(filter.field, event.currentTarget.value)}
                        >
                            <option value="">{filter.placeholder}</option>
                            {#each choices[filter.field] ?? [] as choice}
                                <option value={choice.value}>{choice.label}</option>
                            {/each}
                        </select>
                    {:else}
                        <label>
                            <input
                                type="checkbox"
                                checked={searchValues[filter.field] === "true"}
                                onchange={(event) =>
                                    onSearch(filter.field, event.currentTarget.checked ? "true" : "")}
                            />
                            {filter.placeholder}
                        </label>
                    {/if}
                </div>
            {/each}
        </div>
    {/if}

    {#if mode === "list"}
        {#if listReady}
        <div class="section-header">
            <div class="item-count">{countText}</div>
            <div class="header-actions">
                {#if !readOnly}
                    <button type="button" data-testid={`add ${readableName}`} onclick={startAdd}>
                        + {translate($lang, "additem", { readablename: readableName })}
                    </button>
                {/if}
                {#if showToggles}
                    <button
                        type="button"
                        class="view-toggle view-cards"
                        class:selected={!tableMode}
                        aria-label="Cards"
                        onclick={() => (tableMode = false)}
                    ></button>
                    <button
                        type="button"
                        class="view-toggle view-table"
                        class:selected={tableMode}
                        aria-label="Table"
                        onclick={() => (tableMode = true)}
                    ></button>
                {/if}
            </div>
        </div>

        {#if useCards}
            <div class="cards">
                {#each items as item}
                    <div class="card-wrapper">
                        <article class="box-card" data-testid={`${titleOf(item)} card`}>
                            <button type="button" class="card-hit" onclick={() => startEdit(item)}>
                                <h3>{titleOf(item)}</h3>
                                {#each Object.entries(cardProps ?? {}) as [key, label]}
                                    <p class="property"><span>{label}:</span> {shown(item, key)}</p>
                                {/each}
                            </button>
                            {#if !readOnly}
                                <div class="commands">
                                    <button
                                        type="button"
                                        class="command-delete"
                                        aria-label={translate($lang, "delete")}
                                        onclick={() => (deleting = item)}
                                    ></button>
                                    <button type="button" data-testid={`edit ${titleOf(item)}`} onclick={() => startEdit(item)}>
                                        {translate($lang, "edit")}
                                    </button>
                                </div>
                            {/if}
                        </article>
                        {#if itemActionTestId}
                            <button
                                type="button"
                                class="extra-action"
                                data-testid={itemActionTestId(item)}
                                onclick={() => onItemAction(item)}
                            >
                                {itemActionLabel}
                            </button>
                        {/if}
                        {#if extraAction}
                            <button
                                type="button"
                                class="extra-action"
                                disabled={extraAction.disabled?.(item) ?? false}
                                onclick={() => extraAction?.run(item)}
                            >
                                {extraAction.label}
                            </button>
                        {/if}
                    </div>
                {/each}
                {#if !readOnly}
                    <button type="button" class="box-card-add" onclick={startAdd}>
                        <span>
                            +
                            {translate($lang, "additem", { readablename: readableName })}
                        </span>
                    </button>
                {/if}
            </div>
        {:else}
            <table>
                {#if columns.length}
                    <thead>
                        <tr>
                            {#each columns as column}
                                <th>
                                    {column.label}{#if column.sortable}<span class="sort">▾</span>{/if}
                                </th>
                            {/each}
                            {#if onOpen}
                                <th class="col-edit"></th>
                            {:else if !readOnly}
                                <th class="col-edit" style:width="{translate($lang, 'edit').length * 13}px"></th>
                                <th class="col-delete"></th>
                            {/if}
                        </tr>
                    </thead>
                {/if}
                <tbody>
                    {#if items.length === 0}
                        <tr class="empty-row">
                            <td colspan={Math.max(columns.length, 1) + (onOpen ? 1 : !readOnly ? 2 : 0)}>No Data</td>
                        </tr>
                    {/if}
                    {#each items as item}
                        <tr>
                            {#each columns as column}
                                <td>{cell(item, column.key)}</td>
                            {:else}
                                <td>{titleOf(item)}</td>
                            {/each}
                            {#if onOpen}
                                <td class="view-cell">
                                    <button type="button" class="view-link" data-testid={`view ${item.name ?? ""}`} onclick={() => onOpen?.(item)}>
                                        {translate($lang, "view")}
                                    </button>
                                </td>
                            {:else if !readOnly}
                                <td class="col-edit">
                                    <button type="button" class="command-edit" data-testid={`edit ${titleOf(item)}`} onclick={() => startEdit(item)}>
                                        {translate($lang, "edit")}
                                    </button>
                                </td>
                                <td class="col-delete">
                                    <button
                                        type="button"
                                        class="command-delete"
                                        aria-label={translate($lang, "delete")}
                                        onclick={() => (deleting = item)}
                                    ></button>
                                </td>
                            {/if}
                        </tr>
                    {/each}
                </tbody>
            </table>
            {#if tableMode && !readOnly}
                <button type="button" class="table-row-add" onclick={startAdd}>
                    <span><span class="plus">+</span>{translate($lang, "additem", { readablename: readableName })}</span>
                </button>
            {/if}
        {/if}
        <div class="total">Total: {total}</div>
        {:else}
            <Loader />
        {/if}
    {:else}
        <button type="button" class="back-link" data-testid="back" onclick={() => (mode = "list")}>
            ‹ {translate($lang, "back")}
        </button>
        <form
            onsubmit={(event) => {
                event.preventDefault();
                save();
            }}
        >
            {#if sections}
                {#each sections as section}
                    <section class="form-section">
                        <h2>{section.title}</h2>
                        {#each section.fields as name}
                            {#if choicesOf(name).length}
                                <div class="field-block">
                                    <span class="field-name">{translate($lang, name)}{#if isRequired(name)}<span class="req">*</span>{/if}</span>
                                    <div class="field-select" class:open={openSelect === name} class:drop-up={dropUp}>
                                        <button
                                            type="button"
                                            data-testid={name}
                                            aria-haspopup="listbox"
                                            aria-expanded={openSelect === name}
                                            onclick={(event) => {
                                                event.stopPropagation();
                                                openField(name, event.currentTarget);
                                            }}
                                        >
                                            <span>{selectedLabel(name)}</span>
                                            <span class="chevron"></span>
                                        </button>
                                        {#if openSelect === name}
                                            <ul role="listbox">
                                                {#each choicesOf(name) as choice}
                                                    <li>
                                                        <button
                                                            type="button"
                                                            role="option"
                                                            aria-selected={selectedValues(name).includes(choice.value)}
                                                            onclick={(event) => {
                                                                event.stopPropagation();
                                                                choose(name, choice.value);
                                                            }}
                                                        >{choice.label}</button>
                                                    </li>
                                                {/each}
                                            </ul>
                                        {/if}
                                    </div>
                                </div>
                            {:else if isBool(name)}
                                <label class="check">
                                    <input
                                        data-testid={name}
                                        type="checkbox"
                                        checked={fieldValue(name) === "true"}
                                        onchange={(event) => (form[name] = event.currentTarget.checked ? "true" : "false")}
                                    />
                                    {translate($lang, name)}
                                </label>
                            {:else if isLong(name)}
                                <label>
                                    {translate($lang, name)}{#if isRequired(name)}<span class="req">*</span>{/if}
                                    <textarea data-testid={name} value={fieldValue(name)} oninput={(event) => (form[name] = event.currentTarget.value)}></textarea>
                                </label>
                            {:else}
                                <label>
                                    {translate($lang, name)}{#if isRequired(name)}<span class="req">*</span>{/if}
                                    <input
                                        data-testid={name}
                                        type={inputType(name)}
                                        placeholder={name === "password" ? "Please input password" : undefined}
                                        value={fieldValue(name)}
                                        oninput={(event) => (form[name] = event.currentTarget.value)}
                                    />
                                </label>
                            {/if}
                        {/each}
                    </section>
                {/each}
            {:else}
                <section class="form-section">
                    {#each names() as name}
                        {#if choicesOf(name).length}
                                <div class="field-block">
                                    <span class="field-name">{translate($lang, name)}{#if isRequired(name)}<span class="req">*</span>{/if}</span>
                                    <div class="field-select" class:open={openSelect === name} class:drop-up={dropUp}>
                                        <button
                                            type="button"
                                            data-testid={name}
                                            aria-haspopup="listbox"
                                            aria-expanded={openSelect === name}
                                            onclick={(event) => {
                                                event.stopPropagation();
                                                openField(name, event.currentTarget);
                                            }}
                                        >
                                            <span>{selectedLabel(name)}</span>
                                            <span class="chevron"></span>
                                        </button>
                                        {#if openSelect === name}
                                            <ul role="listbox">
                                                {#each choicesOf(name) as choice}
                                                    <li>
                                                        <button
                                                            type="button"
                                                            role="option"
                                                            aria-selected={selectedValues(name).includes(choice.value)}
                                                            onclick={(event) => {
                                                                event.stopPropagation();
                                                                choose(name, choice.value);
                                                            }}
                                                        >{choice.label}</button>
                                                    </li>
                                                {/each}
                                            </ul>
                                        {/if}
                                    </div>
                                </div>
                            {:else if isBool(name)}
                            <label class="check">
                                <input
                                    data-testid={name}
                                    type="checkbox"
                                    checked={fieldValue(name) === "true"}
                                    onchange={(event) => (form[name] = event.currentTarget.checked ? "true" : "false")}
                                />
                                {translate($lang, name)}
                            </label>
                        {:else if isLong(name)}
                            <label>
                                {translate($lang, name)}{#if isRequired(name)}<span class="req">*</span>{/if}
                                <textarea data-testid={name} value={fieldValue(name)} oninput={(event) => (form[name] = event.currentTarget.value)}></textarea>
                            </label>
                        {:else}
                            <label>
                                {translate($lang, name)}{#if isRequired(name)}<span class="req">*</span>{/if}
                                <input
                                    data-testid={name}
                                    type={inputType(name)}
                                    placeholder={name === "password" ? "Please input password" : undefined}
                                    value={fieldValue(name)}
                                    oninput={(event) => (form[name] = event.currentTarget.value)}
                                />
                            </label>
                        {/if}
                    {/each}
                </section>
            {/if}
            {#if themeField}
                <ThemeFields value={themeValue()} onchange={(next) => (form.data = next)} />
            {/if}
            {#if saveError}<p>{saveError}</p>{/if}
            <div class="form-actions">
                {#if editingId}
                    <button type="button" class="delete" onclick={() => (deleting = { id: editingId })}>
                        {translate($lang, "delete")}
                    </button>
                {:else}
                    <span></span>
                {/if}
                <div class="form-commands">
                    <button type="button" class="cancel" onclick={() => (mode = "list")}>Cancel</button>
                    <button type="submit" data-testid="save changes">Save changes</button>
                </div>
            </div>
        </form>
    {/if}
</div>

{#if deleting}
    <div class="dialog-backdrop">
        <div class="dialog" role="dialog" aria-modal="true">
            <h2>{translate($lang, "warning")}</h2>
            <p>{translate($lang, "deleteitemwarning")}</p>
            <div class="dialog-actions">
                <button type="button" onclick={() => (deleting = null)}>{translate($lang, "cancel")}</button>
                <button type="button" class="confirm" onclick={confirmDelete}>{translate($lang, "confirm")}</button>
            </div>
        </div>
    </div>
{/if}
