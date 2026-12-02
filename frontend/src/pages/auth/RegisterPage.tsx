import { useState, type FormEvent } from "react";
import { useMutation } from "@tanstack/react-query";
import { Link } from "react-router-dom";

import { useAuth } from "../../auth/useAuth";
import { errorText } from "../../utils/errors";

const MIN_PASSWORD_LENGTH = 8;
const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

function validate(form: { display_name: string; email: string; password: string }): string | null {
  if (!form.display_name.trim()) return "Вкажіть ім'я";
  if (!EMAIL_PATTERN.test(form.email.trim())) return "Вкажіть коректну адресу email";
  if (form.password.length < MIN_PASSWORD_LENGTH) {
    return `Пароль має містити щонайменше ${MIN_PASSWORD_LENGTH} символів`;
  }
  return null;
}

export function RegisterPage() {
  const { register } = useAuth();
  const [form, setForm] = useState({ display_name: "", email: "", password: "" });
  const [validationError, setValidationError] = useState<string | null>(null);
  // GuestRoute sends the new user to /profile once they are logged in.
  const mutation = useMutation({ mutationFn: register });
  const error = validationError ?? (mutation.isError ? errorText(mutation.error) : null);
  const submitting = mutation.isPending;

  const update = (field: keyof typeof form) => (value: string) =>
    setForm((current) => ({ ...current, [field]: value }));

  const handleSubmit = (event: FormEvent) => {
    event.preventDefault();
    const problem = validate(form);
    setValidationError(problem);
    if (problem) return;
    mutation.mutate({ ...form, display_name: form.display_name.trim(), email: form.email.trim() });
  };

  return (
    <div className="auth-page">
      <form className="card auth-card" onSubmit={handleSubmit} noValidate>
        <h1>Реєстрація</h1>
        <label className="field">
          Ім'я
          <input
            required
            maxLength={100}
            value={form.display_name}
            onChange={(event) => update("display_name")(event.target.value)}
          />
        </label>
        <label className="field">
          Email
          <input
            type="email"
            required
            autoComplete="email"
            value={form.email}
            onChange={(event) => update("email")(event.target.value)}
          />
        </label>
        <label className="field">
          Пароль
          <input
            type="password"
            required
            autoComplete="new-password"
            value={form.password}
            onChange={(event) => update("password")(event.target.value)}
          />
        </label>
        {error && (
          <p className="alert alert--error" role="alert">
            {error}
          </p>
        )}
        <button type="submit" className="btn btn--primary" disabled={submitting}>
          {submitting ? "Реєстрація…" : "Зареєструватися"}
        </button>
        <p className="muted">
          Вже маєте акаунт? <Link to="/login">Увійти</Link>
        </p>
      </form>
    </div>
  );
}
