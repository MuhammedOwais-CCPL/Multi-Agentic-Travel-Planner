import type { Metadata } from "next";
import Link from "next/link";

import { AuthHero } from "@/components/auth/auth-hero";
import { LoginForm } from "@/components/auth/login-form";

export const metadata: Metadata = {
  title: "Sign in",
};

export default function LoginPage() {
  return (
    <AuthHero
      heading="Welcome back"
      subheading="Sign in to continue planning your next adventure."
      footer={
        <>
          New here?{" "}
          <Link href="/register" className="font-medium text-white hover:underline">
            Create an account
          </Link>
        </>
      }
    >
      <LoginForm />
    </AuthHero>
  );
}
