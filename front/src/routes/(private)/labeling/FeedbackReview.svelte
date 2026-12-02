<script lang="ts">
    import { apiFetch } from "$lib/api-fetch";
    let { messageId }: { messageId: string } = $props();

    let reviewId = $state<string | null>(null);
    let score = $state<number | null>(null);
    let kind = $state("");
    let message = $state("");
    let timer: ReturnType<typeof setTimeout> | undefined;

    async function load() {
        const response = await apiFetch(`/back/api/broker/admin-review/?message=${messageId}&limit=1`);
        if (!response.ok) return;
        const review = (await response.json()).results?.[0];
        reviewId = review?.id ?? null;
        score = review?.gen_review_val ?? null;
        kind = review?.gen_review_type ?? "";
        message = review?.gen_review_msg ?? "";
    }

    async function save() {
        const payload = {
            message: messageId,
            gen_review_val: score,
            gen_review_type: kind || null,
            gen_review_msg: message,
        };
        const response = await apiFetch(reviewId ? `/back/api/broker/admin-review/${reviewId}/` : "/back/api/broker/admin-review/", {
            method: reviewId ? "PATCH" : "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
        });
        if (response.ok && !reviewId) {
            const body = await response.json();
            reviewId = body.id ?? reviewId;
        }
    }

    $effect(() => {
        messageId;
        load();
    });
</script>

<div class="feedback">
    <h2>Rating</h2>
    <p>Read the guidelines in order to rate accordingly</p>
    <div class="ratings">
        {#each [0, 1, 2, 3, 4] as value}
            <button type="button" class:selected={score === value} onclick={() => { score = value; save(); }}>{value + 1}</button>
        {/each}
    </div>
    <h2>Feedback</h2>
    <select
        value={kind}
        onchange={(event) => {
            kind = event.currentTarget.value;
            save();
        }}
    >
        <option value=""></option>
        <option value="alternative_answer">Alternative Answer</option>
        <option value="review">Review</option>
    </select>
    <textarea
        rows="3"
        placeholder="Give an alternative answer"
        value={message}
        oninput={(event) => {
            message = event.currentTarget.value;
            clearTimeout(timer);
            timer = setTimeout(save, 400);
        }}
    ></textarea>
</div>

<style>
    h2 {
        margin: 16px 0 8px;
        color: #020c1c;
        font-size: 16px;
        font-weight: 600;
    }

    p {
        margin: 0 0 12px;
        color: #545a64;
        font-size: 14px;
    }

    .ratings {
        display: flex;
        gap: 8px;
    }

    .ratings button {
        width: 36px;
        height: 36px;
        border: 1px solid #dfdaea;
        border-radius: 8px;
        background: white;
        color: #463075;
        cursor: pointer;
    }

    .ratings button.selected {
        background: #463075;
        color: white;
    }

    select,
    textarea {
        display: block;
        width: 100%;
        margin-top: 8px;
        border: 1px solid #dcdfe6;
        border-radius: 8px;
        padding: 8px 12px;
        font: inherit;
    }

    textarea {
        resize: vertical;
    }
</style>
