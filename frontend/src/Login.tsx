import { useState, type FormEvent } from "react";
import { useLocation, useNavigate } from "react-router";
import { useAuth } from "./auth";

export default function Login() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [error, setError] = useState("");

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    try {
      await login(String(form.get("username")), String(form.get("password")));
      navigate(location.state?.from ?? "/profile", { replace: true });
    } catch {
      setError("İstifadəçi adı və ya parol yanlışdır.");
    }
  }

  return (
    <form onSubmit={submit}>
      <h1>Daxil ol</h1>
      <label>
        İstifadəçi adı
        <input name="username" autoComplete="username" required />
      </label>
      <label>
        Parol
        <input name="password" type="password" autoComplete="current-password" required />
      </label>
      {error && <p className="error">{error}</p>}
      <button>Daxil ol</button>
    </form>
  );
}
