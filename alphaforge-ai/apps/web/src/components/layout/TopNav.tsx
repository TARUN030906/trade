'use client';

import React from 'react';
import { Menu } from 'lucide-react';
import { cn } from '../../lib/utils';
import { useUIStore } from '../../store/ui-store';
import { WorkspaceSwitcher } from '../nav/WorkspaceSwitcher';
import { GlobalSearch } from '../nav/GlobalSearch';
import { NotificationCenter } from '../nav/NotificationCenter';
import { ThemeToggle } from '../nav/ThemeToggle';
import { UserMenu } from '../nav/UserMenu';
import { QuickCreate } from '../nav/QuickCreate';
import { Breadcrumb } from './Breadcrumb';

export function TopNav() {
    const { setSidebarOpen } = useUIStore();

    return (
        <header
            role="banner"
            className="fixed left-0 right-0 top-0 z-50 flex h-[var(--topnav-height)] items-center gap-3 border-b border-border bg-background/80 px-3 backdrop-blur-md sm:px-4"
        >
            {/* Mobile hamburger */}
            <button
                onClick={() => setSidebarOpen(true)}
                aria-label="Open sidebar"
                className="flex h-8 w-8 items-center justify-center rounded-lg text-muted-foreground hover:bg-accent hover:text-foreground transition-colors lg:hidden"
            >
                <Menu className="h-4 w-4" />
            </button>

            {/* Workspace switcher */}
            <WorkspaceSwitcher />

            {/* Breadcrumb — hide on small screens */}
            <div className="hidden items-center md:flex">
                <div className="h-4 w-px bg-border mx-2" />
                <Breadcrumb />
            </div>

            {/* Spacer */}
            <div className="flex-1" />

            {/* Right section */}
            <div className="flex items-center gap-1.5 sm:gap-2">
                <GlobalSearch />
                <div className="h-5 w-px bg-border" />
                <NotificationCenter />
                <ThemeToggle />
                <div className="h-5 w-px bg-border" />
                <QuickCreate />
                <div className="h-5 w-px bg-border" />
                <UserMenu />
            </div>
        </header>
    );
}
