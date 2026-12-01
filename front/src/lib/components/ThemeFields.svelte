<script lang="ts">
    import { onMount } from "svelte";
    import { lang, translate } from "$lib/i18n";
    import { apiFetch } from "$lib/api-fetch";

    interface ThemeField {
        section?: string;
        type?: string;
        value?: unknown;
    }

    let { value = null, onchange }: { value?: Record<string, unknown> | null; onchange?: (next: Record<string, unknown>) => void } = $props();

    let defaults = $state<Record<string, ThemeField>>({});
    let dark = $state<Record<string, boolean>>({});

    const sections = $derived.by(() => {
        const grouped: Record<string, string[]> = {};
        for (const [key, field] of Object.entries(defaults)) {
            const section = field.section || "general";
            grouped[section] = [...(grouped[section] ?? []), key];
        }
        return grouped;
    });

    function current(key: string): string {
        const stored = value?.[key];
        const field = defaults[key];
        const source = stored ?? field?.value;
        if (source && typeof source === "object") {
            const pair = source as { light?: string; dark?: string };
            return (dark[field?.section || ""] ? pair.dark : pair.light) ?? "";
        }
        return source === undefined || source === null ? "" : String(source);
    }

    function write(key: string, next: string) {
        const field = defaults[key];
        const previous = value?.[key] ?? field?.value;
        let stored: unknown = next;
        if (previous && typeof previous === "object" && ("light" in previous || "dark" in previous)) {
            const pair = { ...(previous as { light?: string; dark?: string }) };
            if (dark[field?.section || ""]) pair.dark = next;
            else pair.light = next;
            stored = pair;
        }
        onchange?.({ ...(value ?? {}), [key]: stored });
    }

    onMount(async () => {
        const response = await apiFetch("/back/api/widget/theme-defaults/");
        if (!response.ok) return;
        defaults = await response.json();
    });
</script>

{#each Object.entries(sections) as [section, keys]}
    <section class="theme-section">
        <h2>{translate($lang, section)}</h2>
        {#each keys as key}
            {@const field = defaults[key]}
            <label>
                {translate($lang, key)}
                {#if field?.type === "color"}
                    <span class="theme-row">
                        <input type="color" value={current(key).slice(0, 7) || "#463075"} oninput={(event) => write(key, event.currentTarget.value)} />
                        <input value={current(key)} oninput={(event) => write(key, event.currentTarget.value)} />
                    </span>
                {:else}
                    <input value={current(key)} oninput={(event) => write(key, event.currentTarget.value)} />
                {/if}
            </label>
        {/each}
    </section>
{/each}
