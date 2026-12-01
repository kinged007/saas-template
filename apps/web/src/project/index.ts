import type { ReactNode } from "react";
import type { MenuItem } from "../components/AppLayout";

export const projectResources = [];

export const projectRoutes: { path: string; element: ReactNode }[] = [];

export const projectMenuItems: MenuItem[] = [];

export const projectPermissionMap: Record<string, Record<string, string>> = {};
