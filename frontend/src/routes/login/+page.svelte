<script>
    import { setAuth, setUser, auth } from "$lib/stores/auth.js";
    import { goto } from "$app/navigation";
    import { login } from "$lib/api/auth.js";

    let email = "";
    let password = "";
    let errorMessage = "";
    let loading = false;

    const validateEmail = (email) => {
        const re = /^(([^<>()[\]\\.,;:\s@"]+(\.[^<>()[\]\\.,;:\s@"]+)*)|(".+"))@((\[[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}])|(([a-zA-Z\-0-9]+\.)+[a-zA-Z]{2,}))$/;
        return re.test(String(email).toLowerCase());
    }

    const handleSubmit = async (e) => {
        e.preventDefault();
        errorMessage = "";
        
        if (!validateEmail(email)) {
            errorMessage = "Inserisci un indirizzo email valido.";
            return;
        }

        loading = true;

        try {
            const response = await login(email, password);
            setAuth(response.access_token, response.user);
            setUser(response.user);
            goto("/dashboard");
        } catch (error) {
            errorMessage = error.message;
        } finally {
            loading = false;
        }
    };
</script>

<div class="login-page">
    <div class="login-card">
        <h2>Accedi a TradePro</h2>
        <form on:submit={handleSubmit}>
            <div class="form-group">
                <label for="email">Email</label>
                <input type="email" id="email" bind:value={email} placeholder="La tua email" required />
            </div>
            <div class="form-group">
                <label for="password">Password</label>
                <input type="password" id="password" bind:value={password} placeholder="La tua password" required />
                <a href="/forgot-password" class="forgot-password">Password dimenticata?</a>
            </div>
            {#if errorMessage}
                <div class="error-message">{errorMessage}</div>
            {/if}
            <button type="submit" class="signin-btn" disabled={loading}>
                {loading ? 'Accesso in corso...' : 'Accedi'}
            </button>
        </form>
    </div>

    <div class="register-prompt">
        Nuovo su TradePro? <a href="/register">Crea un account</a>
    </div>
</div>

<style>
    .login-page {
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        min-height: 100vh;
        background: #0a0a0a;
        padding: 2rem;
    }

    .login-card {
        background: #1a1a1a;
        padding: 2.5rem;
        box-shadow: 0 4px 20px rgba(255, 127, 0, 0.1);
        border-radius: 12px;
        width: 100%;
        max-width: 400px;
        text-align: center;
        border: 1px solid #2a2a2a;
    }

    .login-card h2 {
        margin-bottom: 2rem;
        font-size: 1.8rem;
        color: #fff;
    }

    .form-group {
        margin-bottom: 1.5rem;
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

    .forgot-password {
        display: block;
        margin-top: 0.5rem;
        font-size: 0.9rem;
        color: #ff7f00;
        text-decoration: none;
        transition: color 0.3s ease;
    }

    .forgot-password:hover {
        color: #ff9500;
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

    .signin-btn {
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

    .signin-btn:hover:not(:disabled) {
        transform: translateY(-2px);
        box-shadow: 0 10px 30px rgba(255, 127, 0, 0.3);
    }

    .signin-btn:disabled {
        opacity: 0.6;
        cursor: not-allowed;
    }

    .register-prompt {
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

    .register-prompt a {
        color: #ff7f00;
        text-decoration: none;
        font-weight: 600;
        transition: color 0.3s ease;
    }

    .register-prompt a:hover {
        color: #ff9500;
    }
</style>
