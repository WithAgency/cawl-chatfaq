<script lang="ts">
    import ResourceView from "$lib/components/ResourceView.svelte";
    import { lang, translate } from "$lib/i18n";

    let itemsKnowledgeBase = $state<string | null>(null);
    let tab = $state("knowledge-base");

    const nameFilter = [{ type: "search" as const, placeholder: "Name", field: "search" }];
</script>

<h1>{translate($lang, "data")}</h1>
<div role="tablist">
    <button type="button" role="tab" aria-selected={tab === "knowledge-base"} onclick={() => (tab = "knowledge-base")}>
        {translate($lang, "knowledgebase")}
    </button>
    <button type="button" role="tab" aria-selected={tab === "knowledge-item"} onclick={() => (tab = "knowledge-item")}>
        {translate($lang, "knowledgeitem")}
    </button>
</div>

{#if tab === "knowledge-base"}
    <ResourceView
        readableName={translate($lang, "knowledgebase")}
        apiUrl="/back/api/language-model/knowledge-bases/"
        explanation={translate($lang, "knowledgebaseexplanation")}
        cardProps={{
            lang: translate($lang, "lang"),
            num_of_data_sources: translate($lang, "datasources"),
            num_of_knowledge_items: translate($lang, "knowledgeitems"),
        }}
        columns={[
            { key: "name", label: translate($lang, "name") },
            { key: "lang", label: translate($lang, "lang") },
            { key: "num_of_data_sources", label: translate($lang, "datasources") },
            { key: "num_of_knowledge_items", label: translate($lang, "knowledgeitems") },
        ]}
        excludeFields={["num_of_data_sources", "num_of_knowledge_items"]}
        filters={nameFilter}
        itemActionLabel={translate($lang, "viewknowledgeitems")}
        itemActionTestId={(item) => `view knowledge items ${item.name}`}
        onItemAction={(item) => {
            itemsKnowledgeBase = String(item.id);
            tab = "knowledge-item";
        }}
    />
{:else}
    <ResourceView
        readableName={translate($lang, "knowledgeitem")}
        apiUrl="/back/api/language-model/knowledge-items/"
        explanation={translate($lang, "knowledgeitemexplanation")}
        columns={[
            { key: "title", label: translate($lang, "title") },
            { key: "created_date", label: translate($lang, "created_date") },
            { key: "knowledge_base", label: translate($lang, "knowledgebase") },
        ]}
        filters={[
            {
                type: "select",
                placeholder: translate($lang, "knowledgebase"),
                field: "knowledge_base__id",
                endpoint: "/back/api/language-model/knowledge-bases/",
            },
            {
                type: "date",
                placeholder: translate($lang, "created_date"),
                field: "created_date",
                startPlaceholder: translate($lang, "startdate"),
                endPlaceholder: translate($lang, "enddate"),
                between: translate($lang, "to"),
            },
            ...nameFilter,
        ]}
        query={itemsKnowledgeBase ? { knowledge_base__id: itemsKnowledgeBase } : {}}
    />
{/if}
