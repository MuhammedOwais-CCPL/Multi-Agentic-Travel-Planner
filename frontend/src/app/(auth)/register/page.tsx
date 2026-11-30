import type { Metadata } from "next";
import Link from "next/link";

import { AuthHero } from "@/components/auth/auth-hero";
import { RegisterForm } from "@/components/auth/register-form";

export const metadata: Metadata = {
  title: "Create account",
};

export default function RegisterPage() {
  return (
    <AuthHero
      heading="Create your account"
      subheading="Start planning smarter trips with your own AI travel team."
      footer={
        <>
          Already have an account?{" "}
          <Link href="/login" className="font-medium text-white hover:underline">
            Sign in
          </Link>
        </>
      }
    >
      <RegisterForm />
    </AuthHero>
  );
}
