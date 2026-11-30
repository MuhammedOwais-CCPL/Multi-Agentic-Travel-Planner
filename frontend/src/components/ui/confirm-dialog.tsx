"use client";

/**
 * Reusable confirmation dialog for irreversible actions (deleting a trip,
 * removing a saved place, forgetting a memory). Guards against accidental
 * clicks so real progress isn't lost. Controlled: the parent owns `open`.
 */

import { Loader2 } from "lucide-react";

import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogClose,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";

export function ConfirmDialog({
  open,
  onOpenChange,
  title,
  description,
  confirmLabel = "Delete",
  cancelLabel = "Cancel",
  onConfirm,
  loading = false,
  destructive = true,
}: {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  title: string;
  description: React.ReactNode;
  confirmLabel?: string;
  cancelLabel?: string;
  onConfirm: () => void;
  loading?: boolean;
  destructive?: boolean;
}) {
  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>{title}</DialogTitle>
          <DialogDescription>{description}</DialogDescription>
        </DialogHeader>
        <DialogFooter>
          <DialogClose render={<Button variant="outline" />} className="h-11 px-5 text-base">
            {cancelLabel}
          </DialogClose>
          <Button
            onClick={onConfirm}
            disabled={loading}
            className={`h-11 px-5 text-base ${
              destructive ? "bg-rose-500 text-white hover:bg-rose-600" : ""
            }`}
          >
            {loading ? (
              <>
                <Loader2 className="size-5 animate-spin" /> Working…
              </>
            ) : (
              confirmLabel
            )}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
