/** Site footer — navigation columns, brand, socials, and legal line. */

import { AtSign, Globe, X } from "lucide-react";

import { Container } from "@/components/landing/container";
import { Logo } from "@/components/landing/logo";
import { siteConfig } from "@/config/site";

const COLUMNS = [
  {
    heading: "Product",
    links: ["Features", "How it works", "The agents", "Pricing", "Changelog"],
  },
  {
    heading: "Company",
    links: ["About", "Careers", "Blog", "Press", "Contact"],
  },
  {
    heading: "Resources",
    links: ["Help center", "Travel guides", "API", "Status", "Community"],
  },
  {
    heading: "Legal",
    links: ["Privacy", "Terms", "Security", "Cookies"],
  },
];

const SOCIALS = [
  { label: "Follow us on X", icon: X },
  { label: "Visit our website", icon: Globe },
  { label: "Email us", icon: AtSign },
];

export function SiteFooter() {
  const year = new Date().getFullYear();

  return (
    <footer className="border-t border-white/10 bg-[#060607]">
      <Container className="py-16">
        <div className="grid gap-12 lg:grid-cols-[1.5fr_repeat(4,1fr)]">
          <div className="max-w-xs">
            <Logo />
            <p className="mt-4 text-sm leading-relaxed text-zinc-500">
              The AI travel team that plans personalized, explainable trips — and follows you the
              whole way there.
            </p>
            <div className="mt-6 flex gap-2">
              {SOCIALS.map((social) => (
                <a
                  key={social.label}
                  href="#"
                  aria-label={social.label}
                  className="grid size-9 place-items-center rounded-lg border border-white/10 bg-white/[0.03] text-zinc-400 transition-colors hover:border-white/20 hover:text-white"
                >
                  <social.icon className="size-4" />
                </a>
              ))}
            </div>
          </div>

          {COLUMNS.map((column) => (
            <nav key={column.heading} aria-label={column.heading}>
              <h3 className="text-sm font-semibold text-white">{column.heading}</h3>
              <ul className="mt-4 space-y-3">
                {column.links.map((link) => (
                  <li key={link}>
                    <a
                      href="#"
                      className="text-sm text-zinc-500 transition-colors hover:text-zinc-200"
                    >
                      {link}
                    </a>
                  </li>
                ))}
              </ul>
            </nav>
          ))}
        </div>

        <div className="mt-14 flex flex-col items-center justify-between gap-4 border-t border-white/10 pt-8 sm:flex-row">
          <p className="text-sm text-zinc-500">
            © {year} {siteConfig.name}. All rights reserved.
          </p>
          <p className="text-sm text-zinc-600">Crafted for travelers, everywhere.</p>
        </div>
      </Container>
    </footer>
  );
}
