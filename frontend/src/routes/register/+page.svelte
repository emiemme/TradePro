<script>
    import { setAuth, setUser } from "$lib/stores/auth.js";
    import { goto } from "$app/navigation";
    import { register } from "$lib/api/auth.js";

    let name = "";
    let email = "";
    let password = "";
    let confirmPassword = "";
    let errorMessage = "";
    let successMessage = "";
    let loading = false;

    const validateEmail = (email) => {
        const re = /^(([^<>()[\]\\.,;:\s@"]+(\.[^<>()[\]\\.,;:\s@"]+)*)|(".+"))@((\[[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}])|(([a-zA-Z\-0-9]+\.)+[a-zA-Z]{2,}))$/;
        return re.test(String(email).toLowerCase());
    }

    const handleSubmit = async (e) => {
        e.preventDefault();
        errorMessage = "";
        successMessage = "";

        if (!validateEmail(email)) {
            errorMessage = "Inserisci un indirizzo email valido.";
            return;
        }

        if (password !== confirmPassword) {
            errorMessage = "Le password non coincidono";
            return;
        }

        if (password.length < 8) {
            errorMessage = "La password deve essere di almeno 8 caratteri";
            return;
        }

        loading = true;

        try {
            const response = await register(name, email, password);
            setAuth(response.access_token, response.user);
            setUser(response.user);
            successMessage = "Registrazione completata! Reindirizzamento...";
            setTimeout(() => {
                goto("/dashboard");
            }, 1000);
        } catch (error) {
            errorMessage = error.message;
        } finally {
            loading = false;
        }
    };
</script>

<div class="register-page">
    <div class="register-card">
        <h2>Crea il tuo Account</h2>
        <form on:submit={handleSubmit}>
            <div class="form-group">
                <label for="name">Nome</label>
                <input type="text" id="name" bind:value={name} placeholder="Il tuo nome" required />
            </div>
            <div class="form-group">
                <label for="email">Email</label>
                <input type="email" id="email" bind:value={email} placeholder="La tua email" required />
            </div>
            <div class="form-group">
                <label for="password">Password</label>
                <input type="password" id="password" bind:value={password} placeholder="Crea una password" required />
            </div>
            <div class="form-group">
                <label for="confirmPassword">Conferma Password</label>
                <input type="password" id="confirmPassword" bind:value={confirmPassword} placeholder="Conferma la password" required />
            </div>
            {#if errorMessage}
                <div class="error-message">{errorMessage}</div>
            {/if}
            {#if successMessage}
                <div class="success-message">{successMessage}</div>
            {/if}
            <button type="submit" class="register-btn" disabled={loading}>
                {loading ? 'Registrazione in corso...' : 'Crea Account'}
            </button>
        </form>
    </div>

    <div class="login-prompt">
        Hai già un account? <a href="/login">Accedi</a>
    </div>
</div>

<style>
    .register-page {
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        min-height: 100vh;
        background: #0a0a0a;
        padding: 2rem;
    }

    .register-card {
        background: #1a1a1a;
        padding: 2.5rem;
        box-shadow: 0 4px 20px rgba(255, 127, 0, 0.1);
        border-radius: 12px;
        width: 100%;
        max-width: 400px;
        text-align: center;
        border: 1px solid #2a2a2a;
    }

    .register-card h2 {
        margin-bottom: 2rem;
        font-size: 1.8rem;
        color: #fff;
    }

    .form-group {
        margin-bottom: 1.25rem;
        text-align: left;
    }

    .form-group label {
        display: block;
        margin-bottom: 0.5rem;
        font-weight: 500;
        color: #aaa;
    }

    .form-group input {
        width: 100%;
        padding: 0.85rem;
        border: 1px solid #333;
        border-radius: 8px;
        font-size: 1rem;
        background: #0a0a0a;
        color: #fff;
        transition: all 0.3s ease;
        box-sizing: border-box;
    }

    .form-group input:focus {
        outline: none;
        border-color: #ff7f00;
        box-shadow: 0 0 0 3px rgba(255, 127, 0, 0.1);
    }

    .error-message {
        background: rgba(255, 0, 0, 0.1);
        border: 1px solid #ff4444;
        color: #ff4444;
        padding: 0.75rem;
        border-radius: 8px;
        margin-bottom: 1rem;
        font-size: 0.9rem;
    }

    .success-message {
        background: rgba(0, 255, 0, 0.1);
        border: 1px solid #00cc00;
        color: #00cc00;
        padding: 0.75rem;
        border-radius: 8px;
        margin-bottom: 1rem;
        font-size: 0.9rem;
    }

    .register-btn {
        width: 100%;
        padding: 0.85rem;
        background: linear-gradient(135deg, #ff7f00 0%, #e66f00 100%);
        border: none;
        color: #fff;
        font-size: 1.1rem;
        font-weight: 600;
        border-radius: 8px;
        cursor: pointer;
        margin-top: 0.5rem;
        transition: all 0.3s ease;
    }

    .register-btn:hover:not(:disabled) {
        transform: translateY(-2px);
        box-shadow: 0 10px 30px rgba(255, 127, 0, 0.3);
    }

    .register-btn:disabled {
        opacity: 0.6;
        cursor: not-allowed;
    }

    .login-prompt {
        margin-top: 2rem;
        padding: 1rem 2rem;
        background: #1a1a1a;
        border: 1px solid #2a2a2a;
        border-radius: 8px;
        width: 100%;
        max-width: 400px;
        text-align: center;
        font-size: 1rem;
        color: #aaa;
    }

    .login-prompt a {
        color: #ff7f00;
        text-decoration: none;
        font-weight: 600;
        transition: color 0.3s ease;
    }

    .login-prompt a:hover {
        color: #ff9500;
    }
</style>
