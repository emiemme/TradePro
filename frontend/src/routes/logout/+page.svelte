<script>
    import { onMount } from "svelte";
    import { goto } from "$app/navigation";
    import { logout } from "$lib/stores/auth.js";

    onMount(() => {
        logout();
        goto("/");
    });
</script>

<div class="logout-page">
    <p>Disconnessione in corso...</p>
</div>

<style>
    .logout-page {
        display: flex;
        justify-content: center;
        align-items: center;
        min-height: 50vh;
        color: #888;
    }
</style>
