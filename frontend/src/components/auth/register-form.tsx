"use client";

import { type FormEvent, useState } from "react";
import { useRouter } from "next/navigation";
import { Eye, EyeOff, Loader2 } from "lucide-react";
import { toast } from "sonner";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { ApiError, authApi } from "@/lib/api";
import { useAuthStore } from "@/store/use-auth-store";

const FIELD =
  "border-white/15 bg-white/5 text-white placeholder:text-zinc-500 focus-visible:border-white/30";

/** Lightweight client-side validation mirroring the backend rules. */
function validate(fields: {
  fullName: string;
  email: string;
  username: string;
  password: string;
}): string | null {
  const name = fields.fullName.trim();
  if (name) {
    if (/\d/.test(name)) return "A name can't contain numbers.";
    // Letters (any script), spaces, hyphens, apostrophes and periods only.
    if (!/^[^\d~!@#$%^&*()_+=[\]{}|\\;:"<>?/,]+$/u.test(name) || !/\p{L}/u.test(name))
      return "Enter a real name (letters, spaces, hyphens and apostrophes only).";
  }
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(fields.email)) return "Enter a valid email address.";
  if (!/^[a-zA-Z0-9_.-]{3,50}$/.test(fields.username))
    return "Username must be 3–50 characters (letters, numbers, . _ -).";
  if (fields.password.length < 8) return "Password must be at least 8 characters.";
  if (!/[a-zA-Z]/.test(fields.password) || !/\d/.test(fields.password))
    return "Password must include both letters and numbers.";
  return null;
}

/** Score a password 0–4 for the strength meter (mirrors the backend rule). */
function passwordStrength(pw: string): { score: number; label: string; color: string } {
  let score = 0;
  if (pw.length >= 8) score++;
  if (/[a-zA-Z]/.test(pw) && /\d/.test(pw)) score++;
  if (pw.length >= 12) score++;
  if (/[^a-zA-Z0-9]/.test(pw)) score++;
  const label = ["Too weak", "Weak", "Fair", "Good", "Strong"][score];
  const color = ["bg-red-500", "bg-red-500", "bg-gold", "bg-cyan", "bg-emerald"][score];
  return { score, label, color };
}

export function RegisterForm() {
  const router = useRouter();
  const setTokens = useAuthStore((s) => s.setTokens);
  const setUser = useAuthStore((s) => s.setUser);

  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const pwStrength = passwordStrength(password);

  async function handleSubmit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const validationError = validate({ fullName, email, username, password });
    if (validationError) {
      setError(validationError);
      return;
    }
    setError(null);
    setLoading(true);
    try {
      await authApi.register({
        email,
        username,
        password,
        full_name: fullName || undefined,
      });
      // Auto sign-in for a seamless first experience.
      const tokens = await authApi.login(email, password);
      setTokens(tokens.access_token, tokens.refresh_token);
      const user = await authApi.me();
      setUser(user);
      toast.success("Welcome aboard! Your account is ready.");
      router.replace("/dashboard");
    } catch (err) {
      const message =
        err instanceof ApiError ? err.message : "Unable to create your account. Please try again.";
      setError(message);
      toast.error(message);
      setLoading(false);
    }
  }

  return (
    <form onSubmit={handleSubmit} noValidate className="space-y-4">
      <div className="space-y-2">
        <Label htmlFor="full_name" className="text-zinc-300">
          Full name <span className="text-zinc-500">(optional)</span>
        </Label>
        <Input
          id="full_name"
          autoComplete="name"
          placeholder="Ada Lovelace"
          value={fullName}
          onChange={(e) => setFullName(e.target.value)}
          className={FIELD}
        />
      </div>

      <div className="space-y-2">
        <Label htmlFor="email" className="text-zinc-300">
          Email
        </Label>
        <Input
          id="email"
          type="email"
          autoComplete="email"
          required
          placeholder="you@example.com"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          className={FIELD}
        />
      </div>

      <div className="space-y-2">
        <Label htmlFor="username" className="text-zinc-300">
          Username
        </Label>
        <Input
          id="username"
          autoComplete="username"
          required
          placeholder="adalovelace"
          value={username}
          onChange={(e) => setUsername(e.target.value)}
          className={FIELD}
        />
      </div>

      <div className="space-y-2">
        <Label htmlFor="password" className="text-zinc-300">
          Password
        </Label>
        <div className="relative">
          <Input
            id="password"
            type={showPassword ? "text" : "password"}
            autoComplete="new-password"
            required
            placeholder="At least 8 characters"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className={`${FIELD} pr-10`}
          />
          <button
            type="button"
            onClick={() => setShowPassword((v) => !v)}
            aria-label={showPassword ? "Hide password" : "Show password"}
            className="absolute top-1/2 right-2 -translate-y-1/2 rounded p-1 text-zinc-400 hover:text-white focus-visible:ring-2 focus-visible:ring-white/40 focus-visible:outline-none"
          >
            {showPassword ? <EyeOff className="size-4" /> : <Eye className="size-4" />}
          </button>
        </div>
        {password && (
          <div className="space-y-1">
            <div className="flex gap-1" aria-hidden>
              {[0, 1, 2, 3].map((i) => (
                <span
                  key={i}
                  className={`h-1 flex-1 rounded-full transition-colors ${
                    i < pwStrength.score ? pwStrength.color : "bg-white/10"
                  }`}
                />
              ))}
            </div>
            <p className="text-xs text-zinc-400">Password strength: {pwStrength.label}</p>
          </div>
        )}
      </div>

      {error && (
        <p role="alert" className="text-sm text-red-400">
          {error}
        </p>
      )}

      <Button
        type="submit"
        disabled={loading}
        className="h-11 w-full bg-white font-medium text-black hover:bg-zinc-200"
      >
        {loading ? <Loader2 className="size-4 animate-spin" /> : "Create account"}
      </Button>
    </form>
  );
}
