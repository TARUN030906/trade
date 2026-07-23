"use client";

import React, { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { useAuthStore } from "../store/authStore";

interface Workspace {
    id: string;
    name: string;
    description?: string;
    organization_id: string;
}

interface Organization {
    id: string;
    name: string;
    slug: string;
}

interface UserSession {
    id: string;
    token_prefix: string;
    expires_at: string;
}

export default function Home() {
    const router = useRouter();
    const { user, accessToken, clearAuth } = useAuthStore();

    const [workspaces, setWorkspaces] = useState<Workspace[]>([]);
    const [organizations, setOrganizations] = useState<Organization[]>([]);
    const [sessions, setSessions] = useState<UserSession[]>([]);
    const [activeWS, setActiveWS] = useState<string | null>(null);

    // Forms inputs
    const [newWSName, setNewWSName] = useState("");
    const [newOrgName, setNewOrgName] = useState("");
    const [inviteEmail, setInviteEmail] = useState("");
    const [inviteRole, setInviteRole] = useState("member");

    // Mock members lists
    const [members, setMembers] = useState([
        { id: "1", username: "trader_bob", email: "bob@alphaforge.ai", role: "admin" },
        { id: "2", username: "quant_alice", email: "alice@alphaforge.ai", role: "member" }
    ]);

    const [error, setError] = useState<string | null>(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        if (!accessToken) {
            router.push("/login");
            return;
        }

        const fetchData = async () => {
            try {
                setError(null);

                // 1. Fetch Workspaces
                const wsRes = await fetch("http://localhost:8000/workspaces", {
                    headers: { Authorization: `Bearer ${accessToken}` }
                });
                if (wsRes.ok) {
                    const wsData = await wsRes.json();
                    setWorkspaces(wsData);
                    if (wsData.length > 0) setActiveWS(wsData[0].id);
                }

                // 2. Fetch Organizations
                const orgRes = await fetch("http://localhost:8000/organizations", {
                    headers: { Authorization: `Bearer ${accessToken}` }
                });
                if (orgRes.ok) {
                    const orgData = await orgRes.json();
                    setOrganizations(orgData);
                }

                // 3. Fetch Sessions
                const sessRes = await fetch("http://localhost:8000/sessions", {
                    headers: { Authorization: `Bearer ${accessToken}` }
                });
                if (sessRes.ok) {
                    const sessData = await sessRes.json();
                    setSessions(sessData);
                }

            } catch (err: any) {
                setError(err.message || "Failed to load dashboard data");
            } finally {
                setLoading(false);
            }
        };

        fetchData();
    }, [accessToken]);

    const handleCreateWorkspace = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!newWSName) return;
        if (organizations.length === 0) {
            alert("Please create an organization first");
            return;
        }

        try {
            const res = await fetch("http://localhost:8000/workspaces", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    Authorization: `Bearer ${accessToken}`
                },
                body: JSON.stringify({
                    name: newWSName,
                    description: "New trade desk workspace",
                    organization_id: organizations[0].id
                })
            });

            if (!res.ok) throw new Error("Workspace creation failed");
            const data = await res.json();
            setWorkspaces([...workspaces, data]);
            setActiveWS(data.id);
            setNewWSName("");
        } catch (err: any) {
            alert(err.message);
        }
    };

    const handleCreateOrg = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!newOrgName) return;

        try {
            const res = await fetch("http://localhost:8000/organizations", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    Authorization: `Bearer ${accessToken}`
                },
                body: JSON.stringify({
                    name: newOrgName,
                    slug: newOrgName.toLowerCase().replace(/\s+/g, "-")
                })
            });

            if (!res.ok) throw new Error("Organization creation failed");
            const data = await res.json();
            setOrganizations([...organizations, data]);
            setNewOrgName("");

            // Auto fetch/refresh workspaces list
            const wsRes = await fetch("http://localhost:8000/workspaces", {
                headers: { Authorization: `Bearer ${accessToken}` }
            });
            if (wsRes.ok) {
                setWorkspaces(await wsRes.json());
            }
        } catch (err: any) {
            alert(err.message);
        }
    };

    const handleInviteMember = (e: React.FormEvent) => {
        e.preventDefault();
        if (!inviteEmail) return;
        const newMember = {
            id: String(members.length + 1),
            username: inviteEmail.split("@")[0],
            email: inviteEmail,
            role: inviteRole
        };
        setMembers([...members, newMember]);
        setInviteEmail("");
        alert(`Invitation sent to ${inviteEmail}`);
    };

    const handleRemoveMember = (id: string) => {
        setMembers(members.filter(m => m.id !== id));
    };

    const handleRevokeSession = async (tokenPrefix: string) => {
        try {
            // Simulate OAuth revocation helper
            const res = await fetch("http://localhost:8000/auth/logout", {
                method: "POST",
                headers: { Authorization: `Bearer ${accessToken}` }
            });
            if (!res.ok) throw new Error("Failed to revoke session");
            setSessions(sessions.filter(s => !s.token_prefix.startsWith(tokenPrefix)));
            alert("Session revoked successfully");
        } catch (err: any) {
            alert(err.message);
        }
    };

    if (loading) {
        return (
            <main className="min-h-screen bg-[#05070f] flex items-center justify-center text-white">
                <p className="text-sm tracking-widest animate-pulse">Loading Identity Context...</p>
            </main>
        );
    }

    return (
        <main className="min-h-screen bg-[#05070f] text-slate-100 p-8">
            {/* Top Navigation Banner */}
            <header className="max-w-6xl mx-auto flex justify-between items-center bg-slate-900/30 border border-white/5 rounded-2xl p-6 mb-8 backdrop-blur-md">
                <div>
                    <h1 className="text-xl font-bold bg-gradient-to-r from-blue-400 to-indigo-400 bg-clip-text text-transparent">
                        AlphaForge Identity Desk
                    </h1>
                    <p className="text-xs text-slate-400 mt-1">Logged in as: <span className="text-slate-200">{user?.username} ({user?.email})</span></p>
                </div>
                <div className="flex space-x-3">
                    <Link href="/profile" className="px-4 py-2 border border-white/10 rounded-lg text-xs font-semibold hover:bg-white/5 transition-colors">
                        Profile Settings
                    </Link>
                    <button
                        onClick={() => {
                            clearAuth();
                            router.push("/login");
                        }}
                        className="px-4 py-2 bg-red-950/20 border border-red-900/30 text-red-400 rounded-lg text-xs font-semibold hover:bg-red-950/40"
                    >
                        Logout
                    </button>
                </div>
            </header>

            {error && (
                <div className="max-w-6xl mx-auto p-4 bg-red-950/20 border border-red-900/20 text-xs text-red-500 rounded-xl mb-6">
                    {error}
                </div>
            )}

            {/* Main Grid Desk layout */}
            <div className="max-w-6xl mx-auto grid grid-cols-1 md:grid-cols-2 gap-8">

                {/* Left Side: Workspaces Manager */}
                <section className="bg-slate-900/10 border border-white/5 rounded-2xl p-6 space-y-6">
                    <div className="border-b border-white/5 pb-3">
                        <h3 className="text-lg font-bold text-white">Workspaces Selector</h3>
                        <p className="text-xs text-slate-450">Partition strategies, layouts and analytics snapshots.</p>
                    </div>

                    <div className="space-y-2">
                        {workspaces.map((ws) => (
                            <div
                                key={ws.id}
                                onClick={() => setActiveWS(ws.id)}
                                className={`p-4 rounded-xl border transition-all cursor-pointer flex justify-between items-center ${activeWS === ws.id
                                        ? "bg-blue-950/20 border-blue-500/40 text-white"
                                        : "bg-slate-950/40 border-white/5 text-slate-350 hover:bg-slate-900/30"
                                    }`}
                            >
                                <div>
                                    <h4 className="text-sm font-semibold">{ws.name}</h4>
                                    <span className="text-[10px] text-slate-450 block truncate max-w-xs">{ws.description}</span>
                                </div>
                                {activeWS === ws.id && (
                                    <span className="text-[10px] bg-blue-500/20 text-blue-450 px-2 py-0.5 rounded border border-blue-500/30">
                                        Active
                                    </span>
                                )}
                            </div>
                        ))}
                    </div>

                    {/* Create Workspace */}
                    <form onSubmit={handleCreateWorkspace} className="flex gap-2">
                        <input
                            type="text"
                            required
                            value={newWSName}
                            onChange={(e) => setNewWSName(e.target.value)}
                            className="flex-1 bg-slate-950/60 border border-white/5 rounded-lg px-3 py-1.5 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-blue-500/50"
                            placeholder="e.g. Backtesting Sandbox"
                        />
                        <button type="submit" className="px-4 py-1.5 bg-blue-600 text-white text-xs font-semibold rounded-lg hover:bg-blue-700">
                            Add Workspace
                        </button>
                    </form>
                </section>

                {/* Right Side: Organizations & Members Manager */}
                <section className="bg-slate-900/10 border border-white/5 rounded-2xl p-6 space-y-6">
                    <div className="border-b border-white/5 pb-3">
                        <h3 className="text-lg font-bold text-white">Teams & Organizations</h3>
                        <p className="text-xs text-slate-450">Collaborate with quant researchers and asset managers.</p>
                    </div>

                    {organizations.length === 0 ? (
                        <form onSubmit={handleCreateOrg} className="space-y-2">
                            <label className="text-xs text-slate-400 block">Create Organization to start modeling</label>
                            <div className="flex gap-2">
                                <input
                                    type="text"
                                    required
                                    value={newOrgName}
                                    onChange={(e) => setNewOrgName(e.target.value)}
                                    className="flex-1 bg-slate-950/60 border border-white/5 rounded-lg px-3 py-1.5 text-xs text-white placeholder-slate-500"
                                    placeholder="Organization Title"
                                />
                                <button type="submit" className="px-4 py-1.5 bg-blue-650 text-white text-xs font-semibold rounded-lg">
                                    Create Org
                                </button>
                            </div>
                        </form>
                    ) : (
                        <div className="space-y-4">
                            <div className="p-3 bg-slate-950/30 border border-white/5 rounded-xl text-xs space-y-1">
                                <div><span className="text-slate-450">Organization:</span> {organizations[0].name}</div>
                                <div><span className="text-slate-450">Slug Code:</span> {organizations[0].slug}</div>
                            </div>

                            {/* Members Inviter */}
                            <form onSubmit={handleInviteMember} className="space-y-2">
                                <label className="text-xs text-slate-400 block">Invite Team Member</label>
                                <div className="flex gap-2">
                                    <input
                                        type="email"
                                        required
                                        value={inviteEmail}
                                        onChange={(e) => setInviteEmail(e.target.value)}
                                        className="flex-1 bg-slate-950/60 border border-white/5 rounded-lg px-3 py-1.5 text-xs text-white"
                                        placeholder="email@alphaforge.ai"
                                    />
                                    <select
                                        value={inviteRole}
                                        onChange={(e) => setInviteRole(e.target.value)}
                                        className="bg-slate-950 border border-white/5 rounded-lg text-xs px-2 text-white"
                                    >
                                        <option value="member">Member</option>
                                        <option value="admin">Admin</option>
                                        <option value="viewer">Viewer</option>
                                    </select>
                                    <button type="submit" className="px-3 py-1.5 bg-blue-600 text-white text-xs font-semibold rounded-lg">
                                        Invite
                                    </button>
                                </div>
                            </form>

                            {/* Active Members Listing */}
                            <div className="space-y-2">
                                <div className="text-xs font-semibold text-slate-400">Organization Members</div>
                                {members.map((m) => (
                                    <div key={m.id} className="flex justify-between items-center p-3 bg-slate-950/40 border border-white/5 rounded-lg text-xs">
                                        <div>
                                            <div className="font-semibold text-white">{m.username}</div>
                                            <div className="text-[10px] text-slate-450">{m.email}</div>
                                        </div>
                                        <div className="flex items-center space-x-2">
                                            <span className="text-[10px] px-2 py-0.5 bg-slate-900 border border-white/10 text-slate-400 rounded-full">
                                                {m.role}
                                            </span>
                                            <button
                                                onClick={() => handleRemoveMember(m.id)}
                                                className="text-red-400 hover:text-red-300 text-[10px]"
                                            >
                                                Remove
                                            </button>
                                        </div>
                                    </div>
                                ))}
                            </div>
                        </div>
                    )}
                </section>

                {/* Bottom Span: Active Devices / Sessions Storage Manager */}
                <section className="bg-slate-900/10 border border-white/5 rounded-2xl p-6 md:col-span-2 space-y-4">
                    <div className="border-b border-white/5 pb-3">
                        <h3 className="text-lg font-bold text-white">Active Device Session Manager</h3>
                        <p className="text-xs text-slate-450">Review security tokens currently active for this trading identity.</p>
                    </div>

                    <div className="space-y-2">
                        {sessions.map((s) => (
                            <div key={s.id} className="flex justify-between items-center p-4 bg-slate-950/40 border border-white/5 rounded-xl text-xs">
                                <div>
                                    <div className="font-mono text-white text-xs">Access Token: {s.token_prefix}</div>
                                    <div className="text-[10px] text-slate-450 mt-1">TTL Limit Expires: {s.expires_at}</div>
                                </div>
                                <button
                                    onClick={() => handleRevokeSession(s.token_prefix)}
                                    className="px-3 py-1.5 bg-red-950/20 border border-red-900/30 text-red-400 rounded-lg hover:bg-red-950/40 transition-colors"
                                >
                                    Revoke Device
                                </button>
                            </div>
                        ))}
                    </div>
                </section>

            </div>
        </main>
    );
}
