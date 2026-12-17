<script lang="ts">
    import en from "$lib/locales/en.json";

    let { data, form } = $props();
    let email = $state("");
    let remember = $state(false);
    let forgotNotice = $state(false);
    $effect(() => {
        email = data.email;
        remember = data.remembered;
    });
</script>

<div class="login-page">
    {#if forgotNotice}
        <div class="message" role="alert">
            <svg class="message-icon" viewBox="0 0 1024 1024" aria-hidden="true">
                <path
                    fill="currentColor"
                    d="M512 64a448 448 0 1 1 0 896.064A448 448 0 0 1 512 64m67.2 275.072c33.28 0 60.288-23.104 60.288-57.344s-27.072-57.344-60.288-57.344c-33.28 0-60.16 23.104-60.16 57.344s26.88 57.344 60.16 57.344M590.912 699.2c0-6.848 2.368-24.64 1.024-34.752l-52.608 60.544c-10.88 11.456-24.512 19.392-30.912 17.28a12.992 12.992 0 0 1-8.256-14.72l87.68-276.992c7.168-35.136-12.544-67.2-54.336-71.296-44.096 0-108.992 44.736-148.48 101.504 0 6.784-1.28 23.68.064 33.792l52.544-60.608c10.88-11.328 23.552-19.328 29.952-17.152a12.8 12.8 0 0 1 7.808 16.128L388.48 728.576c-10.048 32.256 8.96 63.872 55.04 71.04 67.84 0 107.904-43.648 147.456-100.416z"
                />
            </svg>
            <p>{en.contactadmin}</p>
        </div>
    {/if}
    <div class="login-wrapper">
        <div class="chatfaq-logo-wrapper">
            <svg class="chatfaq-logo" width="40" height="37" viewBox="0 0 40 37" fill="none" aria-hidden="true">
                <path
                    d="M17.8622 27.3772C12.5664 27.3772 8.25856 23.0834 8.25856 17.8049C8.25856 12.5264 12.5664 8.23261 17.8622 8.23261V0C8.01286 0 0 7.98669 0 17.8039C0 27.6211 8.01286 35.6078 17.8622 35.6078V27.3762V27.3772Z"
                    fill="#463075"
                />
                <path d="M40.0004 36.2825H28.7822L16.7588 16.4619H27.978L40.0004 36.2825Z" fill="#CE0578" />
            </svg>
        </div>
        <h1 class="login-title">{en.welcometochatfaq}</h1>
        <p class="login-subtitle">{en.pleaseenteryourdetails}</p>
        <form class="login-form" method="POST">
            <label>
                {en.email}
                <input
                    data-testid="email"
                    name="email"
                    type="email"
                    autocomplete="username"
                    placeholder={en.enteryouremail}
                    bind:value={email}
                />
            </label>
            <label class="password">
                {en.password}
                <input
                    data-testid="password"
                    name="password"
                    type="password"
                    autocomplete="current-password"
                    placeholder={en.enteryourpassword}
                />
            </label>
            {#if form?.error}
                <p class="error">{form.error}</p>
            {/if}
            <div class="remember-row">
                <label class="remember">
                    <input name="remember" type="checkbox" bind:checked={remember} />
                    <span class="box"></span>
                    {en.rememberme}
                </label>
                <button class="forgot" type="button" onclick={() => (forgotNotice = true)}>Forgot password?</button>
            </div>
            <button data-testid="login" type="submit">{en.login}</button>
        </form>
    </div>
</div>

<style>
    .login-page {
        position: fixed;
        inset: 0;
        background: #f2f0f7;
    }

    .login-wrapper {
        width: 330px;
        position: absolute;
        top: calc(50% - 9px);
        left: 50%;
        transform: translate(-50%, -50%);
    }

    .chatfaq-logo-wrapper {
        display: flex;
        justify-content: center;
        margin-bottom: 60px;
    }

    .login-title {
        font-family: Montserrat, sans-serif;
        font-size: 24px;
        font-weight: 700;
        line-height: 30px;
        text-align: left;
        margin: 0;
        white-space: nowrap;
    }

    .login-subtitle {
        font-size: 14px;
        font-weight: 400;
        line-height: 20px;
        margin: 8px 0 0;
    }

    .login-form {
        margin-top: 32px;
    }

    label {
        display: block;
        color: #463075;
        font-size: 14px;
        font-weight: 600;
        line-height: 20px;
    }

    .password {
        margin-top: 32px;
    }

    input[type="email"],
    input[type="password"] {
        display: block;
        width: 100%;
        height: 40px;
        margin-top: 8px;
        padding: 9px 16px 11px;
        border-radius: 10px;
        border: 1px solid #e7e8e9;
        background: white;
        box-sizing: border-box;
        font: inherit;
        font-weight: 400;
    }

    input::placeholder {
        color: #80858d;
    }

    .remember-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-top: 16px;
    }

    .remember {
        position: relative;
        display: flex;
        align-items: center;
        gap: 8px;
        color: #80858d;
        font-weight: 400;
    }

    .remember input {
        position: absolute;
        opacity: 0;
        width: 14px;
        height: 14px;
        margin: 0;
    }

    .remember .box {
        width: 14px;
        height: 14px;
        border: 1px solid #dcdfe6;
        border-radius: 2px;
        background: white;
        flex: none;
    }

    .forgot {
        padding: 0;
        border: 0;
        background: transparent;
        color: #545a64;
        text-decoration: underline;
        cursor: pointer;
        font: inherit;
    }

    .message {
        position: fixed;
        top: 20px;
        left: 50%;
        z-index: 5;
        display: flex;
        align-items: center;
        width: fit-content;
        max-width: calc(100% - 32px);
        padding: 11px 15px;
        border: 1px solid #e9e9eb;
        border-radius: 4px;
        background: #f4f4f5;
        color: #909399;
        transform: translateX(-50%);
        box-sizing: border-box;
    }

    .message-icon {
        width: 16px;
        height: 16px;
        margin-right: 8px;
        flex: none;
    }

    .message p {
        margin: 0;
        font-size: 14px;
        font-weight: 400;
        line-height: 16px;
    }

    .error {
        margin: 8px 0 0;
        color: #ce0578;
        font-size: 14px;
        font-weight: 400;
    }

    button[data-testid="login"] {
        width: 100%;
        height: 36px;
        margin-top: 50px;
        padding: 8px 32px;
        border: 0;
        border-radius: 8px;
        background: #463075;
        color: white;
        font-family: "Open Sans", sans-serif;
        font-size: 14px;
        font-weight: 500;
        line-height: 20px;
        cursor: pointer;
    }
</style>
