import { useEffect } from "react";
import { useGetIdentity } from "@refinedev/core";

import { IDENTITY_QUERY_OPTIONS, useWorkspace } from "@/contexts/WorkspaceContext";
import type { Identity } from "@/types";

import i18n, { SUPPORTED_LOCALES } from "./index";
import { resolveLocale } from "./resolve";

/**
 * Applies the signed-in user's locale; renders nothing. Mounted inside
 * `AppLayout`, not `WorkspaceProvider`: an identity observer in the provider
 * wedges the identity query (see `WorkspaceContext.tsx`).
 */
export function LocaleSync() {
  const { data: identity } = useGetIdentity<Identity>({ queryOptions: IDENTITY_QUERY_OPTIONS });
  const { workspace } = useWorkspace();
  const lng = resolveLocale(
    {
      user: identity?.profile?.locale,
      workspace: workspace?.default_locale,
      browser: navigator.languages,
    },
    SUPPORTED_LOCALES,
  );
  useEffect(() => {
    if (i18n.language !== lng) void i18n.changeLanguage(lng);
  }, [lng]);
  return null;
}
